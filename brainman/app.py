"""Aplicação principal BrainMan — orquestra widgets e lógica de negócio."""

from __future__ import annotations

import logging
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import pyperclip

from brainman import config
from brainman.data import DataManager
from brainman.models import Conversation
from brainman.theme import COLORS, apply_theme
from brainman.widgets.action_bar import ActionBar
from brainman.widgets.card import ConversationCard
from brainman.widgets.sidebar import Sidebar
from brainman.widgets.viewer import Viewer


log = logging.getLogger(__name__)


class BrainManApp(ctk.CTk):
    """Janela principal do BrainMan."""

    def __init__(self) -> None:
        super().__init__()

        self.title("BrainMan")
        self.geometry("1220x820")
        self.minsize(850, 520)
        apply_theme(self)

        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="brainman")
        self._scan_pending = False
        self.config_data = config.load_config()
        self.data_manager = DataManager(Path(config.get_active_profile_path()))

        self.current_conv: Conversation | None = None
        self.selected_card: ConversationCard | None = None

        self._build_layout()
        self._bind_shortcuts()
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.refresh_conversations_threaded()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def _on_closing(self) -> None:
        """Cleanup de recursos antes de fechar a janela."""
        self._executor.shutdown(wait=False, cancel_futures=True)
        self.destroy()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_layout(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True)

        # Sidebar
        profile_options = list(self.config_data.get("profiles", {}).keys()) + [
            "Escolher Outra Pasta..."
        ]
        active_prof = self.config_data.get("active_profile", profile_options[0])

        self.sidebar = Sidebar(
            container,
            profile_options=profile_options,
            active_profile=active_prof,
            on_profile_selected=self._on_profile_selected,
            on_refresh=self.refresh_conversations_threaded,
            on_select=self._select_conversation,
            on_delete=self._delete_conversation_prompt,
            on_pin=self._toggle_pin_conversation,
            on_search=self._on_search,
            on_clear_all=self._delete_all_conversations_prompt,
        )
        self.sidebar.pack(side="left", fill="y")

        # Divider
        ctk.CTkFrame(
            container, width=1, fg_color=COLORS["divider"], corner_radius=0
        ).pack(side="left", fill="y")

        # Main view
        main_frame = ctk.CTkFrame(container, fg_color=COLORS["canvas"], corner_radius=0)
        main_frame.pack(side="left", fill="both", expand=True)

        # Action bar
        self.action_bar = ActionBar(
            main_frame,
            on_pin=self._on_toggle_pin_current,
            on_copy=self._copy_to_clipboard,
            on_export=self._export_to_file,
            on_delete=self._delete_current_conversation,
        )
        self.action_bar.pack(fill="x", side="top")

        # Divider
        ctk.CTkFrame(
            main_frame, height=1, fg_color=COLORS["divider"], corner_radius=0
        ).pack(fill="x")

        # Viewer
        self.viewer = Viewer(main_frame)
        self.viewer.pack(fill="both", expand=True, padx=16, pady=12)

    # ------------------------------------------------------------------
    # Atalhos
    # ------------------------------------------------------------------

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-f>", lambda e: self.sidebar.focus_search())
        self.bind("<Control-F>", lambda e: self.sidebar.focus_search())
        self.bind("<Control-r>", lambda e: self.refresh_conversations_threaded())
        self.bind("<Control-R>", lambda e: self.refresh_conversations_threaded())
        self.bind("<Control-s>", lambda e: self._export_to_file())
        self.bind("<Control-S>", lambda e: self._export_to_file())
        self.bind("<Control-p>", lambda e: self._on_toggle_pin_current())
        self.bind("<Control-P>", lambda e: self._on_toggle_pin_current())
        self.bind("<Escape>", lambda e: self._on_escape())
        self.bind("<Delete>", lambda e: self._delete_current_conversation())

    def _on_escape(self) -> None:
        self.sidebar.clear_search()
        self.focus_set()
        self._on_search("")

    # ------------------------------------------------------------------
    # Perfil
    # ------------------------------------------------------------------

    def _on_profile_selected(self, choice: str) -> None:
        if choice == "Escolher Outra Pasta...":
            chosen = filedialog.askdirectory(
                title="Selecionar Pasta do Brain ou Antigravity"
            )
            if chosen:
                pname = Path(chosen).name
                config.add_custom_profile(f"Pasta: {pname}", chosen)
                self.config_data = config.load_config()
                self._update_profile_menu()
                self.data_manager.set_brain_dir(Path(chosen))
                self.refresh_conversations_threaded()
            else:
                self.sidebar.profile_menu.set(
                    self.config_data.get("active_profile", "")
                )
            return

        config.set_active_profile(choice)
        self.config_data = config.load_config()
        new_path = Path(self.config_data["profiles"][choice])
        self.data_manager.set_brain_dir(new_path)
        self.refresh_conversations_threaded()

    def _update_profile_menu(self) -> None:
        options = list(self.config_data.get("profiles", {}).keys()) + [
            "Escolher Outra Pasta..."
        ]
        active = self.config_data.get("active_profile", options[0])
        self.sidebar.update_profile_menu(options, active)

    # ------------------------------------------------------------------
    # Conversas — carregamento
    # ------------------------------------------------------------------

    def refresh_conversations_threaded(self) -> None:
        """Inicia varredura assíncrona de conversas."""
        if self._scan_pending:
            return
        self._scan_pending = True
        self.sidebar.set_footer_text("Escaneando...")
        self._executor.submit(self._scan_task)

    def _scan_task(self) -> None:
        self.data_manager.scan_conversations()
        self.after(0, self._on_scan_complete)

    def _on_scan_complete(self) -> None:
        self._scan_pending = False
        convs = self.data_manager.conversations
        self.sidebar.render_conversation_list(convs)
        if convs:
            first_card = (
                self.sidebar.card_widgets[0] if self.sidebar.card_widgets else None
            )
            self._select_conversation(convs[0], first_card)
        else:
            self.current_conv = None
            self.action_bar.set_empty_state("Nenhuma conversa encontrada")
            self.viewer.clear()

    # ------------------------------------------------------------------
    # Conversas — seleção
    # ------------------------------------------------------------------

    def _select_conversation(
        self,
        conv: Conversation,
        card_widget: ConversationCard | None = None,
    ) -> None:
        if self.selected_card:
            self.selected_card.set_selected(False)

        self.current_conv = self.data_manager.load_full_conversation(conv)

        if card_widget:
            self.selected_card = card_widget
            self.selected_card.set_selected(True)

        self.action_bar.update_for_conversation(conv)
        self.viewer.display_text(conv.to_markdown())

    # ------------------------------------------------------------------
    # Conversas — busca
    # ------------------------------------------------------------------

    def _on_search(self, query: str) -> None:
        if not query:
            filtered = self.data_manager.conversations
        else:
            filtered = [
                c
                for c in self.data_manager.conversations
                if query in c.title.lower()
                or query in c.id.lower()
                or query in c.raw_preview.lower()
            ]
        self.sidebar.render_conversation_list(filtered)

    # ------------------------------------------------------------------
    # Conversas — pin
    # ------------------------------------------------------------------

    def _toggle_pin_conversation(self, conv: Conversation) -> None:
        self.data_manager.toggle_pin(conv)
        self._on_search(self.sidebar.get_search_query())
        if self.current_conv and self.current_conv.id == conv.id:
            self.action_bar.update_for_conversation(conv)

    def _on_toggle_pin_current(self) -> None:
        if self.current_conv:
            self._toggle_pin_conversation(self.current_conv)

    # ------------------------------------------------------------------
    # Ações — copiar, exportar, excluir
    # ------------------------------------------------------------------

    def _copy_to_clipboard(self) -> None:
        if not self.current_conv:
            return
        md_text = self.current_conv.to_markdown()
        try:
            pyperclip.copy(md_text)
        except pyperclip.PyperclipException:
            log.warning("pyperclip indisponível, usando clipboard Tk.")
            self.clipboard_clear()
            self.clipboard_append(md_text)
        self.action_bar.show_copy_feedback(self)

    def _export_to_file(self) -> None:
        if not self.current_conv:
            return
        default_name = re.sub(
            r"[^\w\s-]", "", self.current_conv.title
        ).strip().replace(" ", "_")
        if not default_name:
            default_name = f"Chat_{self.current_conv.id[:8]}"
        default_name += ".md"

        file_path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[
                ("Markdown Files", "*.md"),
                ("Text Files", "*.txt"),
                ("All Files", "*.*"),
            ],
            initialfile=default_name,
            title="Salvar Conversa em Markdown",
        )
        if file_path:
            try:
                Path(file_path).write_text(
                    self.current_conv.to_markdown(), encoding="utf-8"
                )
                messagebox.showinfo(
                    "Sucesso", f"Conversa exportada para:\n{file_path}"
                )
            except OSError as exc:
                log.error("Falha ao exportar conversa: %s", exc)
                messagebox.showerror(
                    "Erro", f"Falha ao salvar arquivo:\n{exc}"
                )

    def _delete_conversation_prompt(self, conv: Conversation) -> None:
        confirm = messagebox.askyesno(
            "Excluir Conversa",
            f'Deseja excluir permanentemente a conversa:\n\n"{conv.title}"?\n\n'
            "Essa ação apagará os logs do brain.",
            icon="warning",
        )
        if confirm:
            success = self.data_manager.delete_conversation(conv)
            if success:
                if self.current_conv == conv:
                    self.current_conv = None
                    self.action_bar.set_empty_state()
                    self.viewer.clear()
                self._on_search(self.sidebar.get_search_query())
                messagebox.showinfo("Excluído", "Conversa excluída com sucesso.")
            else:
                messagebox.showerror("Erro", "Falha ao excluir conversa.")

    def _delete_current_conversation(self) -> None:
        if self.current_conv:
            self._delete_conversation_prompt(self.current_conv)

    def _delete_all_conversations_prompt(self) -> None:
        total = len(self.data_manager.conversations)
        if total == 0:
            messagebox.showinfo("Vazio", "Nenhuma conversa encontrada para excluir.")
            return

        confirm1 = messagebox.askyesno(
            "ATENÇÃO: Excluir Todas as Conversas",
            f"Você está prestes a excluir TODAS as {total} conversas "
            "salvas neste perfil.\n\nEssa ação NÃO pode ser desfeita.\n\n"
            "Tem certeza absoluta?",
            icon="error",
        )
        if not confirm1:
            return

        confirm2 = messagebox.askyesno(
            "Confirmação Final",
            "Deseja realmente apagar todos os registros do histórico agora?",
            icon="warning",
        )
        if confirm2:
            deleted_count = self.data_manager.delete_all_conversations()
            self.current_conv = None
            self.action_bar.set_empty_state()
            self.viewer.clear()
            self.sidebar.render_conversation_list([])
            messagebox.showinfo(
                "Concluído",
                f"{deleted_count} conversas foram excluídas com sucesso.",
            )

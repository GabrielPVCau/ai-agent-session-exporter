import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import pyperclip
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional, List
from data_manager import DataManager
from models import Conversation
import config_manager
import prompt_manager
from theme import COLORS, FONT_DISPLAY, FONT_TITLE, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_MONO, RADIUS, apply_theme

class ConversationCard(ctk.CTkFrame):
    def __init__(self, master, conv: Conversation, on_select_cb, on_delete_cb, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["surface_raised"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=RADIUS["md"],
            cursor="hand2",
            **kwargs
        )
        self.conv = conv
        self.on_select_cb = on_select_cb
        self.on_delete_cb = on_delete_cb
        self.is_selected = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text=conv.title,
            font=ctk.CTkFont(family=FONT_TITLE[0], size=13, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w",
            wraplength=230,
            justify="left"
        )
        self.title_label.grid(row=0, column=0, padx=(12, 4), pady=(10, 2), sticky="w")

        # Subtitle
        info_text = f"📅 {conv.formatted_date}  •  💾 {conv.file_size_kb:.1f} KB"
        self.info_label = ctk.CTkLabel(
            self,
            text=info_text,
            font=ctk.CTkFont(family=FONT_SMALL[0], size=10),
            text_color=COLORS["text_muted"],
            anchor="w"
        )
        self.info_label.grid(row=1, column=0, padx=12, pady=(0, 4), sticky="w")

        # Preview snippet
        if conv.raw_preview:
            preview_clean = conv.raw_preview.replace("\n", " ")
            if len(preview_clean) > 46:
                preview_clean = preview_clean[:43] + "..."
            self.preview_label = ctk.CTkLabel(
                self,
                text=preview_clean,
                font=ctk.CTkFont(family=FONT_BODY[0], size=11),
                text_color=COLORS["text_secondary"],
                anchor="w"
            )
            self.preview_label.grid(row=2, column=0, padx=12, pady=(0, 10), sticky="w")

        # Delete icon button
        self.quick_del_btn = ctk.CTkButton(
            self,
            text="🗑️",
            width=26,
            height=26,
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_muted"],
            command=self._on_delete_click
        )
        self.quick_del_btn.grid(row=0, column=1, rowspan=2, padx=(0, 8), pady=(8, 0), sticky="ne")

        # Event Bindings
        for widget in [self, self.title_label, self.info_label]:
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
        if hasattr(self, 'preview_label'):
            self.preview_label.bind("<Button-1>", self._on_click)
            self.preview_label.bind("<Enter>", self._on_enter)
            self.preview_label.bind("<Leave>", self._on_leave)

    def _on_click(self, event=None):
        self.on_select_cb(self.conv, self)

    def _on_delete_click(self):
        self.on_delete_cb(self.conv)

    def _on_enter(self, event=None):
        if not self.is_selected:
            self.configure(fg_color=COLORS["surface_hover"])
            self.quick_del_btn.configure(text_color=COLORS["danger"])

    def _on_leave(self, event=None):
        if not self.is_selected:
            self.configure(fg_color=COLORS["surface_raised"])
            self.quick_del_btn.configure(text_color=COLORS["text_muted"])

    def set_selected(self, selected: bool):
        self.is_selected = selected
        if selected:
            self.configure(
                fg_color=COLORS["surface_selected"],
                border_width=1,
                border_color=COLORS["accent_strong"]
            )
        else:
            self.configure(
                fg_color=COLORS["surface_raised"],
                border_width=1,
                border_color=COLORS["border"]
            )


class BrainManApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("BrainMan")
        self.geometry("1220x820")
        self.minsize(850, 520)
        apply_theme(self)

        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="brainman")
        self.config_data = config_manager.load_config()
        self.data_manager = DataManager(Path(config_manager.get_active_profile_path()))
        
        self.current_conv: Optional[Conversation] = None
        self.card_widgets: List[ConversationCard] = []
        self.selected_card: Optional[ConversationCard] = None
        self.active_tab = "chats"  # 'chats' | 'system_prompt'

        self._build_layout()
        self._bind_shortcuts()
        self.refresh_conversations_threaded()

    def _build_layout(self):
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True)

        # ----------------- SIDEBAR (LEFT) -----------------
        self.sidebar_frame = ctk.CTkFrame(
            container,
            width=350,
            fg_color=COLORS["surface"],
            corner_radius=0
        )
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)

        # Sidebar Header (Logo + Reload)
        header_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=16, pady=(16, 8))

        logo_label = ctk.CTkLabel(
            header_frame,
            text="🧠 BrainMan",
            font=ctk.CTkFont(family=FONT_DISPLAY[0], size=17, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        logo_label.pack(side="left")

        reload_btn = ctk.CTkButton(
            header_frame,
            text="🔄",
            width=30,
            height=30,
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=RADIUS["sm"],
            command=self.refresh_conversations_threaded
        )
        reload_btn.pack(side="right")

        # Tab Navigation Switcher (Conversas vs System Prompt)
        tab_nav_frame = ctk.CTkFrame(self.sidebar_frame, fg_color=COLORS["surface_raised"], corner_radius=RADIUS["md"])
        tab_nav_frame.pack(fill="x", padx=16, pady=(0, 10))

        self.tab_chats_btn = ctk.CTkButton(
            tab_nav_frame,
            text="💬 Conversas",
            font=ctk.CTkFont(family=FONT_BODY_BOLD[0], size=11, weight="bold"),
            fg_color=COLORS["surface_selected"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            height=30,
            corner_radius=RADIUS["sm"],
            command=lambda: self._switch_tab("chats")
        )
        self.tab_chats_btn.pack(side="left", fill="x", expand=True, padx=2, pady=2)

        self.tab_prompt_btn = ctk.CTkButton(
            tab_nav_frame,
            text="⚙️ System Prompt",
            font=ctk.CTkFont(family=FONT_BODY[0], size=11),
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_secondary"],
            height=30,
            corner_radius=RADIUS["sm"],
            command=lambda: self._switch_tab("system_prompt")
        )
        self.tab_prompt_btn.pack(side="left", fill="x", expand=True, padx=2, pady=2)

        # Profile / Workspace Selector Dropdown
        profile_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        profile_frame.pack(fill="x", padx=16, pady=(0, 10))

        profile_options = list(self.config_data.get("profiles", {}).keys()) + ["📁 Escolher Outra Pasta..."]
        active_prof = self.config_data.get("active_profile", profile_options[0])

        self.profile_menu = ctk.CTkOptionMenu(
            profile_frame,
            values=profile_options,
            command=self._on_profile_selected,
            font=ctk.CTkFont(family=FONT_BODY[0], size=11),
            fg_color=COLORS["surface_raised"],
            button_color=COLORS["surface_hover"],
            button_hover_color=COLORS["border_focus"],
            text_color=COLORS["text_primary"],
            dropdown_fg_color=COLORS["surface_raised"],
            dropdown_hover_color=COLORS["surface_hover"],
            dropdown_text_color=COLORS["text_primary"],
            height=30,
            corner_radius=RADIUS["sm"]
        )
        self.profile_menu.set(active_prof)
        self.profile_menu.pack(fill="x")

        # Search Box
        self.search_entry = ctk.CTkEntry(
            self.sidebar_frame,
            placeholder_text="Buscar conversas... (Ctrl+F)",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color=COLORS["surface_raised"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            height=36,
            corner_radius=RADIUS["md"]
        )
        self.search_entry.pack(fill="x", padx=16, pady=(0, 10))
        self.search_entry.bind("<KeyRelease>", self._on_search)

        # Scrollable Conversation List
        self.conv_list_frame = ctk.CTkScrollableFrame(
            self.sidebar_frame,
            fg_color="transparent",
            corner_radius=0
        )
        self.conv_list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.conv_list_frame.grid_columnconfigure(0, weight=1)

        # Sidebar Bottom Tools (Footer + Clear All Button)
        bottom_bar = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=14, pady=(0, 12))

        self.sidebar_footer = ctk.CTkLabel(
            bottom_bar,
            text="Carregando...",
            font=ctk.CTkFont(family=FONT_SMALL[0], size=11),
            text_color=COLORS["text_muted"],
            anchor="w"
        )
        self.sidebar_footer.pack(side="left")

        self.clear_all_btn = ctk.CTkButton(
            bottom_bar,
            text="Limpar Tudo",
            font=ctk.CTkFont(family=FONT_SMALL[0], size=11),
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["danger"],
            height=24,
            width=70,
            command=self.delete_all_conversations_prompt
        )
        self.clear_all_btn.pack(side="right")

        # ----------------- DIVIDER LINE -----------------
        ctk.CTkFrame(container, width=1, fg_color=COLORS["divider"], corner_radius=0).pack(side="left", fill="y")

        # ----------------- MAIN VIEW (RIGHT) -----------------
        self.main_container = ctk.CTkFrame(container, fg_color=COLORS["canvas"], corner_radius=0)
        self.main_container.pack(side="left", fill="both", expand=True)

        # 1. CHATS VIEW PANEL
        self.chats_view = ctk.CTkFrame(self.main_container, fg_color="transparent", corner_radius=0)
        self.chats_view.pack(fill="both", expand=True)

        # Top Action Bar (Chats)
        self.action_bar = ctk.CTkFrame(self.chats_view, fg_color=COLORS["surface"], height=62, corner_radius=0)
        self.action_bar.pack(fill="x", side="top")
        self.action_bar.pack_propagate(False)

        self.title_info_frame = ctk.CTkFrame(self.action_bar, fg_color="transparent")
        self.title_info_frame.pack(side="left", fill="both", expand=True, padx=18, pady=8)

        self.current_title_label = ctk.CTkLabel(
            self.title_info_frame,
            text="Selecione uma conversa",
            font=ctk.CTkFont(family=FONT_TITLE[0], size=15, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        self.current_title_label.pack(anchor="w")

        self.current_meta_label = ctk.CTkLabel(
            self.title_info_frame,
            text="",
            font=ctk.CTkFont(family=FONT_SMALL[0], size=11),
            text_color=COLORS["text_muted"],
            anchor="w"
        )
        self.current_meta_label.pack(anchor="w")

        self.btn_frame = ctk.CTkFrame(self.action_bar, fg_color="transparent")
        self.btn_frame.pack(side="right", padx=16, pady=10)

        self.copy_btn = ctk.CTkButton(
            self.btn_frame,
            text="📋 Copiar Markdown",
            font=ctk.CTkFont(family=FONT_BODY_BOLD[0], size=12, weight="bold"),
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            corner_radius=RADIUS["sm"],
            command=self.copy_to_clipboard
        )
        self.copy_btn.pack(side="left", padx=(0, 8))

        self.export_btn = ctk.CTkButton(
            self.btn_frame,
            text="💾 Salvar .md",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            corner_radius=RADIUS["sm"],
            command=self.export_to_file
        )
        self.export_btn.pack(side="left", padx=(0, 8))

        self.delete_btn = ctk.CTkButton(
            self.btn_frame,
            text="🗑️ Excluir",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["danger"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            width=70,
            corner_radius=RADIUS["sm"],
            command=self.delete_current_conversation
        )
        self.delete_btn.pack(side="left")

        ctk.CTkFrame(self.chats_view, height=1, fg_color=COLORS["divider"], corner_radius=0).pack(fill="x")

        self.viewer_textbox = ctk.CTkTextbox(
            self.chats_view,
            font=ctk.CTkFont(family=FONT_MONO[0], size=12),
            fg_color=COLORS["canvas"],
            text_color=COLORS["text_primary"],
            wrap="word",
            corner_radius=0
        )
        self.viewer_textbox.pack(fill="both", expand=True, padx=16, pady=12)

        # 2. SYSTEM PROMPT VIEW PANEL
        self.prompt_view = ctk.CTkFrame(self.main_container, fg_color="transparent", corner_radius=0)

        # Top Action Bar (System Prompt)
        self.prompt_action_bar = ctk.CTkFrame(self.prompt_view, fg_color=COLORS["surface"], height=62, corner_radius=0)
        self.prompt_action_bar.pack(fill="x", side="top")
        self.prompt_action_bar.pack_propagate(False)

        prompt_info_frame = ctk.CTkFrame(self.prompt_action_bar, fg_color="transparent")
        prompt_info_frame.pack(side="left", fill="both", expand=True, padx=18, pady=8)

        prompt_title = ctk.CTkLabel(
            prompt_info_frame,
            text="⚙️ System Prompt Global (GEMINI.md)",
            font=ctk.CTkFont(family=FONT_TITLE[0], size=15, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        prompt_title.pack(anchor="w")

        prompt_meta = ctk.CTkLabel(
            prompt_info_frame,
            text=f"Arquivo: {prompt_manager.GLOBAL_PROMPT_FILE}",
            font=ctk.CTkFont(family=FONT_SMALL[0], size=10),
            text_color=COLORS["text_muted"],
            anchor="w"
        )
        prompt_meta.pack(anchor="w")

        prompt_btn_frame = ctk.CTkFrame(self.prompt_action_bar, fg_color="transparent")
        prompt_btn_frame.pack(side="right", padx=16, pady=10)

        self.save_prompt_btn = ctk.CTkButton(
            prompt_btn_frame,
            text="💾 Salvar System Prompt",
            font=ctk.CTkFont(family=FONT_BODY_BOLD[0], size=12, weight="bold"),
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            corner_radius=RADIUS["sm"],
            command=self._save_prompt_changes
        )
        self.save_prompt_btn.pack(side="left", padx=(0, 8))

        self.reset_prompt_btn = ctk.CTkButton(
            prompt_btn_frame,
            text="↩️ Restaurar Padrão",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["accent"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            corner_radius=RADIUS["sm"],
            command=self._reset_prompt_prompt
        )
        self.reset_prompt_btn.pack(side="left")

        ctk.CTkFrame(self.prompt_view, height=1, fg_color=COLORS["divider"], corner_radius=0).pack(fill="x")

        # Editable Textbox for System Prompt
        self.prompt_textbox = ctk.CTkTextbox(
            self.prompt_view,
            font=ctk.CTkFont(family=FONT_MONO[0], size=12),
            fg_color=COLORS["canvas"],
            text_color=COLORS["text_primary"],
            wrap="word",
            corner_radius=0,
            undo=True
        )
        self.prompt_textbox.pack(fill="both", expand=True, padx=16, pady=12)

    def _switch_tab(self, tab_name: str):
        self.active_tab = tab_name
        if tab_name == "chats":
            self.tab_chats_btn.configure(fg_color=COLORS["surface_selected"], text_color=COLORS["text_primary"], font=ctk.CTkFont(family=FONT_BODY_BOLD[0], size=11, weight="bold"))
            self.tab_prompt_btn.configure(fg_color="transparent", text_color=COLORS["text_secondary"], font=ctk.CTkFont(family=FONT_BODY[0], size=11))
            self.prompt_view.pack_forget()
            self.chats_view.pack(fill="both", expand=True)
        else:
            self.tab_prompt_btn.configure(fg_color=COLORS["surface_selected"], text_color=COLORS["text_primary"], font=ctk.CTkFont(family=FONT_BODY_BOLD[0], size=11, weight="bold"))
            self.tab_chats_btn.configure(fg_color="transparent", text_color=COLORS["text_secondary"], font=ctk.CTkFont(family=FONT_BODY[0], size=11))
            self.chats_view.pack_forget()
            self.prompt_view.pack(fill="both", expand=True)
            self._load_system_prompt_into_editor()

    def _load_system_prompt_into_editor(self):
        content = prompt_manager.load_system_prompt()
        self.prompt_textbox.delete("1.0", "end")
        self.prompt_textbox.insert("1.0", content)

    def _save_prompt_changes(self):
        new_content = self.prompt_textbox.get("1.0", "end-1c")
        success = prompt_manager.save_system_prompt(new_content)
        if success:
            orig_text = self.save_prompt_btn.cget("text")
            orig_fg = self.save_prompt_btn.cget("fg_color")
            self.save_prompt_btn.configure(text="✅ Salvo no GEMINI.md!", fg_color=COLORS["success"])
            self.after(1800, lambda: self.save_prompt_btn.configure(text=orig_text, fg_color=orig_fg))
            messagebox.showinfo("Sucesso", f"System Prompt Global atualizado em:\n{prompt_manager.GLOBAL_PROMPT_FILE}")
        else:
            messagebox.showerror("Erro", "Não foi possível salvar o arquivo de configuração.")

    def _reset_prompt_prompt(self):
        confirm = messagebox.askyesno(
            "Restaurar Padrão",
            "Deseja realmente restaurar o System Prompt para as diretrizes padrão de fábrica?",
            icon="question"
        )
        if confirm:
            default_content = prompt_manager.reset_to_default_prompt()
            self.prompt_textbox.delete("1.0", "end")
            self.prompt_textbox.insert("1.0", default_content)
            messagebox.showinfo("Restaurado", "System Prompt restaurado para as configurações padrão com sucesso.")

    def _bind_shortcuts(self):
        self.bind("<Control-f>", lambda e: self.search_entry.focus_set())
        self.bind("<Control-F>", lambda e: self.search_entry.focus_set())
        self.bind("<Control-r>", lambda e: self.refresh_conversations_threaded())
        self.bind("<Control-R>", lambda e: self.refresh_conversations_threaded())
        self.bind("<Control-s>", lambda e: self._on_save_shortcut())
        self.bind("<Control-S>", lambda e: self._on_save_shortcut())
        self.bind("<Escape>", lambda e: self._on_escape())
        self.bind("<Delete>", lambda e: self.delete_current_conversation())

    def _on_save_shortcut(self):
        if self.active_tab == "system_prompt":
            self._save_prompt_changes()
        else:
            self.export_to_file()

    def _on_escape(self):
        self.search_entry.delete(0, "end")
        self.focus_set()
        self._on_search()

    def _on_profile_selected(self, choice: str):
        if choice == "📁 Escolher Outra Pasta...":
            chosen = filedialog.askdirectory(title="Selecionar Pasta do Brain ou Antigravity")
            if chosen:
                pname = Path(chosen).name
                config_manager.add_custom_profile(f"Pasta: {pname}", chosen)
                self.config_data = config_manager.load_config()
                self._update_profile_menu()
                self.data_manager.set_brain_dir(Path(chosen))
                self.refresh_conversations_threaded()
            else:
                self.profile_menu.set(self.config_data.get("active_profile", ""))
            return

        config_manager.set_active_profile(choice)
        self.config_data = config_manager.load_config()
        new_path = Path(self.config_data["profiles"][choice])
        self.data_manager.set_brain_dir(new_path)
        self.refresh_conversations_threaded()

    def _update_profile_menu(self):
        profile_options = list(self.config_data.get("profiles", {}).keys()) + ["📁 Escolher Outra Pasta..."]
        self.profile_menu.configure(values=profile_options)
        self.profile_menu.set(self.config_data.get("active_profile", profile_options[0]))

    def refresh_conversations_threaded(self):
        self.sidebar_footer.configure(text="Escanenado...")
        self._executor.submit(self._scan_task)

    def _scan_task(self):
        self.data_manager.scan_conversations()
        self.after(0, self._on_scan_complete)

    def _on_scan_complete(self):
        self._render_conversation_list(self.data_manager.conversations)
        if self.data_manager.conversations:
            self._select_conversation(self.data_manager.conversations[0], self.card_widgets[0] if self.card_widgets else None)
        else:
            self.current_conv = None
            self.current_title_label.configure(text="Nenhuma conversa encontrada")
            self.current_meta_label.configure(text="")
            self.viewer_textbox.delete("1.0", "end")

    def _render_conversation_list(self, conv_list: List[Conversation]):
        for widget in self.conv_list_frame.winfo_children():
            widget.destroy()
        self.card_widgets.clear()

        for idx, conv in enumerate(conv_list):
            card = ConversationCard(self.conv_list_frame, conv, self._select_conversation, self.delete_conversation_prompt)
            card.grid(row=idx, column=0, pady=3, sticky="ew")
            self.card_widgets.append(card)

        self.sidebar_footer.configure(text=f"{len(conv_list)} conversas (Mais recentes)")

    def _on_search(self, event=None):
        query = self.search_entry.get().strip().lower()
        if not query:
            filtered = self.data_manager.conversations
        else:
            filtered = [
                c for c in self.data_manager.conversations
                if query in c.title.lower() or query in c.id.lower() or query in c.raw_preview.lower()
            ]
        self._render_conversation_list(filtered)

    def _select_conversation(self, conv: Conversation, card_widget: Optional[ConversationCard] = None):
        if self.selected_card:
            self.selected_card.set_selected(False)

        self.current_conv = self.data_manager.load_full_conversation(conv)

        if card_widget:
            self.selected_card = card_widget
            self.selected_card.set_selected(True)

        self.current_title_label.configure(text=conv.title)
        meta_str = f"📅 {conv.formatted_date}  •  👤 {conv.user_count} prompts  •  🤖 {conv.assistant_count} respostas  •  🆔 {conv.id[:8]}..."
        self.current_meta_label.configure(text=meta_str)

        md_text = conv.to_markdown()
        self.viewer_textbox.delete("1.0", "end")
        self.viewer_textbox.insert("1.0", md_text)

    def copy_to_clipboard(self):
        if not self.current_conv:
            return
        md_text = self.current_conv.to_markdown()
        try:
            pyperclip.copy(md_text)
        except Exception:
            self.clipboard_clear()
            self.clipboard_append(md_text)

        orig_text = self.copy_btn.cget("text")
        orig_fg = self.copy_btn.cget("fg_color")
        self.copy_btn.configure(text="✅ Copiado!", fg_color=COLORS["success"])
        self.after(1800, lambda: self.copy_btn.configure(text=orig_text, fg_color=orig_fg))

    def export_to_file(self):
        if not self.current_conv:
            return
        default_name = re.sub(r'[^\w\s-]', '', self.current_conv.title).strip().replace(" ", "_")
        if not default_name:
            default_name = f"Chat_{self.current_conv.id[:8]}"
        default_name += ".md"

        file_path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown Files", "*.md"), ("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile=default_name,
            title="Salvar Conversa em Markdown"
        )
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(self.current_conv.to_markdown())
            messagebox.showinfo("Sucesso", f"Conversa exportada para:\n{file_path}")

    def delete_conversation_prompt(self, conv: Conversation):
        confirm = messagebox.askyesno(
            "Excluir Conversa",
            f"Deseja excluir permanentemente a conversa:\n\n\"{conv.title}\"?\n\nEssa ação apagará os logs do brain.",
            icon="warning"
        )
        if confirm:
            success = self.data_manager.delete_conversation(conv)
            if success:
                if self.current_conv == conv:
                    self.current_conv = None
                    self.current_title_label.configure(text="Selecione uma conversa")
                    self.current_meta_label.configure(text="")
                    self.viewer_textbox.delete("1.0", "end")
                self._on_search()
                messagebox.showinfo("Excluído", "Conversa excluída com sucesso.")
            else:
                messagebox.showerror("Erro", "Falha ao excluir conversa.")

    def delete_current_conversation(self):
        if self.current_conv:
            self.delete_conversation_prompt(self.current_conv)

    def delete_all_conversations_prompt(self):
        total = len(self.data_manager.conversations)
        if total == 0:
            messagebox.showinfo("Vazio", "Nenhuma conversa encontrada para excluir.")
            return

        confirm1 = messagebox.askyesno(
            "⚠️ ATENÇÃO: Excluir Todas as Conversas",
            f"Você está prestes a excluir TODAS as {total} conversas salvas neste perfil.\n\nEssa ação NÃO pode ser desfeita.\n\nTem certeza absoluta?",
            icon="error"
        )
        if not confirm1:
            return

        confirm2 = messagebox.askyesno(
            "Confirmação Final",
            "Deseja realmente apagar todos os registros do histórico agora?",
            icon="warning"
        )
        if confirm2:
            deleted_count = self.data_manager.delete_all_conversations()
            self.current_conv = None
            self.current_title_label.configure(text="Selecione uma conversa")
            self.current_meta_label.configure(text="")
            self.viewer_textbox.delete("1.0", "end")
            self._render_conversation_list([])
            messagebox.showinfo("Concluído", f"{deleted_count} conversas foram excluídas com sucesso.")

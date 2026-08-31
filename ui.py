import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import pyperclip
from pathlib import Path
from typing import Optional, List
from data_manager import DataManager
from models import Conversation
import theme

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ConversationCard(ctk.CTkFrame):
    def __init__(self, master, conv: Conversation, on_select_cb, **kwargs):
        super().__init__(master, fg_color=theme.COLOR_CARD, corner_radius=8, cursor="hand2", **kwargs)
        self.conv = conv
        self.on_select_cb = on_select_cb
        self.is_selected = False

        # Layout
        self.grid_columnconfigure(0, weight=1)

        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text=conv.title,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=13, weight="bold"),
            text_color=theme.COLOR_TEXT_MAIN,
            anchor="w",
            wraplength=260,
            justify="left"
        )
        self.title_label.grid(row=0, column=0, padx=12, pady=(10, 2), sticky="w")

        # Subtitle / Info row
        info_text = f"📅 {conv.formatted_date}  •  💬 {conv.total_messages} msgs"
        self.info_label = ctk.CTkLabel(
            self,
            text=info_text,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
            text_color=theme.COLOR_TEXT_MUTED,
            anchor="w"
        )
        self.info_label.grid(row=1, column=0, padx=12, pady=(0, 4), sticky="w")

        # Preview line
        if conv.raw_preview:
            preview_clean = conv.raw_preview.replace("\n", " ")
            if len(preview_clean) > 55:
                preview_clean = preview_clean[:52] + "..."
            self.preview_label = ctk.CTkLabel(
                self,
                text=preview_clean,
                font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
                text_color=theme.COLOR_TEXT_DIM,
                anchor="w"
            )
            self.preview_label.grid(row=2, column=0, padx=12, pady=(0, 10), sticky="w")

        # Bind clicks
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

    def _on_enter(self, event=None):
        if not self.is_selected:
            self.configure(fg_color=theme.COLOR_CARD_HOVER)

    def _on_leave(self, event=None):
        if not self.is_selected:
            self.configure(fg_color=theme.COLOR_CARD)

    def set_selected(self, selected: bool):
        self.is_selected = selected
        if selected:
            self.configure(fg_color=theme.COLOR_CARD_ACTIVE, border_width=1, border_color=theme.COLOR_ACCENT)
        else:
            self.configure(fg_color=theme.COLOR_CARD, border_width=0)


class BrainManApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("🧠 BrainMan — Antigravity Chat Viewer & Markdown Exporter")
        self.geometry("1180x780")
        self.minsize(850, 550)
        self.configure(fg_color=theme.COLOR_BG)

        self.data_manager = DataManager()
        self.current_conv: Optional[Conversation] = None
        self.card_widgets: List[ConversationCard] = []
        self.selected_card: Optional[ConversationCard] = None

        self._build_ui()
        self._bind_shortcuts()
        self.refresh_conversations()

    def _build_ui(self):
        # 2-Column Grid Layout: Sidebar (320px) and Main Content
        self.grid_columnconfigure(0, weight=0, minsize=320)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ----------------- SIDEBAR -----------------
        self.sidebar_frame = ctk.CTkFrame(self, fg_color=theme.COLOR_SIDEBAR, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.sidebar_frame.grid_columnconfigure(0, weight=1)
        self.sidebar_frame.grid_rowconfigure(2, weight=1)

        # App Header
        header_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=16, pady=(16, 12), sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        logo_label = ctk.CTkLabel(
            header_frame,
            text="🧠 BrainMan",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=20, weight="bold"),
            text_color=theme.COLOR_ACCENT,
            anchor="w"
        )
        logo_label.grid(row=0, column=0, sticky="w")

        reload_btn = ctk.CTkButton(
            header_frame,
            text="🔄",
            width=32,
            height=32,
            fg_color=theme.COLOR_CARD,
            hover_color=theme.COLOR_CARD_HOVER,
            command=self.refresh_conversations
        )
        reload_btn.grid(row=0, column=1, sticky="e")

        # Search Entry
        self.search_entry = ctk.CTkEntry(
            self.sidebar_frame,
            placeholder_text="🔍 Buscar conversas... (Ctrl+F)",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
            fg_color=theme.COLOR_CARD,
            border_color=theme.COLOR_BORDER,
            text_color=theme.COLOR_TEXT_MAIN,
            height=36,
            corner_radius=6
        )
        self.search_entry.grid(row=1, column=0, padx=16, pady=(0, 12), sticky="ew")
        self.search_entry.bind("<KeyRelease>", self._on_search)

        # Scrollable Conversation List
        self.conv_list_frame = ctk.CTkScrollableFrame(
            self.sidebar_frame,
            fg_color="transparent",
            corner_radius=0
        )
        self.conv_list_frame.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.conv_list_frame.grid_columnconfigure(0, weight=1)

        # Sidebar Footer
        self.sidebar_footer = ctk.CTkLabel(
            self.sidebar_frame,
            text="0 conversas encontradas",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
            text_color=theme.COLOR_TEXT_DIM
        )
        self.sidebar_footer.grid(row=3, column=0, padx=16, pady=(0, 12), sticky="w")

        # ----------------- MAIN VIEW -----------------
        self.main_frame = ctk.CTkFrame(self, fg_color=theme.COLOR_BG, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        # Top Action Bar
        self.action_bar = ctk.CTkFrame(self.main_frame, fg_color=theme.COLOR_SIDEBAR, height=64, corner_radius=0)
        self.action_bar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        self.action_bar.grid_columnconfigure(0, weight=1)

        # Title & Meta Info in Action Bar
        self.title_info_frame = ctk.CTkFrame(self.action_bar, fg_color="transparent")
        self.title_info_frame.grid(row=0, column=0, padx=20, pady=10, sticky="w")

        self.current_title_label = ctk.CTkLabel(
            self.title_info_frame,
            text="Selecione uma conversa ao lado",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=16, weight="bold"),
            text_color=theme.COLOR_TEXT_MAIN,
            anchor="w"
        )
        self.current_title_label.grid(row=0, column=0, sticky="w")

        self.current_meta_label = ctk.CTkLabel(
            self.title_info_frame,
            text="",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
            text_color=theme.COLOR_TEXT_MUTED,
            anchor="w"
        )
        self.current_meta_label.grid(row=1, column=0, sticky="w")

        # Buttons Frame
        self.btn_frame = ctk.CTkFrame(self.action_bar, fg_color="transparent")
        self.btn_frame.grid(row=0, column=1, padx=20, pady=10, sticky="e")

        self.copy_btn = ctk.CTkButton(
            self.btn_frame,
            text="📋 Copiar Markdown",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"),
            fg_color=theme.COLOR_ACCENT,
            hover_color=theme.COLOR_ACCENT_HOVER,
            text_color="#1a1b26",
            height=36,
            corner_radius=6,
            command=self.copy_to_clipboard
        )
        self.copy_btn.grid(row=0, column=0, padx=(0, 10))

        self.export_btn = ctk.CTkButton(
            self.btn_frame,
            text="💾 Salvar como .md",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"),
            fg_color=theme.COLOR_CARD,
            hover_color=theme.COLOR_CARD_HOVER,
            text_color=theme.COLOR_TEXT_MAIN,
            height=36,
            corner_radius=6,
            command=self.export_to_file
        )
        self.export_btn.grid(row=0, column=1)

        # Markdown Content Viewer Box
        self.viewer_textbox = ctk.CTkTextbox(
            self.main_frame,
            font=ctk.CTkFont(family="Consolas", size=13),
            fg_color=theme.COLOR_BG,
            text_color=theme.COLOR_TEXT_MAIN,
            wrap="word",
            corner_radius=0
        )
        self.viewer_textbox.grid(row=1, column=0, sticky="nsew", padx=20, pady=(15, 15))

    def _bind_shortcuts(self):
        self.bind("<Control-f>", lambda e: self.search_entry.focus_set())
        self.bind("<Control-F>", lambda e: self.search_entry.focus_set())
        self.bind("<Control-r>", lambda e: self.refresh_conversations())
        self.bind("<Control-R>", lambda e: self.refresh_conversations())
        self.bind("<Control-s>", lambda e: self.export_to_file())
        self.bind("<Control-S>", lambda e: self.export_to_file())

    def refresh_conversations(self):
        self.data_manager.scan_conversations()
        self._render_conversation_list(self.data_manager.conversations)
        if self.data_manager.conversations and not self.current_conv:
            self._select_conversation(self.data_manager.conversations[0], self.card_widgets[0] if self.card_widgets else None)

    def _render_conversation_list(self, conv_list: List[Conversation]):
        for widget in self.conv_list_frame.winfo_children():
            widget.destroy()
        self.card_widgets.clear()

        for idx, conv in enumerate(conv_list):
            card = ConversationCard(self.conv_list_frame, conv, self._select_conversation)
            card.grid(row=idx, column=0, pady=4, sticky="ew")
            self.card_widgets.append(card)

        self.sidebar_footer.configure(text=f"{len(conv_list)} conversas encontradas")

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

        # Update Header
        self.current_title_label.configure(text=conv.title)
        meta_str = f"📅 {conv.formatted_date}  •  👤 {conv.user_count} prompts  •  🤖 {conv.assistant_count} respostas  •  🆔 {conv.id}"
        self.current_meta_label.configure(text=meta_str)

        # Render Markdown in viewer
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

        # Visual feedback on button
        orig_text = self.copy_btn.cget("text")
        orig_fg = self.copy_btn.cget("fg_color")
        self.copy_btn.configure(text="✅ Copiado com Sucesso!", fg_color=theme.COLOR_SUCCESS)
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
            messagebox.showinfo("Sucesso", f"Conversa exportada com sucesso para:\n{file_path}")

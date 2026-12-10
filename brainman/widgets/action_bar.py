"""Widget da barra de ações superior (título, metadados, botões)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from brainman.models import Conversation
from brainman.theme import COLORS, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_TITLE, RADIUS


class ActionBar(ctk.CTkFrame):
    """Barra de ações no topo do painel principal."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_pin: Callable[[], None],
        on_copy: Callable[[], None],
        on_export: Callable[[], None],
        on_delete: Callable[[], None],
        **kwargs: Any,
    ) -> None:
        super().__init__(
            master,
            fg_color=COLORS["surface"],
            height=62,
            corner_radius=0,
            **kwargs,
        )
        self.pack_propagate(False)

        # ---- Título e metadados ----
        title_info_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_info_frame.pack(side="left", fill="both", expand=True, padx=18, pady=8)

        self.title_label = ctk.CTkLabel(
            title_info_frame,
            text="Selecione uma conversa",
            font=ctk.CTkFont(family=FONT_TITLE[0], size=15, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        self.title_label.pack(anchor="w")

        self.meta_label = ctk.CTkLabel(
            title_info_frame,
            text="",
            font=ctk.CTkFont(family=FONT_SMALL[0], size=11),
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        self.meta_label.pack(anchor="w")

        # ---- Botões ----
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(side="right", padx=16, pady=10)

        self.pin_btn = ctk.CTkButton(
            btn_frame,
            text="Fixar",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            width=75,
            corner_radius=RADIUS["sm"],
            command=on_pin,
        )
        self.pin_btn.pack(side="left", padx=(0, 8))

        self.copy_btn = ctk.CTkButton(
            btn_frame,
            text="Copiar",
            font=ctk.CTkFont(family=FONT_BODY_BOLD[0], size=12, weight="bold"),
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            corner_radius=RADIUS["sm"],
            command=on_copy,
        )
        self.copy_btn.pack(side="left", padx=(0, 8))

        self.export_btn = ctk.CTkButton(
            btn_frame,
            text="Salvar",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            corner_radius=RADIUS["sm"],
            command=on_export,
        )
        self.export_btn.pack(side="left", padx=(0, 8))

        self.delete_btn = ctk.CTkButton(
            btn_frame,
            text="Excluir",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["danger"],
            border_color=COLORS["border"],
            border_width=1,
            height=34,
            width=70,
            corner_radius=RADIUS["sm"],
            command=on_delete,
        )
        self.delete_btn.pack(side="left")

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------

    def update_for_conversation(self, conv: Conversation) -> None:
        """Atualiza título, metadados e estado do botão pin."""
        pin_prefix = "Pin  " if conv.is_pinned else ""
        self.title_label.configure(text=f"{pin_prefix}{conv.title}")

        meta_str = (
            f"{conv.formatted_date}  ·  "
            f"{conv.user_count} prompts  ·  "
            f"{conv.assistant_count} respostas  ·  "
            f"{conv.id[:8]}..."
        )
        self.meta_label.configure(text=meta_str)

        if conv.is_pinned:
            self.pin_btn.configure(text="Fixado", text_color=COLORS["accent"])
        else:
            self.pin_btn.configure(text="Fixar", text_color=COLORS["text_primary"])

    def set_empty_state(self, text: str = "Selecione uma conversa") -> None:
        """Estado vazio — sem conversa selecionada."""
        self.title_label.configure(text=text)
        self.meta_label.configure(text="")
        self.pin_btn.configure(text="Fixar", text_color=COLORS["text_primary"])

    def show_copy_feedback(self, root: ctk.CTk) -> None:
        """Feedback visual temporário de cópia."""
        orig_text = self.copy_btn.cget("text")
        orig_fg = self.copy_btn.cget("fg_color")
        self.copy_btn.configure(text="Copiado!", fg_color=COLORS["success"])
        root.after(
            1800,
            lambda: self.copy_btn.configure(text=orig_text, fg_color=orig_fg),
        )

"""Widget de card de conversa para a sidebar."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from brainman.models import Conversation
from brainman.theme import COLORS, FONT_BODY, FONT_SMALL, FONT_TITLE, RADIUS


class ConversationCard(ctk.CTkFrame):
    """Card clicável representando uma conversa na sidebar."""

    def __init__(
        self,
        master: ctk.CTkBaseClass | ctk.CTkScrollableFrame,
        conv: Conversation,
        on_select_cb: Callable[[Conversation, "ConversationCard"], None],
        on_delete_cb: Callable[[Conversation], None],
        on_pin_cb: Callable[[Conversation], None],
        **kwargs: Any,
    ) -> None:
        border_col = COLORS["accent"] if conv.is_pinned else COLORS["border"]
        super().__init__(
            master,
            fg_color=COLORS["surface_raised"],
            border_color=border_col,
            border_width=1,
            corner_radius=RADIUS["md"],
            cursor="hand2",
            **kwargs,
        )
        self.conv = conv
        self._on_select_cb = on_select_cb
        self._on_delete_cb = on_delete_cb
        self._on_pin_cb = on_pin_cb
        self.is_selected: bool = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=0)

        # Título
        pin_prefix = "Pin  " if conv.is_pinned else ""
        self.title_label = ctk.CTkLabel(
            self,
            text=f"{pin_prefix}{conv.title}",
            font=ctk.CTkFont(family=FONT_TITLE[0], size=13, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w",
            wraplength=210,
            justify="left",
        )
        self.title_label.grid(row=0, column=0, padx=(12, 4), pady=(10, 2), sticky="w")

        # Subtítulo — data e tamanho, sem emojis
        info_text = f"{conv.formatted_date}  ·  {conv.file_size_kb:.1f} KB"
        self.info_label = ctk.CTkLabel(
            self,
            text=info_text,
            font=ctk.CTkFont(family=FONT_SMALL[0], size=10),
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        self.info_label.grid(row=1, column=0, padx=12, pady=(0, 4), sticky="w")

        # Preview
        self.preview_label: ctk.CTkLabel | None = None
        if conv.raw_preview:
            preview_clean = conv.raw_preview.replace("\n", " ")
            if len(preview_clean) > 42:
                preview_clean = preview_clean[:39] + "..."
            self.preview_label = ctk.CTkLabel(
                self,
                text=preview_clean,
                font=ctk.CTkFont(family=FONT_BODY[0], size=11),
                text_color=COLORS["text_secondary"],
                anchor="w",
            )
            self.preview_label.grid(row=2, column=0, padx=12, pady=(0, 10), sticky="w")

        # Botão de pin — texto utilitário
        pin_text_color = COLORS["accent"] if conv.is_pinned else COLORS["text_muted"]
        self.pin_btn = ctk.CTkButton(
            self,
            text="Pin",
            width=28,
            height=24,
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=pin_text_color,
            font=ctk.CTkFont(family=FONT_SMALL[0], size=9),
            command=self._on_pin_click,
        )
        self.pin_btn.grid(row=0, column=1, rowspan=2, padx=(0, 2), pady=(6, 0), sticky="ne")

        # Botão de delete — texto utilitário
        self.quick_del_btn = ctk.CTkButton(
            self,
            text="×",
            width=24,
            height=24,
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_muted"],
            font=ctk.CTkFont(family=FONT_BODY[0], size=14),
            command=self._on_delete_click,
        )
        self.quick_del_btn.grid(
            row=0, column=2, rowspan=2, padx=(0, 6), pady=(6, 0), sticky="ne"
        )

        # Bindings de evento
        clickable_widgets = [self, self.title_label, self.info_label]
        if self.preview_label is not None:
            clickable_widgets.append(self.preview_label)

        for widget in clickable_widgets:
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    # ------------------------------------------------------------------
    # Handlers
    # ------------------------------------------------------------------

    def _on_click(self, event: object = None) -> None:
        self._on_select_cb(self.conv, self)

    def _on_delete_click(self) -> None:
        self._on_delete_cb(self.conv)

    def _on_pin_click(self) -> None:
        self._on_pin_cb(self.conv)

    def _on_enter(self, event: object = None) -> None:
        if not self.is_selected:
            self.configure(fg_color=COLORS["surface_hover"])
            self.quick_del_btn.configure(text_color=COLORS["danger"])

    def _on_leave(self, event: object = None) -> None:
        if not self.is_selected:
            self.configure(fg_color=COLORS["surface_raised"])
            self.quick_del_btn.configure(text_color=COLORS["text_muted"])

    def set_selected(self, selected: bool) -> None:
        """Atualiza estilo visual de seleção."""
        self.is_selected = selected
        if selected:
            self.configure(
                fg_color=COLORS["surface_selected"],
                border_width=1,
                border_color=COLORS["accent_strong"],
            )
        else:
            border_col = COLORS["accent"] if self.conv.is_pinned else COLORS["border"]
            self.configure(
                fg_color=COLORS["surface_raised"],
                border_width=1,
                border_color=border_col,
            )

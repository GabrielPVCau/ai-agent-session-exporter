"""Widget do painel de visualização de conversa (textbox markdown)."""

from __future__ import annotations

from typing import Any

import customtkinter as ctk

from brainman.theme import COLORS, FONT_MONO


class Viewer(ctk.CTkTextbox):
    """Caixa de texto somente-leitura para exibir conversas em Markdown."""

    def __init__(self, master: ctk.CTkBaseClass, **kwargs: Any) -> None:
        super().__init__(
            master,
            font=ctk.CTkFont(family=FONT_MONO[0], size=12),
            fg_color=COLORS["canvas"],
            text_color=COLORS["text_primary"],
            wrap="word",
            corner_radius=0,
            **kwargs,
        )

    def display_text(self, text: str) -> None:
        """Substitui o conteúdo do viewer."""
        self.delete("1.0", "end")
        self.insert("1.0", text)

    def clear(self) -> None:
        """Limpa o viewer."""
        self.delete("1.0", "end")

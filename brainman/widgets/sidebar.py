"""Widget de sidebar — header, perfil, busca, lista de conversas e footer."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from brainman.models import Conversation
from brainman.theme import (
    COLORS,
    FONT_BODY,
    FONT_DISPLAY,
    FONT_SMALL,
    RADIUS,
    SIDEBAR_WIDTH,
)
from brainman.widgets.card import ConversationCard


class Sidebar(ctk.CTkFrame):
    """Painel lateral com lista de conversas, busca e controles."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        profile_options: list[str],
        active_profile: str,
        on_profile_selected: Callable[[str], None],
        on_refresh: Callable[[], None],
        on_select: Callable[[Conversation, ConversationCard], None],
        on_delete: Callable[[Conversation], None],
        on_pin: Callable[[Conversation], None],
        on_search: Callable[[str], None],
        on_clear_all: Callable[[], None],
        **kwargs: Any,
    ) -> None:
        super().__init__(
            master,
            width=SIDEBAR_WIDTH,
            fg_color=COLORS["surface"],
            corner_radius=0,
            **kwargs,
        )
        self.pack_propagate(False)

        self._on_select = on_select
        self._on_delete = on_delete
        self._on_pin = on_pin
        self._on_search_cb = on_search

        self.card_widgets: list[ConversationCard] = []
        self._search_debounce_id: str | None = None

        # ---- Header ----
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=16, pady=(16, 10))

        ctk.CTkLabel(
            header_frame,
            text="BrainMan",
            font=ctk.CTkFont(family=FONT_DISPLAY[0], size=17, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w",
        ).pack(side="left")

        ctk.CTkButton(
            header_frame,
            text="↻",
            width=30,
            height=30,
            fg_color=COLORS["surface_raised"],
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["text_primary"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=RADIUS["sm"],
            font=ctk.CTkFont(family=FONT_BODY[0], size=14),
            command=on_refresh,
        ).pack(side="right")

        # ---- Profile Selector ----
        profile_frame = ctk.CTkFrame(self, fg_color="transparent")
        profile_frame.pack(fill="x", padx=16, pady=(0, 10))

        self.profile_menu = ctk.CTkOptionMenu(
            profile_frame,
            values=profile_options,
            command=on_profile_selected,
            font=ctk.CTkFont(family=FONT_BODY[0], size=11),
            fg_color=COLORS["surface_raised"],
            button_color=COLORS["surface_hover"],
            button_hover_color=COLORS["border_focus"],
            text_color=COLORS["text_primary"],
            dropdown_fg_color=COLORS["surface_raised"],
            dropdown_hover_color=COLORS["surface_hover"],
            dropdown_text_color=COLORS["text_primary"],
            height=30,
            corner_radius=RADIUS["sm"],
        )
        self.profile_menu.set(active_profile)
        self.profile_menu.pack(fill="x")

        # ---- Search ----
        self.search_entry = ctk.CTkEntry(
            self,
            placeholder_text="Buscar conversas... (Ctrl+F)",
            font=ctk.CTkFont(family=FONT_BODY[0], size=12),
            fg_color=COLORS["surface_raised"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            height=36,
            corner_radius=RADIUS["md"],
        )
        self.search_entry.pack(fill="x", padx=16, pady=(0, 10))
        self.search_entry.bind("<KeyRelease>", self._on_search_key)

        # ---- Scrollable List ----
        self.conv_list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
        )
        self.conv_list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.conv_list_frame.grid_columnconfigure(0, weight=1)

        # ---- Footer ----
        bottom_bar = ctk.CTkFrame(self, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=14, pady=(0, 12))

        self.footer_label = ctk.CTkLabel(
            bottom_bar,
            text="Carregando...",
            font=ctk.CTkFont(family=FONT_SMALL[0], size=11),
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        self.footer_label.pack(side="left")

        ctk.CTkButton(
            bottom_bar,
            text="Limpar Tudo",
            font=ctk.CTkFont(family=FONT_SMALL[0], size=11),
            fg_color="transparent",
            hover_color=COLORS["surface_hover"],
            text_color=COLORS["danger"],
            height=24,
            width=70,
            command=on_clear_all,
        ).pack(side="right")

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------

    def render_conversation_list(self, conv_list: list[Conversation]) -> None:
        """Renderiza a lista de cards de conversa."""
        for widget in self.conv_list_frame.winfo_children():
            widget.destroy()
        self.card_widgets.clear()

        for idx, conv in enumerate(conv_list):
            card = ConversationCard(
                self.conv_list_frame,
                conv,
                self._on_select,
                self._on_delete,
                self._on_pin,
            )
            card.grid(row=idx, column=0, pady=3, sticky="ew")
            self.card_widgets.append(card)

        self.footer_label.configure(text=f"{len(conv_list)} conversas")

    def update_profile_menu(self, options: list[str], active: str) -> None:
        """Atualiza as opções do menu de perfil."""
        self.profile_menu.configure(values=options)
        self.profile_menu.set(active)

    def set_footer_text(self, text: str) -> None:
        """Atualiza texto do footer."""
        self.footer_label.configure(text=text)

    def get_search_query(self) -> str:
        """Retorna o texto atual da busca."""
        return self.search_entry.get().strip().lower()

    def focus_search(self) -> None:
        """Foca no campo de busca."""
        self.search_entry.focus_set()

    def clear_search(self) -> None:
        """Limpa o campo de busca."""
        self.search_entry.delete(0, "end")

    # ------------------------------------------------------------------
    # Internos
    # ------------------------------------------------------------------

    def _on_search_key(self, event: object = None) -> None:
        if self._search_debounce_id is not None:
            self.after_cancel(self._search_debounce_id)
        self._search_debounce_id = self.after(
            200, lambda: self._on_search_cb(self.get_search_query())
        )

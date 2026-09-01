"""Testes unitários para o módulo brainman.theme."""

from __future__ import annotations

from brainman.theme import (
    COLORS,
    FONT_BODY,
    FONT_DISPLAY,
    FONT_MONO,
    FONT_SMALL,
    FONT_TITLE,
    RADIUS,
    SIDEBAR_WIDTH,
    SPACING,
)


class TestThemeTokens:
    def test_color_tokens_exist_and_are_valid_hex(self) -> None:
        required_keys = [
            "canvas",
            "surface",
            "surface_raised",
            "surface_hover",
            "surface_selected",
            "divider",
            "border",
            "border_focus",
            "accent",
            "accent_strong",
            "text_primary",
            "text_secondary",
            "text_muted",
            "text_on_accent",
            "danger",
            "danger_hover",
            "success",
        ]
        for key in required_keys:
            assert key in COLORS, f"Chave {key} ausente em COLORS"
            val = COLORS[key]
            assert isinstance(val, str)
            assert val.startswith("#")
            assert len(val) in (4, 7)

    def test_typography_tokens(self) -> None:
        assert isinstance(FONT_DISPLAY, tuple)
        assert isinstance(FONT_TITLE, tuple)
        assert isinstance(FONT_BODY, tuple)
        assert isinstance(FONT_SMALL, tuple)
        assert isinstance(FONT_MONO, tuple)

    def test_spacing_and_radius_tokens(self) -> None:
        assert SPACING["xs"] == 4
        assert SPACING["sm"] == 8
        assert SPACING["md"] == 12
        assert RADIUS["sm"] == 4
        assert RADIUS["md"] == 6
        assert RADIUS["lg"] == 8
        assert SIDEBAR_WIDTH == 350

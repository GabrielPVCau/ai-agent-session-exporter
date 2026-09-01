"""Design system dark minimalista do BrainMan (inspirado no Linear/Raycast)."""

from __future__ import annotations

from typing import Any, Dict, Tuple, Union

# ---------------------------------------------------------------------------
# Color Tokens — Surface Elevation
# canvas → surface → raised → hover → selected
# ---------------------------------------------------------------------------
COLORS: Dict[str, str] = {
    "canvas": "#0B0C0E",
    "surface": "#121417",
    "surface_raised": "#181B20",
    "surface_hover": "#1F232A",
    "surface_selected": "#252B33",
    "divider": "#242830",
    "border": "#2A2F37",
    "border_focus": "#3E4652",
    "accent": "#A6B4C2",
    "accent_strong": "#CCD5DE",
    "text_primary": "#F0F2F5",
    "text_secondary": "#A0A8B4",
    "text_muted": "#68717D",
    "text_on_accent": "#F0F2F5",
    "danger": "#D47B7B",
    "danger_hover": "#E08D8D",
    "success": "#7EA88E",
}

# ---------------------------------------------------------------------------
# Typography — Tuplas (family, size[, weight])
# ---------------------------------------------------------------------------
FontSpec = Union[Tuple[str, int], Tuple[str, int, str]]

FONT_DISPLAY: FontSpec = ("Segoe UI Variable Display", 18, "bold")
FONT_TITLE: FontSpec = ("Segoe UI Variable Display", 15, "bold")
FONT_BODY: FontSpec = ("Segoe UI Variable Text", 12)
FONT_BODY_BOLD: FontSpec = ("Segoe UI Variable Text", 12, "bold")
FONT_SMALL: FontSpec = ("Segoe UI Variable Text", 10)
FONT_MONO: FontSpec = ("Cascadia Mono", 12)

# ---------------------------------------------------------------------------
# Spacing & Radius (grid de 4px)
# ---------------------------------------------------------------------------
SPACING: Dict[str, int] = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "2xl": 32}
RADIUS: Dict[str, int] = {"sm": 4, "md": 6, "lg": 8}
SIDEBAR_WIDTH: int = 350


def apply_theme(root: Any) -> None:
    """Aplica o modo escuro e a superfície base ao root Tk."""
    import customtkinter as ctk

    ctk.set_appearance_mode("dark")
    root.configure(fg_color=COLORS["canvas"])

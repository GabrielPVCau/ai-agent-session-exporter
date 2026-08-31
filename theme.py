"""Design system dark minimalista do BrainMan (inspirado no MenuMan)."""

from __future__ import annotations
from typing import Any

COLORS: dict[str, str] = {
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
    "danger": "#D47B7B",
    "danger_hover": "#E08D8D",
    "success": "#7EA88E",
}

FONT_DISPLAY: tuple[str, int, str] = ("Segoe UI Variable Display", 18, "bold")
FONT_TITLE: tuple[str, int, str] = ("Segoe UI Variable Display", 15, "bold")
FONT_BODY: tuple[str, int] = ("Segoe UI Variable Text", 12)
FONT_BODY_BOLD: tuple[str, int, str] = ("Segoe UI Variable Text", 12, "bold")
FONT_SMALL: tuple[str, int] = ("Segoe UI Variable Text", 10)
FONT_MONO: tuple[str, int] = ("Cascadia Mono", 12)

SPACING: dict[str, int] = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "2xl": 32}
RADIUS: dict[str, int] = {"sm": 4, "md": 6, "lg": 8}
SIDEBAR_WIDTH = 340

def apply_theme(root: Any) -> None:
    """Aplica o modo escuro e a superfície base ao root Tk."""
    import customtkinter as ctk
    ctk.set_appearance_mode("dark")
    root.configure(fg_color=COLORS["canvas"])

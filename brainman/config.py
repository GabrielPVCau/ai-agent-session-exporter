"""Gerenciador de configuração persistente do BrainMan."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import TypedDict

log = logging.getLogger(__name__)

CONFIG_DIR: Path = Path.home() / ".brainman"
CONFIG_FILE: Path = CONFIG_DIR / "config.json"

DEFAULT_PROFILES: dict[str, str] = {
    "Antigravity IDE (Todos os Perfis)": str(
        Path.home() / ".gemini" / "antigravity-ide" / "brain"
    ),
    "Antigravity CLI / Sidecar": str(
        Path.home() / ".gemini" / "antigravity" / "brain"
    ),
}


class BrainManConfig(TypedDict):
    """Estrutura tipada da configuração persistente."""

    active_profile: str
    profiles: dict[str, str]
    pinned_chats: list[str]


_DEFAULT_CONFIG: BrainManConfig = {
    "active_profile": "Antigravity IDE (Todos os Perfis)",
    "profiles": dict(DEFAULT_PROFILES),
    "pinned_chats": [],
}


def load_config() -> BrainManConfig:
    """Carrega configuração do disco ou retorna defaults."""
    if not CONFIG_FILE.exists():
        return BrainManConfig(
            active_profile=_DEFAULT_CONFIG["active_profile"],
            profiles=dict(_DEFAULT_CONFIG["profiles"]),
            pinned_chats=list(_DEFAULT_CONFIG["pinned_chats"]),
        )
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        if "profiles" not in data:
            data["profiles"] = dict(DEFAULT_PROFILES)
        if "active_profile" not in data or data["active_profile"] not in data["profiles"]:
            data["active_profile"] = next(iter(data["profiles"]))
        if "pinned_chats" not in data:
            data["pinned_chats"] = []
        return BrainManConfig(
            active_profile=data["active_profile"],
            profiles=data["profiles"],
            pinned_chats=data["pinned_chats"],
        )
    except (json.JSONDecodeError, OSError) as exc:
        log.warning("Falha ao ler config (%s). Usando defaults.", exc)
        return BrainManConfig(
            active_profile=_DEFAULT_CONFIG["active_profile"],
            profiles=dict(_DEFAULT_CONFIG["profiles"]),
            pinned_chats=list(_DEFAULT_CONFIG["pinned_chats"]),
        )


def save_config(cfg: BrainManConfig) -> None:
    """Persiste configuração em disco."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(
        json.dumps(cfg, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def get_active_profile_path() -> Path:
    """Retorna o Path do perfil ativo."""
    cfg = load_config()
    active_name = cfg.get("active_profile", "Antigravity IDE (Todos os Perfis)")
    path_str = cfg.get("profiles", {}).get(
        active_name,
        DEFAULT_PROFILES["Antigravity IDE (Todos os Perfis)"],
    )
    return Path(path_str)


def set_active_profile(name: str) -> None:
    """Define o perfil ativo pelo nome."""
    cfg = load_config()
    if name in cfg.get("profiles", {}):
        cfg["active_profile"] = name
        save_config(cfg)


def add_custom_profile(name: str, path: str) -> None:
    """Adiciona um perfil customizado e o ativa."""
    cfg = load_config()
    cfg["profiles"][name] = path
    cfg["active_profile"] = name
    save_config(cfg)


def get_pinned_chat_ids() -> set[str]:
    """Retorna IDs dos chats fixados."""
    cfg = load_config()
    return set(cfg.get("pinned_chats", []))


def toggle_pin_chat(conv_id: str) -> bool:
    """Alterna fixação de um chat. Retorna True se ficou fixado."""
    cfg = load_config()
    pinned = set(cfg.get("pinned_chats", []))
    if conv_id in pinned:
        pinned.discard(conv_id)
        is_now_pinned = False
    else:
        pinned.add(conv_id)
        is_now_pinned = True
    cfg["pinned_chats"] = sorted(pinned)
    save_config(cfg)
    return is_now_pinned


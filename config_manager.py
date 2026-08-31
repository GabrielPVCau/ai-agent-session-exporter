import os
import json
from pathlib import Path
from typing import List, Set

CONFIG_DIR = Path(os.path.expanduser("~\\.brainman"))
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_PROFILES = {
    "Antigravity IDE (Todos os Perfis)": str(Path(os.path.expanduser("~\\.gemini\\antigravity-ide\\brain"))),
    "Antigravity CLI / Sidecar": str(Path(os.path.expanduser("~\\.gemini\\antigravity\\brain"))),
}

def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return {
            "active_profile": "Antigravity IDE (Todos os Perfis)",
            "profiles": DEFAULT_PROFILES,
            "pinned_chats": []
        }
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "profiles" not in data:
                data["profiles"] = DEFAULT_PROFILES
            if "active_profile" not in data or data["active_profile"] not in data["profiles"]:
                data["active_profile"] = list(data["profiles"].keys())[0]
            if "pinned_chats" not in data:
                data["pinned_chats"] = []
            return data
    except Exception:
        return {
            "active_profile": "Antigravity IDE (Todos os Perfis)",
            "profiles": DEFAULT_PROFILES,
            "pinned_chats": []
        }

def save_config(config: dict):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def get_active_profile_path() -> Path:
    cfg = load_config()
    active_name = cfg.get("active_profile", "Antigravity IDE (Todos os Perfis)")
    path_str = cfg.get("profiles", {}).get(active_name, str(DEFAULT_PROFILES["Antigravity IDE (Todos os Perfis)"]))
    return Path(path_str)

def set_active_profile(name: str):
    cfg = load_config()
    if name in cfg.get("profiles", {}):
        cfg["active_profile"] = name
        save_config(cfg)

def add_custom_profile(name: str, path: str):
    cfg = load_config()
    cfg["profiles"][name] = path
    cfg["active_profile"] = name
    save_config(cfg)

def get_pinned_chat_ids() -> Set[str]:
    cfg = load_config()
    return set(cfg.get("pinned_chats", []))

def toggle_pin_chat(conv_id: str) -> bool:
    """Retorna True se o chat ficou fixado, False se foi desafixado."""
    cfg = load_config()
    pinned = set(cfg.get("pinned_chats", []))
    if conv_id in pinned:
        pinned.remove(conv_id)
        is_now_pinned = False
    else:
        pinned.add(conv_id)
        is_now_pinned = True
    cfg["pinned_chats"] = list(pinned)
    save_config(cfg)
    return is_now_pinned

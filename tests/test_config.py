"""Testes unitários para brainman.config."""

from __future__ import annotations

import json
from pathlib import Path

from brainman import config


class TestLoadConfig:
    def test_returns_defaults_when_no_file(self, tmp_config_dir: Path) -> None:
        cfg = config.load_config()
        assert cfg["active_profile"] == "Antigravity IDE (Todos os Perfis)"
        assert "profiles" in cfg
        assert "pinned_chats" in cfg
        assert cfg["pinned_chats"] == []

    def test_loads_existing_config(self, tmp_config_dir: Path) -> None:
        data = {
            "active_profile": "custom",
            "profiles": {"custom": "/some/path"},
            "pinned_chats": ["id-1"],
        }
        (tmp_config_dir / "config.json").write_text(
            json.dumps(data), encoding="utf-8"
        )
        cfg = config.load_config()
        assert cfg["active_profile"] == "custom"
        assert cfg["profiles"]["custom"] == "/some/path"
        assert "id-1" in cfg["pinned_chats"]

    def test_repairs_missing_profiles(self, tmp_config_dir: Path) -> None:
        data = {"active_profile": "missing"}
        (tmp_config_dir / "config.json").write_text(
            json.dumps(data), encoding="utf-8"
        )
        cfg = config.load_config()
        assert "profiles" in cfg
        assert len(cfg["profiles"]) > 0
        # active_profile should be corrected since "missing" is not in profiles
        assert cfg["active_profile"] in cfg["profiles"]

    def test_handles_corrupt_json(self, tmp_config_dir: Path) -> None:
        (tmp_config_dir / "config.json").write_text("not json", encoding="utf-8")
        cfg = config.load_config()
        assert cfg["active_profile"] == "Antigravity IDE (Todos os Perfis)"


class TestSaveConfig:
    def test_save_and_reload(self, tmp_config_dir: Path) -> None:
        data = {
            "active_profile": "test",
            "profiles": {"test": "/test/path"},
            "pinned_chats": ["a", "b"],
        }
        config.save_config(data)
        loaded = json.loads(
            (tmp_config_dir / "config.json").read_text(encoding="utf-8")
        )
        assert loaded["active_profile"] == "test"
        assert loaded["profiles"]["test"] == "/test/path"

    def test_creates_directory_if_missing(self, tmp_path: Path, monkeypatch) -> None:
        new_dir = tmp_path / "new_config_dir"
        monkeypatch.setattr("brainman.config.CONFIG_DIR", new_dir)
        monkeypatch.setattr("brainman.config.CONFIG_FILE", new_dir / "config.json")
        config.save_config({"active_profile": "x", "profiles": {}, "pinned_chats": []})
        assert (new_dir / "config.json").exists()


class TestTogglePinChat:
    def test_pin_and_unpin(self, tmp_config_dir: Path) -> None:
        # First toggle pins
        result = config.toggle_pin_chat("conv-abc")
        assert result is True
        assert "conv-abc" in config.get_pinned_chat_ids()

        # Second toggle unpins
        result = config.toggle_pin_chat("conv-abc")
        assert result is False
        assert "conv-abc" not in config.get_pinned_chat_ids()


class TestGetPinnedChatIds:
    def test_empty_by_default(self, tmp_config_dir: Path) -> None:
        assert config.get_pinned_chat_ids() == set()


class TestSetActiveProfile:
    def test_sets_valid_profile(self, tmp_config_dir: Path) -> None:
        # Save a config with the profile first
        config.save_config({
            "active_profile": "old",
            "profiles": {"old": "/old", "new": "/new"},
            "pinned_chats": [],
        })
        config.set_active_profile("new")
        cfg = config.load_config()
        assert cfg["active_profile"] == "new"

    def test_ignores_invalid_profile(self, tmp_config_dir: Path) -> None:
        config.save_config({
            "active_profile": "current",
            "profiles": {"current": "/path"},
            "pinned_chats": [],
        })
        config.set_active_profile("nonexistent")
        cfg = config.load_config()
        assert cfg["active_profile"] == "current"


class TestAddCustomProfile:
    def test_adds_and_activates(self, tmp_config_dir: Path) -> None:
        config.add_custom_profile("Custom", "/custom/path")
        cfg = config.load_config()
        assert cfg["active_profile"] == "Custom"
        assert cfg["profiles"]["Custom"] == "/custom/path"


class TestGetActiveProfilePath:
    def test_returns_default_profile_path(self, tmp_config_dir: Path) -> None:
        path = config.get_active_profile_path()
        assert isinstance(path, Path)
        assert "brain" in str(path)

    def test_returns_custom_active_profile_path(self, tmp_config_dir: Path) -> None:
        config.save_config({
            "active_profile": "MeuPerfil",
            "profiles": {"MeuPerfil": "C:/custom/brain/path"},
            "pinned_chats": [],
        })
        path = config.get_active_profile_path()
        assert str(path) == str(Path("C:/custom/brain/path"))


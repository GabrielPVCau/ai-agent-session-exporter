"""Testes unitários e de integração para brainman.data."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from brainman.data import DataManager
from brainman.models import MessageRole


class TestCleanUserContent:
    def test_extracts_user_request_tag(self) -> None:
        raw = "<USER_REQUEST>Olá mundo</USER_REQUEST>"
        assert DataManager.clean_user_content(raw) == "Olá mundo"

    def test_removes_additional_metadata(self) -> None:
        raw = "Texto <ADDITIONAL_METADATA>lixo</ADDITIONAL_METADATA> limpo"
        assert DataManager.clean_user_content(raw) == "Texto  limpo"

    def test_removes_user_settings_change(self) -> None:
        raw = "<USER_SETTINGS_CHANGE>config</USER_SETTINGS_CHANGE>Real content"
        assert DataManager.clean_user_content(raw) == "Real content"

    def test_removes_multiple_tags(self) -> None:
        raw = (
            "<identity>sys</identity>"
            "<user_information>info</user_information>"
            "Conteúdo real"
        )
        assert DataManager.clean_user_content(raw) == "Conteúdo real"

    def test_plain_text_unchanged(self) -> None:
        raw = "Texto simples sem tags"
        assert DataManager.clean_user_content(raw) == "Texto simples sem tags"


class TestGenerateSmartTitle:
    def setup_method(self) -> None:
        self.dm = DataManager.__new__(DataManager)

    def test_fallback_to_conv_id(self) -> None:
        title = self.dm.generate_smart_title("", "", "abcdef12-3456-7890")
        assert title == "Conversa abcdef12"

    def test_uses_first_user_line(self) -> None:
        title = self.dm.generate_smart_title("Como funciona o Python?", "", "id123")
        assert title == "Como funciona o Python?"

    def test_truncates_long_title(self) -> None:
        long_text = "A" * 60
        title = self.dm.generate_smart_title(long_text, "", "id123")
        assert len(title) <= 55

    def test_bot_msg_with_keyword(self) -> None:
        bot_msg = "# Oficina de Flashcards\nConteúdo"
        title = self.dm.generate_smart_title("", bot_msg, "id")
        assert "Oficina de Flashcards" in title

    def test_estudo_prefix_from_contexto_ia(self) -> None:
        user_msg = "Contexto ia - Mecânica Quântica"
        title = self.dm.generate_smart_title(user_msg, "", "id")
        assert title.startswith("Estudo:")


class TestScanConversations:
    def test_scans_mock_brain_dir(self, mock_brain_dir: Path, tmp_config_dir: Path) -> None:
        dm = DataManager(brain_dir=mock_brain_dir)
        convs = dm.scan_conversations()
        assert len(convs) == 1
        assert convs[0].id == "test-conv-001"
        assert convs[0].file_size_kb > 0

    def test_empty_dir_returns_empty(self, tmp_path: Path) -> None:
        empty_dir = tmp_path / "empty_brain"
        empty_dir.mkdir()
        dm = DataManager(brain_dir=empty_dir)
        convs = dm.scan_conversations()
        assert convs == []

    def test_nonexistent_dir_returns_empty(self, tmp_path: Path) -> None:
        dm = DataManager(brain_dir=tmp_path / "nonexistent")
        convs = dm.scan_conversations()
        assert convs == []


class TestLoadFullConversation:
    def test_loads_messages(self, mock_brain_dir: Path, tmp_config_dir: Path) -> None:
        dm = DataManager(brain_dir=mock_brain_dir)
        convs = dm.scan_conversations()
        assert len(convs) == 1

        conv = dm.load_full_conversation(convs[0])
        assert conv.is_loaded is True
        assert conv.user_count == 2  # "Como funciona o Python?" + "Obrigado!"
        assert conv.assistant_count == 1
        assert len(conv.messages) == 3

        # Check message roles
        assert conv.messages[0].role == MessageRole.USER
        assert conv.messages[1].role == MessageRole.ASSISTANT
        assert conv.messages[2].role == MessageRole.USER

    def test_skips_already_loaded(self, mock_brain_dir: Path, tmp_config_dir: Path) -> None:
        dm = DataManager(brain_dir=mock_brain_dir)
        convs = dm.scan_conversations()
        conv = dm.load_full_conversation(convs[0])
        # Reload should be a no-op
        conv2 = dm.load_full_conversation(conv)
        assert conv is conv2


class TestDeleteConversation:
    def test_delete_removes_folder(self, mock_brain_dir: Path, tmp_config_dir: Path) -> None:
        dm = DataManager(brain_dir=mock_brain_dir)
        convs = dm.scan_conversations()
        assert len(convs) == 1

        conv = convs[0]
        folder_path = Path(conv.folder_path)
        assert folder_path.exists()

        result = dm.delete_conversation(conv)
        assert result is True
        assert not folder_path.exists()
        assert len(dm.conversations) == 0


class TestTogglePin:
    def test_pin_and_unpin(self, mock_brain_dir: Path, tmp_config_dir: Path) -> None:
        dm = DataManager(brain_dir=mock_brain_dir)
        convs = dm.scan_conversations()
        conv = convs[0]

        assert conv.is_pinned is False
        dm.toggle_pin(conv)
        assert conv.is_pinned is True
        dm.toggle_pin(conv)
        assert conv.is_pinned is False

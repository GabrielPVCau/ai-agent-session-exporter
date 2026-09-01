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

    def test_removes_all_system_and_governance_tags(self) -> None:
        raw = (
            "<conversation_summaries>histórico anterior</conversation_summaries>"
            "<skills>lista de skills</skills>"
            "<messaging>regras de mensagens</messaging>"
            "<knowledge_items>items de conhecimento</knowledge_items>"
            "<artifacts>artefatos</artifacts>"
            "<slash_commands>comandos</slash_commands>"
            "<planning_mode>modo de planejamento</planning_mode>"
            "<planning_mode_artifacts>planos</planning_mode_artifacts>"
            "<guidelines>diretrizes</guidelines>"
            "<communication_style>estilo</communication_style>"
            "<web_application_development>web stack</web_application_development>"
            "<customizations>customizações</customizations>"
            "<SYSTEM_MESSAGE>mensagem do sistema</SYSTEM_MESSAGE>"
            "Mensagem real e limpa do usuário"
        )
        assert DataManager.clean_user_content(raw) == "Mensagem real e limpa do usuário"

    def test_plain_text_unchanged(self) -> None:
        raw = "Texto simples sem tags"
        assert DataManager.clean_user_content(raw) == "Texto simples sem tags"


class TestGenerateSmartTitle:
    def test_fallback_to_conv_id(self) -> None:
        title = DataManager.generate_smart_title("", "", "abcdef12-3456-7890")
        assert title == "Conversa abcdef12"

    def test_uses_first_user_line(self) -> None:
        title = DataManager.generate_smart_title("Como funciona o Python?", "", "id123")
        assert title == "Como funciona o Python?"

    def test_truncates_long_title(self) -> None:
        long_text = "A" * 60
        title = DataManager.generate_smart_title(long_text, "", "id123")
        assert len(title) <= 55

    def test_bot_msg_with_keyword(self) -> None:
        bot_msg = "# Oficina de Flashcards\nConteúdo"
        title = DataManager.generate_smart_title("", bot_msg, "id")
        assert "Oficina de Flashcards" in title

    def test_estudo_prefix_from_contexto_ia(self) -> None:
        user_msg = "Contexto ia - Mecânica Quântica"
        title = DataManager.generate_smart_title(user_msg, "", "id")
        assert title.startswith("Estudo:")

    def test_role_prefix_matching(self) -> None:
        user_msg = "Objetivo: Atue como arquiteto de estudos e me ensine cálculo."
        title = DataManager.generate_smart_title(user_msg, "", "id")
        assert title == "Protocolo de Co-Criação Flashcards"

        user_msg2 = "Você atuará como um revisor de código senior."
        title2 = DataManager.generate_smart_title(user_msg2, "", "id")
        assert "Revisor de código senior" in title2


class TestDataManagerRootResolution:
    def test_resolve_brain_root_nonexistent(self, tmp_path: Path) -> None:
        dm = DataManager(brain_dir=tmp_path / "nonexistent")
        assert dm._resolve_brain_root() is None

    def test_resolve_brain_root_direct(self, tmp_path: Path) -> None:
        direct_dir = tmp_path / "my_brain"
        direct_dir.mkdir()
        dm = DataManager(brain_dir=direct_dir)
        assert dm._resolve_brain_root() == direct_dir

    def test_resolve_brain_root_nested_brain(self, tmp_path: Path) -> None:
        outer_dir = tmp_path / "profile_dir"
        outer_dir.mkdir()
        nested_dir = outer_dir / "brain"
        nested_dir.mkdir()

        dm = DataManager(brain_dir=outer_dir)
        assert dm._resolve_brain_root() == nested_dir

    def test_set_brain_dir_resets_conversations(self, mock_brain_dir: Path, tmp_path: Path) -> None:
        dm = DataManager(brain_dir=mock_brain_dir)
        dm.scan_conversations()
        assert len(dm.conversations) == 1

        new_dir = tmp_path / "new_empty_dir"
        new_dir.mkdir()
        dm.set_brain_dir(new_dir)
        assert dm.brain_dir == new_dir
        assert len(dm.conversations) == 0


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

    def test_scans_with_corrupt_lines_in_transcript(self, tmp_path: Path, tmp_config_dir: Path) -> None:
        brain_dir = tmp_path / "corrupt_brain"
        brain_dir.mkdir()
        conv_dir = brain_dir / "corrupt-conv"
        logs_dir = conv_dir / ".system_generated" / "logs"
        logs_dir.mkdir(parents=True)

        transcript_file = logs_dir / "transcript.jsonl"
        with open(transcript_file, "w", encoding="utf-8") as f:
            f.write("LINHA CORROMPIDA NAO JSON\n")
            f.write(json.dumps({"type": "USER_INPUT", "content": "Pergunta válida"}) + "\n")
            f.write("{json invalido\n")

        dm = DataManager(brain_dir=brain_dir)
        convs = dm.scan_conversations()
        assert len(convs) == 1
        assert convs[0].title == "Pergunta válida"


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

    def test_handles_corrupt_json_lines_during_full_load(self, tmp_path: Path, tmp_config_dir: Path) -> None:
        brain_dir = tmp_path / "test_brain"
        brain_dir.mkdir()
        conv_dir = brain_dir / "conv-corrupt-load"
        logs_dir = conv_dir / ".system_generated" / "logs"
        logs_dir.mkdir(parents=True)

        transcript_file = logs_dir / "transcript_full.jsonl"
        with open(transcript_file, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "USER_INPUT", "content": "Passo 1", "created_at": "2026-01-01T00:00:00Z", "step_index": 0}) + "\n")
            f.write("NAO_EH_JSON\n")
            f.write(json.dumps({"type": "PLANNER_RESPONSE", "content": "Resposta 1", "created_at": "2026-01-01T00:01:00Z", "step_index": 1}) + "\n")

        dm = DataManager(brain_dir=brain_dir)
        convs = dm.scan_conversations()
        assert len(convs) == 1
        loaded_conv = dm.load_full_conversation(convs[0])
        assert loaded_conv.is_loaded is True
        assert len(loaded_conv.messages) == 2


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


class TestDeleteAllConversations:
    def test_delete_all_removes_all_folders(self, tmp_path: Path, tmp_config_dir: Path) -> None:
        brain_dir = tmp_path / "multi_brain"
        brain_dir.mkdir()

        # Criar 3 conversas mock
        for i in range(3):
            c_dir = brain_dir / f"conv-{i}"
            l_dir = c_dir / ".system_generated" / "logs"
            l_dir.mkdir(parents=True)
            (l_dir / "transcript.jsonl").write_text(
                json.dumps({"type": "USER_INPUT", "content": f"Mensagem {i}"}) + "\n",
                encoding="utf-8"
            )

        dm = DataManager(brain_dir=brain_dir)
        convs = dm.scan_conversations()
        assert len(convs) == 3

        deleted_count = dm.delete_all_conversations()
        assert deleted_count == 3
        assert len(dm.conversations) == 0
        # Todas as subpastas devem ter sido apagadas
        assert list(brain_dir.iterdir()) == []

    def test_delete_all_nonexistent_returns_zero(self, tmp_path: Path) -> None:
        dm = DataManager(brain_dir=tmp_path / "nonexistent")
        assert dm.delete_all_conversations() == 0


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

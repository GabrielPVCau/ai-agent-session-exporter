"""Testes unitários para brainman.models."""

from __future__ import annotations

from datetime import datetime

from brainman.models import Conversation, Message, MessageRole


class TestMessageRole:
    def test_enum_values(self) -> None:
        assert MessageRole.USER.value == "USER"
        assert MessageRole.ASSISTANT.value == "ASSISTANT"
        assert MessageRole.SYSTEM.value == "SYSTEM"

    def test_enum_from_string(self) -> None:
        assert MessageRole("USER") is MessageRole.USER


class TestMessage:
    def test_creation_defaults(self) -> None:
        msg = Message(role=MessageRole.USER, content="Olá")
        assert msg.role == MessageRole.USER
        assert msg.content == "Olá"
        assert msg.timestamp is None
        assert msg.step_index == 0

    def test_creation_with_all_fields(self) -> None:
        msg = Message(
            role=MessageRole.ASSISTANT,
            content="Resposta",
            timestamp="2026-01-01T00:00:00Z",
            step_index=5,
        )
        assert msg.step_index == 5
        assert msg.timestamp == "2026-01-01T00:00:00Z"


class TestConversation:
    def _make_conv(self, **kwargs: object) -> Conversation:
        defaults = {
            "id": "abc-123",
            "folder_path": "/fake/path",
            "title": "Conversa de Teste",
            "updated_at": datetime(2026, 6, 15, 14, 30),
        }
        defaults.update(kwargs)
        return Conversation(**defaults)

    def test_formatted_date(self) -> None:
        conv = self._make_conv()
        assert conv.formatted_date == "15/06/2026 14:30"

    def test_total_messages_not_loaded(self) -> None:
        conv = self._make_conv(is_loaded=False, user_count=3, assistant_count=2)
        assert conv.total_messages == 0

    def test_total_messages_loaded(self) -> None:
        conv = self._make_conv(is_loaded=True, user_count=3, assistant_count=2)
        assert conv.total_messages == 5

    def test_to_markdown_empty(self) -> None:
        conv = self._make_conv()
        md = conv.to_markdown()
        assert "# Conversa de Teste" in md
        assert "**ID da Conversa:** `abc-123`" in md
        assert "15/06/2026 14:30" in md
        # Sem emojis
        assert "🧠" not in md
        assert "👤" not in md
        assert "🤖" not in md

    def test_to_markdown_with_messages(self) -> None:
        conv = self._make_conv(
            messages=[
                Message(role=MessageRole.USER, content="Pergunta"),
                Message(role=MessageRole.ASSISTANT, content="Resposta"),
            ],
            user_count=1,
            assistant_count=1,
        )
        md = conv.to_markdown()
        assert "## Usuário" in md
        assert "Pergunta" in md
        assert "## Assistente" in md
        assert "Resposta" in md

    def test_to_markdown_system_messages_excluded(self) -> None:
        conv = self._make_conv(
            messages=[
                Message(role=MessageRole.SYSTEM, content="Mensagem do sistema"),
            ]
        )
        md = conv.to_markdown()
        assert "Mensagem do sistema" not in md

    def test_default_values(self) -> None:
        conv = self._make_conv()
        assert conv.file_size_kb == 0.0
        assert conv.messages == []
        assert conv.raw_preview == ""
        assert conv.is_loaded is False
        assert conv.is_pinned is False

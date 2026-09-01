"""Testes unitários para o módulo brainman.formatter."""

from __future__ import annotations

from datetime import datetime

from brainman.formatter import render_conversation_markdown
from brainman.models import Conversation, Message, MessageRole


def _create_sample_conversation() -> Conversation:
    return Conversation(
        id="conv-uuid-1234",
        folder_path="/fake/path/conv-uuid-1234",
        title="Título de Teste",
        updated_at=datetime(2026, 6, 15, 14, 30),
        user_count=2,
        assistant_count=2,
        messages=[
            Message(role=MessageRole.USER, content="Qual a capital da França?"),
            Message(role=MessageRole.ASSISTANT, content="A capital da França é Paris."),
            Message(role=MessageRole.USER, content="E da Itália?"),
            Message(role=MessageRole.ASSISTANT, content="A capital da Itália é Roma."),
            Message(role=MessageRole.SYSTEM, content="Contexto interno que não deve ser exibido"),
        ],
    )


class TestFormatter:
    def test_render_conversation_markdown_structure(self) -> None:
        conv = _create_sample_conversation()
        md = render_conversation_markdown(conv)

        assert "# Título de Teste" in md
        assert "**ID da Conversa:** `conv-uuid-1234`" in md
        assert "**Data da Sessão:** 15/06/2026 14:30" in md
        assert "**Total de Mensagens:** 4 (2 do usuário | 2 do assistente)" in md
        assert "## Usuário\nQual a capital da França?" in md
        assert "## Assistente\nA capital da França é Paris." in md
        assert "## Usuário\nE da Itália?" in md
        assert "## Assistente\nA capital da Itália é Roma." in md
        assert "Contexto interno que não deve ser exibido" not in md

    def test_render_conversation_markdown_no_decorative_emojis(self) -> None:
        conv = _create_sample_conversation()
        md = render_conversation_markdown(conv)

        assert "🧠" not in md
        assert "👤" not in md
        assert "🤖" not in md

    def test_model_delegates_to_formatter(self) -> None:
        conv = _create_sample_conversation()
        assert conv.to_markdown() == render_conversation_markdown(conv)

    def test_model_markdown_caching(self) -> None:
        conv = _create_sample_conversation()
        assert conv._cached_markdown is None
        md1 = conv.to_markdown()
        assert conv._cached_markdown is not None
        assert conv._cached_markdown == md1

        # Chamada subsequente deve retornar do cache
        md2 = conv.to_markdown()
        assert md1 is md2

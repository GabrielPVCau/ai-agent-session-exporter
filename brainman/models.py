"""Modelos de dados do BrainMan."""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from datetime import datetime


class MessageRole(enum.Enum):
    """Papel do autor de uma mensagem."""

    USER = "USER"
    ASSISTANT = "ASSISTANT"
    SYSTEM = "SYSTEM"


@dataclass
class Message:
    """Uma mensagem individual dentro de uma conversa."""

    role: MessageRole
    content: str
    timestamp: str | None = None
    step_index: int = 0


@dataclass
class Conversation:
    """Metadados e conteúdo de uma conversa do Antigravity IDE."""

    id: str
    folder_path: str
    title: str
    updated_at: datetime
    file_size_kb: float = 0.0
    messages: list[Message] = field(default_factory=list)
    user_count: int = 0
    assistant_count: int = 0
    raw_preview: str = ""
    is_loaded: bool = False
    is_pinned: bool = False
    _cached_markdown: str | None = field(default=None, repr=False)

    @property
    def formatted_date(self) -> str:
        """Data formatada para exibição (DD/MM/YYYY HH:MM)."""
        return self.updated_at.strftime("%d/%m/%Y %H:%M")

    @property
    def total_messages(self) -> int:
        """Total de mensagens (usuário + assistente)."""
        if self.is_loaded:
            return self.user_count + self.assistant_count
        return 0

    def to_markdown(self) -> str:
        """Exporta a conversa como Markdown limpo, sem emojis decorativos."""
        if self._cached_markdown is not None:
            return self._cached_markdown

        from brainman.formatter import render_conversation_markdown

        result = render_conversation_markdown(self)
        self._cached_markdown = result
        return result


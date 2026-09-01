"""Modelos de dados do BrainMan."""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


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
    timestamp: Optional[str] = None
    step_index: int = 0


@dataclass
class Conversation:
    """Metadados e conteúdo de uma conversa do Antigravity IDE."""

    id: str
    folder_path: str
    title: str
    updated_at: datetime
    file_size_kb: float = 0.0
    messages: List[Message] = field(default_factory=list)
    user_count: int = 0
    assistant_count: int = 0
    raw_preview: str = ""
    is_loaded: bool = False
    is_pinned: bool = False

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
        lines = [
            f"# {self.title}",
            f"**ID da Conversa:** `{self.id}`  ",
            f"**Data da Sessão:** {self.formatted_date}  ",
            f"**Total de Mensagens:** {self.user_count + self.assistant_count} "
            f"({self.user_count} do usuário | {self.assistant_count} do assistente)  ",
            "",
            "---",
            "",
        ]
        for msg in self.messages:
            if msg.role == MessageRole.USER:
                lines.append("## Usuário")
                lines.append(msg.content.strip())
                lines.append("")
                lines.append("---")
                lines.append("")
            elif msg.role == MessageRole.ASSISTANT:
                lines.append("## Assistente")
                lines.append(msg.content.strip())
                lines.append("")
                lines.append("---")
                lines.append("")
        return "\n".join(lines)

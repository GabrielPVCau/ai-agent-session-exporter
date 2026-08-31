from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

@dataclass
class Message:
    role: str  # 'USER' | 'ASSISTANT' | 'SYSTEM'
    content: str
    timestamp: Optional[str] = None
    step_index: int = 0

@dataclass
class Conversation:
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
        return self.updated_at.strftime("%d/%m/%Y %H:%M")

    @property
    def total_messages(self) -> int:
        if self.is_loaded:
            return self.user_count + self.assistant_count
        return 0

    def to_markdown(self) -> str:
        lines = [
            f"# 🧠 {self.title}",
            f"**ID da Conversa:** `{self.id}`  ",
            f"**Data da Sessão:** {self.formatted_date}  ",
            f"**Total de Mensagens:** {self.user_count + self.assistant_count} (👤 {self.user_count} | 🤖 {self.assistant_count})  ",
            "",
            "---",
            ""
        ]
        for msg in self.messages:
            if msg.role == 'USER':
                lines.append("### 👤 Usuário")
                lines.append(msg.content.strip())
                lines.append("")
                lines.append("---")
                lines.append("")
            elif msg.role == 'ASSISTANT':
                lines.append("### 🤖 Assistente")
                lines.append(msg.content.strip())
                lines.append("")
                lines.append("---")
                lines.append("")
        return "\n".join(lines)

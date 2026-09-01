"""Formatação de conversas para exportação em Markdown."""

from __future__ import annotations

from brainman.models import Conversation, MessageRole


def render_conversation_markdown(conv: Conversation) -> str:
    """Renderiza uma conversa como Markdown limpo, sem emojis decorativos.

    Esta função é a implementação canônica de renderização. O método
    ``Conversation.to_markdown()`` delega para cá.
    """
    lines = [
        f"# {conv.title}",
        f"**ID da Conversa:** `{conv.id}`  ",
        f"**Data da Sessão:** {conv.formatted_date}  ",
        f"**Total de Mensagens:** {conv.user_count + conv.assistant_count} "
        f"({conv.user_count} do usuário | {conv.assistant_count} do assistente)  ",
        "",
        "---",
        "",
    ]
    for msg in conv.messages:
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

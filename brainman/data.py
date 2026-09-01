"""Gerenciador de dados — leitura, parsing e manipulação de conversas."""

from __future__ import annotations

import json
import logging
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from brainman import config
from brainman.models import Conversation, Message, MessageRole

log = logging.getLogger(__name__)


class DataManager:
    """Escaneia, carrega e gerencia conversas do Antigravity IDE."""

    def __init__(self, brain_dir: Optional[Path] = None) -> None:
        self.brain_dir: Path = brain_dir or config.get_active_profile_path()
        self.conversations: List[Conversation] = []

    def set_brain_dir(self, new_dir: Path) -> None:
        """Troca o diretório raiz e limpa o cache de conversas."""
        self.brain_dir = new_dir
        self.conversations = []

    # ------------------------------------------------------------------
    # Limpeza de conteúdo
    # ------------------------------------------------------------------

    @staticmethod
    def clean_user_content(text: str) -> str:
        """Remove metadados e tags técnicas do conteúdo do usuário."""
        match = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", text, re.DOTALL)
        if match:
            text = match.group(1)
        tag_patterns = [
            r"<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>",
            r"<USER_SETTINGS_CHANGE>.*?</USER_SETTINGS_CHANGE>",
            r"<SYSTEM_MESSAGE>.*?</SYSTEM_MESSAGE>",
            r"<identity>.*?</identity>",
            r"<user_information>.*?</user_information>",
        ]
        for pattern in tag_patterns:
            text = re.sub(pattern, "", text, flags=re.DOTALL)
        return text.strip()

    # ------------------------------------------------------------------
    # Geração de título
    # ------------------------------------------------------------------

    def generate_smart_title(
        self, first_user_msg: str, first_bot_msg: str, conv_id: str
    ) -> str:
        """Gera um título legível a partir do conteúdo da conversa."""
        if first_bot_msg:
            lines = [ln.strip() for ln in first_bot_msg.splitlines() if ln.strip()]
            for ln in lines[:4]:
                clean_ln = re.sub(r"[*#_`]", "", ln).strip()
                keywords = (
                    "oficina de",
                    "kit de estudos",
                    "auditoria de",
                    "protocolo de",
                    "gestão de",
                )
                if any(k in clean_ln.lower() for k in keywords):
                    return clean_ln[:52] + "..." if len(clean_ln) > 55 else clean_ln

        m_file = re.search(
            r"Contexto ia\s*[-—:]\s*([^.\\\"`\r\n\]]+)",
            first_user_msg,
            re.IGNORECASE,
        )
        if m_file:
            clean_name = m_file.group(1).strip()
            if clean_name and not clean_name.startswith("["):
                return f"Estudo: {clean_name}"

        clean_user = self.clean_user_content(first_user_msg)
        clean_user_no_md = re.sub(r"[*#_`]", "", clean_user).strip()
        lines = [line.strip() for line in clean_user_no_md.splitlines() if line.strip()]

        role_prefixes = (
            "objetivo:",
            "você é",
            "você atuará",
            "atue como",
            "perfil:",
        )
        for line in lines:
            if line.lower().startswith(role_prefixes):
                m_sub = re.search(
                    r"(?:como o?|como a?)\s+([^.\n]+)", line, re.IGNORECASE
                )
                if m_sub:
                    role = m_sub.group(1).strip()
                    if any(
                        k in role.lower()
                        for k in ("arquiteto de estudos", "oficina de flashcards")
                    ):
                        return "Protocolo de Co-Criação Flashcards"
                    return role.capitalize()[:55]
                continue
            if len(line) >= 4:
                return line[:52] + "..." if len(line) > 55 else line

        if lines:
            first = lines[0]
            return first[:52] + "..." if len(first) > 55 else first

        return f"Conversa {conv_id[:8]}"

    # ------------------------------------------------------------------
    # Varredura
    # ------------------------------------------------------------------

    def scan_conversations(self) -> List[Conversation]:
        """Escaneia o diretório brain e retorna lista de conversas."""
        convs: List[Conversation] = []
        target_root = self.brain_dir
        pinned_ids = config.get_pinned_chat_ids()

        if not target_root.exists():
            self.conversations = []
            return []

        if (target_root / "brain").is_dir():
            target_root = target_root / "brain"

        for folder in target_root.iterdir():
            if not folder.is_dir():
                continue

            log_dir = folder / ".system_generated" / "logs"
            transcript_compact = log_dir / "transcript.jsonl"
            transcript_full = log_dir / "transcript_full.jsonl"

            target_log = (
                transcript_compact
                if transcript_compact.exists()
                else (transcript_full if transcript_full.exists() else None)
            )
            if not target_log:
                continue

            try:
                stat = target_log.stat()
                updated_at = datetime.fromtimestamp(stat.st_mtime)
                size_kb = stat.st_size / 1024.0
            except OSError as exc:
                log.debug("Stat falhou para %s: %s", target_log, exc)
                updated_at = datetime.now()
                size_kb = 0.0

            first_user_msg = ""
            first_bot_msg = ""
            try:
                with open(target_log, "r", encoding="utf-8", errors="ignore") as f:
                    for i, line in enumerate(f):
                        if i > 8:
                            break
                        if not line.strip():
                            continue
                        try:
                            data = json.loads(line)
                            step_type = data.get("type")
                            content = data.get("content", "")
                            if step_type == "USER_INPUT" and not first_user_msg and content:
                                first_user_msg = content
                            elif (
                                step_type == "PLANNER_RESPONSE"
                                and not first_bot_msg
                                and content
                            ):
                                first_bot_msg = content.strip()
                        except (json.JSONDecodeError, KeyError):
                            continue
            except OSError as exc:
                log.debug("Leitura falhou para %s: %s", target_log, exc)

            title = self.generate_smart_title(first_user_msg, first_bot_msg, folder.name)
            preview = (
                self.clean_user_content(first_user_msg)[:100] if first_user_msg else ""
            )
            conv = Conversation(
                id=folder.name,
                folder_path=str(folder),
                title=title,
                updated_at=updated_at,
                file_size_kb=size_kb,
                raw_preview=preview,
                is_pinned=(folder.name in pinned_ids),
            )
            convs.append(conv)

        # Pinned primeiro, depois mais recentes
        convs.sort(key=lambda c: (not c.is_pinned, -c.updated_at.timestamp()))
        self.conversations = convs
        return convs

    # ------------------------------------------------------------------
    # Carregamento completo
    # ------------------------------------------------------------------

    def toggle_pin(self, conv: Conversation) -> bool:
        """Alterna fixação e reordena a lista."""
        new_state = config.toggle_pin_chat(conv.id)
        conv.is_pinned = new_state
        self.conversations.sort(
            key=lambda c: (not c.is_pinned, -c.updated_at.timestamp())
        )
        return new_state

    def load_full_conversation(self, conv: Conversation) -> Conversation:
        """Carrega todas as mensagens de uma conversa (lazy)."""
        if conv.is_loaded:
            return conv

        folder = Path(conv.folder_path)
        log_dir = folder / ".system_generated" / "logs"
        transcript_full = log_dir / "transcript_full.jsonl"
        transcript_compact = log_dir / "transcript.jsonl"
        target_log = transcript_full if transcript_full.exists() else transcript_compact

        if not target_log.exists():
            return conv

        messages: List[Message] = []
        user_count = 0
        assistant_count = 0

        try:
            with open(target_log, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if not line.strip():
                        continue
                    try:
                        data = json.loads(line)
                        step_type = data.get("type")
                        content = data.get("content", "")
                        created_at = data.get("created_at")
                        step_idx = data.get("step_index", 0)

                        if step_type == "USER_INPUT":
                            clean_content = self.clean_user_content(content)
                            if clean_content:
                                messages.append(
                                    Message(
                                        role=MessageRole.USER,
                                        content=clean_content,
                                        timestamp=created_at,
                                        step_index=step_idx,
                                    )
                                )
                                user_count += 1
                        elif step_type == "PLANNER_RESPONSE":
                            if content and content.strip():
                                messages.append(
                                    Message(
                                        role=MessageRole.ASSISTANT,
                                        content=content.strip(),
                                        timestamp=created_at,
                                        step_index=step_idx,
                                    )
                                )
                                assistant_count += 1
                    except (json.JSONDecodeError, KeyError):
                        continue
        except OSError as exc:
            log.error("Falha ao carregar conversa %s: %s", conv.id, exc)

        conv.messages = messages
        conv.user_count = user_count
        conv.assistant_count = assistant_count
        conv.is_loaded = True
        return conv

    # ------------------------------------------------------------------
    # Deleção
    # ------------------------------------------------------------------

    def delete_conversation(self, conv: Conversation) -> bool:
        """Remove uma conversa do disco e da lista interna."""
        try:
            folder = Path(conv.folder_path)
            if folder.exists() and folder.is_dir():
                shutil.rmtree(folder)
            if conv in self.conversations:
                self.conversations.remove(conv)
            return True
        except OSError as exc:
            log.error("Erro ao excluir conversa %s: %s", conv.id, exc)
            return False

    def delete_all_conversations(self) -> int:
        """Remove todas as conversas do perfil ativo. Retorna quantidade deletada."""
        count = 0
        target_root = self.brain_dir
        if (target_root / "brain").is_dir():
            target_root = target_root / "brain"

        if not target_root.exists():
            return 0

        for folder in list(target_root.iterdir()):
            if folder.is_dir():
                try:
                    shutil.rmtree(folder)
                    count += 1
                except OSError as exc:
                    log.error("Erro ao excluir pasta %s: %s", folder, exc)

        self.conversations.clear()
        return count

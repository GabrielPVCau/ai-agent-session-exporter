import os
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from models import Conversation, Message
import config_manager

class DataManager:
    def __init__(self, brain_dir: Optional[Path] = None):
        self.brain_dir = brain_dir or config_manager.get_active_profile_path()
        self.conversations: List[Conversation] = []

    def set_brain_dir(self, new_dir: Path):
        self.brain_dir = new_dir
        self.conversations = []

    def clean_user_content(self, text: str) -> str:
        match = re.search(r'<USER_REQUEST>(.*?)</USER_REQUEST>', text, re.DOTALL)
        if match:
            text = match.group(1)
        text = re.sub(r'<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>', '', text, flags=re.DOTALL)
        text = re.sub(r'<USER_SETTINGS_CHANGE>.*?</USER_SETTINGS_CHANGE>', '', text, flags=re.DOTALL)
        text = re.sub(r'<SYSTEM_MESSAGE>.*?</SYSTEM_MESSAGE>', '', text, flags=re.DOTALL)
        text = re.sub(r'<identity>.*?</identity>', '', text, flags=re.DOTALL)
        text = re.sub(r'<user_information>.*?</user_information>', '', text, flags=re.DOTALL)
        return text.strip()

    def generate_smart_title(self, first_user_msg: str, first_bot_msg: str, conv_id: str) -> str:
        if first_bot_msg:
            lines = [l.strip() for l in first_bot_msg.splitlines() if l.strip()]
            for l in lines[:4]:
                clean_l = re.sub(r'[*#_`]', '', l).strip()
                if any(k in clean_l.lower() for k in ['oficina de', 'kit de estudos', 'auditoria de', 'protocolo de', 'gestão de']):
                    if len(clean_l) > 55:
                        return clean_l[:52] + "..."
                    return clean_l

        m_file = re.search(r'Contexto ia\s*[-—:]\s*([^.\\`\r\n\]]+)', first_user_msg, re.IGNORECASE)
        if m_file:
            clean_name = m_file.group(1).strip()
            if clean_name and not clean_name.startswith('['):
                return f"Estudo: {clean_name}"

        clean_user = self.clean_user_content(first_user_msg)
        clean_user_no_md = re.sub(r'[*#_`]', '', clean_user).strip()
        lines = [line.strip() for line in clean_user_no_md.splitlines() if line.strip()]

        for line in lines:
            if line.lower().startswith(('objetivo:', 'você é', 'você atuará', 'atue como', 'perfil:')):
                m_sub = re.search(r'(?:como o?|como a?)\s+([^.\n]+)', line, re.IGNORECASE)
                if m_sub:
                    role = m_sub.group(1).strip()
                    if 'arquiteto de estudos' in role.lower() or 'oficina de flashcards' in role.lower():
                        return "Protocolo de Co-Criação Flashcards"
                    return role.capitalize()[:55]
                continue
            if len(line) >= 4:
                if len(line) > 55:
                    return line[:52] + "..."
                return line

        if lines:
            first = lines[0]
            return first[:52] + "..." if len(first) > 55 else first

        return f"Conversa {conv_id[:8]}"

    def scan_conversations(self) -> List[Conversation]:
        convs = []
        target_root = self.brain_dir
        pinned_ids = config_manager.get_pinned_chat_ids()

        if not target_root.exists():
            self.conversations = []
            return []

        if (target_root / "brain").exists() and (target_root / "brain").is_dir():
            target_root = target_root / "brain"

        candidate_folders = []
        for folder in target_root.iterdir():
            if folder.is_dir():
                candidate_folders.append(folder)

        for folder in candidate_folders:
            log_dir = folder / ".system_generated" / "logs"
            transcript_compact = log_dir / "transcript.jsonl"
            transcript_full = log_dir / "transcript_full.jsonl"
            
            target_log = transcript_compact if transcript_compact.exists() else (transcript_full if transcript_full.exists() else None)
            if not target_log:
                continue

            try:
                stat = target_log.stat()
                updated_at = datetime.fromtimestamp(stat.st_mtime)
                size_kb = stat.st_size / 1024.0
            except Exception:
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
                            elif step_type == "PLANNER_RESPONSE" and not first_bot_msg and content:
                                first_bot_msg = content.strip()
                        except Exception:
                            continue
            except Exception:
                pass

            title = self.generate_smart_title(first_user_msg, first_bot_msg, folder.name)
            conv = Conversation(
                id=folder.name,
                folder_path=str(folder),
                title=title,
                updated_at=updated_at,
                file_size_kb=size_kb,
                raw_preview=self.clean_user_content(first_user_msg)[:100] if first_user_msg else "",
                is_pinned=(folder.name in pinned_ids)
            )
            convs.append(conv)

        # STRICT SORT: Pinned first (True before False), then most recently modified
        convs.sort(key=lambda c: (not c.is_pinned, -c.updated_at.timestamp()))
        self.conversations = convs
        return convs

    def toggle_pin(self, conv: Conversation) -> bool:
        new_state = config_manager.toggle_pin_chat(conv.id)
        conv.is_pinned = new_state
        self.conversations.sort(key=lambda c: (not c.is_pinned, -c.updated_at.timestamp()))
        return new_state

    def load_full_conversation(self, conv: Conversation) -> Conversation:
        if conv.is_loaded:
            return conv

        folder = Path(conv.folder_path)
        log_dir = folder / ".system_generated" / "logs"
        transcript_full = log_dir / "transcript_full.jsonl"
        transcript_compact = log_dir / "transcript.jsonl"
        target_log = transcript_full if transcript_full.exists() else transcript_compact

        if not target_log.exists():
            return conv

        messages = []
        user_count = 0
        assistant_count = 0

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
                            messages.append(Message(role="USER", content=clean_content, timestamp=created_at, step_index=step_idx))
                            user_count += 1
                    elif step_type == "PLANNER_RESPONSE":
                        if content and content.strip():
                            messages.append(Message(role="ASSISTANT", content=content.strip(), timestamp=created_at, step_index=step_idx))
                            assistant_count += 1
                except Exception:
                    continue

        conv.messages = messages
        conv.user_count = user_count
        conv.assistant_count = assistant_count
        conv.is_loaded = True
        return conv

    def delete_conversation(self, conv: Conversation) -> bool:
        try:
            folder = Path(conv.folder_path)
            if folder.exists() and folder.is_dir():
                shutil.rmtree(folder)
            if conv in self.conversations:
                self.conversations.remove(conv)
            return True
        except Exception as e:
            print(f"Error deleting conversation: {e}")
            return False

    def delete_all_conversations(self) -> int:
        count = 0
        target_root = self.brain_dir
        if (target_root / "brain").exists() and (target_root / "brain").is_dir():
            target_root = target_root / "brain"

        if not target_root.exists():
            return 0

        for folder in list(target_root.iterdir()):
            if folder.is_dir():
                try:
                    shutil.rmtree(folder)
                    count += 1
                except Exception as e:
                    print(f"Error deleting folder {folder}: {e}")

        self.conversations.clear()
        return count

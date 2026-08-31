import os
import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from models import Conversation, Message

DEFAULT_BRAIN_PATH = Path(os.path.expanduser(r"~\\.gemini\\antigravity-ide\\brain"))

class DataManager:
    def __init__(self, brain_dir: Optional[Path] = None):
        self.brain_dir = brain_dir or DEFAULT_BRAIN_PATH
        self.conversations: List[Conversation] = []

    def clean_user_content(self, text: str) -> str:
        # Extract content inside <USER_REQUEST> if present
        match = re.search(r'<USER_REQUEST>(.*?)</USER_REQUEST>', text, re.DOTALL)
        if match:
            text = match.group(1)
        # Remove any system/metadata tags
        text = re.sub(r'<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>', '', text, flags=re.DOTALL)
        text = re.sub(r'<USER_SETTINGS_CHANGE>.*?</USER_SETTINGS_CHANGE>', '', text, flags=re.DOTALL)
        text = re.sub(r'<SYSTEM_MESSAGE>.*?</SYSTEM_MESSAGE>', '', text, flags=re.DOTALL)
        text = re.sub(r'<identity>.*?</identity>', '', text, flags=re.DOTALL)
        text = re.sub(r'<user_information>.*?</user_information>', '', text, flags=re.DOTALL)
        return text.strip()

    def generate_smart_title(self, first_user_msg: str, first_bot_msg: str, conv_id: str) -> str:
        # 1. Check if first user prompt has a specific file or book mentioned
        m_file = re.search(r'Contexto ia - ([^.\\`\r\n\]]+)', first_user_msg, re.IGNORECASE)
        if m_file:
            clean_name = m_file.group(1).strip()
            if clean_name and not clean_name.startswith('['):
                return f"Estudo: {clean_name}"

        # 2. Check first lines of bot response if it has a nice title
        if first_bot_msg:
            lines = [l.strip() for l in first_bot_msg.splitlines() if l.strip()]
            for l in lines[:3]:
                if any(k in l.lower() for k in ['oficina de', 'kit de estudos', 'auditoria de', 'estudo de']):
                    clean_l = re.sub(r'[*#_`]', '', l).strip()
                    if len(clean_l) > 55:
                        return clean_l[:52] + "..."
                    return clean_l

        # 3. Clean user message
        clean_user = self.clean_user_content(first_user_msg)
        clean_user_no_md = re.sub(r'[*#_`]', '', clean_user).strip()
        lines = [line.strip() for line in clean_user_no_md.splitlines() if line.strip()]

        for line in lines:
            if line.lower().startswith(('objetivo:', 'você é', 'você atuará', 'atue como', 'perfil:')):
                # Try to extract the role
                m_sub = re.search(r'(?:como o?|como a?)\s+([^.\n]+)', line, re.IGNORECASE)
                if m_sub:
                    return m_sub.group(1).strip().capitalize()[:55]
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
        if not self.brain_dir.exists():
            return []

        for folder in self.brain_dir.iterdir():
            if not folder.is_dir():
                continue
            log_dir = folder / ".system_generated" / "logs"
            transcript_full = log_dir / "transcript_full.jsonl"
            transcript_compact = log_dir / "transcript.jsonl"
            
            target_log = transcript_full if transcript_full.exists() else (transcript_compact if transcript_compact.exists() else None)
            if not target_log:
                continue

            try:
                stat = target_log.stat()
                updated_at = datetime.fromtimestamp(stat.st_mtime)
                created_at = datetime.fromtimestamp(stat.st_ctime)
            except Exception:
                updated_at = datetime.now()
                created_at = datetime.now()

            first_user_msg = ""
            first_bot_msg = ""
            user_count = 0
            assistant_count = 0
            total_steps = 0
            
            try:
                with open(target_log, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        total_steps += 1
                        try:
                            data = json.loads(line)
                            step_type = data.get("type")
                            content = data.get("content", "")
                            if step_type == "USER_INPUT":
                                user_count += 1
                                if not first_user_msg and content:
                                    first_user_msg = content
                            elif step_type == "PLANNER_RESPONSE":
                                if content:
                                    assistant_count += 1
                                    if not first_bot_msg and content.strip():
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
                created_at=created_at,
                updated_at=updated_at,
                user_count=user_count,
                assistant_count=assistant_count,
                total_steps=total_steps,
                raw_preview=self.clean_user_content(first_user_msg)[:120] if first_user_msg else ""
            )
            convs.append(conv)

        # Sort by updated_at descending
        convs.sort(key=lambda c: c.updated_at, reverse=True)
        self.conversations = convs
        return convs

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

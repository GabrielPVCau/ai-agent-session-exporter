import os
from pathlib import Path

GLOBAL_CONFIG_DIR = Path(os.path.expanduser("~\\.gemini\\config"))
GLOBAL_PROMPT_FILE = GLOBAL_CONFIG_DIR / "GEMINI.md"

DEFAULT_SYSTEM_PROMPT = """# Diretrizes e Instruções Globais (Antigravity IDE)

## 🎯 Perfil e Tom de Resposta
- Responda em Português Brasileiro de forma clara, técnica e objetiva.
- Seja cirúrgico nas explicações, priorizando precisão conceitual e clareza.
- Preserve sempre a integridade do código e documentações existentes.

## 🧠 Metodologia de Aprendizagem e Raciocínio
- Adote princípios de aprendizagem ativa e retenção cognitiva (ex: Make It Stick).
- Ao criar ou revisar conceitos, estruture o raciocínio de forma atômica e causal.
"""

def load_system_prompt() -> str:
    """Lê o System Prompt global do disco. Se não existir, retorna o template padrão sem salvar."""
    if GLOBAL_PROMPT_FILE.exists():
        try:
            with open(GLOBAL_PROMPT_FILE, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"Erro ao ler {GLOBAL_PROMPT_FILE}: {e}")
    return DEFAULT_SYSTEM_PROMPT

def save_system_prompt(content: str) -> bool:
    """Salva o System Prompt global em ~/.gemini/config/GEMINI.md."""
    try:
        GLOBAL_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(GLOBAL_PROMPT_FILE, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Erro ao salvar {GLOBAL_PROMPT_FILE}: {e}")
        return False

def reset_to_default_prompt() -> str:
    """Restaura o System Prompt para o modelo padrão e salva."""
    save_system_prompt(DEFAULT_SYSTEM_PROMPT)
    return DEFAULT_SYSTEM_PROMPT

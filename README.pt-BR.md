[🇺🇸 English](README.md) · [🇧🇷 Português](README.pt-BR.md)

# AI Agent Session Exporter (BrainMan)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://github.com/GabrielPVCau/ai-agent-session-exporter/actions/workflows/ci.yml/badge.svg)](https://github.com/GabrielPVCau/ai-agent-session-exporter/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/Tests-58%20passed%20(5%20suites)-22c55e)](#testes-e-qualidade)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **Observabilidade e Portabilidade de Contexto para Sessões de Agentes de IA:** aplicação desktop em Python (tipada com `Pyright` em modo `standard` e coberta por `58` testes unitários em `5` suítes pytest) que lê logs locais de sessões de agentes de IA, sanitiza metadados/tags internas e exporta o histórico em **Markdown limpo** para auditoria, documentação e reuso de contexto.

---

## Por que este projeto existe?

No desenvolvimento assistido por agentes de IA, decisões técnicas, diagnósticos e raciocínios importantes ficam presos em logs `.jsonl` brutos de IDE cheios de ruído estrutural e tags XML internas. O **BrainMan** resolve a **auditoria e portabilidade de contexto** com:

- **Descoberta Automática de Perfis:** detecta sessões locais do Antigravity IDE (`~/.gemini/antigravity-ide/brain`) e Antigravity CLI/Sidecar (`~/.gemini/antigravity/brain`), além de pastas customizadas salvas em `~/.brainman/config.json`.
- **Sanitização & Títulos Inteligentes:** regex pré-compiladas no `DataManager` extraem o bloco `<USER_REQUEST>`, removem metadados e tags técnicas (`<ADDITIONAL_METADATA>`, `<SYSTEM_MESSAGE>`, `<USER_SETTINGS_CHANGE>`, etc.) e geram títulos legíveis automaticamente.
- **Varredura Assíncrona & Lazy Loading:** utiliza `ThreadPoolExecutor` para escanear sessões sem travar a interface e carrega o arquivo completo `transcript_full.jsonl` sob demanda ao selecionar uma conversa.
- **Busca Instantânea & Chats Fixados:** filtra sessões por título, ID ou trecho (`Ctrl+F`) e permite fixar conversas prioritárias (`Ctrl+P`) com persistência em disco.
- **Exportação em 1 Clique:** renderiza Markdown limpo em cache via `render_conversation_markdown()` para visualização, cópia para a área de transferência (`pyperclip` com fallback para Tkinter) ou exportação em `.md` (`Ctrl+S`).
- **Arquitetura Modular & Tipada:** separação clara entre configuração (`config.py`), modelos de domínio (`models.py`), parsing (`data.py`), formatação (`formatter.py`), design system dark (`theme.py`) e widgets CustomTkinter (`widgets/`).

---

## Arquitetura e Pipeline de Dados

```mermaid
flowchart LR
    subgraph Storage["Armazenamento Local"]
        Logs["Logs de Sessão: transcript.jsonl e transcript_full.jsonl"]
        Cfg["Configuração Persistente: ~/.brainman/config.json"]
    end

    subgraph Core["Domínio e Pipeline (brainman/)"]
        ConfigMod["config.py — Perfis e Chats Fixados"]
        DataMgr["data.py (DataManager) — Varredura, Sanitização e Lazy Load"]
        Models["models.py — Conversation e Message"]
        Formatter["formatter.py — render_conversation_markdown()"]
    end

    subgraph UI["Interface Desktop (CustomTkinter + theme.py)"]
        App["app.py (BrainManApp) — ThreadPoolExecutor e Atalhos"]
        Sidebar["widgets/sidebar.py — Perfis, Busca e Cards"]
        ActionBar["widgets/action_bar.py — Fixar, Copiar, Exportar e Excluir"]
        Viewer["widgets/viewer.py — Pré-visualização Markdown"]
    end

    Cfg <--> ConfigMod
    ConfigMod --> DataMgr
    Logs --> DataMgr
    DataMgr --> Models
    Models --> Formatter
    App --> DataMgr
    App --> Sidebar
    App --> ActionBar
    App --> Viewer
    Formatter --> Viewer
    Formatter --> ActionBar
```

---

## Estrutura do Projeto

```text
ai-agent-session-exporter/
├── main.py                     # Ponto de entrada da aplicação
├── BrainMan.bat                # Atalho Windows (pythonw main.py)
├── pyproject.toml              # Metadados do pacote, dependências e config do pytest
├── pyrightconfig.json          # Configuração de checagem estática Pyright (modo standard)
├── brainman/
│   ├── app.py                  # Controlador BrainManApp, threads e atalhos de teclado
│   ├── config.py               # Persistência tipada com TypedDict (~/.brainman/config.json)
│   ├── data.py                 # DataManager: descoberta, sanitização regex e lazy load
│   ├── formatter.py            # Renderizador canônico de Markdown
│   ├── models.py               # Dataclasses MessageRole, Message e Conversation
│   ├── theme.py                # Tokens do design system dark (cores, fontes e espaçamentos)
│   └── widgets/
│       ├── sidebar.py          # Seletor de perfil, busca e lista de conversas
│       ├── card.py             # Card individual de conversa
│       ├── action_bar.py       # Ações: Fixar, Copiar, Exportar .md e Excluir
│       └── viewer.py           # Visualizador de Markdown limpo
└── tests/                      # 5 suítes de testes pytest (58 testes no total)
    ├── conftest.py
    ├── test_config.py
    ├── test_data.py
    ├── test_formatter.py
    ├── test_models.py
    └── test_theme.py
```

---

## Como Executar

Requer **Python 3.10+**.

```bash
git clone https://github.com/GabrielPVCau/ai-agent-session-exporter.git
cd ai-agent-session-exporter
python -m pip install -e .
python main.py
```

No Windows, você também pode iniciar a interface gráfica diretamente sem janela de terminal usando o arquivo `BrainMan.bat`.

---

## Testes e Qualidade

Instale as dependências de desenvolvimento (`pytest`, `pytest-cov`) e execute os testes:

```bash
python -m pip install -e ".[dev]"
pytest -v
```

Com relatório de cobertura:

```bash
pytest --cov=brainman --cov-report=term-missing
```

A checagem estática de tipos está configurada em `pyrightconfig.json` (`typeCheckingMode: "standard"`, Python `3.10` cobrindo `brainman/`):

```bash
pyright
```

---

## Atalhos de Teclado

| Atalho | Ação |
| :--- | :--- |
| `Ctrl+F` | Focar na barra de busca |
| `Ctrl+S` | Exportar sessão atual para `.md` |
| `Ctrl+P` | Fixar / desfixar sessão atual |
| `Ctrl+R` | Recarregar lista de sessões |
| `Esc` | Limpar filtro de busca e redefinir foco |
| `Delete` | Excluir sessão atual (com confirmação) |
| `Ctrl+C` | Copiar trecho selecionado no visualizador (ou use o botão Copiar para copiar todo o Markdown) |

---

## Autor

**Gabriel Cau** — Engenheiro de Software & IA Generativa (Python, RAG, Agentes de IA, MCP, Azure OpenAI, Copilot Studio & Power Platform)  
[LinkedIn](https://www.linkedin.com/in/gabrielcau/) · [GitHub](https://github.com/GabrielPVCau)

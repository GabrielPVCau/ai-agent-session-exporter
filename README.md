[🇺🇸 English](README.md) · [🇧🇷 Português](README.pt-BR.md)

# AI Agent Session Exporter (BrainMan)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://github.com/GabrielPVCau/ai-agent-session-exporter/actions/workflows/ci.yml/badge.svg)](https://github.com/GabrielPVCau/ai-agent-session-exporter/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/Tests-58%20passed%20(5%20suites)-22c55e)](#tests--quality)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **Observability & Context Portability for AI Agent Sessions:** a typed Python desktop application (`Pyright` standard mode + `58` unit tests across `5` pytest suites) that discovers local AI agent session logs, strips internal system/governance noise, and exports clean **Markdown** for technical audits, knowledge bases, and context reuse.

---

## Why This Project Exists

During AI-assisted engineering, critical architecture decisions, debugging trails, and prompts end up buried inside raw IDE transcript logs packed with internal XML-style tags and metadata. **BrainMan** turns those raw `.jsonl` transcripts into clean, searchable, portable documentation:

- **Automatic Profile Discovery:** Scans local Antigravity IDE (`~/.gemini/antigravity-ide/brain`) and Antigravity CLI/Sidecar (`~/.gemini/antigravity/brain`) directories, or any custom folder via `~/.brainman/config.json`.
- **Log Sanitization & Smart Titles:** Pre-compiled regex pipelines in `DataManager` extract `<USER_REQUEST>` payloads, strip internal metadata/system tags (`<ADDITIONAL_METADATA>`, `<SYSTEM_MESSAGE>`, `<USER_SETTINGS_CHANGE>`, etc.), and infer readable session titles.
- **Non-Blocking Threaded Scan & Lazy Loading:** Uses a `ThreadPoolExecutor` for background directory discovery and lazy-loads full `transcript_full.jsonl` histories only when a session is selected.
- **Instant Search & Pinned Sessions:** Filter sessions by title, ID, or preview snippet (`Ctrl+F`) and pin priority chats (`Ctrl+P`) with persistent state.
- **One-Click Markdown Export:** Render cached clean Markdown via `render_conversation_markdown()` to preview, copy to clipboard (`pyperclip` with Tkinter fallback), or save as `.md` (`Ctrl+S`).
- **Modular Typed Architecture:** Clean separation between configuration (`config.py`), domain models (`models.py`), parsing (`data.py`), Markdown rendering (`formatter.py`), dark design-system tokens (`theme.py`), and CustomTkinter UI widgets (`widgets/`).

---

## Architecture & Data Pipeline

```mermaid
flowchart LR
    subgraph Storage["Local Storage"]
        Logs["Session Logs: transcript.jsonl & transcript_full.jsonl"]
        Cfg["Persistent Config: ~/.brainman/config.json"]
    end

    subgraph Core["Core Domain & Pipeline (brainman/)"]
        ConfigMod["config.py — Profiles & Pinned Chats"]
        DataMgr["data.py (DataManager) — Threaded Scan, Sanitization & Lazy Load"]
        Models["models.py — Conversation & Message"]
        Formatter["formatter.py — render_conversation_markdown()"]
    end

    subgraph UI["Desktop UI (CustomTkinter + theme.py)"]
        App["app.py (BrainManApp) — ThreadPoolExecutor & Shortcuts"]
        Sidebar["widgets/sidebar.py — Profiles, Search & Cards"]
        ActionBar["widgets/action_bar.py — Pin, Copy, Export & Delete"]
        Viewer["widgets/viewer.py — Markdown Preview"]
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

## Project Structure

```text
ai-agent-session-exporter/
├── main.py                     # Application entry point
├── BrainMan.bat                # Windows launcher (pythonw main.py)
├── pyproject.toml              # Package metadata, dependencies & pytest config
├── pyrightconfig.json          # Pyright static type-checking config (standard mode)
├── brainman/
│   ├── app.py                  # BrainManApp controller, threading & keyboard bindings
│   ├── config.py               # TypedDict config persistence (~/.brainman/config.json)
│   ├── data.py                 # DataManager: log discovery, regex sanitization & lazy load
│   ├── formatter.py            # Canonical Markdown renderer
│   ├── models.py               # MessageRole, Message & Conversation dataclasses
│   ├── theme.py                # Dark design-system color, font & spacing tokens
│   └── widgets/
│       ├── sidebar.py          # Profile selector, search bar & conversation list
│       ├── card.py             # Individual conversation card widget
│       ├── action_bar.py       # Pin, Copy, Export .md & Delete actions
│       └── viewer.py           # Clean Markdown viewer
└── tests/                      # 5 pytest test suites (58 tests total)
    ├── conftest.py
    ├── test_config.py
    ├── test_data.py
    ├── test_formatter.py
    ├── test_models.py
    └── test_theme.py
```

---

## Getting Started

Requires **Python 3.10+**.

```bash
git clone https://github.com/GabrielPVCau/ai-agent-session-exporter.git
cd ai-agent-session-exporter
python -m pip install -e .
python main.py
```

On Windows, you can also launch the GUI directly without a console window using `BrainMan.bat`.

---

## Tests & Quality

Install development dependencies (`pytest`, `pytest-cov`) and run the test suite:

```bash
python -m pip install -e ".[dev]"
pytest -v
```

With coverage reporting:

```bash
pytest --cov=brainman --cov-report=term-missing
```

Static type checking is configured via `pyrightconfig.json` (`typeCheckingMode: "standard"`, Python `3.10` targeting `brainman/`):

```bash
pyright
```

---

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl+F` | Focus the search bar |
| `Ctrl+S` | Export the active session to `.md` |
| `Ctrl+P` | Pin / unpin the active session |
| `Ctrl+R` | Reload conversation list |
| `Esc` | Clear search filter and reset focus |
| `Delete` | Delete the active session (with confirmation) |
| `Ctrl+C` | Copy selected text in viewer (or use the Copy button for full Markdown) |

---

## Author

**Gabriel Cau** — Software & Generative AI Engineer (Python, RAG, AI Agents, MCP, Azure OpenAI, Copilot Studio & Power Platform)  
[LinkedIn](https://www.linkedin.com/in/gabrielcau/) · [GitHub](https://github.com/GabrielPVCau)

# Contributing to AI Agent Session Exporter (BrainMan)

Thank you for your interest in contributing to **AI Agent Session Exporter (BrainMan)**!

## Local Setup

1. Clone the repository and create a Python 3.10+ virtual environment:
   ```bash
   git clone https://github.com/GabrielPVCau/ai-agent-session-exporter.git
   cd ai-agent-session-exporter
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # Linux/macOS: source .venv/bin/activate
   python -m pip install -e ".[dev]"
   ```
2. Launch the desktop app locally:
   ```bash
   python main.py
   ```
3. Run static type checking and unit tests (matching [`.github/workflows/ci.yml`](./.github/workflows/ci.yml)):
   ```bash
   pip install pyright
   pyright
   pytest -v
   ```

## Project Guidelines

- Keep core parsing, formatting, and config logic in `brainman/` decoupled from CustomTkinter UI widgets in `brainman/widgets/`.
- Preserve `pyrightconfig.json` (`typeCheckingMode: "standard"`) compliance across `brainman/`.
- Add or update unit tests in `tests/` (`test_config.py`, `test_data.py`, `test_formatter.py`, `test_models.py`, `test_theme.py`) when changing behavior.
- Never commit local agent transcripts, personal `.brainman/config.json` files, or `.jsonl` logs.

## Pull Request Process

1. Create a focused branch from `main` (e.g., `feat/...`, `fix/...`, `docs/...`).
2. Use clear commit prefixes (`feat:`, `fix:`, `docs:`, `ci:`, `test:`).
3. Ensure both `pyright` and `pytest -v` pass with zero errors before opening your PR.
4. Keep PRs small and explain **what** changed, **why**, and **how** it was verified.

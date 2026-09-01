"""Fixtures compartilhadas para os testes do BrainMan."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Generator

import pytest


@pytest.fixture()
def tmp_config_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redireciona CONFIG_DIR e CONFIG_FILE para um diretório temporário."""
    config_dir = tmp_path / ".brainman"
    config_dir.mkdir()
    monkeypatch.setattr("brainman.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("brainman.config.CONFIG_FILE", config_dir / "config.json")
    return config_dir


@pytest.fixture()
def mock_brain_dir(tmp_path: Path) -> Path:
    """Cria um diretório brain simulado com uma conversa de exemplo."""
    brain_dir = tmp_path / "brain"
    brain_dir.mkdir()

    conv_id = "test-conv-001"
    conv_dir = brain_dir / conv_id
    log_dir = conv_dir / ".system_generated" / "logs"
    log_dir.mkdir(parents=True)

    transcript_lines = [
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "<USER_REQUEST>Como funciona o Python?</USER_REQUEST>",
            "created_at": "2026-01-15T10:00:00Z",
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "content": "Python é uma linguagem de programação de alto nível.",
            "created_at": "2026-01-15T10:01:00Z",
        },
        {
            "step_index": 2,
            "type": "USER_INPUT",
            "content": "Obrigado!",
            "created_at": "2026-01-15T10:02:00Z",
        },
    ]

    transcript_file = log_dir / "transcript.jsonl"
    with open(transcript_file, "w", encoding="utf-8") as f:
        for line_data in transcript_lines:
            f.write(json.dumps(line_data, ensure_ascii=False) + "\n")

    return brain_dir


@pytest.fixture()
def sample_transcript_jsonl() -> list[dict]:
    """Retorna dados brutos de um transcript de exemplo."""
    return [
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "Explique recursão.",
            "created_at": "2026-03-01T08:00:00Z",
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "content": "Recursão é quando uma função chama a si mesma.",
            "created_at": "2026-03-01T08:01:00Z",
        },
    ]

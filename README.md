# AI Agent Session Exporter (BrainMan)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://github.com/GabrielPVCau/ai-agent-session-exporter/actions/workflows/ci.yml/badge.svg)](https://github.com/GabrielPVCau/ai-agent-session-exporter/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/Tests-7%20Pytest%20Suites-22c55e)](#testes-e-qualidade)

> **Observabilidade e Exportação de Sessões de Agentes de IA:** aplicação desktop em Python (tipada com Pyright e coberta por 7 suítes de testes) que lê logs locais de sessões de agentes de IA, sanitiza metadados/tags internas e exporta o histórico em **Markdown limpo** para auditoria, documentação e reuso de contexto.

---

## Por que este projeto existe?

No desenvolvimento assistido por agentes de IA, decisões técnicas, diagnósticos e raciocínios importantes ficam presos em logs brutos de IDE cheios de ruído estrutural. Este projeto resolve a **auditoria e portabilidade de contexto** com:

- **Varredura Automática:** detecta sessões de agentes locais no disco sem configuração manual.
- **Sanitização & Formatação Markdown:** remove metadados internos e tags técnicas, preservando o diálogo limpo (Usuário ↔ Agente).
- **Busca Instantânea (`Ctrl+F`):** filtra sessões por título, ID ou trecho de texto.
- **Exportação em 1 Clique (`Ctrl+C` / `Ctrl+S`):** copia para a área de transferência ou salva em `.md` pronto para bases de conhecimento (Obsidian, Git, Docs).
- **Arquitetura Modular & Tipada:** separação limpa entre `models.py`, `data.py`, `formatter.py`, `config.py` e `widgets/` com `pyproject.toml` e `pyrightconfig.json`.

---

## Como Executar

Requer **Python 3.10+**.

```bash
git clone https://github.com/GabrielPVCau/ai-agent-session-exporter.git
cd ai-agent-session-exporter
python -m pip install -e .
python main.py
```

## Testes e Qualidade

```bash
pytest -v
```

---

## Atalhos de Teclado

| Atalho | Ação |
| :--- | :--- |
| `Ctrl+F` | Focar na barra de busca |
| `Ctrl+S` | Exportar sessão atual para `.md` |
| `Ctrl+R` | Recarregar lista de sessões |
| `Ctrl+C` | Copiar trecho selecionado ou sessão completa |

---

## Autor

**Gabriel Cau** — Engenheiro de Software & IA Generativa (Python, RAG, Agentes de IA, MCP, Azure OpenAI, Copilot Studio & Power Platform)  
[LinkedIn](https://www.linkedin.com/in/gabrielcau/) · [GitHub](https://github.com/GabrielPVCau)

# 🧠 BrainMan

**BrainMan** é um visualizador e exportador desktop para Windows que lê automaticamente todas as conversas e logs do **Google Antigravity IDE** (`~/.gemini/antigravity-ide/brain/`), formata o diálogo em Markdown limpo e permite copiar ou salvar como `.md` com 1 clique.

---

## ⚡ Recursos

- **Varredura Automática:** Detecta instantaneamente todas as sessões do Antigravity no disco.
- **Formatação Markdown Limpa:** Filtra metadados e tags técnicas internas do IDE, mantendo apenas o diálogo puro (Usuário $\leftrightarrow$ Assistente).
- **📋 Copiar em 1 Clique:** Copia o chat integral formatado para a sua área de transferência (`Ctrl+C` ou Botão).
- **💾 Salvar como `.md`:** Salva o chat direto em qualquer pasta do seu Obsidian (ex: como `Oficina - Registro do Deck Zero.md`).
- **🔍 Busca Rápida:** Filtra conversas por título, ID ou trecho de texto (`Ctrl+F`).
- **Interface Dark Moderna:** Desenvolvida em CustomTkinter inspirada no MenuMan.

---

## 🚀 Como Executar

Requer Python 3.10 ou superior.

```powershell
cd C:\Users\Gabriel\Documents\GitHub\brainman
python -m pip install -e .
python main.py
```

---

## ⌨️ Atalhos de Teclado

| Atalho | Ação |
|---|---|
| `Ctrl+F` | Focar na barra de busca |
| `Ctrl+S` | Exportar conversa atual para `.md` |
| `Ctrl+R` | Recarregar lista de conversas |
| `Ctrl+C` | Copiar texto selecionado ou conversa |

# Problemas conhecidos

Problemas verificados e ainda não resolvidos.

---

## 1. Erro do ruff 0.17

Desde a atualização das dependências de 29/11/2026, `uv run ruff check src` acusa 1 erro de
regra nova; no ruff 0.15.10 o código passava (fonte: repositório, 29/11/2026).

- `src/models/brasao.py:26`: PYI063 (usar a sintaxe da PEP 570 para parâmetros só posicionais).

---


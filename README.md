# rancho-mcp

Servidores MCP de compras de supermercado (`brasao` e `rancho`). Servidores, tools, transporte e
autenticação: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Uso em container

Estado verificado em 30/11/2026 (fonte: repositório e consulta).

- A imagem roda Python 3.15.2 (`python:3.15.2-slim-trixie`) sem as dependências de dev. O builder
  usa a imagem da Astral `ghcr.io/astral-sh/uv:0.13.7-python3.15-trixie-slim`, fixada por digest.
- O runtime roda como o usuário `nonroot` (uid 9999) e leva só `.venv`, `src/`, `pyproject.toml`
  e `uv.lock`. O `.dockerignore` deixa de fora `.env`, `.playwright-mcp/`, `docs/`, `scripts/` e
  outros arquivos que os servidores não usam: nenhuma credencial entra na imagem.
- `docker-compose.yml` tem uma imagem (`rancho-mcp`) e dois serviços, `brasao` e `rancho`, em
  HTTP (`MCP_TRANSPORT=http`, com `MCP_HOST=0.0.0.0` dentro do container; variáveis em
  [Transporte](docs/ARCHITECTURE.md#transporte)). As portas são publicadas só no loopback do host:
  `127.0.0.1:8765` (`brasao`) e `127.0.0.1:8766` (`rancho`), com o endpoint `/mcp`. Os serviços
  têm `restart: unless-stopped`.
- As credenciais (`BRASAO_USER` e `BRASAO_PASSWORD`) e a loja (`BRASAO_STORE_ID`, opcional; ver
  [Tools e suporte por mercado](docs/ARCHITECTURE.md#tools-e-suporte-por-mercado)) vêm do `.env` pelo `env_file`. Escreva os
  valores entre aspas simples: sem aspas, o compose tenta interpolar `$` nos valores, e o aviso que
  ele imprime mostra trecho da senha. Com aspas simples o compose não interpola, e o python-dotenv
  lê o mesmo valor.
- Não use `docker compose config` para depurar: ele imprime os valores do `.env`.

Para subir os dois servidores, rode `docker compose up -d` na raiz do repositório. Para
registrá-los no Claude Code:

```bash
claude mcp add --transport http --scope user brasao http://127.0.0.1:8765/mcp
claude mcp add --transport http --scope user rancho http://127.0.0.1:8766/mcp
```

---

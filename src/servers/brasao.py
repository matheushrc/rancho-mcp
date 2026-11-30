"""Servidor MCP `brasao`: só o Brasão. As tools ficam em `src/tools/brasao.py`.

Transporte: stdio por padrão; `--transport http` (ou `MCP_TRANSPORT=http`) sobe o streamable
HTTP em `http://127.0.0.1:8765/mcp`. Host e porta: `--host`/`MCP_HOST` e
`--port`/`BRASAO_MCP_PORT`. Detalhes e segurança em `src/servers/runner.py`.

Login: as tools autenticadas usam a conta de `BRASAO_USER` e `BRASAO_PASSWORD` (ambiente ou `.env`
na raiz do repositório), com o login feito sob demanda (`src/tools/session.py`).
"""

import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.utilities.logging import configure_logging

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.servers.runner import run
from src.tools import BRASAO_INSTRUCTIONS, BRASAO_TOOLS
from src.tools.session import brasao_lifespan

configure_logging(level="INFO")

DEFAULT_PORT = 8765

mcp = MCPServer(
    name="brasao", instructions=BRASAO_INSTRUCTIONS, lifespan=brasao_lifespan
)
for tool in BRASAO_TOOLS:
    mcp.add_tool(tool)


def main():
    run(mcp, default_port=DEFAULT_PORT)


if __name__ == "__main__":
    main()

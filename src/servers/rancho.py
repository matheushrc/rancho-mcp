"""Servidor MCP `rancho`: tools com o parâmetro `supermarket`.

As tools ficam em `src/tools/rancho.py`; para incluir um mercado, siga a docstring do topo dele.

Transporte: stdio por padrão; `--transport http` (ou `MCP_TRANSPORT=http`) sobe o streamable
HTTP em `http://127.0.0.1:8766/mcp`. Host e porta: `--host`/`MCP_HOST` e
`--port`/`RANCHO_MCP_PORT`. Detalhes e segurança em `src/servers/runner.py`.

Login: as tools autenticadas usam a conta de `BRASAO_USER` e `BRASAO_PASSWORD` (ambiente ou `.env`
na raiz do repositório), com o login feito sob demanda (`src/tools/session.py`).
"""

import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.utilities.logging import configure_logging

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.servers.runner import run
from src.tools import RANCHO_INSTRUCTIONS, RANCHO_TOOLS
from src.tools.session import brasao_lifespan

configure_logging(level="INFO")

DEFAULT_PORT = 8766

mcp = MCPServer(
    name="rancho", instructions=RANCHO_INSTRUCTIONS, lifespan=brasao_lifespan
)
for tool in RANCHO_TOOLS:
    mcp.add_tool(tool)


def main():
    run(mcp, default_port=DEFAULT_PORT)


if __name__ == "__main__":
    main()

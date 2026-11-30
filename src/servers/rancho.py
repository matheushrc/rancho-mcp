"""Servidor MCP `rancho`: tools com o parâmetro `supermarket`.

As tools ficam em `src/tools/rancho.py`; para incluir um mercado, siga a docstring do topo dele.
"""

import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.utilities.logging import configure_logging

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.tools import RANCHO_INSTRUCTIONS, RANCHO_TOOLS

configure_logging(level="INFO")

mcp = MCPServer(name="rancho", instructions=RANCHO_INSTRUCTIONS)
for tool in RANCHO_TOOLS:
    mcp.add_tool(tool)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

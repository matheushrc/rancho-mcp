"""Servidor MCP `brasao`: só o Brasão. As tools ficam em `src/tools/brasao.py`."""

import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.utilities.logging import configure_logging

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.tools import BRASAO_INSTRUCTIONS, BRASAO_TOOLS

configure_logging(level="INFO")

mcp = MCPServer(name="brasao", instructions=BRASAO_INSTRUCTIONS)
for tool in BRASAO_TOOLS:
    mcp.add_tool(tool)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

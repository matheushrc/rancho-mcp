"""Base comum das tools dos servidores MCP."""

from typing import Literal, Never

from mcp.server.mcpserver.exceptions import ToolError

type Supermarket = Literal["brasao"]


def not_supported(supermarket: str, operation: str) -> Never:
    """Levanta o erro devolvido ao modelo quando o mercado não implementa a operação."""
    msg = (
        f"'{operation}' is not supported for supermarket '{supermarket}'. "
        "Supported supermarkets for this operation are listed in the tool docstring."
    )
    raise ToolError(msg)

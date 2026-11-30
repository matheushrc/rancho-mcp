"""Partida comum dos servidores: stdio (padrão) ou streamable HTTP local.

Uso, para cada servidor (`src/servers/brasao.py` e `src/servers/rancho.py`):

    uv run --directory <raiz do repo> python src/servers/<nome>.py [opções]

Opções, cada uma com a variável de ambiente que a substitui (a opção vence a variável):

- `--transport {stdio,http}` / `MCP_TRANSPORT`: padrão `stdio`. No `http` o endpoint é
  `http://<host>:<porta>/mcp`.
- `--host` / `MCP_HOST`: padrão `127.0.0.1`. Num container use `0.0.0.0` e publique a porta só
  no loopback do host (`-p 127.0.0.1:<porta>:<porta>`).
- `--port` / `BRASAO_MCP_PORT` ou `RANCHO_MCP_PORT`: padrão 8765 (`brasao`) e 8766 (`rancho`),
  diferentes para os dois poderem subir juntos.

Segurança: o stdio não abre porta. No HTTP a proteção do SDK contra DNS rebinding fica sempre
ligada, e `transport_security` é passado de forma explícita porque o SDK só a liga sozinho
quando o host é de loopback; com `0.0.0.0` ela ficaria desligada. Só são aceitos `Host` e
`Origin` de `127.0.0.1`, `localhost` e `[::1]` (com qualquer porta), o que cobre a porta
publicada de um container. Não há autenticação própria: não publique a porta fora do loopback.

O stdout é o canal do JSON-RPC no stdio: nada daqui escreve nele (os erros de uso do `argparse`
vão para o stderr).
"""

import argparse
import os
from collections.abc import Sequence

from mcp.server.mcpserver import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

DEFAULT_HOST = "127.0.0.1"

# Mesma lista que o SDK usa por padrão quando o host é de loopback
LOOPBACK_SECURITY = TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    allowed_hosts=["127.0.0.1:*", "localhost:*", "[::1]:*"],
    allowed_origins=["http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*"],
)


def parse_args(
    name: str, default_port: int, argv: Sequence[str] | None = None
) -> argparse.Namespace:
    port_env = f"{name.upper()}_MCP_PORT"
    parser = argparse.ArgumentParser(
        prog=f"{name}.py", description=f"Servidor MCP `{name}`."
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "http"],
        default=os.environ.get("MCP_TRANSPORT", "stdio"),
        help="stdio (padrão) ou http (streamable HTTP); variável MCP_TRANSPORT",
    )
    parser.add_argument(
        "--host",
        default=os.environ.get("MCP_HOST", DEFAULT_HOST),
        help=f"host do HTTP (padrão {DEFAULT_HOST}); variável MCP_HOST",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help=f"porta do HTTP (padrão {default_port}); variável {port_env}",
    )
    args = parser.parse_args(argv)
    if args.port is None:
        port = os.environ.get(port_env)
        try:
            args.port = int(port) if port is not None else default_port
        except ValueError:
            parser.error(f"{port_env} inválido: {port!r} (use um número de porta)")
    if not 0 < args.port < 65536:
        parser.error(f"porta inválida: {args.port} (use de 1 a 65535)")
    if args.transport not in ("stdio", "http"):
        parser.error(f"MCP_TRANSPORT inválido: {args.transport!r} (use stdio ou http)")
    return args


def run(mcp: MCPServer, default_port: int, argv: Sequence[str] | None = None) -> None:
    """Sobe `mcp` no transporte escolhido por argumento ou variável de ambiente."""
    args = parse_args(mcp.name, default_port, argv)
    if args.transport == "http":
        mcp.run(
            transport="streamable-http",
            host=args.host,
            port=args.port,
            transport_security=LOOPBACK_SECURITY,
        )
    else:
        mcp.run(transport="stdio")

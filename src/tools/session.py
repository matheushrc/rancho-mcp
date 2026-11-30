"""Sessão do Brasão compartilhada pelas tools: login pela conta do `.env`, sob demanda.

O `lifespan` dos servidores cria uma `BrasaoSession` e as tools autenticadas a leem pelo
parâmetro `ctx: Context` (fora do schema da tool). A sessão lê `BRASAO_USER` e `BRASAO_PASSWORD` do
ambiente ou do `.env` na raiz do repositório (o ambiente tem precedência), faz o login na
primeira necessidade e guarda o token. Nada disso vai para log nem para mensagem de erro.

A loja usada por todas as tools vem de `BRASAO_STORE_ID` (mesma origem das credenciais), com
padrão "1" (Brasão Avenida); ver `brasao_store_id`.

Renovação do token: o JWT do `login` vale 24 h e a API não devolve `refreshToken`. A sessão
refaz o login quando faltam menos de `RENEW_MARGIN` segundos para o `exp` do token e, se a API
responder `UNAUTHENTICATED`, refaz uma vez e repete a operação. Um `asyncio.Lock` evita dois
logins simultâneos.

Login recusado por credencial (erro da API no `login`, não falha de rede): a sessão guarda a
mensagem e, por `LOGIN_RETRY_DELAY` segundos, devolve o mesmo erro sem chamar a API, para não
bloquear a conta com tentativas repetidas. Depois disso tenta de novo, o que permite corrigir o
`.env` sem reiniciar o servidor.
"""

import asyncio
import base64
import json
import os
import re
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.utilities.logging import get_logger
from pydantic import ValidationError

from src.repositories import brasao as repo
from src.repositories.brasao import AuthenticationError

logger = get_logger(__name__)

ROOT = Path(__file__).resolve().parents[2]
RENEW_MARGIN = 300
LOGIN_RETRY_DELAY = 60
# Brasão Avenida, a única loja que faz entregas hoje
DEFAULT_STORE_ID = "1"


def _expires_at(token: str) -> float | None:
    """`exp` do JWT, sem validar a assinatura; `None` se não der para ler."""
    try:
        payload = token.split(".")[1]
        claims = json.loads(
            base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))
        )
        return float(claims["exp"])
    except IndexError, ValueError, KeyError, TypeError:
        return None


def _load_env() -> None:
    """Carrega o `.env` da raiz sem sobrescrever o ambiente (o ambiente tem precedência)."""
    load_dotenv(ROOT / ".env", override=False)


def brasao_store_id() -> str:
    """ID da loja do Brasão que todas as tools usam: `BRASAO_STORE_ID` ou o padrão "1".

    Hoje só o Brasão Avenida (loja "1") faz entregas e o estoque é sempre o dele; por isso o
    modelo não escolhe a loja e, sem a variável no ambiente ou no `.env`, vale o padrão
    `DEFAULT_STORE_ID`. Serve às tools autenticadas e às públicas (busca, departamentos).
    """
    _load_env()
    return os.environ.get("BRASAO_STORE_ID", "").strip() or DEFAULT_STORE_ID


def _credentials() -> tuple[str, str]:
    _load_env()
    user, password = os.environ.get("BRASAO_USER"), os.environ.get("BRASAO_PASSWORD")
    missing = [
        n for n, v in (("BRASAO_USER", user), ("BRASAO_PASSWORD", password)) if not v
    ]
    if missing or user is None or password is None:
        raise ToolError(
            f"Missing Brasão credentials: {' and '.join(missing)} not set. "
            "Define them in the server environment or in the .env file at the repository root."
        )
    return user, password


def receipt_document_no() -> str:
    """CPF do login (`BRASAO_USER`) no formato 000.000.000-00, para a nota do pedido.

    O erro não traz o valor da variável.
    """
    digits = re.sub(r"\D", "", _credentials()[0])
    if len(digits) != 11:
        raise ToolError(
            "BRASAO_USER is not a CPF with 11 digits, so it cannot go on the receipt: "
            "use include_cpf_on_receipt=false"
        )
    return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:]}"


async def _anticipated[T](awaitable: Awaitable[T]) -> T:
    """Espera `awaitable` e converte as falhas esperadas da API em `ToolError`.

    No `mcp` 2.x só o `ToolError` leva a mensagem ao modelo; qualquer outra exceção chega como
    "Error executing tool" e o texto fica no servidor. `AuthenticationError` passa: a sessão a
    trata. As mensagens de `ValueError` vêm do repositório e não têm credencial nem token.
    """
    try:
        return await awaitable
    except AuthenticationError, ValidationError:
        raise
    except ValueError as exc:
        raise ToolError(str(exc)) from exc
    except httpx.HTTPError as exc:
        raise ToolError(f"Brasão API request failed ({type(exc).__name__})") from exc


class BrasaoSession:
    """Token do Brasão da conta do `.env`, com login sob demanda e renovação."""

    def __init__(self) -> None:
        self._token: str | None = None
        self._lock = asyncio.Lock()
        # Mensagem da última recusa de login e até quando (`time.monotonic`) repeti-la
        self._login_rejected: tuple[str, float] | None = None

    def _is_fresh(self, token: str) -> bool:
        expires_at = _expires_at(token)
        return expires_at is None or expires_at - time.time() > RENEW_MARGIN

    async def _token_for_use(self, stale: str | None = None) -> str:
        """Token válido; faz o login se não há token, se ele vai expirar ou se é o `stale`."""
        async with self._lock:
            token = self._token
            if token is not None and token != stale and self._is_fresh(token):
                return token
            rejected = self._login_rejected
            if rejected is not None and time.monotonic() < rejected[1]:
                raise ToolError(rejected[0])
            user, password = _credentials()
            try:
                result = await _anticipated(repo.login(user, password))
            except ToolError as exc:
                # `ValueError` é a recusa da API; falha de rede (`httpx`) não entra na espera
                if isinstance(exc.__cause__, ValueError):
                    self._login_rejected = (
                        str(exc),
                        time.monotonic() + LOGIN_RETRY_DELAY,
                    )
                raise
            self._login_rejected = None
            token = result.get("accessToken")
            if not token:
                raise ToolError("Login failed: the API returned no access token")
            self._token = token
            logger.info("brasao session: login done")
            return token

    async def call[T](self, operation: Callable[[str], Awaitable[T]]) -> T:
        """Executa `operation(token)`; se a API recusar o token, refaz o login e repete uma vez."""
        token = await self._token_for_use()
        try:
            return await _anticipated(operation(token))
        except AuthenticationError:
            logger.info("brasao session: token rejected, logging in again")
            token = await self._token_for_use(stale=token)
            try:
                return await _anticipated(operation(token))
            except AuthenticationError as exc:
                raise ToolError(
                    "The Brasão API rejected the token after a new login"
                ) from exc


@asynccontextmanager
async def brasao_lifespan(_server: MCPServer) -> AsyncIterator[BrasaoSession]:
    """Estado compartilhado dos servidores: a sessão do Brasão (sem login até a 1ª tool)."""
    yield BrasaoSession()


def brasao_session(ctx: Context) -> BrasaoSession:
    """Sessão do Brasão guardada no `lifespan` do servidor."""
    return ctx.request_context.lifespan_context

# syntax=docker/dockerfile:1.7
# Imagem única para os servidores `brasao` e `rancho` em HTTP (ver docker-compose.yml).
# O serviço escolhe o servidor pelo `command`; as credenciais vêm do ambiente em tempo de
# execução, nunca da imagem.

# A tag da Astral só traz a versão menor do Python; o digest fixa o 3.15.2, igual ao runtime
FROM ghcr.io/astral-sh/uv:0.13.7-python3.15-trixie-slim@sha256:1017e944d8b320412287a572b8221cda45742348d0feb99e500f1f4c4b019206 AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Dependências antes do código: a camada só refaz quando o uv.lock muda
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock,readonly \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml,readonly \
    uv sync --locked --no-install-project

COPY pyproject.toml uv.lock ./
COPY src/ ./src/

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable


FROM python:3.15.2-slim-trixie

RUN groupadd --system --gid 9999 nonroot \
    && useradd --system --gid 9999 --uid 9999 --no-create-home --home-dir /nonexistent nonroot

WORKDIR /app

COPY --from=builder --chown=nonroot:nonroot /app /app

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

USER nonroot

EXPOSE 8765 8766

CMD ["python", "src/servers/brasao.py"]

"""Gera o `docs/SUMARIO.md` e valida os divisores `---` dos docs Markdown.

Uso (na raiz do repositório):

    uv run python scripts/docs_sumario.py                      # grava docs/SUMARIO.md
    uv run python scripts/docs_sumario.py --check              # divisores e sumário em dia?
    uv run python scripts/docs_sumario.py --inserir-divisores  # corrige os divisores

Os arquivos vêm de `git ls-files`: pastas ignoradas nunca entram. As regras de divisor estão
em `docs/PADRAO-DOCS.md`.
"""

import argparse
import fnmatch
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

SUMARIO = "docs/SUMARIO.md"
PASTA_GRAPHQL = "docs/"
SEM_TITULO = "(sem título)"

FORA_DO_ESCOPO: tuple[str, ...] = (
    "docs/.old-docs/**",
    "CLAUDE.md",
    ".claude/**",
    # Prompts lidos pelo agente de compras: um divisor mudaria o texto deles.
    "prompts/**",
    ".github/**",
)

_CERCA = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_TITULO = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
_FECHO_TITULO = re.compile(r"[ \t]+#+[ \t]*$")
_DEFINICAO_GRAPHQL = re.compile(
    r"^(?:(?P<op>query|mutation)[ \t]+(?P<nome_op>[A-Za-z_][A-Za-z0-9_]*)"
    r"|fragment[ \t]+(?P<nome_frag>[A-Za-z_][A-Za-z0-9_]*)[ \t]+on[ \t]+(?P<tipo>[A-Za-z_][A-Za-z0-9_]*))"
)

_VAZIO = "vazio"
_TEXTO = "texto"
_CODIGO = "codigo"
_TITULO_TIPO = "titulo"
_DIVISOR = "divisor"


@dataclass(frozen=True)
class Secao:
    nivel: int
    titulo: str
    inicio: int
    fim: int


def _linhas(texto: str) -> list[str]:
    """Quebra em linhas sem depender do fim de linha (CRLF, LF ou CR)."""
    linhas = texto.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if linhas and linhas[-1] == "":
        linhas.pop()
    return linhas


def _classificar(linhas: list[str]) -> list[tuple[str, int, str]]:
    """Dá a cada linha (tipo, nível, título), ignorando o que está em cercas de código."""
    itens: list[tuple[str, int, str]] = []
    cerca: str | None = None
    for linha in linhas:
        if cerca is not None:
            fecho = re.match(
                rf"^ {{0,3}}{re.escape(cerca[0])}{{{len(cerca)},}}[ \t]*$", linha
            )
            itens.append((_CODIGO, 0, ""))
            if fecho:
                cerca = None
            continue
        abertura = _CERCA.match(linha)
        if abertura and not (abertura.group(1)[0] == "`" and "`" in abertura.group(2)):
            cerca = abertura.group(1)
            itens.append((_CODIGO, 0, ""))
        elif linha == "---":
            itens.append((_DIVISOR, 0, ""))
        elif not linha.strip():
            itens.append((_VAZIO, 0, ""))
        else:
            titulo = _TITULO.match(linha)
            if titulo and len(titulo.group(1)) <= 4:
                texto = _FECHO_TITULO.sub("", titulo.group(2) or "")
                itens.append((_TITULO_TIPO, len(titulo.group(1)), texto))
            else:
                itens.append((_TEXTO, 0, ""))
    return itens


def ler_secoes(texto: str) -> list[Secao]:
    """Devolve as seções de nível 1 a 4, com as linhas (base 1) de início e de fim."""
    linhas = _linhas(texto)
    itens = _classificar(linhas)
    titulos = [i for i, (tipo, _, _) in enumerate(itens) if tipo == _TITULO_TIPO]
    secoes: list[Secao] = []
    for posicao, i in enumerate(titulos):
        nivel, titulo = itens[i][1], itens[i][2]
        if nivel == 1:
            secoes.append(Secao(nivel, titulo, i + 1, len(linhas)))
            continue
        limite = len(linhas)
        for j in titulos[posicao + 1 :]:
            if itens[j][1] <= nivel:
                limite = j
                break
        fim = i
        divisores = [k for k in range(i + 1, limite) if itens[k][0] == _DIVISOR]
        if divisores:
            fim = divisores[-1]
        else:
            naovazias = [k for k in range(i + 1, limite) if itens[k][0] != _VAZIO]
            fim = naovazias[-1] if naovazias else i
        secoes.append(Secao(nivel, titulo, i + 1, fim + 1))
    return secoes


def checar_divisores(texto: str) -> list[str]:
    """Devolve os erros de divisor no formato `linha N: <motivo>`."""
    itens = _classificar(_linhas(texto))
    erros: list[str] = []
    anterior: int | None = None
    for i, (tipo, nivel, titulo) in enumerate(itens):
        if tipo == _VAZIO:
            continue
        if tipo == _DIVISOR:
            if i == 0:
                erros.append("linha 1: `---` na primeira linha vira frontmatter YAML")
            elif itens[i - 1][0] != _VAZIO:
                erros.append(
                    f"linha {i + 1}: `---` sem linha em branco antes (vira título setext)"
                )
        elif tipo == _TITULO_TIPO and 2 <= nivel <= 4 and anterior is not None:
            tipo_ant, nivel_ant, _ = itens[anterior]
            if not (
                tipo_ant == _DIVISOR or (tipo_ant == _TITULO_TIPO and nivel_ant == 1)
            ):
                erros.append(f'linha {i + 1}: o título "{titulo}" não tem `---` antes')
        anterior = i
    if anterior is not None and itens[anterior][0] != _DIVISOR:
        erros.append(f"linha {anterior + 1}: a última seção não termina com `---`")
    return erros


def inserir_divisores(texto: str) -> str:
    """Corrige os divisores mecanicamente: idempotente e com fim de linha LF."""
    linhas = _linhas(texto)
    itens = _classificar(linhas)
    saida: list[str] = []
    marcas: list[tuple[str, int]] = []

    def anexar(linha: str, tipo: str, nivel: int = 0) -> None:
        saida.append(linha)
        marcas.append((tipo, nivel))

    def ultima_nao_vazia() -> int | None:
        for k in range(len(saida) - 1, -1, -1):
            if marcas[k][0] != _VAZIO:
                return k
        return None

    for linha, (tipo, nivel, _) in zip(linhas, itens, strict=True):
        if tipo == _DIVISOR:
            if ultima_nao_vazia() is None:
                continue
            if marcas[-1][0] != _VAZIO:
                anexar("", _VAZIO)
        elif tipo == _TITULO_TIPO and 2 <= nivel <= 4:
            k = ultima_nao_vazia()
            if k is not None:
                tipo_ant, nivel_ant = marcas[k]
                if not (
                    tipo_ant == _DIVISOR
                    or (tipo_ant == _TITULO_TIPO and nivel_ant == 1)
                ):
                    del saida[k + 1 :], marcas[k + 1 :]
                    anexar("", _VAZIO)
                    anexar("---", _DIVISOR)
                    anexar("", _VAZIO)
            if marcas and marcas[-1][0] == _DIVISOR:
                anexar("", _VAZIO)
        anexar(linha, tipo, nivel)

    k = ultima_nao_vazia()
    if k is None:
        return ""
    del saida[k + 1 :], marcas[k + 1 :]
    if marcas[k][0] != _DIVISOR:
        anexar("", _VAZIO)
        anexar("---", _DIVISOR)
    return "\n".join(saida) + "\n"


def _arquivos_versionados(raiz: Path) -> list[str]:
    saida = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=raiz,
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8")
    caminhos = [c for c in saida.split("\0") if c and (raiz / c).is_file()]
    return sorted(caminhos)


def _fora_do_escopo(caminho: str) -> bool:
    return any(fnmatch.fnmatchcase(caminho, padrao) for padrao in FORA_DO_ESCOPO)


def _docs(arquivos: list[str]) -> list[str]:
    return [a for a in arquivos if a.endswith(".md") and a != SUMARIO]


def _ler(raiz: Path, caminho: str) -> str:
    return (raiz / caminho).read_bytes().decode("utf-8", errors="replace")


def _h1(texto: str) -> str:
    for secao in ler_secoes(texto):
        if secao.nivel == 1:
            return secao.titulo or SEM_TITULO
    return SEM_TITULO


def _definicoes_graphql(texto: str) -> list[str]:
    """Devolve ``- `L<linha>` query Nome`` para cada definição de topo, na ordem do arquivo."""
    itens: list[str] = []
    for numero, linha in enumerate(_linhas(texto), start=1):
        achado = _DEFINICAO_GRAPHQL.match(linha)
        if achado is None:
            continue
        if achado["op"]:
            descricao = f"{achado['op']} {achado['nome_op']}"
        else:
            descricao = f"fragment {achado['nome_frag']} on {achado['tipo']}"
        itens.append(f"- `L{numero}` {descricao}")
    return itens


def gerar_sumario(raiz: Path) -> str:
    """Monta o texto do `docs/SUMARIO.md` a partir dos arquivos versionados em `raiz`."""
    arquivos = _arquivos_versionados(raiz)
    docs = _docs(arquivos)
    blocos = [
        (
            "# Sumário da documentação\n\n"
            "<!-- markdownlint-disable-file MD013 -->\n\n"
            "Gerado por `scripts/docs_sumario.py`; não edite à mão. "
            "Leia o trecho com Read (offset/limit).\n"
        )
    ]

    for caminho in (d for d in docs if not _fora_do_escopo(d)):
        texto = _ler(raiz, caminho)
        linhas = [f"## {caminho} — {_h1(texto)}", ""]
        for secao in ler_secoes(texto):
            recuo = "  " * (secao.nivel - 1)
            linhas.append(f"{recuo}- `{secao.inicio}-{secao.fim}` {secao.titulo}")
        blocos.append("\n".join(linhas) + "\n")

    linhas = ["## GraphQL", ""]
    graphqls = [
        a for a in arquivos if a.endswith(".graphql") and a.startswith(PASTA_GRAPHQL)
    ]
    for caminho in graphqls:
        linhas += [f"### {caminho}", "", *_definicoes_graphql(_ler(raiz, caminho)), ""]
    blocos.append("\n".join(linhas).rstrip("\n") + "\n")

    linhas = ["## Fora do escopo", ""]
    for caminho in (d for d in docs if _fora_do_escopo(d)):
        linhas.append(f"- `{caminho}` — {_h1(_ler(raiz, caminho))}")
    blocos.append("\n".join(linhas) + "\n")

    return "\n".join(blocos)


def _raiz_do_repositorio() -> Path:
    saida = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8")
    return Path(saida.strip())


def _gravar(caminho: Path, texto: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(texto)


def _verificar(raiz: Path) -> int:
    arquivos = _arquivos_versionados(raiz)
    problemas = 0
    for caminho in (d for d in _docs(arquivos) if not _fora_do_escopo(d)):
        for erro in checar_divisores(_ler(raiz, caminho)):
            print(f"{caminho}:{erro}")
            problemas += 1
    atual = raiz / SUMARIO
    esperado = gerar_sumario(raiz)
    gravado = _ler(raiz, SUMARIO).replace("\r\n", "\n") if atual.is_file() else None
    if gravado != esperado:
        print(f"{SUMARIO}: desatualizado; rode `uv run python scripts/docs_sumario.py`")
        problemas += 1
    return 1 if problemas else 0


def _inserir(raiz: Path) -> int:
    arquivos = _arquivos_versionados(raiz)
    for caminho in (d for d in _docs(arquivos) if not _fora_do_escopo(d)):
        original = _ler(raiz, caminho)
        novo = inserir_divisores(original)
        if novo != original:
            _gravar(raiz / caminho, novo)
            print(f"{caminho}: divisores ajustados")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument(
        "--check",
        action="store_true",
        help="sai com 1 se houver erro de divisor ou se o sumário estiver desatualizado",
    )
    grupo.add_argument(
        "--inserir-divisores",
        action="store_true",
        help="corrige os divisores dos docs do escopo",
    )
    args = parser.parse_args(argv)
    raiz = _raiz_do_repositorio()
    if args.check:
        return _verificar(raiz)
    if args.inserir_divisores:
        return _inserir(raiz)
    _gravar(raiz / SUMARIO, gerar_sumario(raiz))
    return 0


if __name__ == "__main__":
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(errors="replace")
    sys.exit(main())

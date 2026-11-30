"""Extrai as operações GraphQL do bundle do app do Brasão para docs/apis/brasao/operacoes-app.graphql.

O app é React Native com Hermes: o texto das operações fica como string em
`assets/index.android.bundle`, dentro do `base.apk`. O script acha cada `query`, `mutation`,
`subscription` e `fragment` pelo casamento de chaves, normaliza com o graphql-core e grava as
operações em ordem alfabética, seguidas dos fragments. Os comentários `#` do topo do arquivo de
saída, se ele já existir, são mantidos.

Uso, na raiz do repositório (o graphql-core não é dependência do projeto):

    uv run --with graphql-core python apps/brasao-android/extrair_operacoes.py
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path

from graphql import parse, print_ast

BUNDLE = "assets/index.android.bundle"
# Fragments e query da introspecção, que vêm de biblioteca e não do app.
DE_BIBLIOTECA = {"IntrospectionQuery", "FullType", "InputValue", "TypeRef"}

_OPERACAO = re.compile(r"\b(query|mutation|subscription)\s+([A-Za-z_]\w*)\s*[({]")
_FRAGMENT = re.compile(r"\bfragment\s+(\w+)\s+on\s+\w+\s*\{")


def _bloco(texto: str, inicio: int) -> str | None:
    """Devolve o documento que começa em `inicio`, até fechar a primeira chave aberta."""
    abre = texto.index("{", inicio)
    nivel = 0
    for k in range(abre, len(texto)):
        if texto[k] == "{":
            nivel += 1
        elif texto[k] == "}":
            nivel -= 1
            if nivel == 0:
                return texto[inicio : k + 1]
    return None


def _avisar(mensagem: str) -> None:
    print(f"aviso: {mensagem}", file=sys.stderr)


def extrair(apk: Path) -> tuple[dict[str, str], dict[str, str]]:
    """Devolve as operações e os fragments do bundle, já normalizados, por nome."""
    texto = zipfile.ZipFile(apk).read(BUNDLE).decode("latin-1")
    operacoes: dict[str, str] = {}
    for achado in _OPERACAO.finditer(texto):
        nome = achado.group(2)
        doc = _bloco(texto, achado.start())
        if nome in DE_BIBLIOTECA or not doc:
            continue
        if len(doc) > 20000:
            _avisar(
                f"operação {nome} descartada: {len(doc)} caracteres, acima de 20000"
            )
            continue
        normalizado = print_ast(parse(doc))
        if nome in operacoes:
            if normalizado != operacoes[nome]:
                _avisar(
                    f"operação {nome} duplicada com texto diferente; mantida a primeira"
                )
            continue
        operacoes[nome] = normalizado
    fragments: dict[str, str] = {}
    for achado in _FRAGMENT.finditer(texto):
        nome = achado.group(1)
        doc = _bloco(texto, achado.start())
        if nome in DE_BIBLIOTECA or not doc:
            continue
        normalizado = print_ast(parse(doc))
        if nome in fragments:
            if normalizado != fragments[nome]:
                _avisar(
                    f"fragment {nome} duplicado com texto diferente; mantido o primeiro"
                )
            continue
        fragments[nome] = normalizado
    return operacoes, fragments


def _cabecalho(saida: Path) -> str:
    if not saida.is_file():
        return ""
    linhas: list[str] = []
    for linha in saida.read_text(encoding="utf-8").splitlines():
        if not linha.startswith("#"):
            break
        linhas.append(linha)
    return "\n".join(linhas) + "\n\n" if linhas else ""


def main(argv: list[str] | None = None) -> int:
    raiz = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--apk", type=Path, default=raiz / "apps/brasao-android/apk/base.apk"
    )
    parser.add_argument(
        "--saida", type=Path, default=raiz / "docs/apis/brasao/operacoes-app.graphql"
    )
    args = parser.parse_args(argv)

    operacoes, fragments = extrair(args.apk)
    usados = set(re.findall(r"\.\.\.(\w+)", "\n".join(operacoes.values())))
    faltando = sorted(usados - fragments.keys())
    if faltando:
        print(f"fragments usados e não encontrados: {faltando}", file=sys.stderr)
        return 1

    corpo = "\n\n".join(
        [operacoes[n] for n in sorted(operacoes)]
        + [fragments[n] for n in sorted(fragments)]
    )
    texto = _cabecalho(args.saida) + corpo + "\n"
    args.saida.write_text(texto, encoding="utf-8")
    tipos = {
        k: sum(v.startswith(k) for v in operacoes.values())
        for k in ("query", "mutation")
    }
    print(
        f"{len(operacoes)} operações {tipos} e {len(fragments)} fragments em {args.saida}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

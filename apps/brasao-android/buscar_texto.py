"""Procura um texto nas strings do bundle do app do Brasão e mostra o contexto de cada ocorrência.

Serve para achar textos de tela, chaves de tradução e nomes de campo que não estão nas operações
GraphQL (por exemplo, o motivo do cancelamento de pedido). As strings do Hermes ficam coladas umas
nas outras, então o contexto mostra pedaços de strings vizinhas.

Uso, na raiz do repositório:

    uv run python apps/brasao-android/buscar_texto.py "motivo do cancelamento" requestCancelReason
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path

BUNDLE = "assets/index.android.bundle"


def buscar(
    apk: Path, termos: list[str], contexto: int = 120, limite: int = 5
) -> list[str]:
    """Devolve até `limite` trechos por termo, sem diferenciar maiúsculas.

    O Hermes guarda as strings ASCII em UTF-8 e as demais em UTF-16LE, então cada termo é
    procurado nos bytes do bundle nos dois encodings, e o contexto é decodificado no encoding do
    achado (em UTF-16LE, `contexto` conta caracteres de 2 bytes).
    """
    dados = zipfile.ZipFile(apk).read(BUNDLE)
    trechos: list[str] = []
    for termo in termos:
        achados: dict[tuple[int, str], int] = {}
        for encoding in ("utf-8", "utf-16-le"):
            for forma in {termo, termo.lower()}:
                padrao = re.escape(forma.encode(encoding))
                for achado in re.finditer(padrao, dados, re.IGNORECASE):
                    achados[(achado.start(), encoding)] = achado.end()
        for (inicio, encoding), fim in sorted(achados.items())[:limite]:
            largura = 2 if encoding == "utf-16-le" else 1
            # Recua um número inteiro de caracteres, mantendo a paridade do achado no UTF-16LE.
            inicio -= largura * min(contexto, inicio // largura)
            fim += largura * contexto
            trecho = dados[inicio:fim].decode(encoding, errors="replace")
            trechos.append(f"{termo} [{encoding}] => {trecho.replace(chr(10), ' ')}")
    return trechos


def main(argv: list[str] | None = None) -> int:
    raiz = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("termos", nargs="+")
    parser.add_argument(
        "--apk", type=Path, default=raiz / "apps/brasao-android/apk/base.apk"
    )
    parser.add_argument("--contexto", type=int, default=120)
    parser.add_argument("--limite", type=int, default=5)
    args = parser.parse_args(argv)
    for trecho in buscar(args.apk, args.termos, args.contexto, args.limite):
        print(trecho)
    return 0


if __name__ == "__main__":
    sys.exit(main())

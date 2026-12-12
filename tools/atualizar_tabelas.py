"""Script do mantenedor: gera base_embutida/tabelas/municipios.csv a partir do IBGE.

Uso: python tools/atualizar_tabelas.py
Não faz parte do app (o app nunca acessa a rede).
"""
from __future__ import annotations

import csv
import json
import urllib.request
from pathlib import Path

URL = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
DESTINO = Path(__file__).resolve().parents[1] / "base_embutida" / "tabelas" / "municipios.csv"


def _uf(m: dict) -> str:
    micro = m.get("microrregiao")
    if micro:
        return micro["mesorregiao"]["UF"]["sigla"]
    return m["regiao-imediata"]["regiao-intermediaria"]["UF"]["sigla"]


def main() -> None:
    with urllib.request.urlopen(URL, timeout=60) as r:  # noqa: S310 (URL fixa, HTTPS)
        dados = json.load(r)
    linhas = sorted((str(m["id"]), m["nome"], _uf(m)) for m in dados)
    linhas.append(("9999999", "EXTERIOR", "EX"))
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with DESTINO.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(("cmun", "nome", "uf"))
        w.writerows(linhas)
    print(f"{len(linhas)} municípios gravados em {DESTINO}")


if __name__ == "__main__":
    main()

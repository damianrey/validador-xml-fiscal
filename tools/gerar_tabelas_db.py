"""Gera base_embutida/tabelas.db a partir dos CSVs de base_embutida/tabelas/ (+ fontes.json).

Uso: python tools/gerar_tabelas_db.py
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from validador.base.tabelas import Tabelas, construir_db  # noqa: E402


def main() -> None:
    csvs, destino = RAIZ / "base_embutida" / "tabelas", RAIZ / "base_embutida" / "tabelas.db"
    construir_db(csvs, destino)
    for tabela, fonte, vig, n in Tabelas(csvs).fontes():
        print(f"{tabela:24} {n:>7} linhas  {vig or '-':10}  {fonte}")
    print(f"{destino} ({destino.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

"""Tabelas de domínio embutidas (UF/cUF, municípios IBGE)."""
from __future__ import annotations

import csv
from pathlib import Path


def _ler(caminho: Path) -> list[dict[str, str]]:
    with caminho.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


class Tabelas:
    def __init__(self, pasta: Path):
        self._pasta = pasta
        self._uf_por_cuf: dict[str, str] | None = None
        self._cuf_por_uf: dict[str, str] = {}
        self._mun: dict[str, str] | None = None

    def _carregar_uf(self) -> None:
        if self._uf_por_cuf is None:
            linhas = _ler(self._pasta / "uf.csv")
            self._uf_por_cuf = {r["cuf"]: r["uf"] for r in linhas}
            self._cuf_por_uf = {r["uf"]: r["cuf"] for r in linhas}

    @property
    def _municipios(self) -> dict[str, str]:
        if self._mun is None:
            self._mun = {r["cmun"]: r["uf"] for r in _ler(self._pasta / "municipios.csv")}
        return self._mun

    def cuf_para_uf(self, cuf: str) -> str | None:
        self._carregar_uf()
        return self._uf_por_cuf.get(cuf)

    def uf_para_cuf(self, uf: str) -> str | None:
        self._carregar_uf()
        return self._cuf_por_uf.get(uf)

    def municipio_existe(self, cmun: str) -> bool:
        return cmun in self._municipios

    def uf_do_municipio(self, cmun: str) -> str | None:
        return self._municipios.get(cmun)

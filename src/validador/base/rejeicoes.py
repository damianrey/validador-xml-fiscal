"""Catalogo de rejeicoes da NF-e (MOC Anexo I e NTs), embutido em base_embutida/rejeicoes/nfe.json."""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

from .paths import pasta_embutida

Classe = Literal["offline", "online", "servico"]


@dataclass(frozen=True)
class Ocorrencia:
    mensagem: str
    campo: str
    modelos: frozenset[int]
    regra: str
    aplic: str
    fonte: str
    versao: str
    pagina: int | None


@dataclass(frozen=True)
class Rejeicao:
    codigo: str
    classe: Classe
    ocorrencias: tuple[Ocorrencia, ...]

    @property
    def mensagem(self) -> str:
        """Mensagem da fonte mais recente (a ultima lida)."""
        return self.ocorrencias[-1].mensagem


def _modelos(txt: str) -> frozenset[int]:
    return frozenset(int(x) for x in txt.replace("/", " ").replace(",", " ").split() if x.isdigit())


@lru_cache(maxsize=1)
def catalogo_nfe(caminho: Path | None = None) -> dict[str, Rejeicao]:
    arq = caminho or pasta_embutida() / "rejeicoes" / "nfe.json"
    dados = json.loads(arq.read_text(encoding="utf-8"))
    out: dict[str, Rejeicao] = {}
    for e in dados["rejeicoes"]:
        oc = tuple(Ocorrencia(o["mensagem"], o["campo"], _modelos(o["modelo"]), o["regra"], o["aplic"],
                              o["fonte"], o["versao"], o["pagina"]) for o in e["ocorrencias"])
        out[e["codigo"]] = Rejeicao(e["codigo"], e["classe"], oc)
    return out


def cobertura() -> list[tuple[str, str]]:
    """(codigo, estado): implementada | pendente | fora_do_escopo."""
    from ..regras import motor  # import tardio: evita ciclo com o motor
    motor.carregar_regras()
    feitos = {c for m, _ in motor.REGRAS for c in (m.codigo_rejeicao, *m.codigos) if c} | {"225", "297", "298"}
    return [(c, "implementada" if c in feitos else ("pendente" if r.classe == "offline" else "fora_do_escopo"))
            for c, r in sorted(catalogo_nfe().items(), key=lambda x: int(x[0]))]

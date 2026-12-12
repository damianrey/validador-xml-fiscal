"""Catálogo embutido de PLs oficiais conhecidos (vigência, NT, hashes)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class EntradaCatalogo:
    pl_id: str
    documento: str
    layout: str
    nt: str
    vigencia_inicio: date
    vigencia_fim: date | None
    xsd_raiz: dict[str, str] = field(default_factory=dict)
    hashes: dict[str, str] = field(default_factory=dict)
    confirmada: bool = True


def _data(v: str | None) -> date | None:
    return date.fromisoformat(v) if v else None


def carregar_catalogo(caminho: Path) -> list[EntradaCatalogo]:
    if not caminho.exists():
        return []
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return [
        EntradaCatalogo(
            pl_id=e["pl_id"], documento=e["documento"], layout=e["layout"], nt=e.get("nt", ""),
            vigencia_inicio=_data(e["vigencia_inicio"]), vigencia_fim=_data(e.get("vigencia_fim")),
            xsd_raiz=e.get("xsd_raiz", {}), hashes=e.get("hashes", {}),
            confirmada=e.get("vigencia_confirmada", True),
        )
        for e in dados.get("pls", [])
    ]

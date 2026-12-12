"""Pacote de schemas instalado (pasta com XSDs + pacote.json)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ARQUIVO = "pacote.json"


@dataclass
class PacoteSchemas:
    pl_id: str
    documento: str
    layout: str
    diretorio: Path
    vigencia_inicio: date
    vigencia_fim: date | None
    confirmada: bool
    xsd_raiz: dict[str, str]
    origem: str  # "embutida" | "importada"
    divergente: bool = False
    ativo: bool = True

    def salvar(self) -> None:
        dados = {
            "pl_id": self.pl_id, "documento": self.documento, "layout": self.layout,
            "vigencia_inicio": self.vigencia_inicio.isoformat(),
            "vigencia_fim": self.vigencia_fim.isoformat() if self.vigencia_fim else None,
            "confirmada": self.confirmada, "xsd_raiz": self.xsd_raiz,
            "origem": self.origem, "divergente": self.divergente, "ativo": self.ativo,
        }
        destino = self.diretorio / ARQUIVO
        tmp = destino.with_name(ARQUIVO + ".tmp")
        tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, destino)

    @classmethod
    def carregar(cls, diretorio: Path) -> "PacoteSchemas":
        d = json.loads((diretorio / ARQUIVO).read_text(encoding="utf-8"))
        return cls(
            pl_id=d["pl_id"], documento=d["documento"], layout=d["layout"], diretorio=diretorio,
            vigencia_inicio=date.fromisoformat(d["vigencia_inicio"]),
            vigencia_fim=date.fromisoformat(d["vigencia_fim"]) if d.get("vigencia_fim") else None,
            confirmada=d["confirmada"], xsd_raiz=d["xsd_raiz"], origem=d["origem"],
            divergente=d.get("divergente", False), ativo=d.get("ativo", True),
        )

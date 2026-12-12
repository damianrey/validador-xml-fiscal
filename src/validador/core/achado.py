"""Modelo de achados e resultado de validação de um arquivo."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from pathlib import Path


class Severidade(StrEnum):
    ERRO = "ERRO"
    AVISO = "AVISO"
    INFO = "INFO"


class Camada(StrEnum):
    LEITURA = "LEITURA"
    DETECCAO = "DETECCAO"
    BASE = "BASE"
    XSD = "XSD"
    REGRA = "REGRA"
    ASSINATURA = "ASSINATURA"
    PROTOCOLO = "PROTOCOLO"


@dataclass(frozen=True)
class Achado:
    severidade: Severidade
    camada: Camada
    mensagem: str
    fonte: str
    codigo_rejeicao: str | None = None
    detalhe: str | None = None
    xpath: str | None = None
    linha: int | None = None
    regra_id: str | None = None

    def para_dict(self) -> dict:
        return {
            "severidade": str(self.severidade),
            "camada": str(self.camada),
            "codigo_rejeicao": self.codigo_rejeicao,
            "mensagem": self.mensagem,
            "detalhe": self.detalhe,
            "xpath": self.xpath,
            "linha": self.linha,
            "fonte": self.fonte,
            "regra_id": self.regra_id,
        }


@dataclass
class ResultadoArquivo:
    caminho: Path
    achados: list[Achado] = field(default_factory=list)
    tipo: str | None = None
    modelo: int | None = None
    chave: str | None = None
    dh_emi: datetime | None = None
    emitente: str | None = None
    pacote_id: str | None = None
    versao_regras: str = ""
    provavel_rejeicao: Achado | None = None
    sha256: str | None = None

    @property
    def tem_erro(self) -> bool:
        return any(a.severidade == Severidade.ERRO for a in self.achados)

    @property
    def contagem(self) -> dict[Severidade, int]:
        c = {s: 0 for s in Severidade}
        for a in self.achados:
            c[a.severidade] += 1
        return c

    def para_dict(self) -> dict:
        return {
            "caminho": str(self.caminho),
            "tipo": self.tipo,
            "modelo": self.modelo,
            "chave": self.chave,
            "dh_emi": self.dh_emi.isoformat() if self.dh_emi else None,
            "emitente": self.emitente,
            "pacote_id": self.pacote_id,
            "versao_regras": self.versao_regras,
            "provavel_rejeicao": (
                self.provavel_rejeicao.para_dict() if self.provavel_rejeicao else None
            ),
            "sha256": self.sha256,
            "achados": [a.para_dict() for a in self.achados],
        }

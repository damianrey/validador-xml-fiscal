"""Registro dos pacotes de schemas instalados e seleção por vigência."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from ..core.achado import Achado, Camada, Severidade
from .pacote import ARQUIVO, PacoteSchemas

FONTE = "Base de schemas"


def _aviso(msg: str) -> Achado:
    return Achado(Severidade.AVISO, Camada.BASE, msg, FONTE)


class RegistroBase:
    def __init__(self, diretorios: list[Path]):
        self.diretorios = list(diretorios)
        self.pacotes: list[PacoteSchemas] = []
        for raiz in diretorios:
            if not raiz.is_dir():
                continue
            for sub in sorted(raiz.iterdir()):
                if (sub / ARQUIVO).exists():
                    self.pacotes.append(PacoteSchemas.carregar(sub))

    def definir_ativo(self, pl_id: str, ativo: bool) -> None:
        for p in self.pacotes:
            if p.pl_id == pl_id:
                p.ativo = ativo
                p.salvar()
                return
        raise KeyError(pl_id)

    @staticmethod
    def _cobre(p: PacoteSchemas, data: date) -> bool:
        return p.vigencia_inicio <= data and (p.vigencia_fim is None or data <= p.vigencia_fim)

    def selecionar(self, documento: str, layout: str, data: date,
                   mensagem: str | None = None) -> tuple[PacoteSchemas | None, list[Achado]]:
        cand = [p for p in self.pacotes
                if p.ativo and p.documento == documento and p.layout == layout]
        # prefere pacotes que contêm o schema da mensagem (ex.: nfeProc); se nenhum tem, segue
        cand = [p for p in cand if mensagem in p.xsd_raiz] or cand if mensagem else cand
        if not cand:
            return None, [Achado(Severidade.ERRO, Camada.BASE,
                                 f"Nenhum schema instalado para {documento} {layout}", FONTE)]
        achados: list[Achado] = []
        cobertos = [p for p in cand if self._cobre(p, data)]
        if cobertos:
            escolhido = max(cobertos, key=lambda p: (
                p.confirmada, p.vigencia_inicio, p.origem == "importada"))
        else:
            def distancia(p: PacoteSchemas) -> int:
                if data < p.vigencia_inicio:
                    return (p.vigencia_inicio - data).days
                return (data - (p.vigencia_fim or data)).days
            escolhido = min(cand, key=distancia)
            achados.append(_aviso(
                f"Data de emissão fora da vigência dos schemas instalados; usado {escolhido.pl_id}"))
        if escolhido.divergente:
            achados.append(_aviso(
                f"Schemas {escolhido.pl_id} diferem do pacote oficial conhecido"))
        if not escolhido.confirmada:
            achados.append(_aviso(f"Schemas {escolhido.pl_id} com vigência não confirmada"))
        return escolhido, achados

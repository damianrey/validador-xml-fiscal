"""Motor de regras: registro, filtragem por documento/modelo/vigência e execução."""
from __future__ import annotations

import importlib
import pkgutil
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import TypeVar

from lxml import etree

import re

from ..base.rejeicoes import catalogo_nfe
from ..base.tabelas import Tabelas
from ..core.achado import Achado, Camada, Severidade
from ..core.documento import DocumentoFiscal

VERSAO_REGRAS = "1.0.0"
T = TypeVar("T")


@dataclass(frozen=True)
class MetaRegra:
    id: str
    codigo_rejeicao: str | None
    documentos: frozenset[str]
    modelos: frozenset[int]
    vigencia: tuple[date, date | None]
    fonte: str
    severidade: Severidade
    ordem: int
    codigos: frozenset[str] = frozenset()  # demais rejeições que a regra pode emitir


class CampoAusente(Exception):
    """Campo necessário à regra não existe; o XSD já reporta a ausência."""


class ValorIlegivel(CampoAusente):
    """Campo presente com valor que não é decimal finito: a regra não conclui (o XSD aponta o formato)."""


def parcela(el: etree._Element | None) -> Decimal:
    """Parcela de uma soma: ausente/vazio = 0; malformado (ex. "1,00", "NaN") interrompe a regra.

    Somar valor ilegível como zero geraria rejeição falsa ou esconderia divergência real.
    """
    texto = el.text.strip() if el is not None and el.text else ""
    if not texto:
        return Decimal(0)
    try:
        v = Decimal(texto)
    except InvalidOperation:
        raise ValorIlegivel() from None
    if not v.is_finite():
        raise ValorIlegivel()
    return v


def tipo_nf(doc: DocumentoFiscal, tag: str) -> str | None:
    """tpNFCredito/tpNFDebito sem zeros à esquerda: o XSD exige "01".."09"; as regras comparam "1".."9"."""
    v = doc.texto(f"n:ide/n:{tag}")
    return v.lstrip("0") or "0" if v else None


def exigir(valor: T | None) -> T:
    if valor is None:
        raise CampoAusente()
    return valor


class ContextoRegra:
    def __init__(self, doc: DocumentoFiscal, tabelas: Tabelas, meta: MetaRegra):
        self.doc, self.tabelas, self.meta = doc, tabelas, meta

    def achado(self, mensagem: str, el: etree._Element | None = None,
               detalhe: str | None = None) -> Achado:
        return Achado(
            self.meta.severidade, Camada.REGRA, mensagem, self.meta.fonte,
            codigo_rejeicao=self.meta.codigo_rejeicao, detalhe=detalhe,
            xpath=self.doc.xpath_de(el) if el is not None else None,
            linha=self.doc.linha_de(el) if el is not None else None,
            regra_id=self.meta.id)


    def achado_rejeicao(self, codigo: str, el: etree._Element | None = None, *,
                        detalhe: str | None = None, **variaveis) -> Achado:
        """Achado com a mensagem do catálogo; `[nItem: 999]`, `[nOcor:nnn]` etc. recebem as variáveis
        informadas (ex.: nItem=3). Sem variável, o marcador é removido."""
        if codigo != self.meta.codigo_rejeicao and codigo not in self.meta.codigos:
            raise ValueError(f"Regra {self.meta.id} não declara a rejeição {codigo}")
        msg = catalogo_nfe()[codigo].mensagem
        for nome in ("nItem", "nOcor"):
            valor = variaveis.get(nome)
            msg = re.sub(rf"\[{nome}:\s*[9n]+\]", f"[{nome}: {valor}]" if valor is not None else "", msg)
        return Achado(
            self.meta.severidade, Camada.REGRA, re.sub(r"\s+", " ", msg).strip(), self.meta.fonte,
            codigo_rejeicao=codigo, detalhe=detalhe,
            xpath=self.doc.xpath_de(el) if el is not None else None,
            linha=self.doc.linha_de(el) if el is not None else None,
            regra_id=self.meta.id)

    def aviso(self, mensagem: str, el: etree._Element | None = None) -> Achado:
        """Achado AVISO sem código de rejeição (regra não conclusiva para este documento)."""
        return Achado(
            Severidade.AVISO, Camada.REGRA, mensagem, self.meta.fonte,
            xpath=self.doc.xpath_de(el) if el is not None else None,
            linha=self.doc.linha_de(el) if el is not None else None,
            regra_id=self.meta.id)


FuncaoRegra = Callable[[ContextoRegra], Iterable[Achado]]
REGRAS: list[tuple[MetaRegra, FuncaoRegra]] = []


def regra(*, id: str, codigo_rejeicao: str | None, documentos, modelos,
          vigencia: tuple[date, date | None], fonte: str,
          severidade: Severidade = Severidade.ERRO, ordem: int = 500, codigos: tuple[str, ...] = ()):
    for c in (codigo_rejeicao, *codigos):
        if c is not None and c not in catalogo_nfe():
            raise ValueError(f"Código de rejeição {c} da regra {id} não existe no catálogo")
    meta = MetaRegra(id, codigo_rejeicao, frozenset(documentos), frozenset(modelos),
                     vigencia, fonte, severidade, ordem, frozenset(codigos))

    def decorador(func: FuncaoRegra) -> FuncaoRegra:
        if any(m.id == id for m, _ in REGRAS):
            raise ValueError(f"Regra duplicada: {id}")
        REGRAS.append((meta, func))
        return func
    return decorador


def _aplica(meta: MetaRegra, doc: DocumentoFiscal) -> bool:
    info = doc.info
    if info.documento not in meta.documentos or info.modelo not in meta.modelos:
        return False
    if info.dh_emi is None:
        return True
    d = info.dh_emi.date()
    ini, fim = meta.vigencia
    return ini <= d and (fim is None or d <= fim)


def regras_ignoradas_por_vigencia(doc: DocumentoFiscal,
                                  regras: list[tuple[MetaRegra, FuncaoRegra]] | None = None) -> list[MetaRegra]:
    """Regras do mesmo documento/modelo que não rodaram só porque a dhEmi está fora da vigência."""
    ignoradas = []
    for meta, _ in sorted(REGRAS if regras is None else regras, key=lambda r: r[0].ordem):
        info = doc.info
        if info.documento in meta.documentos and info.modelo in meta.modelos and not _aplica(meta, doc):
            ignoradas.append(meta)
    return ignoradas


def executar_regras(doc: DocumentoFiscal, tabelas: Tabelas,
                    regras: list[tuple[MetaRegra, FuncaoRegra]] | None = None) -> list[Achado]:
    achados: list[Achado] = []
    for meta, func in sorted(REGRAS if regras is None else regras, key=lambda r: r[0].ordem):
        if not _aplica(meta, doc):
            continue
        try:
            achados.extend(func(ContextoRegra(doc, tabelas, meta)))
        except CampoAusente:
            continue
        except Exception as e:  # noqa: BLE001 — uma regra com defeito não derruba o lote
            achados.append(Achado(
                Severidade.AVISO, Camada.REGRA,
                f"Falha interna ao executar regra {meta.id}: {e}", meta.fonte, regra_id=meta.id))
    return achados


def provavel_rejeicao(achados: list[Achado]) -> Achado | None:
    for camada in (Camada.XSD, Camada.ASSINATURA, Camada.REGRA):
        for a in achados:
            if a.camada == camada and a.severidade == Severidade.ERRO and a.codigo_rejeicao:
                return a
    return None


def carregar_regras() -> None:
    """Importa os módulos de regras para que seus decorators as registrem."""
    for sub in ("nfe",):
        pacote = importlib.import_module(f"validador.regras.{sub}")
        for m in pkgutil.iter_modules(pacote.__path__):
            importlib.import_module(f"{pacote.__name__}.{m.name}")

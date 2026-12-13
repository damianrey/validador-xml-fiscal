"""Totais do grupo W (ICMSTot e ISSQNtot) que devem ser a soma dos valores dos itens (MOC 7.0 Anexo I)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from lxml import etree

from ..motor import ContextoRegra, regra

_VIG = (date(2010, 1, 1), None)
_ZERO = Decimal("0")
_ICMS = "{*}imposto/{*}ICMS/*/{*}"
# (código, id do total, tag no total, caminho do valor em cada item, filtro do item, nulo=zero)
_ICMSTOT = (
    ("531", "W03", "vBC", _ICMS + "vBC", None, False),
    ("532", "W04", "vICMS", _ICMS + "vICMS", None, False),
    ("533", "W05", "vBCST", _ICMS + "vBCST", None, False),
    ("534", "W06", "vST", _ICMS + "vICMSST", None, False),
    ("535", "W08", "vFrete", "{*}prod/{*}vFrete", None, False),
    ("536", "W09", "vSeg", "{*}prod/{*}vSeg", None, False),
    ("537", "W10", "vDesc", "{*}prod/{*}vDesc", None, False),
    ("538", "W12", "vIPI", "{*}imposto/{*}IPI/{*}IPITrib/{*}vIPI", None, False),
    ("601", "W11", "vII", "{*}imposto/{*}II/{*}vII", None, False),
    ("602", "W13", "vPIS", "{*}imposto/{*}PIS/*/{*}vPIS", "ICMS", False),
    ("603", "W14", "vCOFINS", "{*}imposto/{*}COFINS/*/{*}vCOFINS", "ICMS", False),
    ("604", "W15", "vOutro", "{*}prod/{*}vOutro", None, False),
    ("685", "W16a", "vTotTrib", "{*}imposto/{*}vTotTrib", None, False),
    ("795", "W04a", "vICMSDeson", _ICMS + "vICMSDeson", None, False),
    ("798", "W04c", "vFCPUFDest", "{*}imposto/{*}ICMSUFDest/{*}vFCPUFDest", None, True),
    ("799", "W04e", "vICMSUFDest", "{*}imposto/{*}ICMSUFDest/{*}vICMSUFDest", None, True),
    ("800", "W04g", "vICMSUFRemet", "{*}imposto/{*}ICMSUFDest/{*}vICMSUFRemet", None, True),
    ("859", "W06b", "vFCPSTRet", _ICMS + "vFCPSTRet", None, False),
    ("861", "W04b", "vFCP", _ICMS + "vFCP", None, False),
    ("862", "W06a", "vFCPST", _ICMS + "vFCPST", None, False),
    ("863", "W12a", "vIPIDevol", "{*}impostoDevol/{*}IPI/{*}vIPIDevol", None, False),
)
_ISSQNTOT = (
    ("605", "W18", "vServ", "{*}prod/{*}vProd", "ISSQN"),
    ("606", "W19", "vBC", "{*}imposto/{*}ISSQN/{*}vBC", "ISSQN"),
    ("607", "W20", "vISS", "{*}imposto/{*}ISSQN/{*}vISS", "ISSQN"),
    ("608", "W21", "vPIS", "{*}imposto/{*}PIS/*/{*}vPIS", "ISSQN"),
    ("609", "W22", "vCOFINS", "{*}imposto/{*}COFINS/*/{*}vCOFINS", "ISSQN"),
    ("364", "W22b", "vDeducao", "{*}imposto/{*}ISSQN/{*}vDeducao", "ISSQN"),
    ("365", "W22c", "vOutro", "{*}imposto/{*}ISSQN/{*}vOutro", "ISSQN"),
    ("366", "W22d", "vDescIncond", "{*}imposto/{*}ISSQN/{*}vDescIncond", "ISSQN"),
    ("367", "W22e", "vDescCond", "{*}imposto/{*}ISSQN/{*}vDescCond", "ISSQN"),
    ("368", "W22f", "vISSRet", "{*}imposto/{*}ISSQN/{*}vISSRet", "ISSQN"),
)


def _dec(el: etree._Element | None) -> Decimal | None:
    if el is None or el.text is None or not el.text.strip():
        return None
    try:
        return Decimal(el.text.strip())
    except InvalidOperation:
        return None


def _soma(dets, caminho: str, filtro: str | None) -> Decimal:
    total = _ZERO
    for det in dets:
        if filtro and det.find(f"{{*}}imposto/{{*}}{filtro}") is None:
            continue
        for el in det.iterfind(caminho):
            total += _dec(el) or _ZERO
    return total


def _conferir(ctx: ContextoRegra, bloco: str, tabela):
    tot = next(iter(ctx.doc.todos(f"n:total/n:{bloco}")), None)
    if tot is None:
        return
    dets = ctx.doc.todos("n:det")
    for cod, _id, tag, caminho, filtro, *resto in tabela:
        no = tot.find(f"{{*}}{tag}")
        informado = _dec(no)
        if informado is None:
            if not (resto and resto[0]):
                continue
            informado = _ZERO
        esperado = _soma(dets, caminho, filtro)
        if informado != esperado:
            yield ctx.achado_rejeicao(cod, no if no is not None else tot,
                                      detalhe=f"{tag}={informado}, soma dos itens {esperado}")


@regra(id="NFE-TOT-SOMA-ICMSTOT", codigo_rejeicao=None, codigos=tuple(t[0] for t in _ICMSTOT),
       documentos={"nfe"}, modelos={55, 65}, vigencia=_VIG, ordem=700,
       fonte="MOC 7.0 Anexo I – totais W03..W16a (soma dos itens)")
def soma_icmstot(ctx: ContextoRegra):
    yield from _conferir(ctx, "ICMSTot", _ICMSTOT)


@regra(id="NFE-TOT-SOMA-ISSQNTOT", codigo_rejeicao=None, codigos=tuple(t[0] for t in _ISSQNTOT),
       documentos={"nfe"}, modelos={55, 65}, vigencia=_VIG, ordem=701,
       fonte="MOC 7.0 Anexo I – totais W18..W22f (soma dos itens ISSQN)")
def soma_issqntot(ctx: ContextoRegra):
    yield from _conferir(ctx, "ISSQNtot", _ISSQNTOT)

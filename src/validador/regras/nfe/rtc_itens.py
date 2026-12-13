"""Reforma Tributária, itens: redução de base (bem móvel usado), estorno de crédito, perda em estoque e ajuste
de competência (NT 2025.002 v1.61, UB16a..UB118a)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from lxml import etree

from ..motor import ContextoRegra, exigir, regra
from .reforma import _d, _f

_DOCS, _AMBOS, _55 = {"nfe"}, {55, 65}, {55}
_VIG = (date(2025, 1, 1), None)
_FONTE = "NT 2025.002 v1.61 (RTC)"
_INICIO_PERDA = date(2027, 1, 1)


def _itens_ibscbs(ctx: ContextoRegra):
    """(nItem, det, IBSCBS) dos itens que têm o grupo IBSCBS."""
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        g = det.find("{*}imposto/{*}IBSCBS")
        if g is not None:
            yield det.get("nItem") or n, det, g


@regra(id="NFE-RTC-REDUCAO-BC", codigo_rejeicao=None, codigos=("1308", "1309", "1310", "1311", "1312"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=830, fonte=_FONTE + " UB16a-10..UB16c-10")
def reducao_base(ctx: ContextoRegra):
    for n, det, ib in _itens_ibscbs(ctx):
        g = ib.find("{*}gIBSCBS")
        if g is None:
            continue
        usado = (det.findtext("{*}prod/{*}indBemMovelUsado") or "").strip()
        red = g.find("{*}gRedBC")
        if usado in ("2", "3"):
            if red is None:
                yield ctx.achado_rejeicao("1309", g, nItem=n)
        elif red is not None:
            yield ctx.achado_rejeicao("1308", red, nItem=n)
        if red is None:
            continue
        ibs, cbs, vbc = _d(red, "{*}vRedBCIBS"), _d(red, "{*}vRedBCCBS"), _d(g, "{*}vBC")
        if ibs is None and cbs is None:
            yield ctx.achado_rejeicao("1310", red, nItem=n)
        if vbc is not None and ibs is not None and ibs > vbc:
            yield ctx.achado_rejeicao("1311", red.find("{*}vRedBCIBS"), nItem=n)
        if vbc is not None and cbs is not None and cbs > vbc:
            yield ctx.achado_rejeicao("1312", red.find("{*}vRedBCCBS"), nItem=n)


@regra(id="NFE-RTC-AJUSTE-ESTORNO", codigo_rejeicao=None, codigos=("1171", "1174"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=831, fonte=_FONTE + " UB116-10/UB118a-10")
def valores_ajuste_estorno(ctx: ContextoRegra):
    perda = ctx.doc.texto("n:ide/n:tpNFDebito") == "7"
    for n, _det, ib in _itens_ibscbs(ctx):
        aj = ib.find("{*}gAjusteCompet")
        if aj is not None:
            vibs, vcbs = _d(aj, "{*}vIBS"), _d(aj, "{*}vCBS")
            if not ((vibs or Decimal(0)) > 0 or (vcbs or Decimal(0)) > 0):
                yield ctx.achado_rejeicao("1171", aj, nItem=n)
        est = ib.find("{*}gEstornoCred")
        if est is not None and not perda:
            vibs, vcbs = _d(est, "{*}vIBSEstCred"), _d(est, "{*}vCBSEstCred")
            if not ((vibs or Decimal(0)) > 0 or (vcbs or Decimal(0)) > 0):
                yield ctx.achado_rejeicao("1174", est, nItem=n)


@regra(id="NFE-RTC-PERDA-ESTOQUE", codigo_rejeicao=None, codigos=("1317", "1318", "1319", "1320", "1321"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=832, fonte=_FONTE + " UB116-40/UB118a-10..40")
def perda_em_estoque(ctx: ContextoRegra):
    perda = ctx.doc.texto("n:ide/n:tpNFDebito") == "7"
    for n, det, ib in _itens_ibscbs(ctx):
        est = ib.find("{*}gEstornoCred")
        if est is None:
            if perda and det.find("{*}imposto/{*}ICMS") is None:
                yield ctx.achado_rejeicao("1317", ib, nItem=n)
            continue
        dp = est.find("{*}dPerda")
        if perda and dp is None:
            yield ctx.achado_rejeicao("1318", est, nItem=n)
        elif not perda and dp is not None:
            yield ctx.achado_rejeicao("1319", dp, nItem=n)
        if dp is not None and (dp.text or "").strip():
            try:
                d = date.fromisoformat(dp.text.strip())
            except ValueError:
                continue
            if d < _INICIO_PERDA:
                yield ctx.achado_rejeicao("1320", dp, nItem=n)
            if d > date.today():
                yield ctx.achado_rejeicao("1321", dp, nItem=n)

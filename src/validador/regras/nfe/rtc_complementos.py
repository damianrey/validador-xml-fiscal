"""Reforma Tributária: valor líquido (NT 2026.008), total de estorno de crédito, grupos proibidos na NFC-e e
repetição do tipo de crédito presumido ZFM (NT 2025.002 v1.61, I11c, W01a, W59f/g, BB01, NB01, UB133)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from ..motor import ContextoRegra, exigir, regra
from .rtc_classificacao import _VIG

_DOCS, _AMBOS, _55 = {"nfe"}, {55, 65}, {55}
_FONTE = "NT 2025.002 v1.61 / NT 2026.008 (RTC)"
_TOL = Decimal("0.01")
_ZERO = Decimal("0")


def _dec(el, caminho: str) -> Decimal | None:
    if el is None:
        return None
    t = el.findtext(caminho)
    try:
        return Decimal(t.strip()) if t and t.strip() else None
    except InvalidOperation:
        return None


@regra(id="NFE-RTC-VLIQ", codigo_rejeicao=None, codigos=("1279", "1282", "1283"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=880, fonte=_FONTE + " I11c-20, W01a-10, W01a-20")
def valor_liquido(ctx: ContextoRegra):
    prods = [(det.get("nItem") or n, det.find("{*}prod")) for n, det in enumerate(ctx.doc.todos("n:det"), 1)]
    exigir(prods or None)
    normal = ctx.doc.texto("n:ide/n:finNFe") == "1"
    liq = [(n, p) for n, p in prods if p is not None and p.find("{*}vProdLiq") is not None]
    for n, p in liq:
        v, u, q = _dec(p, "{*}vProdLiq"), _dec(p, "{*}vUnComLiq"), _dec(p, "{*}qCom")
        if normal and None not in (v, u, q) and abs(v - u * q) > _TOL:
            yield ctx.achado_rejeicao("1279", p.find("{*}vProdLiq"), nItem=n, detalhe=f"informado {v}, calculado {u * q:.2f}")
    total = next(iter(ctx.doc.todos("n:total")), None)
    tot = total.find("{*}vProdLiqTot") if total is not None else None
    if liq and tot is None:
        yield ctx.achado_rejeicao("1282", total)
    elif tot is not None:
        soma = sum((_dec(p, "{*}vProdLiq") or _ZERO for _, p in liq), _ZERO)
        informado = _dec(total, "{*}vProdLiqTot")
        if informado is not None and abs(informado - soma) > _TOL:
            yield ctx.achado_rejeicao("1283", tot, detalhe=f"informado {informado}, soma dos itens {soma}")


@regra(id="NFE-RTC-ESTORNO-TOTAL", codigo_rejeicao=None, codigos=("1176", "1177"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=881, fonte=_FONTE + " W59f-10, W59g-10")
def total_estorno(ctx: ContextoRegra):
    tot = next(iter(ctx.doc.todos("n:total/n:IBSCBSTot/n:gEstornoCred")), None)
    exigir(tot)
    itens = [det.find("{*}imposto/{*}IBSCBS/{*}gEstornoCred") for det in ctx.doc.todos("n:det")]
    for cod, campo in (("1176", "vIBSEstCred"), ("1177", "vCBSEstCred")):
        v = _dec(tot, "{*}" + campo)
        soma = sum((_dec(e, "{*}" + campo) or _ZERO for e in itens if e is not None), _ZERO)
        if v is not None and abs(v - soma) > _TOL:
            yield ctx.achado_rejeicao(cod, tot.find("{*}" + campo), detalhe=f"informado {v}, soma dos itens {soma}")


@regra(id="NFE-RTC-NFCE-GRUPOS", codigo_rejeicao=None, codigos=("1006", "1280"), documentos=_DOCS, modelos={65},
       vigencia=_VIG, ordem=882, fonte=_FONTE + " BB01-10, NB01-10")
def grupos_proibidos_na_nfce(ctx: ContextoRegra):
    gov = next(iter(ctx.doc.todos("n:ide/n:gCompraGov")), None)
    if gov is not None:
        yield ctx.achado_rejeicao("1006", gov)
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        g = det.find("{*}imposto/{*}ICMS/{*}ICMSPrevistoPagtoAntecip")
        if g is not None:
            yield ctx.achado_rejeicao("1280", g, nItem=det.get("nItem") or n)


@regra(id="NFE-RTC-ZFM-TIPO", codigo_rejeicao=None, codigos=("1136",), documentos=_DOCS, modelos=_55, vigencia=_VIG,
       ordem=883, fonte=_FONTE + " UB133-10")
def tipo_zfm_repetido(ctx: ContextoRegra):
    vistos: set[str] = set()
    achou = False
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        tp = det.find("{*}imposto/{*}IBSCBS/{*}gCredPresIBSZFM/{*}tpCredPresIBSZFM")
        if tp is None or not (tp.text or "").strip():
            continue
        achou = True
        if tp.text.strip() in vistos:
            yield ctx.achado_rejeicao("1136", tp, nItem=det.get("nItem") or n)
        vistos.add(tp.text.strip())
    exigir(True if achou else None)

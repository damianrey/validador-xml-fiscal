"""Reforma Tributária: crédito presumido, ZFM, transferência de crédito, ajuste de competência e estorno,
conforme indicadores das tabelas oficiais (NT 2025.002 v1.61, UB106..UB133; IT 2025.002 v1.70/v1.71)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from ..motor import ContextoRegra, exigir, regra
from .rtc_classificacao import _VIG, _n

_DOCS, _AMBOS, _55 = {"nfe"}, {55, 65}, {55}
_FONTE = "NT 2025.002 v1.61 (RTC)"
_ZERO = Decimal("0")


def _dec(el, caminho: str) -> Decimal | None:
    if el is None:
        return None
    t = el.findtext(caminho)
    try:
        return Decimal(t.strip()) if t and t.strip() else None
    except InvalidOperation:
        return None


def _vprod(det) -> Decimal:
    return _dec(det, "{*}prod/{*}vProd") or _ZERO


def _com_grupo(ctx: ContextoRegra):
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        ib = det.find("{*}imposto/{*}IBSCBS")
        if ib is not None:
            yield det.get("nItem") or n, det, ib


@regra(id="NFE-RTC-CREDPRES", codigo_rejeicao=None, documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=860,
       codigos=("1049", "1055", "1368", "1322", "1323", "1324", "1325", "1053", "1054", "1050", "1058", "1107",
                "1124", "1056", "1060"),
       fonte=_FONTE + " UB120-20..UB131-50 (tabela cCredPres v1.70)")
def credito_presumido_da_operacao(ctx: ContextoRegra):
    itens = [(n, det, ib, ib.find("{*}gCredPresOper")) for n, det, ib in _com_grupo(ctx)]
    exigir([i for i in itens if i[3] is not None] or None)
    ano = ctx.doc.info.dh_emi.year if ctx.doc.info.dh_emi else None
    for n, det, ib, g in itens:
        if g is None:
            continue
        if ctx.doc.info.modelo == 65:
            yield ctx.achado_rejeicao("1049", g, nItem=n)
            continue
        cc = (g.findtext("{*}cCredPres") or "").strip()
        if not cc:
            continue
        el = g.find("{*}cCredPres")
        t = ctx.tabelas.linha("cred_pres", cc)
        if t is None:
            yield ctx.achado_rejeicao("1055", el, nItem=n)
            continue
        if t["apropria_nf"] == "0":
            yield ctx.achado_rejeicao("1368", el, nItem=n)
        classe = (ib.findtext("{*}cClassTrib") or "").strip()
        if classe and ((cc == "03") != (classe == "410016")):
            yield ctx.achado_rejeicao("1322", ib.find("{*}cClassTrib"), nItem=n)
        if cc == "04" and (det.findtext("{*}prod/{*}indBemMovelUsado") or "").strip() != "1":
            yield ctx.achado_rejeicao("1323", el, nItem=n)
        tem_decl = g.find("{*}xDecPag") is not None
        if t["inddecpag"] == "0" and tem_decl:
            yield ctx.achado_rejeicao("1324", g.find("{*}xDecPag"), nItem=n)
        if t["inddecpag"] == "1" and not tem_decl:
            yield ctx.achado_rejeicao("1325", g, nItem=n)
        for sub, ind, indevido, ausente, cod_ve, cod_cs, inicio in (
                ("gIBSCredPres", "ind_gibscredpres", "1053", "1054", "1107", "1056", 2033),
                ("gCBSCredPres", "ind_gcbscredpres", "1050", "1058", "1124", "1060", 2027)):
            gr = g.find("{*}" + sub)
            if t[ind] == "0" and gr is not None:
                yield ctx.achado_rejeicao(indevido, gr, nItem=n)
            if t[ind] == "1" and gr is None:
                yield ctx.achado_rejeicao(ausente, g, nItem=n)
            if gr is None:
                continue
            v = _dec(gr, "{*}vCredPres")
            if cc == "04" and v is not None and v > _vprod(det):
                yield ctx.achado_rejeicao(cod_ve, gr.find("{*}vCredPres"), nItem=n)
            if gr.find("{*}vCredPresCondSus") is not None and ((ano is not None and ano < inicio) or cc != "04"):
                yield ctx.achado_rejeicao(cod_cs, gr.find("{*}vCredPresCondSus"), nItem=n)


@regra(id="NFE-RTC-ZFM", codigo_rejeicao=None, codigos=("1138", "1158", "1159", "1160"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=861, fonte=_FONTE + " UB131..UB133 (crédito presumido de IBS na ZFM)")
def credito_presumido_zfm(ctx: ContextoRegra):
    itens = list(_com_grupo(ctx))
    exigir(itens or None)
    cred = _n(ctx.doc.texto("n:ide/n:tpNFCredito") or "")
    hoje = date.today()
    for n, _det, ib in itens:
        g = ib.find("{*}gCredPresIBSZFM")
        if g is not None and ctx.doc.info.modelo == 65:
            yield ctx.achado_rejeicao("1138", g, nItem=n)
            continue
        if ctx.doc.info.modelo != 55:
            continue
        if g is not None and cred != "2":
            yield ctx.achado_rejeicao("1158", g, nItem=n)
        if g is None and cred == "2":
            yield ctx.achado_rejeicao("1159", ib, nItem=n)
        comp = (g.findtext("{*}competApur") or "").strip() if g is not None else ""
        if len(comp) >= 7 and comp[:4].isdigit() and comp[5:7].isdigit() and (int(comp[:4]), int(comp[5:7])) > (hoje.year, hoje.month):
            yield ctx.achado_rejeicao("1160", g.find("{*}competApur"), nItem=n)


@regra(id="NFE-RTC-GRUPOS-INDICADOR", codigo_rejeicao=None, codigos=("1169", "1170", "1172", "1173", "1133", "1168", "1129"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=862,
       fonte=_FONTE + " UB106-30..UB118a-40 (indicadores ind_gAjusteCompet, ind_gEstornoCred; gTransfCred)")
def grupos_por_indicador(ctx: ContextoRegra):
    itens = list(_com_grupo(ctx))
    exigir(itens or None)
    d = ctx.doc
    fin, deb, cred = d.texto("n:ide/n:finNFe"), _n(d.texto("n:ide/n:tpNFDebito") or ""), _n(d.texto("n:ide/n:tpNFCredito") or "")
    for n, _det, ib in itens:
        cst = (ib.findtext("{*}CST") or "").strip()
        lc = ctx.tabelas.linha("cst_ibscbs", cst) if cst else None
        if lc is not None:
            aj = ib.find("{*}gAjusteCompet")
            if lc["ind_gAjusteCompet"] == "0" and aj is not None:
                yield ctx.achado_rejeicao("1169", aj, nItem=n)
            if lc["ind_gAjusteCompet"] == "1" and aj is None:
                yield ctx.achado_rejeicao("1170", ib, nItem=n)
        classe = (ib.findtext("{*}cClassTrib") or "").strip()
        lt = ctx.tabelas.linha("cclasstrib", classe) if classe else None
        if lt is not None and deb != "7":
            est = ib.find("{*}gEstornoCred")
            if lt["ind_gestornocred"] == "0" and est is not None:
                yield ctx.achado_rejeicao("1172", est, nItem=n)
            if lt["ind_gestornocred"] == "1" and est is None:
                yield ctx.achado_rejeicao("1173", ib, nItem=n)
        tr = ib.find("{*}gTransfCred")
        if tr is not None:
            if fin not in ("5", "6"):
                yield ctx.achado_rejeicao("1133", tr, nItem=n)
            if deb not in ("5", "1") and cred != "5":
                yield ctx.achado_rejeicao("1168", tr, nItem=n)
            if not ((_dec(tr, "{*}vIBS") or _ZERO) > 0 or (_dec(tr, "{*}vCBS") or _ZERO) > 0):
                yield ctx.achado_rejeicao("1129", tr, nItem=n)

"""Reforma Tributária: CST e cClassTrib do IBS/CBS contra as tabelas oficiais (NT 2025.002 v1.61, UB13..UB14,
IT 2025.002 v1.71 / v1.70). Tabelas em base_embutida/tabelas (cst_ibscbs, cclasstrib)."""
from __future__ import annotations

from datetime import date

from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS = {"nfe"}, {55, 65}
_VIG = (date(2027, 1, 1), None)  # mesmo critério de NFE-RTC-GRUPO-AUSENTE (uso previsto do app)
_FONTE = "NT 2025.002 v1.61 (RTC)"
# Notas em que a presença dos grupos do CST não é exigida (UB13-30/UB14-xx)
_EXCECAO_GRUPO = {"finNFe": {"4"}, "tpNFCredito": {"03", "3", "06", "6"}, "tpNFDebito": {"07", "7", "09", "9"}}


def _ibscbs(ctx: ContextoRegra):
    """(nItem, det, IBSCBS, linha do CST ou None, CST) dos itens com o grupo IBSCBS."""
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        ib = det.find("{*}imposto/{*}IBSCBS")
        if ib is None:
            continue
        cst = (ib.findtext("{*}CST") or "").strip()
        yield det.get("nItem") or n, det, ib, (ctx.tabelas.linha("cst_ibscbs", cst) if cst else None), cst


def _isenta_grupo(ctx: ContextoRegra) -> bool:
    d = ctx.doc
    return any(d.texto(f"n:ide/n:{tag}") in valores for tag, valores in _EXCECAO_GRUPO.items())


@regra(id="NFE-RTC-CST", codigo_rejeicao=None, codigos=("1020", "1021", "1022", "1116", "1151", "1131", "1132", "1134", "1135"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=850, fonte=_FONTE + " UB13-10..UB14-30, UB131")
def cst_e_grupos(ctx: ContextoRegra):
    itens = list(_ibscbs(ctx))
    exigir(itens or None)
    isenta = _isenta_grupo(ctx)
    simples_sem_regime = ctx.doc.texto("n:emit/n:CRT") == "1" and not ctx.doc.todos("n:det/n:imposto/n:IBSCBS/n:gIBSCBS/n:tpRegimeIBSCBS")
    for n, det, ib, linha, cst in itens:
        if not cst:
            continue
        if linha is None:
            yield ctx.achado_rejeicao("1020", ib.find("{*}CST"), nItem=n)
            continue
        tem = lambda nome: ib.find("{*}" + nome) is not None  # noqa: E731
        combustivel = det.find("{*}prod/{*}comb/{*}cProdANP") is not None
        if linha["ind_gIBSCBS"] == "0" and tem("gIBSCBS"):
            yield ctx.achado_rejeicao("1021", ib.find("{*}gIBSCBS"), nItem=n)
        if linha["ind_gIBSCBS"] == "1" and not tem("gIBSCBS") and not isenta and not simples_sem_regime and not combustivel:
            yield ctx.achado_rejeicao("1022", ib, nItem=n)
        if linha["ind_gIBSCBSMono"] == "0" and tem("gIBSCBSMono"):
            yield ctx.achado_rejeicao("1151", ib.find("{*}gIBSCBSMono"), nItem=n)
        if linha["ind_gIBSCBSMono"] == "1" and not tem("gIBSCBSMono") and not isenta:
            yield ctx.achado_rejeicao("1116", ib, nItem=n)
        if linha["ind_gTransfCred"] == "0" and tem("gTransfCred"):
            yield ctx.achado_rejeicao("1131", ib.find("{*}gTransfCred"), nItem=n)
        if linha["ind_gTransfCred"] == "1" and not tem("gTransfCred") and not isenta:
            yield ctx.achado_rejeicao("1132", ib, nItem=n)
        if linha["ind_gCredPresIBSZFM"] == "0" and tem("gCredPresIBSZFM"):
            yield ctx.achado_rejeicao("1134", ib.find("{*}gCredPresIBSZFM"), nItem=n)
        if linha["ind_gCredPresIBSZFM"] == "1" and not tem("gCredPresIBSZFM"):
            yield ctx.achado_rejeicao("1135", ib, nItem=n)


@regra(id="NFE-RTC-CCLASSTRIB", codigo_rejeicao=None, codigos=("1023", "1024", "1025", "1065", "1175"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=851, fonte=_FONTE + " UB14-10..UB14-30; IT 2025.002 v1.71")
def classificacao_tributaria(ctx: ContextoRegra):
    itens = list(_ibscbs(ctx))
    exigir(itens or None)
    modelo = ctx.doc.info.modelo
    for n, det, ib, _linha, cst in itens:
        cc = (ib.findtext("{*}cClassTrib") or "").strip()
        if not cc:
            continue
        el = ib.find("{*}cClassTrib")
        linha = ctx.tabelas.linha("cclasstrib", cc)
        if linha is None:
            yield ctx.achado_rejeicao("1023", el, nItem=n)
            continue
        if cst and linha["cst"] != cst:
            yield ctx.achado_rejeicao("1024", el, nItem=n)
        if (linha["indnfe"] == "0" and modelo == 55) or (linha["indnfce"] == "0" and modelo == 65):
            yield ctx.achado_rejeicao("1025", el, nItem=n)
        reg = ib.find("{*}gIBSCBS/{*}gTribRegular")
        if linha["ind_gtribregular"] == "1" and ib.find("{*}gIBSCBS") is not None and reg is None:
            yield ctx.achado_rejeicao("1065", ib.find("{*}gIBSCBS"), nItem=n)
        usado = (det.findtext("{*}prod/{*}indBemMovelUsado") or "").strip() == "1"  # exceção 1 de UB120-20
        if linha["ind_gcredpresoper"] == "0" and ib.find("{*}gCredPresOper") is not None and not usado:
            yield ctx.achado_rejeicao("1175", ib.find("{*}gCredPresOper"), nItem=n)


_POR_DEBITO = {"1": {"800002"}, "2": {"811001"}, "3": {"811002"}, "5": {"800001"}, "7": {"410030", "410029"}, "8": {"811003"}}
_POR_CREDITO = {"2": {"810001"}, "5": {"800001"}}
_EXIGE_TIPO = {"410030": ("d", "7"), "800001": ("dc", "5"), "800002": ("d", "1"), "810001": ("c", "2"),
               "811001": ("d", "2"), "811002": ("d", "3"), "811003": ("d", "8")}


def _n(v: str) -> str:
    return v.lstrip("0") or "0"


@regra(id="NFE-RTC-CCLASSTRIB-NOTA", codigo_rejeicao=None, codigos=("1200", "1201", "1202"),
       documentos=_DOCS, modelos={55}, vigencia=_VIG, ordem=852, fonte=_FONTE + " UB14-60..UB14-80")
def classificacao_x_tipo_de_nota(ctx: ContextoRegra):
    itens = list(_ibscbs(ctx))
    exigir(itens or None)
    deb, cred = _n(ctx.doc.texto("n:ide/n:tpNFDebito") or ""), _n(ctx.doc.texto("n:ide/n:tpNFCredito") or "")
    for n, _det, ib, _l, _c in itens:
        cc = (ib.findtext("{*}cClassTrib") or "").strip()
        el = ib.find("{*}cClassTrib")
        if not cc:
            continue
        if deb != "0" and deb in _POR_DEBITO and cc not in _POR_DEBITO[deb]:
            yield ctx.achado_rejeicao("1200", el, nItem=n)
        if cred != "0" and cred in _POR_CREDITO and cc not in _POR_CREDITO[cred]:
            yield ctx.achado_rejeicao("1201", el, nItem=n)
        if cc in _EXIGE_TIPO:
            onde, tipo = _EXIGE_TIPO[cc]
            ok = (("d" in onde and deb == tipo) or ("c" in onde and cred == tipo))
            if not ok:
                yield ctx.achado_rejeicao("1202", el, nItem=n)

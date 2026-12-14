"""Finalidade da NF-e: notas de crédito/débito (finNFe 5 e 6), devolução e contingência (NT 2025.002 v1.61, MOC 7.0)."""
from __future__ import annotations

from datetime import date, timedelta

from ...core.digitos import chave_formato_ok
from ..motor import ContextoRegra, exigir, regra, tipo_nf

_DOCS, _AMBOS, _55 = {"nfe"}, {55, 65}, {55}
_VIG = (date(2010, 1, 1), None)
_VIG_RTC = (date(2025, 1, 1), None)
_FONTE_RTC = "NT 2025.002 v1.61 (RTC) B25-40..B25-100"
_IMPOSTOS_PROIBIDOS = ("ICMS", "ISSQN", "IPI", "II", "PIS", "PISST", "COFINS", "COFINSST", "ICMSUFDest", "impostoDevol")
_ISENTAS_1001 = {("tpNFCredito", "3"), ("tpNFCredito", "4"), ("tpNFCredito", "6"),
                 ("tpNFDebito", "7"), ("tpNFDebito", "9")}


def _el(ctx: ContextoRegra, caminho: str):
    r = ctx.doc.todos(caminho)
    return r[0] if r else None


@regra(id="NFE-FIN-CREDITO", codigo_rejeicao=None, codigos=("254", "255", "269", "678", "1027", "1003"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG_RTC, ordem=800, fonte=_FONTE_RTC)
def referencias_credito(ctx: ContextoRegra):
    d = ctx.doc
    cred = tipo_nf(d, "tpNFCredito")
    exigir(cred)
    refs = d.todos("n:ide/n:NFref")
    ide = _el(ctx, "n:ide")
    if cred == "2":
        if refs:
            yield ctx.achado_rejeicao("1027", refs[0])
        return
    if cred in ("1", "3", "4"):
        if not refs:
            yield ctx.achado_rejeicao("254", ide)
        elif len(refs) > 1:
            yield ctx.achado_rejeicao("255", refs[1])
    if cred in ("3", "4"):
        for r in refs:
            ch = (r.findtext("{*}refNFe") or "").strip()
            if chave_formato_ok(ch):
                emit = d.texto("n:emit/n:CNPJ") or d.texto("n:emit/n:CPF")
                if ch[6:20] != (emit or "").rjust(14, "0")[-14:]:
                    yield ctx.achado_rejeicao("269", r.find("{*}refNFe"))
                uf_emit = ctx.tabelas.uf_para_cuf(d.texto("n:emit/n:enderEmit/n:UF") or "")
                if uf_emit and ch[:2] != uf_emit:
                    yield ctx.achado_rejeicao("678", r.find("{*}refNFe"))


@regra(id="NFE-FIN-DOC-CREDITO", codigo_rejeicao="1003", documentos=_DOCS, modelos=_55, vigencia=_VIG_RTC,
       ordem=801, fonte=_FONTE_RTC)
def credito_referencia_nfe55(ctx: ContextoRegra):
    if ctx.doc.texto("n:ide/n:finNFe") != "5":
        return
    for r in ctx.doc.todos("n:ide/n:NFref"):
        ch = (r.findtext("{*}refNFe") or "").strip()
        if not (len(ch) == 44 and ch[20:22] == "55"):
            yield ctx.achado_rejeicao("1003", r)


@regra(id="NFE-FIN-SEM-IMPOSTOS", codigo_rejeicao="1001", documentos=_DOCS, modelos=_55, vigencia=_VIG_RTC,
       ordem=802, fonte=_FONTE_RTC)
def credito_debito_sem_impostos_antigos(ctx: ContextoRegra):
    d = ctx.doc
    fin, gov = d.texto("n:ide/n:finNFe"), d.texto("n:ide/n:gCompraGov/n:tpOperGov")
    if fin not in ("5", "6") and gov != "2":
        return
    for tag in ("tpNFCredito", "tpNFDebito"):
        v = tipo_nf(d, tag)
        if (tag, v) in _ISENTAS_1001:
            return
    antecip = tipo_nf(d, "tpNFDebito") == "6"
    for n, det in enumerate(d.todos("n:det"), 1):
        imp = det.find("{*}imposto")
        if imp is None:
            continue
        for nome in _IMPOSTOS_PROIBIDOS:
            el = imp.find(f"{{*}}{nome}")
            if el is None or (not len(el.findall("*")) and nome in ("ICMS", "PIS", "COFINS", "IPI")):
                continue
            if antecip and nome == "IPI":
                continue
            if antecip and nome == "ICMS" and el.find("{*}ICMSPrevistoPagtoAntecip") is not None:
                continue
            yield ctx.achado_rejeicao("1001", el, nItem=det.get("nItem") or n)
            return


@regra(id="NFE-FIN-DEVOLUCAO", codigo_rejeicao="321", documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=803,
       fonte="MOC 7.0 Anexo I B25-70 (NT 2013/005 v1.20)")
def devolucao_sem_referencia(ctx: ContextoRegra):
    d = ctx.doc
    if d.texto("n:ide/n:finNFe") != "4":
        return
    if d.todos("n:ide/n:NFref") or d.todos("n:det/n:DFeReferenciado"):
        return
    isentos = {"1201", "1202", "1410", "1411", "5921", "6921"}
    if any((x.text or "").strip() in isentos for x in d.todos("n:det/n:prod/n:CFOP")):
        return
    yield ctx.achado_rejeicao("321", _el(ctx, "n:ide/n:finNFe"))


@regra(id="NFE-IDE-DHCONT", codigo_rejeicao="569", documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=804,
       fonte="MOC 7.0 Anexo I B28-40 (NT 2010/004)")
def contingencia_atrasada(ctx: ContextoRegra):
    from datetime import datetime
    emi = ctx.doc.info.dh_emi
    txt = ctx.doc.texto("n:ide/n:dhCont")
    exigir(txt)
    exigir(emi)
    try:
        cont = datetime.fromisoformat(txt)
    except ValueError:
        return
    if (cont.tzinfo is None) != (emi.tzinfo is None):  # um dos dois sem fuso: assume o fuso do outro
        if cont.tzinfo is None:
            cont = cont.replace(tzinfo=emi.tzinfo)
        else:
            emi = emi.replace(tzinfo=cont.tzinfo)
    if cont < emi - timedelta(days=30):
        yield ctx.achado_rejeicao("569", _el(ctx, "n:ide/n:dhCont"))

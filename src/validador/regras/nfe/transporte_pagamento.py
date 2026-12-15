"""Transporte, cobrança, pagamento, documentos referenciados, exportação, compra, cana e responsável técnico."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from lxml import etree

from ...core.digitos import chave_formato_ok, cnpj_valido, cpf_valido, dv_chave
from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS, _55, _65 = {"nfe"}, {55, 65}, {55}, {65}
_VIG = (date(2010, 1, 1), None)
_Z = Decimal("0")


def _t(el: etree._Element | None, tag: str) -> str | None:
    x = el.find(f"{{*}}{tag}") if el is not None else None
    return x.text.strip() if x is not None and x.text and x.text.strip() else None


def _d(el: etree._Element | None, tag: str) -> Decimal | None:
    v = _t(el, tag)
    try:
        return Decimal(v) if v is not None else None
    except InvalidOperation:
        return None


def _el(ctx: ContextoRegra, caminho: str):
    r = ctx.doc.todos(caminho)
    return r[0] if r else None


# --- transporte ---------------------------------------------------------------------------------
@regra(id="NFE-TRANSP-ID", codigo_rejeicao=None, codigos=("542", "543", "559", "868"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=770, fonte="MOC 7.0 Anexo I X02-20/X04-20/X05-10/X07-10 (NT 2012/003, 2016.002)")
def transportador(ctx: ContextoRegra):
    t = _el(ctx, "n:transp/n:transporta")
    if t is not None:
        cnpj, cpf = _t(t, "CNPJ"), _t(t, "CPF")
        if cnpj and not cnpj_valido(cnpj):
            yield ctx.achado_rejeicao("542", t.find("{*}CNPJ"))
        if cpf and not cpf_valido(cpf):
            yield ctx.achado_rejeicao("543", t.find("{*}CPF"))
        if _t(t, "IE") and _t(t, "UF") is None:
            yield ctx.achado_rejeicao("559", t.find("{*}IE"))
    tr = _el(ctx, "n:transp")
    if (ctx.doc.info.modelo == 55 and ctx.doc.texto("n:ide/n:idDest") == "2" and tr is not None
            and (tr.find("{*}veicTransp") is not None or tr.find("{*}reboque") is not None)):
        yield ctx.achado_rejeicao("868", tr.find("{*}veicTransp") if tr.find("{*}veicTransp") is not None
                                  else tr.find("{*}reboque"))


@regra(id="NFE-TRANSP-NFCE", codigo_rejeicao=None, codigos=("753", "754", "755", "756", "757", "758", "759", "786"),
       documentos=_DOCS, modelos=_65, vigencia=_VIG, ordem=771, fonte="MOC 7.0 Anexo I X02-10..X25b-10 (NT 2015.002)")
def transporte_nfce(ctx: ContextoRegra):
    tr = _el(ctx, "n:transp")
    exigir(tr)
    domicilio = ctx.doc.texto("n:ide/n:indPres") == "4"
    mod = _t(tr, "modFrete")
    if mod is not None and mod != "9" and not domicilio:
        yield ctx.achado_rejeicao("753", tr.find("{*}modFrete"))
    if tr.find("{*}transporta") is not None and not domicilio:
        yield ctx.achado_rejeicao("754", tr.find("{*}transporta"))
    if domicilio and tr.find("{*}transporta") is None:
        yield ctx.achado_rejeicao("786", tr)
    for cod, tag in (("755", "retTransp"), ("756", "veicTransp"), ("757", "reboque"), ("758", "vagao"), ("759", "balsa")):
        if tr.find(f"{{*}}{tag}") is not None:
            yield ctx.achado_rejeicao(cod, tr.find(f"{{*}}{tag}"))


# --- cobrança -----------------------------------------------------------------------------------
@regra(id="NFE-COBR", codigo_rejeicao=None, codigos=("905", "901", "902", "851", "852", "853", "850", "900"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=772, fonte="MOC 7.0 Anexo I Y01-20..Y10-10 (NT 2016.002)")
def cobranca(ctx: ContextoRegra):
    cobr = _el(ctx, "n:cobr")
    exigir(cobr)
    fat = cobr.find("{*}fat")
    if not (fat is not None and _t(fat, "nFat") and _t(fat, "vOrig") and _t(fat, "vLiq")):
        yield ctx.achado_rejeicao("905", fat if fat is not None else cobr)
    if fat is not None:
        orig, desc, liq = _d(fat, "vOrig"), _d(fat, "vDesc"), _d(fat, "vLiq")
        if orig is not None and desc is not None and desc > orig:
            yield ctx.achado_rejeicao("901", fat.find("{*}vDesc"))
        if orig is not None and liq is not None and liq != orig - (desc or _Z):
            yield ctx.achado_rejeicao("902", fat.find("{*}vLiq"))
    dups = cobr.findall("{*}dup")
    if not dups:
        return
    a_prazo = any(_t(p, "indPag") == "1" for p in ctx.doc.todos("n:pag/n:detPag"))  # 853 é só para pagamento à vista
    if len(dups) == 1 and not a_prazo:
        yield ctx.achado_rejeicao("853", dups[0])
    emissao = ctx.doc.info.dh_emi.date() if ctx.doc.info.dh_emi else None
    anterior = None
    soma = _Z
    for i, dup in enumerate(dups, 1):
        n = _t(dup, "nDup")
        if n != f"{i:03d}":
            yield ctx.achado_rejeicao("852", dup.find("{*}nDup") if n else dup)
        try:
            venc = date.fromisoformat(_t(dup, "dVenc") or "")
        except ValueError:
            venc = None
        if venc is None or (anterior is not None and venc < anterior):
            yield ctx.achado_rejeicao("850", dup.find("{*}dVenc") if venc else dup)
        if emissao and (venc is None or venc < emissao):
            yield ctx.achado_rejeicao("900", dup.find("{*}dVenc") if venc else dup)
        anterior = venc or anterior
        soma += _d(dup, "vDup") or _Z
    liq = _d(fat, "vLiq") if fat is not None else None
    if liq is not None and soma != liq:
        yield ctx.achado_rejeicao("851", dups[0])


@regra(id="NFE-COBR-NFCE", codigo_rejeicao="760", documentos=_DOCS, modelos=_65, vigencia=_VIG, ordem=773,
       fonte="MOC 7.0 Anexo I Y01-10 (NT 2015.002)")
def cobranca_nfce(ctx: ContextoRegra):
    c = _el(ctx, "n:cobr")
    if c is not None:
        yield ctx.achado_rejeicao("760", c)


# --- pagamento ----------------------------------------------------------------------------------
@regra(id="NFE-PAG", codigo_rejeicao=None,
       codigos=("391", "436", "437", "857", "865", "866", "869", "871", "899", "904"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=774, fonte="MOC 7.0 Anexo I YA02..YA09 (NT 2016.002, 2020.006); NT 2025.002 v1.61 YA03-10/20, YA09-10 (vNFTot)")
def pagamento(ctx: ContextoRegra):
    pag = _el(ctx, "n:pag")
    exigir(pag)
    modelo, fin = ctx.doc.info.modelo, ctx.doc.texto("n:ide/n:finNFe")
    vnf = _d(_el(ctx, "n:total/n:ICMSTot"), "vNF")
    # NT 2025.002 (YA03-20/YA09-10): com vNFTot informado, o total da nota para o pagamento é o vNFTot (com IBS/CBS/IS)
    base = _d(_el(ctx, "n:total"), "vNFTot")
    base = vnf if base is None else base
    soma = _Z
    for dp in pag.findall("{*}detPag"):
        tp, v = _t(dp, "tPag"), _d(dp, "vPag")
        soma += v or _Z
        el = dp.find("{*}tPag")
        card = dp.find("{*}card")
        if tp in ("03", "04") and card is None and modelo == 65:
            yield ctx.achado_rejeicao("391", el)
        if card is not None and _t(card, "CNPJ") and not cnpj_valido(_t(card, "CNPJ")):
            yield ctx.achado_rejeicao("437", card.find("{*}CNPJ"))
        if modelo == 65 and tp == "99":
            yield ctx.achado_rejeicao("436", el)
        if modelo == 65 and tp == "14":
            yield ctx.achado_rejeicao("857", el)
        if modelo == 65 and tp == "90":
            yield ctx.achado_rejeicao("899", el)
        if tp == "90" and v is not None and v != 0:
            yield ctx.achado_rejeicao("904", dp.find("{*}vPag"))
        if modelo == 55 and fin in ("3", "4") and tp != "90":
            yield ctx.achado_rejeicao("871", el)
    troco = _d(pag, "vTroco")
    sem_pagto = any(_t(dp, "tPag") == "90" for dp in pag.findall("{*}detPag"))
    if base is None:
        return
    if modelo == 65 and soma < base and fin not in ("3", "4") and not sem_pagto:
        yield ctx.achado_rejeicao("865", pag)
    if soma > base and troco is None:
        yield ctx.achado_rejeicao("866", pag)
    if troco is not None and troco != soma - base:
        yield ctx.achado_rejeicao("869", pag.find("{*}vTroco"))


# --- documentos referenciados -------------------------------------------------------------------
def _mes_ok(aamm: str, anos: int, hoje: date) -> bool:
    try:
        ano, mes = 2000 + int(aamm[:2]), int(aamm[2:])
    except ValueError:
        return True
    atual = hoje.year * 12 + hoje.month
    return atual - anos * 12 <= ano * 12 + mes <= atual


@regra(id="NFE-REF", codigo_rejeicao=None,
       codigos=("316", "317", "322", "522", "524", "547", "548", "549", "550", "552", "679", "683", "708", "864", "923"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=775, fonte="MOC 7.0 Anexo I BA01..BA20 (NT 2013/003, 2015.002, 2018.001, 2019.001)")
def referenciados(ctx: ContextoRegra):
    d = ctx.doc
    refs = d.todos("n:ide/n:NFref")
    modelo = d.info.modelo
    hoje = d.info.dh_emi.date() if d.info.dh_emi else date.today()
    chave_atual = d.info.chave
    if modelo == 65 and refs:
        yield ctx.achado_rejeicao("708", refs[0])
    if modelo == 55 and d.texto("n:ide/n:indPres") == "5" and not any(
            r.find("{*}refNFe") is not None or r.find("{*}refNF") is not None for r in refs):
        yield ctx.achado_rejeicao("864", _el(ctx, "n:ide/n:indPres"))
    for r in refs:
        ch_el = r.find("{*}refNFe")
        ch = _t(r, "refNFe")
        if chave_formato_ok(ch):
            if ch == chave_atual:
                yield ctx.achado_rejeicao("316", ch_el)
            if dv_chave(ch[:43]) != int(ch[43]):
                yield ctx.achado_rejeicao("547", ch_el)
            if ctx.tabelas.cuf_para_uf(ch[:2]) is None:
                yield ctx.achado_rejeicao("522", ch_el)
            aa = int(ch[2:4])
            if aa < 6 or aa > hoje.year - 2000:
                yield ctx.achado_rejeicao("524", ch_el)
            if ch[20:22] not in ("55", "65", "59"):
                yield ctx.achado_rejeicao("679", ch_el)
            if int(ch[25:34]) == 0:
                yield ctx.achado_rejeicao("683", ch_el)
            doc, serie = ch[6:20], int(ch[22:25])
            if 0 <= serie <= 909 and (not cnpj_valido(doc)):
                yield ctx.achado_rejeicao("552", ch_el)
            elif 910 <= serie <= 969 and not cpf_valido(doc[3:]):
                yield ctx.achado_rejeicao("552", ch_el)
        nf = r.find("{*}refNF")
        if nf is not None:
            if _t(nf, "CNPJ") and not cnpj_valido(_t(nf, "CNPJ")):
                yield ctx.achado_rejeicao("548", nf.find("{*}CNPJ"))
            aamm = _t(nf, "AAMM")
            if aamm and not _mes_ok(aamm, 20, hoje):
                yield ctx.achado_rejeicao("317", nf.find("{*}AAMM"))
            if d.texto("n:ide/n:idDest") != "1":
                yield ctx.achado_rejeicao("923", nf)
        nfp = r.find("{*}refNFP")
        if nfp is not None:
            if _t(nfp, "CNPJ") and not cnpj_valido(_t(nfp, "CNPJ")):
                yield ctx.achado_rejeicao("549", nfp.find("{*}CNPJ"))
            if _t(nfp, "CPF") and not cpf_valido(_t(nfp, "CPF")):
                yield ctx.achado_rejeicao("550", nfp.find("{*}CPF"))
            aamm = _t(nfp, "AAMM")
            if aamm and not _mes_ok(aamm, 20, hoje):
                yield ctx.achado_rejeicao("322", nfp.find("{*}AAMM"))
        if r.find("{*}refECF") is not None and d.texto("n:ide/n:idDest") != "1":
            yield ctx.achado_rejeicao("923", r.find("{*}refECF"))


# --- exportação, compra, cana, responsável técnico ----------------------------------------------
@regra(id="NFE-EXPORTA", codigo_rejeicao=None, codigos=("355", "356", "814"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=776, fonte="MOC 7.0 Anexo I ZA01 (NT 2015.002)")
def exporta(ctx: ContextoRegra):
    d = ctx.doc
    ex = _el(ctx, "n:exporta")
    if d.info.modelo == 65:
        if ex is not None:
            yield ctx.achado_rejeicao("814", ex)
        return
    exportacao = d.texto("n:ide/n:tpNF") == "1" and d.texto("n:ide/n:idDest") == "3"
    if exportacao and ex is None:
        yield ctx.achado_rejeicao("355", _el(ctx, "n:ide/n:idDest"))
    elif not exportacao and ex is not None:
        yield ctx.achado_rejeicao("356", ex)


@regra(id="NFE-GRUPOS-NFCE", codigo_rejeicao=None, codigos=("762", "763"), documentos=_DOCS, modelos=_65,
       vigencia=_VIG, ordem=777, fonte="MOC 7.0 Anexo I ZB01-10/ZC01-10 (NT 2015.002)")
def nfce_compra_cana(ctx: ContextoRegra):
    for cod, caminho in (("762", "n:compra"), ("763", "n:cana")):
        e = _el(ctx, caminho)
        if e is not None:
            yield ctx.achado_rejeicao(cod, e)


@regra(id="NFE-RESPTEC", codigo_rejeicao="973", documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=778,
       fonte="MOC 7.0 Anexo I ZD02-10 (NT 2018.005)")
def responsavel_tecnico(ctx: ContextoRegra):
    r = _el(ctx, "n:infRespTec")
    exigir(r)
    cnpj = _t(r, "CNPJ")
    if cnpj and not cnpj_valido(cnpj):
        yield ctx.achado_rejeicao("973", r.find("{*}CNPJ"))

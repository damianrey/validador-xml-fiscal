"""Emitente, destinatário, locais de retirada/entrega e autorizações de download (grupos C, D, E, F, G, GA)."""
from __future__ import annotations

import re
from datetime import date

from lxml import etree

from ...core.digitos import cnpj_valido, cpf_valido
from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS, _55, _65 = {"nfe"}, {55, 65}, {55}, {65}
_VIG = (date(2010, 1, 1), None)
_HOMOLOG = "NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL"


def _t(el: etree._Element | None, tag: str) -> str | None:
    x = el.find(f"{{*}}{tag}") if el is not None else None
    return x.text.strip() if x is not None and x.text and x.text.strip() else None


def _el(ctx: ContextoRegra, caminho: str):
    r = ctx.doc.todos(caminho)
    return r[0] if r else None


def _serie(ctx: ContextoRegra) -> int | None:
    s = ctx.doc.texto("n:ide/n:serie")
    return int(s) if s and s.isdigit() else None


# --- emitente -----------------------------------------------------------------------------------
@regra(id="NFE-PART-EMIT", codigo_rejeicao=None, codigos=("401", "503", "495", "337", "229", "554", "718", "363", "347"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=740,
       fonte="MOC 7.0 Anexo I C02a/C02-30/C17/C18 (NT 2012/003, 2015.002, 2018.001)")
def emitente(ctx: ContextoRegra):
    d = ctx.doc
    modelo = d.info.modelo
    cpf, cnpj = d.texto("n:emit/n:CPF"), d.texto("n:emit/n:CNPJ")
    serie = _serie(ctx)
    if cpf:
        el = _el(ctx, "n:emit/n:CPF")
        if not cpf_valido(cpf):
            yield ctx.achado_rejeicao("401", el)
        if modelo == 65:
            yield ctx.achado_rejeicao("337", el)
        elif serie is not None and not (890 <= serie <= 899 or 910 <= serie <= 969):
            yield ctx.achado_rejeicao("495", _el(ctx, "n:ide/n:serie"))
    elif cnpj and serie is not None and not 0 <= serie <= 909:
        yield ctx.achado_rejeicao("503", _el(ctx, "n:ide/n:serie"))
    ie_el = _el(ctx, "n:emit/n:IE")
    ie = d.texto("n:emit/n:IE")
    if ie_el is not None:
        if ie is None or (ie.isdigit() and int(ie) == 0):
            yield ctx.achado_rejeicao("229", ie_el)
        elif ie.upper() == "ISENTO" and (modelo == 65 or (serie is not None and not 890 <= serie <= 919)):
            yield ctx.achado_rejeicao("554", ie_el)
    iest = d.texto("n:emit/n:IEST")
    if iest:
        iest_el = _el(ctx, "n:emit/n:IEST")
        if modelo == 65:
            yield ctx.achado_rejeicao("718", iest_el)
        else:
            if iest in (ie, d.texto("n:dest/n:IE")):
                yield ctx.achado_rejeicao("363", iest_el)
            if d.texto("n:ide/n:idDest") in ("1", "3"):
                yield ctx.achado_rejeicao("347", iest_el)


@regra(id="NFE-PART-AVULSA", codigo_rejeicao=None, codigos=("369", "403"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=741, fonte="MOC 7.0 Anexo I D01-10/D01-20")
def avulsa(ctx: ContextoRegra):
    proc = exigir(ctx.doc.texto("n:ide/n:procEmi"))
    av = _el(ctx, "n:avulsa")
    if proc in ("1", "2") and av is None:
        yield ctx.achado_rejeicao("369", _el(ctx, "n:ide/n:procEmi"))
    elif proc not in ("1", "2") and av is not None:
        yield ctx.achado_rejeicao("403", av)


# --- destinatário -------------------------------------------------------------------------------
@regra(id="NFE-PART-DEST-ID", codigo_rejeicao=None, codigos=("208", "237", "220", "372", "925"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=742, fonte="MOC 7.0 Anexo I E02/E03/E03a (NT 2013/003, 2015.002)")
def destinatario_identificacao(ctx: ContextoRegra):
    d = ctx.doc
    dest = _el(ctx, "n:dest")
    exigir(dest)
    cnpj, cpf, est = _t(dest, "CNPJ"), _t(dest, "CPF"), _t(dest, "idEstrangeiro")
    if cnpj:
        if not cnpj_valido(cnpj):
            yield ctx.achado_rejeicao("208", dest.find("{*}CNPJ"))
        elif d.info.modelo == 65 and cnpj == d.texto("n:emit/n:CNPJ"):
            yield ctx.achado_rejeicao("220", dest.find("{*}CNPJ"))
    if cpf and not cpf_valido(cpf):
        yield ctx.achado_rejeicao("237", dest.find("{*}CPF"))
    if est:
        if not re.fullmatch(r"[0-9A-Za-z:.+\- /()]+", est):
            yield ctx.achado_rejeicao("372", dest.find("{*}idEstrangeiro"))
        if _t(dest, "IE"):
            yield ctx.achado_rejeicao("925", dest.find("{*}IE"))


@regra(id="NFE-PART-DEST-ENDERECO", codigo_rejeicao=None, codigos=("274", "275", "509", "727", "510", "511", "926"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=743,
       fonte="MOC 7.0 Anexo I E10/E12/E14 (NT 2015.002, 2019.001)")
def destinatario_endereco(ctx: ContextoRegra):
    d = ctx.doc
    end = _el(ctx, "n:dest/n:enderDest")
    exigir(end)
    uf, cmun, pais = _t(end, "UF"), _t(end, "cMun"), _t(end, "cPais")
    id_dest, est = d.texto("n:ide/n:idDest"), _t(_el(ctx, "n:dest"), "idEstrangeiro")
    if uf and cmun:
        if uf == "EX":
            if cmun != "9999999":
                yield ctx.achado_rejeicao("509", end.find("{*}cMun"))
        elif not ctx.tabelas.municipio_existe(cmun):
            yield ctx.achado_rejeicao("274", end.find("{*}cMun"))
        else:
            cuf = ctx.tabelas.uf_para_cuf(uf)
            if cuf and cmun[:2] != cuf:
                yield ctx.achado_rejeicao("275", end.find("{*}cMun"))
    if id_dest == "3" and uf and uf != "EX":
        yield ctx.achado_rejeicao("727", end.find("{*}UF"))
    if id_dest == "3" and (pais is None or pais.lstrip("0") == "1058"):
        yield ctx.achado_rejeicao("510", end.find("{*}cPais") if pais else end)
    if id_dest not in (None, "3") and pais and pais.lstrip("0") != "1058" and not est:
        yield ctx.achado_rejeicao("511", end.find("{*}cPais"))
    if uf == "EX" and pais and pais.lstrip("0") == "1058":
        yield ctx.achado_rejeicao("926", end.find("{*}cPais"))


@regra(id="NFE-PART-DEST-IE", codigo_rejeicao=None,
       codigos=("720", "721", "728", "791", "792", "789", "790", "729", "730", "696", "772", "773", "787", "788", "598"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=744,
       fonte="MOC 7.0 Anexo I E01..E18 (NT 2011/002, 2015.002, 2015.003)")
def destinatario_indicadores(ctx: ContextoRegra):
    d = ctx.doc
    dest = _el(ctx, "n:dest")
    modelo = d.info.modelo
    id_dest, ind_final, tp_nf, pres = (d.texto(f"n:ide/n:{t}") for t in ("idDest", "indFinal", "tpNF", "indPres"))
    if dest is None:
        if modelo == 65 and pres == "4":
            yield ctx.achado_rejeicao("787", _el(ctx, "n:ide/n:indPres"))
        return
    ind, ie, uf_dest = _t(dest, "indIEDest"), _t(dest, "IE"), _t(dest.find("{*}enderDest"), "UF")
    if modelo == 55:
        if id_dest == "3" and dest.find("{*}idEstrangeiro") is None:
            yield ctx.achado_rejeicao("720", dest)
        if id_dest not in (None, "3") and _t(dest, "idEstrangeiro") and ind_final != "1":
            yield ctx.achado_rejeicao("721", dest.find("{*}idEstrangeiro"))
        if ind == "1" and not ie:
            yield ctx.achado_rejeicao("728", dest.find("{*}indIEDest"))
        if ind == "2" and ie:
            yield ctx.achado_rejeicao("791", dest.find("{*}IE"))
        if ie and uf_dest == "EX":
            yield ctx.achado_rejeicao("792", dest.find("{*}IE"))
        if id_dest == "3" and ind not in (None, "9"):
            yield ctx.achado_rejeicao("790", dest.find("{*}indIEDest"))
        if ind == "9" and ind_final == "0" and tp_nf == "1" and id_dest != "3":
            yield ctx.achado_rejeicao("696", dest.find("{*}indIEDest"))
        uf_emit = d.texto("n:emit/n:enderEmit/n:UF")
        if tp_nf == "1" and uf_dest and uf_emit:
            if id_dest == "2" and uf_dest == uf_emit and d.texto("n:emit/n:CNPJ") != _t(dest, "CNPJ"):
                yield ctx.achado_rejeicao("772", dest.find("{*}enderDest/{*}UF"))
            if id_dest == "1" and ind_final != "1" and uf_dest != uf_emit:
                yield ctx.achado_rejeicao("773", dest.find("{*}enderDest/{*}UF"))
    else:
        if ind not in (None, "9"):
            yield ctx.achado_rejeicao("789", dest.find("{*}indIEDest"))
        if id_dest == "3" and ie:
            yield ctx.achado_rejeicao("729", dest.find("{*}IE"))
        if dest.find("{*}ISUF") is not None:
            yield ctx.achado_rejeicao("730", dest.find("{*}ISUF"))
        if pres == "4" and dest.find("{*}enderDest") is None:
            yield ctx.achado_rejeicao("788", dest)
    if d.info.dh_emi is not None and d.texto("n:ide/n:tpAmb") == "2":
        nome = _t(dest, "xNome")
        if nome is not None and nome != _HOMOLOG:
            yield ctx.achado_rejeicao("598", dest.find("{*}xNome"))


# --- locais de retirada/entrega e autXML --------------------------------------------------------
def _local(ctx: ContextoRegra, tag: str, cod_cnpj: str, cod_cpf: str, cod_mun_inex: str, cod_mun_uf: str,
           cod_ex: str):
    loc = _el(ctx, f"n:{tag}")
    exigir(loc)
    cnpj, cpf, uf, cmun = _t(loc, "CNPJ"), _t(loc, "CPF"), _t(loc, "UF"), _t(loc, "cMun")
    if cnpj and not cnpj_valido(cnpj):
        yield ctx.achado_rejeicao(cod_cnpj, loc.find("{*}CNPJ"))
    if cpf and not cpf_valido(cpf):
        yield ctx.achado_rejeicao(cod_cpf, loc.find("{*}CPF"))
    if uf and cmun:
        if uf == "EX":
            if cmun != "9999999":
                yield ctx.achado_rejeicao(cod_ex, loc.find("{*}cMun"))
        elif not ctx.tabelas.municipio_existe(cmun):
            yield ctx.achado_rejeicao(cod_mun_inex, loc.find("{*}cMun"))
        else:
            cuf = ctx.tabelas.uf_para_cuf(uf)
            if cuf and cmun[:2] != cuf:
                yield ctx.achado_rejeicao(cod_mun_uf, loc.find("{*}cMun"))


@regra(id="NFE-PART-RETIRADA", codigo_rejeicao=None, codigos=("512", "540", "276", "277", "513"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=745, fonte="MOC 7.0 Anexo I F02/F02a/F07 (NT 2012/003, 2015.002)")
def local_retirada(ctx: ContextoRegra):
    yield from _local(ctx, "retirada", "512", "540", "276", "277", "513")


@regra(id="NFE-PART-ENTREGA", codigo_rejeicao=None, codigos=("514", "541", "278", "279", "515"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=746, fonte="MOC 7.0 Anexo I G02/G02a/G07 (NT 2012/003, 2015.002)")
def local_entrega(ctx: ContextoRegra):
    yield from _local(ctx, "entrega", "514", "541", "278", "279", "515")


@regra(id="NFE-PART-AUTXML", codigo_rejeicao=None, codigos=("323", "324", "325", "326"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=747, fonte="MOC 7.0 Anexo I GA02/GA03 (NT 2012/003)")
def autxml(ctx: ContextoRegra):
    dest_cnpj, dest_cpf = ctx.doc.texto("n:dest/n:CNPJ"), ctx.doc.texto("n:dest/n:CPF")
    for a in ctx.doc.todos("n:autXML"):
        cnpj, cpf = _t(a, "CNPJ"), _t(a, "CPF")
        if cnpj:
            if not cnpj_valido(cnpj):
                yield ctx.achado_rejeicao("323", a.find("{*}CNPJ"))
            elif cnpj == dest_cnpj:
                yield ctx.achado_rejeicao("324", a.find("{*}CNPJ"))
        if cpf:
            if not cpf_valido(cpf):
                yield ctx.achado_rejeicao("325", a.find("{*}CPF"))
            elif cpf == dest_cpf:
                yield ctx.achado_rejeicao("326", a.find("{*}CPF"))

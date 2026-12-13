"""Reforma Tributária: identificação adicional, contranota de produtor, DPI e bem móvel usado (NT 2025.002 v1.61)."""
from __future__ import annotations

from datetime import date

from lxml import etree

from ...core.digitos import cnpj_valido, cpf_valido, dv_chave
from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS, _55, _65 = {"nfe"}, {55, 65}, {55}, {65}
_VIG = (date(2025, 1, 1), None)
_FONTE = "NT 2025.002 v1.61 (RTC)"
_AREA_INCENTIVADA = {
    "1302603", "1303569", "1301902",  # ZFM
    "1304062", "1600303", "1600600", "1100106", "1400100", "1400159", "1200104", "1200252", "1200203",  # ALC
}


def _t(el: etree._Element | None, tag: str) -> str | None:
    x = el.find(f"{{*}}{tag}") if el is not None else None
    return x.text.strip() if x is not None and x.text and x.text.strip() else None


def _el(ctx: ContextoRegra, caminho: str):
    r = ctx.doc.todos(caminho)
    return r[0] if r else None


def _adicional(ctx: ContextoRegra, parte: str, c_cpf_ind: str, c_cpf_inv: str, c_cnpj_ind: str, c_cnpj_inv: str):
    p = _el(ctx, f"n:{parte}")
    g = p.find("{*}gIdentificacaoAdicional") if p is not None else None
    exigir(g)
    cpf_a, cnpj_a = g.find("{*}CPFAdicional"), g.find("{*}CNPJAdicional")
    if _t(p, "CPF") and cpf_a is not None:
        yield ctx.achado_rejeicao(c_cpf_ind, cpf_a)
    if cpf_a is not None and (cpf_a.text or "").strip() and not cpf_valido(cpf_a.text.strip()):
        yield ctx.achado_rejeicao(c_cpf_inv, cpf_a)
    if _t(p, "CNPJ") and cnpj_a is not None:
        yield ctx.achado_rejeicao(c_cnpj_ind, cnpj_a)
    if cnpj_a is not None and (cnpj_a.text or "").strip() and not cnpj_valido(cnpj_a.text.strip()):
        yield ctx.achado_rejeicao(c_cnpj_inv, cnpj_a)


@regra(id="NFE-RTC-ADIC-EMIT", codigo_rejeicao=None, codigos=("1291", "1292", "1293", "1294"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=820, fonte=_FONTE + " C24/C25")
def adicional_emitente(ctx: ContextoRegra):
    yield from _adicional(ctx, "emit", "1291", "1292", "1293", "1294")


@regra(id="NFE-RTC-ADIC-DEST", codigo_rejeicao=None, codigos=("1299", "1300", "1301", "1302"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=821, fonte=_FONTE + " E22/E23")
def adicional_destinatario(ctx: ContextoRegra):
    yield from _adicional(ctx, "dest", "1299", "1300", "1301", "1302")


@regra(id="NFE-RTC-EMIT-AREA", codigo_rejeicao="1185", documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=822,
       fonte=_FONTE + " C24-10: ISUFEmit só para municípios da ZFM/ALC")
def emitente_suframa_municipio(ctx: ContextoRegra):
    exigir(_el(ctx, "n:emit/n:ISUFEmit"))
    cmun = exigir(ctx.doc.texto("n:emit/n:enderEmit/n:cMun"))
    if cmun not in _AREA_INCENTIVADA:
        yield ctx.achado_rejeicao("1185", _el(ctx, "n:emit/n:enderEmit/n:cMun"))


@regra(id="NFE-RTC-CONTRANOTA", codigo_rejeicao=None, codigos=("1295", "1296"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=823, fonte=_FONTE + " C26/C27")
def contranota_produtor(ctx: ContextoRegra):
    g = _el(ctx, "n:emit/n:gContranotaPR")
    exigir(g)
    if ctx.doc.info.modelo == 65:
        yield ctx.achado_rejeicao("1295", g)
    elif ctx.doc.texto("n:ide/n:tpNF") != "0" or ctx.doc.texto("n:ide/n:finNFe") != "1":
        yield ctx.achado_rejeicao("1296", g)


@regra(id="NFE-RTC-DPI-BEM-USADO", codigo_rejeicao=None, codigos=("1303", "1304", "1305", "1306"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=824, fonte=_FONTE + " I07-10..I17c-10")
def dpi_e_bem_usado(ctx: ContextoRegra):
    modelo = ctx.doc.info.modelo
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        item = det.get("nItem") or n
        prod = det.find("{*}prod")
        dpi = prod.find("{*}nDPI") if prod is not None else None
        if dpi is not None:
            if modelo == 65:
                yield ctx.achado_rejeicao("1303", dpi, nItem=item)
            v = (dpi.text or "").strip()
            if len(v) == 15 and v.isdigit() and dv_chave(v[:14]) != int(v[14]):
                yield ctx.achado_rejeicao("1304", dpi, nItem=item)
            if det.find("{*}imposto/{*}II") is None:
                yield ctx.achado_rejeicao("1305", dpi, nItem=item)
        usado = prod.find("{*}indBemMovelUsado") if prod is not None else None
        if usado is not None and modelo == 65:
            yield ctx.achado_rejeicao("1306", usado, nItem=item)

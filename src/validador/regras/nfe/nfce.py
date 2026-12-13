"""NFC-e e itens afins: QR-Code (NT 2025.001), limite sem destinatário, intermediador e total IBS/CBS."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from urllib.parse import parse_qs, urlparse

from lxml import etree

from ...core.digitos import cnpj_valido
from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS, _55, _65 = {"nfe"}, {55, 65}, {55}, {65}
_VIG = (date(2016, 4, 1), None)
_LIMITE = Decimal("10000.00")


def _t(el: etree._Element | None, tag: str) -> str | None:
    x = el.find(f"{{*}}{tag}") if el is not None else None
    return x.text.strip() if x is not None and x.text and x.text.strip() else None


def _supl(ctx: ContextoRegra):
    return ctx.doc.info.elemento_doc.find("{*}infNFeSupl")


def _qr_params(url: str) -> tuple[str, list[str]]:
    """('p', [chave, versao, tpAmb, ...]) para o leiaute v2/v3; ('q', [...]) para o v1 (nVersao=100)."""
    q = urlparse(url).query
    if q.startswith("p="):
        return "p", q[2:].split("|")
    return "q", [url]


@regra(id="NFE-NFCE-QRCODE", codigo_rejeicao=None, codigos=("393", "394", "396", "397", "398", "444", "445", "474", "903"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=790,
       fonte="MOC 7.0 Anexo I ZX01/ZX02; NT 2025.001 v1.03 (QR-Code v3)")
def qrcode(ctx: ContextoRegra):
    d = ctx.doc
    supl = _supl(ctx)
    if d.info.modelo == 55:
        if supl is not None:
            yield ctx.achado_rejeicao("393", supl)
        return
    qr = supl.find("{*}qrCode") if supl is not None else None
    url = (qr.text or "").strip() if qr is not None else ""
    if not url:
        yield ctx.achado_rejeicao("394", supl if supl is not None else d.info.elemento_inf)
        return
    tp_emis, tp_amb = d.texto("n:ide/n:tpEmis"), d.texto("n:ide/n:tpAmb")
    forma, params = _qr_params(url)
    if forma == "q":  # leiaute v1 (nVersao=100), válido só até 30/09/2018
        qs = parse_qs(urlparse(url).query)
        if qs.get("nVersao", [""])[0] == "100" and d.info.dh_emi and d.info.dh_emi.date() > date(2018, 9, 30):
            yield ctx.achado_rejeicao("903", qr)
        ch = qs.get("chNFe", [""])[0]
        if not ch:
            yield ctx.achado_rejeicao("396", qr)
        elif ch != d.info.chave:
            yield ctx.achado_rejeicao("397", qr)
        return
    if len(params) < 3 or not params[0]:
        yield ctx.achado_rejeicao("396", qr)
        return
    chave, versao, amb = params[0], params[1], params[2]
    if chave != d.info.chave:
        yield ctx.achado_rejeicao("397", qr)
    if versao not in ("2", "3"):
        yield ctx.achado_rejeicao("398", qr)
    if amb != tp_amb:
        yield ctx.achado_rejeicao("397", qr)
    if versao == "2" and d.texto("n:emit/n:CPF"):
        yield ctx.achado_rejeicao("444", qr)
    if versao == "3":
        contingencia = tp_emis == "9"
        if contingencia and not (len(params) >= 8 and params[-1]):
            yield ctx.achado_rejeicao("474", qr)
        elif not contingencia and len(params) > 3:
            yield ctx.achado_rejeicao("445", qr)


@regra(id="NFE-NFCE-SEM-DEST", codigo_rejeicao=None, codigos=("750", "751", "752"), documentos=_DOCS, modelos=_65,
       vigencia=(date(2015, 1, 1), None), ordem=791, fonte="MOC 7.0 Anexo I W16-40/50/60 (NT 2015.002)")
def nfce_acima_do_limite(ctx: ContextoRegra):
    vnf = ctx.doc.decimal("n:total/n:ICMSTot/n:vNF")
    exigir(vnf)
    if vnf <= _LIMITE:
        return
    dest = ctx.doc.todos("n:dest")
    d = dest[0] if dest else None
    if d is None or not (_t(d, "CNPJ") or _t(d, "CPF") or d.find("{*}idEstrangeiro") is not None):
        yield ctx.achado_rejeicao("750", d if d is not None else ctx.doc.todos("n:total/n:ICMSTot/n:vNF")[0])
    if d is None or _t(d, "xNome") is None:
        yield ctx.achado_rejeicao("751", d if d is not None else ctx.doc.todos("n:total/n:ICMSTot/n:vNF")[0])
    if d is None or d.find("{*}enderDest") is None:
        yield ctx.achado_rejeicao("752", d if d is not None else ctx.doc.todos("n:total/n:ICMSTot/n:vNF")[0])


@regra(id="NFE-INTERMEDIADOR", codigo_rejeicao=None, codigos=("438", "439", "440"), documentos=_DOCS, modelos=_55,
       vigencia=(date(2021, 9, 1), None), ordem=792, fonte="MOC 7.0 Anexo I YB01/YB02 (NT 2020.006)")
def intermediador(ctx: ContextoRegra):
    ind = ctx.doc.texto("n:ide/n:indIntermed")
    exigir(ind)
    info = ctx.doc.todos("n:infIntermed")
    if ind == "1" and not info:
        yield ctx.achado_rejeicao("438", ctx.doc.todos("n:ide/n:indIntermed")[0])
    elif ind != "1" and info:
        yield ctx.achado_rejeicao("439", info[0])
    for i in info:
        cnpj = _t(i, "CNPJ")
        if cnpj and not cnpj_valido(cnpj):
            yield ctx.achado_rejeicao("440", i.find("{*}CNPJ"))


@regra(id="NFE-RTC-VNFTOT", codigo_rejeicao=None, codigos=("1004", "1094"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=(date(2027, 4, 26), None), ordem=793,
       fonte="NT 2025.002 v1.61 W60-05/W60-10 (homologação 29/03/2027, produção 26/04/2027)")
def vnftot(ctx: ContextoRegra):
    tot = ctx.doc.todos("n:total/n:IBSCBSTot")
    exigir(tot or None)
    vnf = ctx.doc.todos("n:total/n:vNFTot")
    if not vnf:
        yield ctx.achado_rejeicao("1004", tot[0])
        return
    try:
        soma = sum((Decimal(x.text.strip()) for x in ctx.doc.todos("n:det/n:vItem") if x.text), Decimal("0"))
        if Decimal(vnf[0].text.strip()) != soma:
            yield ctx.achado_rejeicao("1094", vnf[0])
    except InvalidOperation:
        return

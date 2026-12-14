"""Regras do ICMS dos itens (grupo N e NA): CST/CSOSN × CRT, cálculos e grupos incompatíveis."""
from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from lxml import etree

from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS, _55, _65 = {"nfe"}, {55, 65}, {55}, {65}
_VIG = (date(2010, 1, 1), None)
_TOL = Decimal("0.01")
_ZERO = Decimal("0")
_CFOP_NFCE = {"5101", "5102", "5103", "5104", "5115"}
_CFOP_NFCE_ST = {"5405", "5656", "5667"}


def _nome(el: etree._Element) -> str:
    return el.tag.rsplit("}", 1)[-1]


def _d(el: etree._Element | None, tag: str) -> Decimal | None:
    if el is None:
        return None
    x = el.find(f"{{*}}{tag}")
    if x is None or not (x.text or "").strip():
        return None
    try:
        return Decimal(x.text.strip())
    except InvalidOperation:
        return None


def _t(el: etree._Element | None, tag: str) -> str | None:
    x = el.find(f"{{*}}{tag}") if el is not None else None
    return (x.text or "").strip() if x is not None and x.text else None


def _grupos(ctx: ContextoRegra):
    """(nItem, det, grupo de tributação do ICMS) de cada item que tem ICMS."""
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        icms = det.find("{*}imposto/{*}ICMS")
        grupo = next((c for c in icms if isinstance(c.tag, str)), None) if icms is not None else None  # sem comentários/PIs
        if grupo is not None:
            yield det.get("nItem") or n, det, grupo


def _cfop(det: etree._Element) -> str:
    return _t(det.find("{*}prod"), "CFOP") or ""


def _arred(v: Decimal) -> Decimal:
    return v.quantize(Decimal("0.01"), ROUND_HALF_UP)


# --- CRT × CST/CSOSN ----------------------------------------------------------------------------
@regra(id="NFE-ICMS-CRT", codigo_rejeicao=None, codigos=("590", "591"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=730, fonte="MOC 7.0 Anexo I N12-20/N12a-10 (NT 2010/010)")
def crt_x_cst(ctx: ContextoRegra):
    crt = exigir(ctx.doc.texto("n:emit/n:CRT"))
    for n, _det, g in _grupos(ctx):
        sn = _nome(g).startswith("ICMSSN")
        # CRT 4 (MEI) também usa CSOSN; o MOC 7.0 só cita CRT=1, estendido por semântica
        if crt in ("1", "4") and not sn:
            yield ctx.achado_rejeicao("590", g, nItem=n)
        elif crt not in ("1", "4") and sn:
            yield ctx.achado_rejeicao("591", g, nItem=n)


# --- cálculos -----------------------------------------------------------------------------------
@regra(id="NFE-ICMS-VALOR", codigo_rejeicao="528", documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG,
       ordem=731, fonte="MOC 7.0 Anexo I N17-20 (NT 2010/010)")
def valor_icms(ctx: ContextoRegra):
    if ctx.doc.texto("n:ide/n:finNFe") != "1":
        return
    for n, _det, g in _grupos(ctx):
        if _nome(g) not in ("ICMS00", "ICMS10", "ICMS20", "ICMS70"):
            continue
        vbc, p, v = _d(g, "vBC"), _d(g, "pICMS"), _d(g, "vICMS")
        if None in (vbc, p, v):
            continue
        esperado = _arred(vbc * p / 100)
        if abs(v - esperado) > _TOL:
            yield ctx.achado_rejeicao("528", g.find("{*}vICMS"), nItem=n,
                                      detalhe=f"vICMS={v}, calculado {esperado}")


@regra(id="NFE-ICMS-DIFERIMENTO", codigo_rejeicao=None, codigos=("351", "352", "353"), documentos=_DOCS,
       modelos=_55, vigencia=_VIG, ordem=732, fonte="MOC 7.0 Anexo I N16a-10/N16c-10/N17-10 (CST 51)")
def cst51(ctx: ContextoRegra):
    for n, _det, g in _grupos(ctx):
        if _nome(g) != "ICMS51":
            continue
        z = lambda tag: _d(g, tag) or _ZERO  # noqa: E731
        op = _d(g, "vICMSOp")
        if op is not None:
            esperado = _arred(z("vBC") * z("pICMS") / 100)
            if abs(op - esperado) > _TOL:
                yield ctx.achado_rejeicao("351", g.find("{*}vICMSOp"), nItem=n,
                                          detalhe=f"vICMSOp={op}, calculado {esperado}")
        dif = _d(g, "vICMSDif")
        if dif is not None:
            esperado = _arred(z("vICMSOp") * z("pDif") / 100)
            if abs(dif - esperado) > _TOL:
                yield ctx.achado_rejeicao("352", g.find("{*}vICMSDif"), nItem=n,
                                          detalhe=f"vICMSDif={dif}, calculado {esperado}")
        v = _d(g, "vICMS")
        if v is not None and dif is not None:  # exceção: não se aplica se vICMSDif e vICMS ausentes
            esperado = z("vICMSOp") - z("vICMSDif")
            if abs(v - esperado) > _TOL:
                yield ctx.achado_rejeicao("353", g.find("{*}vICMS"), nItem=n,
                                          detalhe=f"vICMS={v}, esperado {esperado}")


# --- exportação, desoneração, ST ----------------------------------------------------------------
@regra(id="NFE-ICMS-EXPORTACAO", codigo_rejeicao="527", documentos=_DOCS, modelos=_55, vigencia=_VIG,
       ordem=733, fonte="MOC 7.0 Anexo I N12-10 (NT 2010/010)")
def exportacao(ctx: ContextoRegra):
    if ctx.doc.texto("n:ide/n:finNFe") == "4":
        return
    for n, det, g in _grupos(ctx):
        if not _cfop(det).startswith("7"):
            continue
        nome = _nome(g)
        csosn, cst = _t(g, "CSOSN"), _t(g, "CST")
        if (nome.startswith("ICMSSN") and csosn != "300") or (not nome.startswith("ICMSSN") and cst != "41"):
            yield ctx.achado_rejeicao("527", g, nItem=n)


@regra(id="NFE-ICMS-DESONERACAO", codigo_rejeicao=None, codigos=("625", "627"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=734, fonte="MOC 7.0 Anexo I N28-10/N28-30 (NT 2011/004)")
def desoneracao(ctx: ContextoRegra):
    for n, det, g in _grupos(ctx):
        mot = _t(g, "motDesICMS")
        if mot is None:
            continue
        v = _d(g, "vICMSDeson")
        if v is None or v <= 0:
            yield ctx.achado_rejeicao("627", g.find("{*}motDesICMS"), nItem=n)
        if mot == "7" and not _cfop(det).startswith(("1", "2")) and not ctx.doc.texto("n:dest/n:ISUF"):
            yield ctx.achado_rejeicao("625", g.find("{*}motDesICMS"), nItem=n)


@regra(id="NFE-ICMS-MVAST", codigo_rejeicao=None, codigos=("932", "933"), documentos=_DOCS, modelos=_55,
       vigencia=_VIG, ordem=735, fonte="MOC 7.0 Anexo I N18-10/N18-20 (regra opcional a critério da UF)")
def mva_st(ctx: ContextoRegra):
    for n, _det, g in _grupos(ctx):
        mod = _t(g, "modBCST")
        if mod is None:
            continue
        mva = g.find("{*}pMVAST")
        if mod == "4" and mva is None:
            yield ctx.achado_rejeicao("932", g.find("{*}modBCST"), nItem=n)
        elif mod != "4" and mva is not None:
            yield ctx.achado_rejeicao("933", mva, nItem=n)


@regra(id="NFE-ICMS-FCP-ZERO", codigo_rejeicao=None, codigos=("880", "881"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=736, fonte="MOC 7.0 Anexo I N17b-10/N23b-10 (NT 2016.002)")
def fcp_zerado(ctx: ContextoRegra):
    for n, _det, g in _grupos(ctx):
        p = _d(g, "pFCP")
        if p is not None and p == 0:
            yield ctx.achado_rejeicao("880", g.find("{*}pFCP"), nItem=n)
        ps = _d(g, "pFCPST")
        if ps is not None and ps == 0 and ctx.doc.info.modelo == 55:
            yield ctx.achado_rejeicao("881", g.find("{*}pFCPST"), nItem=n)


# --- ICMS para a UF de destino (NA) -------------------------------------------------------------
@regra(id="NFE-ICMS-UFDEST", codigo_rejeicao=None, codigos=("694", "695"), documentos=_DOCS, modelos=_55,
       vigencia=_VIG, ordem=737, fonte="MOC 7.0 Anexo I NA01-20/NA01-30 (NT 2015.003)")
def icms_uf_destino(ctx: ContextoRegra):
    d = ctx.doc.texto
    id_dest, ind_final, ind_ie = d("n:ide/n:idDest"), d("n:ide/n:indFinal"), d("n:dest/n:indIEDest")
    exigir(ind_ie)
    fin = d("n:ide/n:finNFe")
    interestadual_cf_nc = id_dest == "2" and ind_final == "1" and ind_ie == "9"
    for n, det, g in _grupos(ctx):
        servico = det.find("{*}imposto/{*}ISSQN") is not None
        uf = det.find("{*}imposto/{*}ICMSUFDest")
        if uf is None:
            if interestadual_cf_nc and not servico and fin != "4" and _nome(g) != "ICMSPart":
                yield ctx.achado_rejeicao("694", det.find("{*}imposto"), nItem=n)
        elif not interestadual_cf_nc or servico:
            yield ctx.achado_rejeicao("695", uf, nItem=n)


# --- NFC-e --------------------------------------------------------------------------------------
@regra(id="NFE-ICMS-NFCE", codigo_rejeicao=None, codigos=("381", "382", "383", "385", "386", "740", "741", "766", "807"),
       documentos=_DOCS, modelos=_65, vigencia=_VIG, ordem=738,
       fonte="MOC 7.0 Anexo I N12-30..N12a-40, NA01-10 (NT 2015.002/2015.003)")
def icms_nfce(ctx: ContextoRegra):
    for n, det, g in _grupos(ctx):
        nome, cfop = _nome(g), _cfop(det)
        cst, csosn = _t(g, "CST"), _t(g, "CSOSN")
        if nome == "ICMS90" and g.find("{*}modBCST") is not None:
            yield ctx.achado_rejeicao("381", g, nItem=n)
        if nome == "ICMSSN900" and g.find("{*}modBCST") is not None:
            yield ctx.achado_rejeicao("385", g, nItem=n)
        if cst in ("00", "20", "40", "41", "90") and cfop not in _CFOP_NFCE:
            yield ctx.achado_rejeicao("382", g, nItem=n)
        if cst == "60" and cfop not in _CFOP_NFCE_ST:
            yield ctx.achado_rejeicao("382", g, nItem=n)
        if csosn in ("102", "103", "300", "400", "900") and cfop not in _CFOP_NFCE:
            yield ctx.achado_rejeicao("386", g, nItem=n)
        if csosn == "500" and cfop not in _CFOP_NFCE_ST:
            yield ctx.achado_rejeicao("386", g, nItem=n)
        if cst is not None and cst not in ("00", "20", "40", "41", "60", "90"):  # 90 aceito (critério da UF, N12-30)
            yield ctx.achado_rejeicao("766", g, nItem=n)
        if csosn is not None and csosn not in ("102", "103", "300", "400", "500", "900"):
            yield ctx.achado_rejeicao("383", g, nItem=n)  # 900 aceito (critério da UF, MOC N12a-20)
        if nome == "ICMSST":
            yield ctx.achado_rejeicao("740", g, nItem=n)
        if nome == "ICMSPart":
            yield ctx.achado_rejeicao("741", g, nItem=n)
        if det.find("{*}imposto/{*}ICMSUFDest") is not None:
            yield ctx.achado_rejeicao("807", det.find("{*}imposto/{*}ICMSUFDest"), nItem=n)

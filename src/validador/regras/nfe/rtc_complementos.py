"""Reforma Tributária: valor líquido (NT 2026.008), total de estorno de crédito, grupos proibidos na NFC-e e
repetição do tipo de crédito presumido ZFM (NT 2025.002 v1.61, I11c, W01a, W59f/g, BB01, NB01, UB133)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from ..motor import ContextoRegra, ValorIlegivel, exigir, parcela, regra, tipo_nf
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
        soma = sum((parcela(p.find("{*}vProdLiq")) for _, p in liq), _ZERO)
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
        try:
            soma = sum((parcela(e.find("{*}" + campo)) for e in itens if e is not None), _ZERO)
        except ValorIlegivel:
            continue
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


@regra(id="NFE-RTC-TRIB-REGULAR-VALORES", codigo_rejeicao=None, codigos=("1040", "1051", "1068"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=884, fonte=_FONTE + " UB72-10, UB72b-10, UB72d-10")
def valores_do_tributo_regular(ctx: ContextoRegra):
    achou = False
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        g = det.find("{*}imposto/{*}IBSCBS/{*}gIBSCBS")
        reg = g.find("{*}gTribRegular") if g is not None else None
        if reg is None:
            continue
        achou = True
        vbc = _dec(g, "{*}vBC")
        if vbc is None:
            continue
        for cod, pc, vc in (("1040", "pAliqEfetRegIBSUF", "vTribRegIBSUF"), ("1051", "pAliqEfetRegIBSMun", "vTribRegIBSMun"),
                            ("1068", "pAliqEfetRegCBS", "vTribRegCBS")):
            p, v = _dec(reg, "{*}" + pc), _dec(reg, "{*}" + vc)
            if p is not None and v is not None and abs(v - vbc * p / 100) > _TOL:
                yield ctx.achado_rejeicao(cod, reg.find("{*}" + vc), nItem=det.get("nItem") or n)
    exigir(True if achou else None)


@regra(id="NFE-RTC-ALC-ZFM-CBS", codigo_rejeicao=None, codigos=("1190", "1191", "1192", "1218"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=885, fonte=_FONTE + " UB66a-10, UB66a-20, UB66c-10, UB66e-10")
def alc_zfm_cbs(ctx: ContextoRegra):
    achou = False
    tem_isuf_emit = ctx.doc.texto("n:emit/n:ISUFEmit") is not None
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        alc = det.find("{*}imposto/{*}IBSCBS/{*}gIBSCBS/{*}gCBS/{*}gALCZFMCBS")
        if alc is None:
            continue
        achou = True
        nitem = det.get("nItem") or n
        if not tem_isuf_emit:
            yield ctx.achado_rejeicao("1190", alc)
        ncm = (det.findtext("{*}prod/{*}NCM") or "").strip()
        proibido = ncm.startswith(("93", "24", "8703")) or ("2203" <= ncm[:4] <= "2208") \
            or (ncm.startswith("33") and not ("3303" <= ncm[:4] <= "3307"))
        if proibido:
            yield ctx.achado_rejeicao("1191", alc, nItem=nitem)
        proc = (alc.findtext("{*}nProcSuframa") or "").strip()
        if (alc.findtext("{*}tpALCZFMCBS") or "").strip() == "2" and (not proc or set(proc) <= {"0"}):
            yield ctx.achado_rejeicao("1192", alc, nItem=nitem)
        vbc = _dec(det.find("{*}imposto/{*}IBSCBS/{*}gIBSCBS"), "{*}vBC")
        p, v = _dec(alc, "{*}pAliqEfetRegCBS"), _dec(alc, "{*}vTribRegCBS")
        if None not in (vbc, p, v) and abs(v - vbc * p / 100) > _TOL:
            yield ctx.achado_rejeicao("1218", alc.find("{*}vTribRegCBS"), nItem=nitem)
    exigir(True if achou else None)


@regra(id="NFE-RTC-ZFM-CLASSIFICACAO", codigo_rejeicao=None, codigos=("1165", "1166"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=886, fonte=_FONTE + " I05k-10, I05k-20")
def classificacao_zfm_no_item(ctx: ContextoRegra):
    uf = ctx.doc.texto("n:emit/n:enderEmit/n:UF")
    mun = ctx.doc.texto("n:emit/n:enderEmit/n:cMun")
    achou = False
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        tp = det.find("{*}prod/{*}tpCredPresIBSZFM")
        if tp is None:
            continue
        achou = True
        if ctx.doc.info.modelo == 65:
            yield ctx.achado_rejeicao("1165", tp)
        elif uf not in ("AC", "AM", "RO", "RR") and not (uf == "AP" and mun in ("1600303", "1600600")):
            yield ctx.achado_rejeicao("1166", tp, nItem=det.get("nItem") or n)
    exigir(True if achou else None)


@regra(id="NFE-RTC-EXCLUSIVO-IBSCBS", codigo_rejeicao=None, codigos=("157", "158", "161", "162"), documentos=_DOCS,
       modelos=_55, vigencia=_VIG, ordem=887, fonte=_FONTE + " C17-43, C18-50, N01-10, UB12-11 (exclusivas da SVRS)")
def contribuinte_exclusivo_ibscbs(ctx: ContextoRegra):
    emit = next(iter(ctx.doc.todos("n:emit")), None)
    exigir(emit)
    if (emit.findtext("{*}IE") or "").strip():
        return
    if not (emit.findtext("{*}CNPJ") or "").strip():
        yield ctx.achado_rejeicao("157", emit)
    if emit.find("{*}IEST") is not None:
        yield ctx.achado_rejeicao("158", emit.find("{*}IEST"))
    fin = ctx.doc.texto("n:ide/n:finNFe")
    cred_recusa = tipo_nf(ctx.doc, "tpNFCredito") == "3"
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        nitem = det.get("nItem") or n
        imp = det.find("{*}imposto")
        if imp is None:
            continue
        if fin != "4" and not cred_recusa:
            for nome in ("ICMS", "ICMSUFDest"):
                g = imp.find("{*}" + nome)
                if g is not None:
                    yield ctx.achado_rejeicao("161", g, nItem=nitem)
        if imp.find("{*}IBSCBS") is None:
            yield ctx.achado_rejeicao("162", imp, nItem=nitem)


@regra(id="NFE-RTC-CREDPRES-TOTAL", codigo_rejeicao=None, codigos=("1086", "1087"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=888, fonte=_FONTE + " W48-10, W56a-10")
def total_credito_presumido(ctx: ContextoRegra):
    tot = next(iter(ctx.doc.todos("n:total/n:IBSCBSTot")), None)
    exigir(tot)
    for cod, grupo, item in (("1086", "gIBS", "gIBSCredPres"), ("1087", "gCBS", "gCBSCredPres")):
        el = tot.find(f"{{*}}{grupo}/{{*}}vCredPres")
        v = _dec(el.getparent(), "{*}vCredPres") if el is not None else None
        if v is None:
            continue
        soma = sum((parcela(g.find("{*}vCredPres")) for g in
                    (det.find(f"{{*}}imposto/{{*}}IBSCBS/{{*}}gCredPresOper/{{*}}{item}") for det in ctx.doc.todos("n:det"))
                    if g is not None), _ZERO)
        if abs(v - soma) > _TOL:
            yield ctx.achado_rejeicao(cod, el, detalhe=f"informado {v}, soma dos itens {soma}")


@regra(id="NFE-RTC-COMPRA-GOV-TRIB", codigo_rejeicao=None, codigos=("1144",), documentos=_DOCS, modelos=_55,
       vigencia=_VIG, ordem=889, fonte=_FONTE + " UB82a-30")
def trib_compra_gov_sem_grupo(ctx: ContextoRegra):
    if next(iter(ctx.doc.todos("n:ide/n:gCompraGov")), None) is not None:
        return
    achou = False
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        g = next(iter(det.iter("{*}gTribCompraGov")), None)
        if g is not None:
            achou = True
            yield ctx.achado_rejeicao("1144", g, nItem=det.get("nItem") or n)
    exigir(True if achou else None)

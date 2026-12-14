"""Dados dos produtos/itens (grupo I, J, K, L, LA): CFOP × operação, GTIN, NCM, importação, exportação, combustível."""
from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal, InvalidOperation

from lxml import etree

from ...core.achado import Severidade
from ...core.digitos import chave_formato_ok, cnpj_valido
from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS, _55, _65 = {"nfe"}, {55, 65}, {55}, {65}
_VIG = (date(2010, 1, 1), None)
_CFOP_NFCE = {"5101", "5102", "5103", "5104", "5115", "5405", "5656", "5667", "5933"}


def _t(el: etree._Element | None, tag: str) -> str | None:
    x = el.find(f"{{*}}{tag}") if el is not None else None
    return x.text.strip() if x is not None and x.text and x.text.strip() else None


def _d(el: etree._Element | None, tag: str) -> Decimal | None:
    v = _t(el, tag)
    try:
        return Decimal(v) if v is not None else None
    except InvalidOperation:
        return None


def _itens(ctx: ContextoRegra):
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        prod = det.find("{*}prod")
        if prod is not None:
            yield det.get("nItem") or n, det, prod, (_t(prod, "CFOP") or "")


def _gtin_dv_ok(g: str) -> bool:
    if not g.isdigit() or len(g) not in (8, 12, 13, 14):
        return False
    soma = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(reversed(g[:-1])))
    return (10 - soma % 10) % 10 == int(g[-1])


# --- CFOP × operação ----------------------------------------------------------------------------
@regra(id="NFE-PROD-CFOP-OPERACAO", codigo_rejeicao=None, codigos=("731", "732", "733", "520", "523", "725", "374"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=750,
       fonte="MOC 7.0 Anexo I I08-30..I08-150 (NT 2010/004, 2010/007, 2013/005, 2015.002)")
def cfop_x_destino(ctx: ContextoRegra):
    d = ctx.doc
    id_dest, modelo = d.texto("n:ide/n:idDest"), d.info.modelo
    uf_emit = d.texto("n:emit/n:enderEmit/n:UF")
    uf_dest = d.texto("n:dest/n:enderDest/n:UF")
    cnpj_e = d.texto("n:emit/n:CNPJ") or d.texto("n:emit/n:CPF")
    cnpj_d = d.texto("n:dest/n:CNPJ") or d.texto("n:dest/n:CPF")
    for n, det, prod, cfop in _itens(ctx):
        if not cfop:
            continue
        el = prod.find("{*}CFOP")
        uf_cons = _t(prod.find("{*}comb"), "UFCons")
        exterior = cfop[0] in "37"
        if exterior and id_dest != "3" and not (uf_cons == "EX" and cfop[0] == "7") and modelo == 55:
            yield ctx.achado_rejeicao("731", el, nItem=n)
        if cfop[0] in "26" and id_dest != "2" and modelo == 55:
            yield ctx.achado_rejeicao("732", el, nItem=n)
        if cfop[0] in "15" and id_dest != "1" and modelo == 55:
            yield ctx.achado_rejeicao("733", el, nItem=n)
        if modelo == 55 and uf_dest:
            if exterior and uf_dest != "EX" and uf_cons != "EX":
                yield ctx.achado_rejeicao("520", el, nItem=n)
            if (cfop[0] in "26" and uf_dest == uf_emit and cnpj_e != cnpj_d
                    and not (uf_cons and uf_cons != uf_emit)):
                yield ctx.achado_rejeicao("523", el, nItem=n)
        if modelo == 65:
            tem_issqn = det.find("{*}imposto/{*}ISSQN") is not None
            if cfop not in _CFOP_NFCE:
                yield ctx.achado_rejeicao("725", el, nItem=n)
            if cfop == "5933" and not tem_issqn:
                yield ctx.achado_rejeicao("374", el, nItem=n)
            elif cfop != "5933" and tem_issqn:
                yield ctx.achado_rejeicao("374", el, nItem=n)


@regra(id="NFE-PROD-CFOP-IMPORTACAO", codigo_rejeicao=None, codigos=("525", "597", "599"), documentos=_DOCS,
       modelos=_55, vigencia=_VIG, ordem=751, fonte="MOC 7.0 Anexo I I08-110/120/130 (NT 2010/007, 2011/004)")
def cfop_importacao(ctx: ContextoRegra):
    exc_di = {"3201", "3202", "3503", "3553"}
    exc_ipi_ii = {"3201", "3202", "3211", "3503", "3553"}
    for n, det, prod, cfop in _itens(ctx):
        if not cfop.startswith("3"):
            continue
        el = prod.find("{*}CFOP")
        if cfop not in exc_di and prod.find("{*}DI") is None:
            yield ctx.achado_rejeicao("525", el, nItem=n)
        if cfop not in exc_ipi_ii:
            if det.find("{*}imposto/{*}IPI") is None:
                yield ctx.achado_rejeicao("597", el, nItem=n)
            if det.find("{*}imposto/{*}II") is None:
                yield ctx.achado_rejeicao("599", el, nItem=n)


# --- valores e datas ----------------------------------------------------------------------------
@regra(id="NFE-PROD-DESCONTO", codigo_rejeicao="483", documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG,
       ordem=752, fonte="MOC 7.0 Anexo I I17-10 (NT 2015.002)")
def desconto_maior(ctx: ContextoRegra):
    for n, _det, prod, _c in _itens(ctx):
        desc, vp = _d(prod, "vDesc"), _d(prod, "vProd")
        if desc is not None and vp is not None and desc > vp:
            yield ctx.achado_rejeicao("483", prod.find("{*}vDesc"), nItem=n)


@regra(id="NFE-PROD-DATAS", codigo_rejeicao=None, codigos=("870", "877"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=753, fonte="MOC 7.0 Anexo I I83-10/I84-10 (NT 2016.002)")
def datas_rastro(ctx: ContextoRegra):
    emissao = ctx.doc.info.dh_emi
    for n, _det, prod, _c in _itens(ctx):
        for r in prod.findall("{*}rastro"):
            fab, val = _t(r, "dFab"), _t(r, "dVal")
            try:
                dfab = date.fromisoformat(fab) if fab else None
                dval = date.fromisoformat(val) if val else None
            except ValueError:
                continue
            if dfab and dval and dval < dfab:
                yield ctx.achado_rejeicao("870", r.find("{*}dVal"), nItem=n)
            if dfab and emissao and dfab > emissao.date():
                yield ctx.achado_rejeicao("877", r.find("{*}dFab"), nItem=n)


# --- GTIN, NCM, indEscala -----------------------------------------------------------------------
def _brando(achado, autorizada: bool):
    return replace(achado, severidade=Severidade.AVISO) if autorizada else achado


@regra(id="NFE-PROD-GTIN", codigo_rejeicao=None, codigos=("611", "612", "883", "888", "885", "886"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=754, fonte="MOC 7.0 Anexo I I03/I12 (NT 2017.001)")
def gtin(ctx: ContextoRegra):
    # NF-e real autorizada (cStat 100) com cEAN/cEANTrib vazios existe: a SEFAZ aceitou, então vira AVISO
    raiz = ctx.doc.info.elemento_inf.getroottree().getroot()
    autorizada = any((e.text or "").strip() == "100" for e in raiz.iterfind(".//{*}protNFe/{*}infProt/{*}cStat"))
    for n, _det, prod, _c in _itens(ctx):
        ean, trib = prod.find("{*}cEAN"), prod.find("{*}cEANTrib")
        e = (ean.text or "").strip() if ean is not None else None
        t = (trib.text or "").strip() if trib is not None else None
        if ean is not None and e == "":
            yield _brando(ctx.achado_rejeicao("883", ean, nItem=n), autorizada)
        if trib is not None and t == "":
            yield _brando(ctx.achado_rejeicao("888", trib, nItem=n), autorizada)
        if e and e != "SEM GTIN" and not _gtin_dv_ok(e):
            yield ctx.achado_rejeicao("611", ean, nItem=n)
        if t and t != "SEM GTIN" and not _gtin_dv_ok(t):
            yield ctx.achado_rejeicao("612", trib, nItem=n)
        tem_e, tem_t = bool(e) and e != "SEM GTIN", bool(t) and t != "SEM GTIN"
        if tem_e and not tem_t and trib is not None:
            yield ctx.achado_rejeicao("885", trib, nItem=n)
        if tem_t and not tem_e and ean is not None:
            yield ctx.achado_rejeicao("886", ean, nItem=n)


@regra(id="NFE-PROD-NCM", codigo_rejeicao=None, codigos=("777", "471"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=755, fonte="MOC 7.0 Anexo I I05-10/I05-24 (NT 2013/005, 2014/004)")
def ncm(ctx: ContextoRegra):
    fin = ctx.doc.texto("n:ide/n:finNFe")
    for n, det, prod, _c in _itens(ctx):
        v = _t(prod, "NCM")
        if v is None:
            continue
        el = prod.find("{*}NCM")
        if len(v) != 8 and v != "00":
            yield ctx.achado_rejeicao("777", el, nItem=n)
        if v == "00" and fin != "3" and det.find("{*}imposto/{*}ISSQN") is None:
            yield ctx.achado_rejeicao("471", el, nItem=n)


@regra(id="NFE-PROD-NCM-TABELA", codigo_rejeicao=None, codigos=("778",), documentos=_DOCS, modelos=_AMBOS,
       vigencia=(date(2022, 4, 1), None), ordem=757, fonte="MOC 7.0 Anexo I I05-20 (NT 2015.002); tabela MDIC (Res. Gecex 926/2026)")
def ncm_na_tabela(ctx: ContextoRegra):
    # Códigos especiais da RFB para o Registro de Exportação não constam da tabela: só confere fora da exportação.
    for n, _det, prod, _c in _itens(ctx):
        v = _t(prod, "NCM")
        if v and len(v) == 8 and v != "00000000" and v.isdigit() and ctx.doc.texto("n:ide/n:idDest") != "3":
            if not ctx.tabelas.ncm_existe(v):
                yield ctx.achado_rejeicao("778", prod.find("{*}NCM"), nItem=n)


_CFOP_EXPORTACAO = {"1501", "2501", "5501", "5502", "5504", "5505", "6501", "6502", "6504", "6505"}


@regra(id="NFE-PROD-UTRIB-EXPORTACAO", codigo_rejeicao=None, codigos=("817",), documentos=_DOCS, modelos={55},
       vigencia=_VIG, ordem=758, fonte="MOC 7.0 Anexo I I14-10 (NT 2016.001); tabela NCM x uTrib do Comércio Exterior (vig. 01/10/2021)")
def utrib_exportacao(ctx: ContextoRegra):
    exportacao = ctx.doc.texto("n:ide/n:tpNF") == "1" and ctx.doc.texto("n:ide/n:idDest") == "3"
    for n, _det, prod, _c in _itens(ctx):
        if not (exportacao or _t(prod, "CFOP") in _CFOP_EXPORTACAO):
            continue
        ncm, u = _t(prod, "NCM"), _t(prod, "uTrib")
        esperada = ctx.tabelas.utrib_exportacao(ncm) if ncm else None
        if esperada and u and u.upper() != esperada:
            yield ctx.achado_rejeicao("817", prod.find("{*}uTrib"), nItem=n)


@regra(id="NFE-PROD-ESCALA", codigo_rejeicao=None, codigos=("879", "489"), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG, ordem=756, fonte="MOC 7.0 Anexo I I05e-10/I05e-20 (NT 2016.002)")
def escala(ctx: ContextoRegra):
    for n, _det, prod, _c in _itens(ctx):
        cnpj = _t(prod, "CNPJFab")
        if _t(prod, "indEscala") == "N" and cnpj is None:
            yield ctx.achado_rejeicao("879", prod.find("{*}indEscala"), nItem=n)
        if cnpj and not cnpj_valido(cnpj):
            yield ctx.achado_rejeicao("489", prod.find("{*}CNPJFab"), nItem=n)


# --- importação / exportação --------------------------------------------------------------------
@regra(id="NFE-PROD-IMPORTACAO", codigo_rejeicao=None, codigos=("330", "331", "332", "333", "334"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=757, fonte="MOC 7.0 Anexo I I23b..I29a (NT 2013/005)")
def importacao(ctx: ContextoRegra):
    for n, _det, prod, cfop in _itens(ctx):
        for di in prod.findall("{*}DI"):
            if _t(di, "tpViaTransp") == "1" and _t(di, "vAFRMM") is None:
                yield ctx.achado_rejeicao("330", di.find("{*}tpViaTransp"), nItem=n)
            if _t(di, "tpIntermedio") in ("2", "3"):
                cnpj = _t(di, "CNPJ") or _t(di, "CPF")
                if cnpj is None:
                    yield ctx.achado_rejeicao("331", di.find("{*}tpIntermedio"), nItem=n)
                elif di.find("{*}CNPJ") is not None and not cnpj_valido(cnpj):
                    yield ctx.achado_rejeicao("332", di.find("{*}CNPJ"), nItem=n)
                if _t(di, "UFTerceiro") is None:
                    yield ctx.achado_rejeicao("333", di.find("{*}tpIntermedio"), nItem=n)
            if cfop in ("3127", "3211"):
                for adi in di.findall("{*}adi"):
                    if _t(adi, "nDraw") is None:
                        yield ctx.achado_rejeicao("334", adi, nItem=n)


@regra(id="NFE-PROD-EXPORTACAO", codigo_rejeicao=None, codigos=("336", "338", "340", "342", "343", "346"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=758, fonte="MOC 7.0 Anexo I I50..I55 (NT 2013/005, 2015.002)")
def exportacao(ctx: ContextoRegra):
    from ...core.digitos import dv_chave
    id_dest, comp = ctx.doc.texto("n:ide/n:idDest"), ctx.doc.texto("n:ide/n:finNFe") == "2"
    for n, _det, prod, cfop in _itens(ctx):
        exps = prod.findall("{*}detExport")
        if exps and id_dest != "3":
            yield ctx.achado_rejeicao("336", exps[0], nItem=n)
        if cfop in ("7127", "7211") and not any(_t(e, "nDraw") for e in exps):
            yield ctx.achado_rejeicao("338", prod.find("{*}CFOP"), nItem=n)
        if cfop in ("3503", "7501") and not comp and not any(e.find("{*}exportInd") is not None for e in exps):
            yield ctx.achado_rejeicao("340", prod.find("{*}CFOP"), nItem=n)
        soma, tem = Decimal("0"), False
        for e in exps:
            ind = e.find("{*}exportInd")
            if ind is None:
                continue
            tem = True
            ch = _t(ind, "chNFe")
            if chave_formato_ok(ch):
                if dv_chave(ch[:43]) != int(ch[43]):
                    yield ctx.achado_rejeicao("342", ind.find("{*}chNFe"), nItem=n)
                if ch[20:22] != "55":
                    yield ctx.achado_rejeicao("343", ind.find("{*}chNFe"), nItem=n)
            soma += _d(ind, "qExport") or Decimal("0")
        qcom = _d(prod, "qCom")
        if tem and qcom is not None and soma != qcom:
            yield ctx.achado_rejeicao("346", prod.find("{*}detExport"), nItem=n)


# --- combustível e grupos incompatíveis com NFC-e -----------------------------------------------
@regra(id="NFE-PROD-COMBUSTIVEL", codigo_rejeicao=None, codigos=("461", "855", "856", "854", "379", "380"),
       documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=759, fonte="MOC 7.0 Anexo I LA03..LA16 (NT 2015.002, 2016.002)")
def combustivel(ctx: ContextoRegra):
    modelo = ctx.doc.info.modelo
    for n, _det, prod, cfop in _itens(ctx):
        comb = prod.find("{*}comb")
        if comb is None:
            continue
        glp = _t(comb, "cProdANP") == "210203001"
        pcts = [_d(comb, t) for t in ("pGLP", "pGNn", "pGNi")]
        if not glp and any(p is not None for p in pcts):
            yield ctx.achado_rejeicao("461", comb, nItem=n)
        if glp:
            if modelo == 55 and _t(comb, "vPart") is None:
                yield ctx.achado_rejeicao("856", comb, nItem=n)
            if sum((p or Decimal("0") for p in pcts), Decimal("0")) != 100 and any(p is not None for p in pcts):
                yield ctx.achado_rejeicao("855", comb, nItem=n)
            if (_t(prod, "uTrib") or "").lower() != "kg":
                yield ctx.achado_rejeicao("854", prod.find("{*}uTrib"), nItem=n)
        for enc in comb.findall("{*}encerrante"):
            if modelo == 55 and cfop not in ("5656", "5667"):
                yield ctx.achado_rejeicao("379", enc, nItem=n)
            ini, fim = _d(enc, "vEncIni"), _d(enc, "vEncFin")
            if ini is not None and fim is not None and fim <= ini:
                yield ctx.achado_rejeicao("380", enc.find("{*}vEncFin"), nItem=n)


@regra(id="NFE-PROD-NFCE-GRUPOS", codigo_rejeicao=None, codigos=("736", "738", "373"), documentos=_DOCS,
       modelos=_65, vigencia=_VIG, ordem=760, fonte="MOC 7.0 Anexo I J01-10/L01-10/I04-10 (NT 2015.002)")
def nfce_grupos(ctx: ContextoRegra):
    for n, _det, prod, _c in _itens(ctx):
        if prod.find("{*}veicProd") is not None:
            yield ctx.achado_rejeicao("736", prod.find("{*}veicProd"), nItem=n)
        if prod.find("{*}arma") is not None:
            yield ctx.achado_rejeicao("738", prod.find("{*}arma"), nItem=n)
    if ctx.doc.texto("n:ide/n:tpAmb") == "2":
        itens = list(_itens(ctx))
        if itens:
            _n, _det, prod, _c = itens[0]
            if _t(prod, "xProd") != "NOTA FISCAL EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL":
                yield ctx.achado_rejeicao("373", prod.find("{*}xProd"), nItem=1)

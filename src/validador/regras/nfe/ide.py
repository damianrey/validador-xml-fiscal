"""Regras do grupo B (identificação da NF-e) e dos indicadores que dependem dele."""
from __future__ import annotations

import calendar
from datetime import date, datetime

from ..motor import ContextoRegra, exigir, regra

_DOCS = {"nfe"}
_AMBOS, _55, _65 = {55, 65}, {55}, {65}
_VIG = (date(2010, 1, 1), None)
_VIG_INTERMED = (date(2021, 9, 1), None)  # MOC B25c: produção a partir de 01/09/2021
_VIG_NT2025 = (date(2025, 1, 1), None)  # NT 2025.002; início exato por NT a confirmar (irrelevante p/ notas de 2027)
_CNF_PROIBIDOS = {d * 8 for d in "0123456789"} | {"12345678", "23456789", "34567890", "45678901",
                                                 "56789012", "67890123", "78901234", "89012345",
                                                 "90123456", "01234567"}
_B = lambda c: f"n:ide/n:{c}"  # noqa: E731


def _el(ctx: ContextoRegra, caminho: str):
    achados = ctx.doc.todos(caminho)
    return achados[0] if achados else None


def _serie(ctx: ContextoRegra) -> int | None:
    s = ctx.doc.texto(_B("serie"))
    return int(s) if s and s.isdigit() else None


def _datahora(texto: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(texto) if texto else None
    except ValueError:
        return None


# --- cNF e processo de emissão ------------------------------------------------------------------
@regra(id="NFE-IDE-CNF", codigo_rejeicao=None, codigos=('897',), documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B03-10 (NT 2019.001)", ordem=120)
def cnf_invalido(ctx: ContextoRegra):
    cnf = exigir(ctx.doc.texto(_B("cNF")))
    nnf = ctx.doc.texto(_B("nNF"))
    if cnf in _CNF_PROIBIDOS or (nnf and nnf.isdigit() and cnf.isdigit() and int(nnf) == int(cnf)):
        yield ctx.achado_rejeicao("897", _el(ctx, _B("cNF")), detalhe=f"cNF={cnf}")


@regra(id="NFE-IDE-PROCEMI-SERIE", codigo_rejeicao=None, codigos=('451', '370', '244'), documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B26-10/B26-20/B26-30 (NT 2018.001)", ordem=121)
def procemi_x_serie_tpemis(ctx: ContextoRegra):
    proc = exigir(ctx.doc.texto(_B("procEmi")))
    serie = _serie(ctx)
    el = _el(ctx, _B("serie"))
    if proc in ("1", "2"):
        if serie is not None and not 890 <= serie <= 919:
            yield ctx.achado_rejeicao("451", el, detalhe=f"série {serie}")
        tp = ctx.doc.texto(_B("tpEmis"))
        if tp is not None and tp not in ("1", "6", "7"):
            yield ctx.achado_rejeicao("370", _el(ctx, _B("tpEmis")), detalhe=f"tpEmis={tp}")
    elif serie is not None and not (0 <= serie <= 889 or 920 <= serie <= 969):
        yield ctx.achado_rejeicao("244", el, detalhe=f"série {serie}")


# --- município do fato gerador ------------------------------------------------------------------
@regra(id="NFE-IDE-CMUNFG", codigo_rejeicao=None, codigos=('270', '271'), documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B12-10/B12-20", ordem=122)
def municipio_fato_gerador(ctx: ContextoRegra):
    cmun = exigir(ctx.doc.texto(_B("cMunFG")))
    el = _el(ctx, _B("cMunFG"))
    if not ctx.tabelas.municipio_existe(cmun):
        yield ctx.achado_rejeicao("270", el, detalhe=f"cMunFG={cmun}")
        return
    uf = exigir(ctx.doc.texto("n:emit/n:enderEmit/n:UF"))
    cuf = exigir(ctx.tabelas.uf_para_cuf(uf))
    if cmun[:2] != cuf:
        yield ctx.achado_rejeicao("271", el, detalhe=f"cMunFG={cmun}, UF do emitente {uf}")


# --- contingência -------------------------------------------------------------------------------
@regra(id="NFE-IDE-CONTINGENCIA", codigo_rejeicao=None, codigos=('556', '557'), documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B28-10/B28-20", ordem=123)
def contingencia(ctx: ContextoRegra):
    tp = exigir(ctx.doc.texto(_B("tpEmis")))
    dh, just = ctx.doc.texto(_B("dhCont")), ctx.doc.texto(_B("xJust"))
    if tp == "1" and (dh or just):
        yield ctx.achado_rejeicao("556", _el(ctx, _B("dhCont")) or _el(ctx, _B("xJust")))
    elif tp in ("2", "4", "5", "9") and not (dh and just):
        yield ctx.achado_rejeicao("557", _el(ctx, _B("tpEmis")))


# --- datas --------------------------------------------------------------------------------------
@regra(id="NFE-IDE-SAIDA-ANTES-EMISSAO", codigo_rejeicao=None, codigos=('506',), documentos=_DOCS, modelos=_55, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B10-40", ordem=124)
def saida_menor_que_emissao(ctx: ContextoRegra):
    if ctx.doc.texto(_B("tpNF")) != "1":
        return
    saida = exigir(_datahora(ctx.doc.texto(_B("dhSaiEnt"))))
    emi = exigir(_datahora(ctx.doc.texto(_B("dhEmi"))))
    if saida.tzinfo and not emi.tzinfo or emi.tzinfo and not saida.tzinfo:
        return
    if saida < emi:
        yield ctx.achado_rejeicao("506", _el(ctx, _B("dhSaiEnt")))


def _mais_meses(d: date, n: int) -> date:
    m = d.month - 1 + n
    ano, mes = d.year + m // 12, m % 12 + 1
    return date(ano, mes, min(d.day, calendar.monthrange(ano, mes)[1]))


@regra(id="NFE-IDE-PREVISAO-ENTREGA", codigo_rejeicao=None, codigos=('1153', '1154', '1155', '1156', '1157'), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG_NT2025, fonte="NT 2025.002 B10a-10..B10a-50", ordem=125)
def previsao_de_entrega(ctx: ContextoRegra):
    prev = _el(ctx, _B("dPrevEntrega"))
    exigir(prev)
    if ctx.doc.info.modelo == 65:
        yield ctx.achado_rejeicao("1153", prev)
        return
    base = _datahora(ctx.doc.texto(_B("dhSaiEnt"))) or exigir(_datahora(ctx.doc.texto(_B("dhEmi"))))
    try:
        data = date.fromisoformat((prev.text or "").strip())
    except ValueError:
        return
    if data > _mais_meses(base.date(), 3):
        yield ctx.achado_rejeicao("1154", prev)
    if data < base.date():
        yield ctx.achado_rejeicao("1155", prev)
    if ctx.doc.texto(_B("finNFe")) not in ("1", "4"):
        yield ctx.achado_rejeicao("1156", prev)
    if ctx.doc.texto("n:transp/n:modFrete") in ("1", "4", "9"):
        yield ctx.achado_rejeicao("1157", prev)


# --- indicadores de presença / intermediador / formato / tipo de emissão ------------------------
@regra(id="NFE-IDE-INTERMEDIADOR", codigo_rejeicao=None, codigos=('434', '435'), documentos=_DOCS, modelos=_AMBOS,
       vigencia=_VIG_INTERMED, fonte="MOC 7.0 Anexo I B25c-10/B25c-20 (NT 2020.006)", ordem=126)
def intermediador(ctx: ContextoRegra):
    pres = exigir(ctx.doc.texto(_B("indPres")))
    tem = _el(ctx, _B("indIntermed")) is not None
    if pres in ("2", "3", "4", "9") and not tem:
        yield ctx.achado_rejeicao("434", _el(ctx, _B("indPres")))
    elif pres not in ("2", "3", "4", "9") and tem:
        yield ctx.achado_rejeicao("435", _el(ctx, _B("indIntermed")))


@regra(id="NFE-IDE-NFE55", codigo_rejeicao=None, codigos=('710', '711', '794', '864'), documentos=_DOCS, modelos=_55, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B21-20/B22-10/B25b-10/B25b-40", ordem=127)
def indicadores_nfe(ctx: ContextoRegra):
    if ctx.doc.texto(_B("tpImp")) in ("4", "5"):
        yield ctx.achado_rejeicao("710", _el(ctx, _B("tpImp")))
    if ctx.doc.texto(_B("tpEmis")) == "9":
        yield ctx.achado_rejeicao("711", _el(ctx, _B("tpEmis")))
    pres = ctx.doc.texto(_B("indPres"))
    if pres == "4":
        yield ctx.achado_rejeicao("794", _el(ctx, _B("indPres")))
    elif pres == "5" and not ctx.doc.todos("n:ide/n:NFref/n:refNFe | n:ide/n:NFref/n:refNF"):
        yield ctx.achado_rejeicao("864", _el(ctx, _B("indPres")))


@regra(id="NFE-IDE-NFCE", codigo_rejeicao=None, codigos=('705', '706', '707', '709', '715', '716', '717'), documentos=_DOCS, modelos=_65, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B10-10/B11-10/B11a-10/B21-10/B25-20/B25a-10/B25b-20", ordem=128)
def indicadores_nfce(ctx: ContextoRegra):
    t = ctx.doc.texto
    if _el(ctx, _B("dhSaiEnt")) is not None:
        yield ctx.achado_rejeicao("705", _el(ctx, _B("dhSaiEnt")))
    if t(_B("tpNF")) == "0":
        yield ctx.achado_rejeicao("706", _el(ctx, _B("tpNF")))
    if t(_B("idDest")) not in (None, "1"):
        yield ctx.achado_rejeicao("707", _el(ctx, _B("idDest")))
    if t(_B("tpImp")) not in (None, "4", "5"):
        yield ctx.achado_rejeicao("709", _el(ctx, _B("tpImp")))
    if t(_B("finNFe")) not in (None, "1"):
        yield ctx.achado_rejeicao("715", _el(ctx, _B("finNFe")))
    if t(_B("indFinal")) == "0":
        yield ctx.achado_rejeicao("716", _el(ctx, _B("indFinal")))
    if t(_B("indPres")) not in (None, "1", "4"):
        yield ctx.achado_rejeicao("717", _el(ctx, _B("indPres")))


# --- NF-e complementar (finNFe=2): documento referenciado ---------------------------------------
def _refs(ctx: ContextoRegra):
    return ctx.doc.todos("n:ide/n:NFref/n:refNFe | n:ide/n:NFref/n:refNF | n:ide/n:NFref/n:refNFP")


@regra(id="NFE-IDE-COMPLEMENTAR", codigo_rejeicao=None, codigos=('254', '255', '269', '678'), documentos=_DOCS, modelos=_55, vigencia=_VIG,
       fonte="MOC 7.0 Anexo I B25-30/B25-40/B25-50/B25-60", ordem=129)
def complementar(ctx: ContextoRegra):
    if ctx.doc.texto(_B("finNFe")) != "2":
        return
    refs = _refs(ctx)
    if not refs:
        yield ctx.achado_rejeicao("254", _el(ctx, _B("finNFe")))
        return
    if len(refs) > 1:
        yield ctx.achado_rejeicao("255", refs[1])
        return
    ref = refs[0]
    cpf = ctx.doc.texto("n:emit/n:CPF")
    emit = ctx.doc.texto("n:emit/n:CNPJ") or (cpf.zfill(14) if cpf else None)
    uf = ctx.doc.texto("n:emit/n:enderEmit/n:UF")
    cuf_emit = ctx.tabelas.uf_para_cuf(uf) if uf else None
    nome = ref.tag.rsplit("}", 1)[-1]
    if nome == "refNFe":
        chave = (ref.text or "").strip()
        if len(chave) == 44 and chave.isdigit():
            doc_ref, cuf_ref = chave[6:20], chave[:2]
        else:
            return
    else:
        def sub(t):  # noqa: E301
            e = ref.find(f"{{*}}{t}")
            return (e.text or "").strip() if e is not None and e.text else None
        doc_ref = sub("CNPJ") or (sub("CPF") or "").zfill(14) or None
        cuf_ref = sub("cUF")
    if emit and doc_ref and doc_ref != emit:
        yield ctx.achado_rejeicao("269", ref)
    if cuf_emit and cuf_ref and cuf_ref != cuf_emit:
        yield ctx.achado_rejeicao("678", ref)

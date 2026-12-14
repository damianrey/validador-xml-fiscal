"""Regras da Reforma Tributária (IBS/CBS) na NF-e: cálculo dos itens e totais (NT 2025.002 v1.61).

Só entram regras aritméticas verificáveis offline. Regras que dependem de tabelas (CST × cClassTrib,
combustíveis monofásicos) ou de dados de outros documentos ficam pendentes no catálogo.
"""
from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from lxml import etree

from ..motor import ContextoRegra, ValorIlegivel, exigir, parcela, regra

_DOCS, _AMBOS, _55 = {"nfe"}, {55, 65}, {55}
_VIG = (date(2025, 1, 1), None)  # início exato por NT a confirmar; irrelevante para notas de 2027
_FONTE = "NT 2025.002 v1.61 (RTC) – regras de validação do IBS/CBS"
_TOL = Decimal("0.01")
_ZERO = Decimal("0")


def _d(el: etree._Element | None, caminho: str) -> Decimal | None:
    if el is None:
        return None
    alvo = el.find(caminho)
    if alvo is None or alvo.text is None or not alvo.text.strip():
        return None
    try:
        return Decimal(alvo.text.strip())
    except InvalidOperation:
        return None


def _f(el, caminho):
    return el.find(caminho) if el is not None else None


def _itens(ctx: ContextoRegra):
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        g = det.find("{*}imposto/{*}IBSCBS/{*}gIBSCBS")
        if g is not None:
            yield det.get("nItem") or n, g


def _alvo(grupo, componente: str):
    """(alíquota usada, elemento gRed) do componente: pAliqEfet se houver redução, senão pIBSUF/pIBSMun/pCBS."""
    nome = {"gIBSUF": "pIBSUF", "gIBSMun": "pIBSMun", "gCBS": "pCBS"}[componente]
    comp = _f(grupo, f"{{*}}{componente}")
    red = _f(comp, "{*}gRed")
    aliq = _d(red, "{*}pAliqEfet") if red is not None else None
    return (aliq if aliq is not None else _d(comp, f"{{*}}{nome}")), comp


def _redutor_gov(ctx: ContextoRegra) -> Decimal:
    g = ctx.doc.todos("n:ide/n:gCompraGov")
    return _d(g[0], "{*}pRedutor") or _ZERO if g else _ZERO


# --- valores do item ----------------------------------------------------------------------------
@regra(id="NFE-RTC-VALOR-ITEM", codigo_rejeicao=None, codigos=("1041", "1052", "1069"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, fonte=_FONTE + " UB35-10/UB54-10/UB67-10", ordem=600)
def valor_ibs_cbs_do_item(ctx: ContextoRegra):
    for n, g in _itens(ctx):
        vbc = _d(g, "{*}vBC")
        if vbc is None:
            continue
        casos = (("gIBSUF", "vIBSUF", "vRedBCIBS", "1041"), ("gIBSMun", "vIBSMun", "vRedBCIBS", "1052"),
                 ("gCBS", "vCBS", "vRedBCCBS", "1069"))
        for comp, v_tag, red_tag, cod in casos:
            aliq, no = _alvo(g, comp)
            valor = _d(no, f"{{*}}{v_tag}")
            if no is None or aliq is None or valor is None:
                continue
            red = _d(_f(g, "{*}gRedBC"), f"{{*}}{red_tag}") or _ZERO
            esperado = ((vbc - red) * aliq / 100
                        - (_d(_f(no, "{*}gDif"), "{*}vDif") or _ZERO)
                        - (_d(_f(no, "{*}gDevTrib"), "{*}vDevTrib") or _ZERO))
            if abs(valor - esperado) > _TOL:
                yield ctx.achado_rejeicao(
                    cod, no.find(f"{{*}}{v_tag}"), nItem=n,
                    detalhe=f"informado {valor}, calculado {esperado.quantize(Decimal('0.01'), ROUND_HALF_UP)}")


@regra(id="NFE-RTC-DIFERIMENTO", codigo_rejeicao=None, codigos=("1031", "1045", "1062"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, fonte=_FONTE + " UB23-10/UB42-10/UB61-10", ordem=601)
def valor_do_diferimento(ctx: ContextoRegra):
    for n, g in _itens(ctx):
        vbc = _d(g, "{*}vBC")
        if vbc is None:
            continue
        for comp, cod in (("gIBSUF", "1031"), ("gIBSMun", "1045"), ("gCBS", "1062")):
            aliq, no = _alvo(g, comp)
            dif = _f(no, "{*}gDif")
            if aliq is None or dif is None:
                continue
            valor, pdif = _d(dif, "{*}vDif"), _d(dif, "{*}pDif")
            if valor is None or pdif is None:
                continue
            esperado = vbc * aliq / 100 * pdif / 100
            if abs(valor - esperado) > _TOL:
                yield ctx.achado_rejeicao(cod, dif.find("{*}vDif"), nItem=n,
                                          detalhe=f"informado {valor}, calculado {esperado:.2f}")


@regra(id="NFE-RTC-ALIQ-EFETIVA", codigo_rejeicao=None, codigos=("1035", "1047", "1064"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, fonte=_FONTE + " UB28-10/UB47-10/UB66-10", ordem=602)
def aliquota_efetiva(ctx: ContextoRegra):
    gov = _redutor_gov(ctx)
    for n, g in _itens(ctx):
        for comp, nome, cod in (("gIBSUF", "pIBSUF", "1035"), ("gIBSMun", "pIBSMun", "1047"),
                                ("gCBS", "pCBS", "1064")):
            no = _f(g, f"{{*}}{comp}")
            red = _f(no, "{*}gRed")
            aliq, pred, efet = _d(no, f"{{*}}{nome}"), _d(red, "{*}pRedAliq"), _d(red, "{*}pAliqEfet")
            if red is None or aliq is None or pred is None or efet is None:
                continue
            esperado = (aliq * (1 - pred / 100) * (1 - gov / 100)).quantize(Decimal("0.0001"), ROUND_HALF_UP)
            if abs(efet - esperado) > Decimal("0.0001"):
                yield ctx.achado_rejeicao(cod, red.find("{*}pAliqEfet"), nItem=n,
                                          detalhe=f"informado {efet}, calculado {esperado}")


# --- totais -------------------------------------------------------------------------------------
_TOTAIS = (  # (código, caminho no total, caminho no item)
    ("1076", "{*}vBCIBSCBS", "{*}vBC"),
    ("1077", "{*}gIBS/{*}gIBSUF/{*}vDif", "{*}gIBSUF/{*}gDif/{*}vDif"),
    ("1078", "{*}gIBS/{*}gIBSUF/{*}vDevTrib", "{*}gIBSUF/{*}gDevTrib/{*}vDevTrib"),
    ("1080", "{*}gIBS/{*}gIBSUF/{*}vIBSUF", "{*}gIBSUF/{*}vIBSUF"),
    ("1081", "{*}gIBS/{*}gIBSMun/{*}vDif", "{*}gIBSMun/{*}gDif/{*}vDif"),
    ("1082", "{*}gIBS/{*}gIBSMun/{*}vDevTrib", "{*}gIBSMun/{*}gDevTrib/{*}vDevTrib"),
    ("1084", "{*}gIBS/{*}gIBSMun/{*}vIBSMun", "{*}gIBSMun/{*}vIBSMun"),
    ("1085", "{*}gIBS/{*}vIBS", "{*}vIBS"),
    ("1088", "{*}gCBS/{*}vDif", "{*}gCBS/{*}gDif/{*}vDif"),
    ("1089", "{*}gCBS/{*}vDevTrib", "{*}gCBS/{*}gDevTrib/{*}vDevTrib"),
    ("1091", "{*}gCBS/{*}vCBS", "{*}gCBS/{*}vCBS"),
)


@regra(id="NFE-RTC-TOTAIS", codigo_rejeicao=None, documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG,
       codigos=("1118", "1119") + tuple(c for c, _, _ in _TOTAIS),
       fonte=_FONTE + " W34..W59", ordem=610)
def totais_ibs_cbs(ctx: ContextoRegra):
    itens = list(_itens(ctx))
    tot = next(iter(ctx.doc.todos("n:total/n:IBSCBSTot")), None)
    if tot is None:
        if itens:
            yield ctx.achado_rejeicao("1119", next(iter(ctx.doc.todos("n:total")), None))
        return
    if not itens:
        yield ctx.achado_rejeicao("1118", tot)
        return
    for cod, no_total, no_item in _TOTAIS:
        alvo = tot.find(no_total)
        if alvo is None or not (alvo.text or "").strip():
            continue
        try:
            informado = Decimal(alvo.text.strip())
        except InvalidOperation:
            continue
        try:
            soma = sum((parcela(g.find(no_item)) if g is not None else _ZERO for _, g in itens), _ZERO)
        except ValorIlegivel:
            continue  # um total não conclusivo não impede conferir os demais
        if informado != soma:
            yield ctx.achado_rejeicao(cod, alvo, detalhe=f"informado {informado}, soma dos itens {soma}")


# --- presença do grupo IBSCBS -------------------------------------------------------------------
@regra(id="NFE-RTC-GRUPO-AUSENTE", codigo_rejeicao="1115", documentos=_DOCS, modelos=_55,
       vigencia=(date(2027, 1, 1), None), ordem=620,
       # a NT põe em homologação desde 01/07/2026 e produção "futura"; adotamos 2027 (uso previsto do app)
       fonte=_FONTE + " UB12-10 (CRT 3; exceções finNFe 2/4 e combustível)")
def grupo_ibscbs_ausente(ctx: ContextoRegra):
    if ctx.doc.texto("n:emit/n:CRT") != "3" or ctx.doc.texto("n:ide/n:finNFe") in ("2", "4"):
        return
    exigir(ctx.doc.todos("n:det"))
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        if det.find("{*}prod/{*}comb/{*}cProdANP") is not None:
            continue  # combustível: exceção só decidível com a tabela de monofásicos (não embutida)
        if det.find("{*}imposto/{*}IBSCBS") is None:
            yield ctx.achado_rejeicao("1115", det, nItem=det.get("nItem") or n)

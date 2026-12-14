"""Regras de totais da nota e de valores dos itens (NF-e/NFC-e)."""
from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from ..motor import ContextoRegra, exigir, regra

_VIG = (date(2010, 1, 1), None)
_DOCS, _MODELOS = {"nfe"}, {55, 65}
TOLERANCIA_ITEM = Decimal("0.01")
_ZERO = Decimal("0")


_AVISO_MANUAL = " — nota com {motivo}; conferência manual (regra não conclusiva, sem código de rejeição)"


def _tem_servicos(ctx: ContextoRegra) -> bool:
    return bool(ctx.doc.todos("n:total/n:ISSQNtot"))


@regra(id="NFE-TOT-VPROD", codigo_rejeicao="564", documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – totais da NF-e (W06 vProd)", ordem=300)
def total_produtos(ctx: ContextoRegra):
    total = exigir(ctx.doc.decimal("n:total/n:ICMSTot/n:vProd"))
    soma = _ZERO
    for prod in ctx.doc.todos("n:det/n:prod"):
        ind = prod.findtext("{*}indTot")
        v = prod.findtext("{*}vProd")
        if (ind is None or ind.strip() == "1") and v:
            soma += Decimal(v)
    if total != soma:
        el = ctx.doc.todos("n:total/n:ICMSTot/n:vProd")[0]
        msg = f"Total dos produtos (vProd={total}) difere da soma dos itens ({soma})"
        if _tem_servicos(ctx):  # itens de serviço (ISSQN) ficam fora de vProd: regra não conclusiva
            yield ctx.aviso(msg + _AVISO_MANUAL.format(motivo="serviços (ISSQN)"), el)
        else:
            yield ctx.achado(msg, el)


_SOMAM = ("vST", "vFCPST", "vFrete", "vSeg", "vOutro", "vII", "vIPI", "vIPIDevol")
_SUBTRAEM = ("vDesc", "vICMSDeson")


@regra(id="NFE-TOT-VNF", codigo_rejeicao="610", documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – totais da NF-e (W16 vNF)", ordem=310)
def total_nota(ctx: ContextoRegra):
    base = "n:total/n:ICMSTot/n:"
    vnf = exigir(ctx.doc.decimal(base + "vNF"))
    vprod = exigir(ctx.doc.decimal(base + "vProd"))
    parcelas = {c: ctx.doc.decimal(base + c) or _ZERO for c in _SOMAM + _SUBTRAEM}
    acrescimos = sum(parcelas[c] for c in _SOMAM)
    reducoes = sum(parcelas[c] for c in _SUBTRAEM)
    calculado = vprod + acrescimos - reducoes
    if vnf != calculado:
        el = ctx.doc.todos(base + "vNF")[0]
        msg = f"Valor total da nota (vNF={vnf}) difere do calculado ({calculado})"
        motivos = []
        if parcelas["vICMSDeson"] != _ZERO:  # só abate de itens com indDeduzDeson=1 (NT 2023.004)
            motivos.append("ICMS desonerado")
        if _tem_servicos(ctx):  # vServ entra em vNF
            motivos.append("serviços (ISSQN)")
        if motivos:
            yield ctx.aviso(msg + _AVISO_MANUAL.format(motivo=" e ".join(motivos)), el)
        else:
            yield ctx.achado(
                msg, el, f"vProd {vprod} + ({'+'.join(_SOMAM)}) {acrescimos} "
                         f"- ({'+'.join(_SUBTRAEM)}) {reducoes} = {calculado}")


@regra(id="NFE-ITEM-VPROD", codigo_rejeicao="629", documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – produto (I11 vProd = qCom × vUnCom)", ordem=320)
def valor_do_item(ctx: ContextoRegra):
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        prod = det.find("{*}prod")
        if prod is None:
            continue
        try:
            q, vun, vp = (Decimal(prod.findtext(f"{{*}}{c}")) for c in ("qCom", "vUnCom", "vProd"))
        except (TypeError, ArithmeticError):
            continue
        if not (q.is_finite() and vun.is_finite() and vp.is_finite()):
            continue  # NaN/Infinity: o XSD aponta; não pode derrubar a conferência dos outros itens
        esperado = (q * vun).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if abs(vp - esperado) > TOLERANCIA_ITEM:
            yield ctx.achado(
                f"Item {det.get('nItem') or n}: vProd ({vp}) difere de qCom × vUnCom ({esperado})",
                prod.find("{*}vProd"))

"""Presença/coerência dos grupos de tributos do item (IPI, II, PIS, COFINS, ISSQN, devolução)."""
from __future__ import annotations

from datetime import date

from ..motor import ContextoRegra, exigir, regra

_DOCS, _AMBOS, _55, _65 = {"nfe"}, {55, 65}, {55}, {65}
_VIG = (date(2010, 1, 1), None)


def _itens(ctx: ContextoRegra):
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        yield det.get("nItem") or n, det, det.find("{*}imposto")


@regra(id="NFE-IMP-NFCE-GRUPOS", codigo_rejeicao=None, codigos=("742", "743", "746", "749", "390"),
       documentos=_DOCS, modelos=_65, vigencia=_VIG, ordem=720,
       fonte="MOC 7.0 Anexo I O01-10/P01-10/R01-10/T01-10/UA01-20 (NFC-e)")
def grupos_proibidos_na_nfce(ctx: ContextoRegra):
    for n, det, imp in _itens(ctx):
        if imp is None:
            continue
        for tag, cod in (("IPI", "742"), ("II", "743"), ("PISST", "746"), ("COFINSST", "749")):
            if imp.find(f"{{*}}{tag}") is not None:
                yield ctx.achado_rejeicao(cod, imp.find(f"{{*}}{tag}"), nItem=n)
        if det.find("{*}impostoDevol") is not None:
            yield ctx.achado_rejeicao("390", det.find("{*}impostoDevol"), nItem=n)


@regra(id="NFE-IMP-NFE-SEM-PISCOFINS", codigo_rejeicao=None, codigos=("745", "748"), documentos=_DOCS,
       modelos=_55, vigencia=_VIG, ordem=721, fonte="MOC 7.0 Anexo I Q01-20/S01-20")
def nfe_sem_pis_cofins(ctx: ContextoRegra):
    for n, det, imp in _itens(ctx):
        if imp is None or imp.find("{*}ICMS") is None:
            continue  # item só de serviço (ISSQN) é tratado em outras regras
        if imp.find("{*}PIS") is None and imp.find("{*}PISST") is None:
            yield ctx.achado_rejeicao("745", imp, nItem=n)
        if imp.find("{*}COFINS") is None and imp.find("{*}COFINSST") is None:
            yield ctx.achado_rejeicao("748", imp, nItem=n)


@regra(id="NFE-IMP-DEVOL", codigo_rejeicao="354", documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=722,
       fonte="MOC 7.0 Anexo I UA01-10 (NT 2013/005)")
def devolucao_de_tributos(ctx: ContextoRegra):
    if ctx.doc.texto("n:ide/n:finNFe") == "4":
        return
    for n, det, _ in _itens(ctx):
        el = det.find("{*}impostoDevol")
        if el is not None:
            yield ctx.achado_rejeicao("354", el, nItem=n)


@regra(id="NFE-IMP-ISSQN", codigo_rejeicao=None, codigos=("287", "389", "530", "592"), documentos=_DOCS,
       modelos=_AMBOS, vigencia=_VIG, ordem=723, fonte="MOC 7.0 Anexo I U01-10/U01-20/U05-10/U14-10")
def issqn(ctx: ContextoRegra):
    com_issqn = [(n, det.find("{*}imposto/{*}ISSQN")) for n, det, _ in _itens(ctx)
                 if det.find("{*}imposto/{*}ISSQN") is not None]
    exigir(com_issqn or None)
    exterior = ctx.doc.texto("n:dest/n:enderDest/n:UF") == "EX"
    for n, iss in com_issqn:
        fg, inc = iss.find("{*}cMunFG"), iss.find("{*}cMun")
        if fg is not None and fg.text:
            c = fg.text.strip()
            if not ctx.tabelas.municipio_existe(c) or (c == "9999999" and not exterior):
                yield ctx.achado_rejeicao("287", fg, nItem=n)
        if inc is not None and inc.text and not ctx.tabelas.municipio_existe(inc.text.strip()):
            yield ctx.achado_rejeicao("389", inc, nItem=n)
    if not ctx.doc.texto("n:emit/n:IM"):
        yield ctx.achado_rejeicao("530", com_issqn[0][1])
    if not any(det.find("{*}imposto/{*}ICMS") is not None for _, det, _ in _itens(ctx)):
        yield ctx.achado_rejeicao("592", com_issqn[0][1])

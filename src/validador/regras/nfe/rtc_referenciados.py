"""Reforma Tributária: referenciamento de item a outro DF-e (grupo VC, NT 2025.002 v1.61)."""
from __future__ import annotations

from datetime import date

from ...core.digitos import dv_chave
from ..motor import ContextoRegra, exigir, regra

_DOCS, _55 = {"nfe"}, {55}
_VIG = (date(2025, 1, 1), None)
_FONTE = "NT 2025.002 v1.61 (RTC)"


def _refs(ctx: ContextoRegra):
    """(nItem, det, DFeReferenciado) de cada ocorrência."""
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        for r in det.findall("{*}DFeReferenciado"):
            yield det.get("nItem") or n, det, r


def _chave(r) -> str:
    return (r.findtext("{*}chaveAcesso") or "").strip()


@regra(id="NFE-RTC-REF-ITEM", codigo_rejeicao=None, codigos=("1010", "1038", "1042"), documentos=_DOCS,
       modelos=_55, vigencia=_VIG, ordem=840, fonte=_FONTE + " VC01-10..VC02-14")
def referenciamento_obrigatorio_e_proibido(ctx: ContextoRegra):
    d = ctx.doc
    fin, deb, cred = d.texto("n:ide/n:finNFe"), d.texto("n:ide/n:tpNFDebito"), d.texto("n:ide/n:tpNFCredito")
    tp_nf = d.texto("n:ide/n:tpNF")
    cabecalho = d.todos("n:ide/n:NFref")
    por_item = list(_refs(ctx))
    if por_item and cabecalho:
        yield ctx.achado_rejeicao("1010", por_item[0][2], nItem=por_item[0][0])
    if fin == "5" and cred != "6" and por_item:
        yield ctx.achado_rejeicao("1042", por_item[0][2], nItem=por_item[0][0])
    for n, det in enumerate(d.todos("n:det"), 1):
        item = det.get("nItem") or n
        exige = (deb in ("3", "4", "9") or cred == "6"
                 or (det.find("{*}prod/{*}indBemMovelUsado") is not None and tp_nf == "1")
                 or det.find("{*}imposto/{*}IBSCBS/{*}gEstornoCred") is not None)
        if exige and det.find("{*}DFeReferenciado") is None:
            yield ctx.achado_rejeicao("1038", det, nItem=item)



@regra(id="NFE-RTC-REF-CHAVE", codigo_rejeicao=None, codigos=("1326", "1327", "1328", "1329", "1072", "1130", "1193"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=841, fonte=_FONTE + " VC02-02..VC02-70")
def chaves_referenciadas(ctx: ContextoRegra):
    d = ctx.doc
    refs = list(_refs(ctx))
    exigir(refs or None)
    deb, fin = d.texto("n:ide/n:tpNFDebito"), d.texto("n:ide/n:finNFe")
    perda = deb == "7"
    atual = d.info.chave
    vistos: set[tuple[str, str]] = set()
    for n, det in enumerate(d.todos("n:det"), 1):
        item = det.get("nItem") or n
        mesmas = det.findall("{*}DFeReferenciado")
        if len(mesmas) > 1 and not perda:
            yield ctx.achado_rejeicao("1326", mesmas[1], nItem=item)
        if perda and det.find("{*}imposto/{*}IBSCBS/{*}gEstornoCred") is not None and not any(
                (m.findtext("{*}indRefPerda") or "").strip() in ("1", "3") for m in mesmas):
            yield ctx.achado_rejeicao("1327", det, nItem=item)
    for item, _det, r in refs:
        ch = _chave(r)
        el = r.find("{*}chaveAcesso")
        if ch == atual:
            yield ctx.achado_rejeicao("1328", el, nItem=item)
        elif len(ch) != 44 or not ch.isdigit() or dv_chave(ch[:43]) != int(ch[43]) or ctx.tabelas.cuf_para_uf(ch[:2]) is None:
            yield ctx.achado_rejeicao("1329", el, nItem=item)
        par = (ch, (r.findtext("{*}nItem") or "").strip())
        if par in vistos and not perda:
            yield ctx.achado_rejeicao("1072", el, nItem=item)
        vistos.add(par)
    if deb not in ("3", "7") and fin != "4":
        chaves = {_chave(r) for _n, _d, r in refs}
        if len(chaves) > 1:
            yield ctx.achado_rejeicao("1130", refs[0][2].find("{*}chaveAcesso"), nItem=refs[0][0])
    if fin == "4":
        bases = {_chave(r)[6:14] for _n, _d, r in refs if len(_chave(r)) == 44}
        if len(bases) > 1:
            yield ctx.achado_rejeicao("1193", refs[0][2].find("{*}chaveAcesso"), nItem=refs[0][0])


@regra(id="NFE-RTC-REF-IND-PERDA", codigo_rejeicao=None, codigos=("1039", "1331", "1332", "1333", "1334", "1335", "1336", "1337"),
       documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=842, fonte=_FONTE + " VC04-10..VC04-60")
def indicador_do_tributo_estornado(ctx: ContextoRegra):
    refs = list(_refs(ctx))
    exigir(refs or None)
    deb = (ctx.doc.texto("n:ide/n:tpNFDebito") or "").lstrip("0")
    perda = deb == "7"
    for n, det, r in refs:
        ind = (r.findtext("{*}indRefPerda") or "").strip()
        if deb == "3" and r.find("{*}nItem") is not None:
            yield ctx.achado_rejeicao("1039", r.find("{*}nItem"), nItem=n)
        if not perda and r.find("{*}indRefPerda") is not None:
            yield ctx.achado_rejeicao("1331", r.find("{*}indRefPerda"), nItem=n)
        if not perda:
            continue
        if not ind:
            yield ctx.achado_rejeicao("1332", r, nItem=n)
            continue
        ib, icms = det.find("{*}imposto/{*}IBSCBS"), det.find("{*}imposto/{*}ICMS")
        if ind in ("1", "3"):
            if ib is None:
                yield ctx.achado_rejeicao("1333", r, nItem=n)
            elif (ib.findtext("{*}cClassTrib") or "").strip() == "410029":
                yield ctx.achado_rejeicao("1334", r.find("{*}indRefPerda"), nItem=n)
        if ind in ("2", "3") and icms is None:
            yield ctx.achado_rejeicao("1335", r, nItem=n)
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        if not perda:
            break
        item = det.get("nItem") or n
        inds = {(r.findtext("{*}indRefPerda") or "").strip() for r in det.findall("{*}DFeReferenciado")}
        ib, icms = det.find("{*}imposto/{*}IBSCBS"), det.find("{*}imposto/{*}ICMS")
        if ib is not None and (ib.findtext("{*}cClassTrib") or "").strip() != "410029" and not inds & {"1", "3"}:
            yield ctx.achado_rejeicao("1336", ib, nItem=item)
        if icms is not None and not inds & {"2", "3"}:
            yield ctx.achado_rejeicao("1337", icms, nItem=item)

"""Reforma Tributária: referenciamento de item a outro DF-e (grupo VC, NT 2025.002 v1.61)."""
from __future__ import annotations

from datetime import date

from ...core.digitos import cnpj_valido, cpf_valido, dv_chave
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


def _chave_valida(ctx: ContextoRegra, ch: str) -> bool:
    return len(ch) == 44 and ch.isdigit() and dv_chave(ch[:43]) == int(ch[43]) and ctx.tabelas.cuf_para_uf(ch[:2]) is not None


@regra(id="NFE-RTC-REF-ANTECIPACAO", codigo_rejeicao=None, codigos=("1146", "1338", "1339", "1340", "1341", "1342"),
       documentos=_DOCS, modelos={55, 65}, vigencia=_VIG, ordem=843, fonte=_FONTE + " VD01-10..VD03-30")
def nota_de_antecipacao_de_pagamento(ctx: ContextoRegra):
    d = ctx.doc
    itens = [(det.get("nItem") or n, det, det.find("{*}gPagAntecipado")) for n, det in enumerate(d.todos("n:det"), 1)]
    itens = [i for i in itens if i[2] is not None]
    exigir(itens or None)
    cabecalho = d.todos("n:ide/n:gPagAntecipado")
    atual = d.info.chave
    vistos: set[str] = set()
    for n, _det, g in itens:
        if d.info.modelo == 65:
            yield ctx.achado_rejeicao("1146", g, nItem=n)
            continue
        if cabecalho:
            yield ctx.achado_rejeicao("1338", g, nItem=n)
        for ref in g.findall("{*}gRefNFe/{*}refNFe"):
            ch = (ref.text or "").strip()
            if ch in vistos:
                yield ctx.achado_rejeicao("1339", ref, nItem=n)
            vistos.add(ch)
            if ch == atual:
                yield ctx.achado_rejeicao("1342", ref, nItem=n)
            elif not _chave_valida(ctx, ch):
                yield ctx.achado_rejeicao("1340", ref, nItem=n)
            elif ch[20:22] != "55":
                yield ctx.achado_rejeicao("1341", ref, nItem=n)


@regra(id="NFE-RTC-COMPRA-GOV-REF", codigo_rejeicao=None, documentos=_DOCS, modelos=_55, vigencia=_VIG, ordem=844,
       codigos=("1195", "1196", "1197", "1198", "1199", "1203", "1204", "1205", "1206", "1207", "1208", "1209", "1210",
                "1212", "1213"), fonte=_FONTE + " BB05-10..BB05-160")
def chaves_da_compra_governamental(ctx: ContextoRegra):
    gov = next(iter(ctx.doc.todos("n:ide/n:gCompraGov")), None)
    exigir(gov)
    tp = (gov.findtext("{*}tpOperGov") or "").strip()
    refs = gov.findall("{*}refDFeAnt")
    if tp in ("1", "4") and refs:
        yield ctx.achado_rejeicao("1195" if tp == "1" else "1199", refs[0])
    if tp == "2" and not refs:
        yield ctx.achado_rejeicao("1196", gov)
    if tp == "2" and len(refs) > 1:
        yield ctx.achado_rejeicao("1197", refs[1])
    if tp == "3" and not refs:
        yield ctx.achado_rejeicao("1198", gov)
    hoje = date.today()
    for i, el in enumerate(refs, 1):
        ch = (el.text or "").strip()
        ocor = {"nOcor": str(i)}
        if len(ch) != 44 or not ch.isdigit():
            yield ctx.achado_rejeicao("1203", el, **ocor)
            continue
        if dv_chave(ch[:43]) != int(ch[43]):
            yield ctx.achado_rejeicao("1204", el, **ocor)
        if ctx.tabelas.cuf_para_uf(ch[:2]) is None:
            yield ctx.achado_rejeicao("1205", el, **ocor)
        if int(ch[2:4]) < 6 or 2000 + int(ch[2:4]) > hoje.year:
            yield ctx.achado_rejeicao("1206", el, **ocor)
        if not 1 <= int(ch[4:6]) <= 12:
            yield ctx.achado_rejeicao("1207", el, **ocor)
        serie, tp_emis, nnf = int(ch[22:25]), ch[34], ch[25:34]
        if tp_emis == "3":
            cnpj_ok = cnpj_valido(ch[6:20]) if nnf[4:5] == "1" else cpf_valido(ch[9:20]) if nnf[4:5] == "2" else True
        else:
            cnpj_ok = cnpj_valido(ch[6:20]) if serie <= 909 else cpf_valido(ch[9:20]) if serie <= 969 else True
        if not cnpj_ok:
            yield ctx.achado_rejeicao("1208", el, **ocor)
        if ch[20:22] != "55":
            yield ctx.achado_rejeicao("1209", el, **ocor)
        if int(nnf) == 0:
            yield ctx.achado_rejeicao("1210", el, **ocor)
        if ch == ctx.doc.info.chave:
            yield ctx.achado_rejeicao("1212", el, **ocor)
        if ch[2:6] > "1104" and tp_emis not in "12345679":
            yield ctx.achado_rejeicao("1213", el, **ocor)

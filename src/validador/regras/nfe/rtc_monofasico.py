"""Reforma Tributária: tributação monofásica de combustíveis (grupo gIBSCBSMono, UB84..UB105b, W58..W59d;
NT 2025.002 v1.61). Regime por ano: IBS ad valorem até 2028 e ad rem a partir de 2029; CBS ad valorem até 2026
e ad rem a partir de 2027. Valores que dependem das tabelas de combustíveis da ANP/MDIC (adRem, pBioObrig:
1223, 1226, 1227, 1240, 1243, 1244, 1255, 1256, 1257, 1268) ficam pendentes: a tabela "a ser publicada" não está embutida."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from ..motor import ContextoRegra, exigir, parcela, regra
from .rtc_classificacao import _VIG

_DOCS, _AMBOS = {"nfe"}, {55, 65}
_FONTE = "NT 2025.002 v1.61 (RTC)"
_TOL = Decimal("0.01")
_ZERO = Decimal("0")

# regime -> (elemento, vale_no_ano(ano)->bool, (indevido, exigido), (padrão: ausente, indevido), (retenção: ausente, indevido),
#            (retido antes: ausente, indevido), (bio: ausente, indevido) ou None)
_REGIMES = (
    ("gIBSMonoAdRem", lambda a: a > 2028, ("1219", "1220"), ("1125", "1126"), ("1127", "1128"), ("1108", "1109"), ("1224", "1225")),
    ("gIBSMonoAdValorem", lambda a: a <= 2028, ("1228", "1229"), ("1230", "1231"), ("1235", "1236"), ("1238", "1239"), ("1241", "1242")),
    ("gCBSMonoAdRem", lambda a: a > 2026, ("1245", "1246"), ("1247", "1248"), ("1250", "1251"), ("1253", "1254"), None),
    ("gCBSMonoAdValorem", lambda a: a <= 2026, ("1258", "1259"), ("1260", "1261"), ("1263", "1264"), ("1266", "1267"), ("1269", "1270")),
)
_CODIGOS = tuple(c for _, _, *cs in _REGIMES for par in cs if par for c in par)


def _dec(el, caminho: str) -> Decimal | None:
    if el is None:
        return None
    t = el.findtext(caminho)
    try:
        return Decimal(t.strip()) if t and t.strip() else None
    except InvalidOperation:
        return None


# regime -> (subgrupo, campo resultado, base, fator, ad valorem?, código): resultado = base × fator (ou × fator/100)
_VALORES = {
    "gIBSMonoAdRem": (("gMonoPadrao", "vIBSMono", "qBCMono", "adRemIBS", False, "1221"),
                      ("gMonoReten", "vIBSMonoReten", "qBCMonoReten", "adRemIBSReten", False, "1222")),
    "gIBSMonoAdValorem": (("gMonoPadrao", "vIBSMonoUF", "vBCMono", "pAliqMonoUF", True, "1232"),
                          ("gMonoPadrao", "vIBSMonoMun", "vBCMono", "pAliqMonoMun", True, "1233"),
                          ("gMonoReten", "vIBSMonoReten", "vBCMonoReten", "pAliqMonoReten", True, "1237")),
    "gCBSMonoAdRem": (("gMonoPadrao", "vCBSMono", "qBCMono", "adRemCBS", False, "1249"),
                      ("gMonoReten", "vCBSMonoReten", "qBCMonoReten", "adRemCBSReten", False, "1252")),
    "gCBSMonoAdValorem": (("gMonoPadrao", "vCBSMono", "vBCMono", "pAliqMonoCBS", True, "1262"),
                          ("gMonoReten", "vCBSMonoReten", "vBCMonoReten", "pAliqMonoReten", True, "1265")),
}


@regra(id="NFE-RTC-MONOFASICO", codigo_rejeicao=None, documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=870,
       codigos=_CODIGOS + ("1221", "1222", "1232", "1233", "1234", "1237", "1249", "1252", "1262", "1265"),
       fonte=_FONTE + " UB85a..UB105 (tabela de cClassTrib v1.71)")
def monofasico(ctx: ContextoRegra):
    com_mono = [(n, det) for n, det in enumerate(ctx.doc.todos("n:det"), 1)
                if det.find("{*}imposto/{*}IBSCBS/{*}gIBSCBSMono") is not None]
    exigir(com_mono or None)
    dh = ctx.doc.info.dh_emi
    ano = dh.year if dh else date.today().year
    for n, det in com_mono:
        nitem = det.get("nItem") or n
        ib = det.find("{*}imposto/{*}IBSCBS")
        mono = ib.find("{*}gIBSCBSMono")
        linha = ctx.tabelas.linha("cclasstrib", (ib.findtext("{*}cClassTrib") or "").strip())
        if linha is None:
            continue
        ind = {k: linha[f"ind_g{k}"] == "1" for k in ("monopadrao", "monoreten", "monoret", "pbiodiferenca")}
        algum = any(ind.values())
        for nome, vale, (indevido, exigido), pad, ret, retido, bio in _REGIMES:
            g = mono.find("{*}" + nome)
            if g is not None and not vale(ano):
                yield ctx.achado_rejeicao(indevido, g, nItem=nitem)
                continue
            if g is None:
                if vale(ano) and algum:
                    yield ctx.achado_rejeicao(exigido, mono, nItem=nitem)
                continue
            for sub, flag, (ausente, indev) in (("gMonoPadrao", "monopadrao", pad), ("gMonoReten", "monoreten", ret),
                                                ("gMonoRet", "monoret", retido),
                                                ("gpBioDiferenca", "pbiodiferenca", bio or (None, None))):
                s = g.find("{*}" + sub)
                if ausente is None:
                    continue
                if ind[flag] and s is None:
                    yield ctx.achado_rejeicao(ausente, g, nItem=nitem)
                if not ind[flag] and s is not None:
                    yield ctx.achado_rejeicao(indev, s, nItem=nitem)
            for sub, resultado, base, fator, ad_valorem, cod in _VALORES[nome]:
                el = g.find("{*}" + sub)
                v, x, y = (_dec(el, "{*}" + c) for c in (resultado, base, fator))
                if None in (v, x, y):
                    continue
                esperado = x * (y / 100 if ad_valorem else y)
                if abs(v - esperado) > _TOL:
                    yield ctx.achado_rejeicao(cod, el.find("{*}" + resultado), nItem=nitem,
                                              detalhe=f"informado {v}, calculado {esperado:.2f}")
            p = g.find("{*}gMonoPadrao")
            if nome == "gIBSMonoAdValorem" and p is not None:
                uf, mun, tot = _dec(p, "{*}vIBSMonoUF"), _dec(p, "{*}vIBSMonoMun"), _dec(p, "{*}vIBSMono")
                if None not in (uf, mun, tot) and abs(tot - (uf + mun)) > _TOL:
                    yield ctx.achado_rejeicao("1234", p.find("{*}vIBSMono"), nItem=nitem)


@regra(id="NFE-RTC-MONOFASICO-TOTAIS", codigo_rejeicao=None, documentos=_DOCS, modelos=_AMBOS, vigencia=_VIG, ordem=871,
       codigos=("1070", "1071", "1092", "1093", "1120", "1121", "1122", "1123"),
       fonte=_FONTE + " UB105a/UB105b, W58..W59d")
def monofasico_totais(ctx: ContextoRegra):
    itens = []
    for det in ctx.doc.todos("n:det"):
        mono = det.find("{*}imposto/{*}IBSCBS/{*}gIBSCBSMono")
        if mono is not None:
            itens.append((det.get("nItem"), mono))
    exigir(itens or None)

    def soma(mono, tributo: str, grupo: str, campo: str) -> Decimal:
        t = _ZERO
        for regime in (f"g{tributo}MonoAdRem", f"g{tributo}MonoAdValorem"):
            t += parcela(mono.find(f"{{*}}{regime}/{{*}}{grupo}/{{*}}{campo}"))
        return t

    for n, mono in itens:
        for tributo, cod in (("IBS", "1070"), ("CBS", "1071")):
            tot = _dec(mono, f"{{*}}vTot{tributo}MonoItem")
            esperado = soma(mono, tributo, "gMonoPadrao", f"v{tributo}Mono") + soma(mono, tributo, "gMonoReten", f"v{tributo}MonoReten")
            if tot is not None and abs(tot - esperado) > _TOL:
                yield ctx.achado_rejeicao(cod, mono.find(f"{{*}}vTot{tributo}MonoItem"), nItem=n)
    total = next(iter(ctx.doc.todos("n:total/n:IBSCBSTot/n:gMono")), None)
    if total is None:
        return
    for campo, cod, trib, grupo, nome in (("vIBSMono", "1092", "IBS", "gMonoPadrao", "vIBSMono"),
                                         ("vCBSMono", "1093", "CBS", "gMonoPadrao", "vCBSMono"),
                                         ("vIBSMonoReten", "1120", "IBS", "gMonoReten", "vIBSMonoReten"),
                                         ("vCBSMonoReten", "1121", "CBS", "gMonoReten", "vCBSMonoReten"),
                                         ("vIBSMonoRet", "1122", "IBS", "gMonoRet", "vIBSMonoRet"),
                                         ("vCBSMonoRet", "1123", "CBS", "gMonoRet", "vCBSMonoRet")):
        v = _dec(total, "{*}" + campo)
        if v is None:
            continue
        s = sum((soma(m, trib, grupo, nome) for _, m in itens), _ZERO)
        if abs(v - s) > _TOL:
            yield ctx.achado_rejeicao(cod, total.find("{*}" + campo), detalhe=f"informado {v}, soma dos itens {s}")

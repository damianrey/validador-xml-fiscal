"""Regras de operação (CFOP × tpNF) e município do emitente."""
from __future__ import annotations

from datetime import date

from ...core.achado import Severidade
from ..motor import ContextoRegra, exigir, regra

_VIG = (date(2010, 1, 1), None)
_DOCS, _MODELOS = {"nfe"}, {55, 65}


@regra(id="NFE-CFOP-TPNF", codigo_rejeicao=None, documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – CFOP × tpNF (código a confirmar)",
       severidade=Severidade.AVISO, ordem=400)
def cfop_x_tpnf(ctx: ContextoRegra):
    tp = exigir(ctx.doc.texto("n:ide/n:tpNF"))
    for n, det in enumerate(ctx.doc.todos("n:det"), 1):
        el = det.find("{*}prod/{*}CFOP")
        cfop = (el.text or "").strip() if el is not None else ""
        if not cfop:
            continue
        item = det.get("nItem") or n
        if tp == "0" and cfop[0] in "567":
            yield ctx.achado(f"Item {item}: CFOP de saída ({cfop}) em nota de entrada", el)
        elif tp == "1" and cfop[0] in "123":
            yield ctx.achado(f"Item {item}: CFOP de entrada ({cfop}) em nota de saída", el)


@regra(id="NFE-EMIT-CMUN-UF", codigo_rejeicao="273", documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – município do emitente", ordem=410)
def municipio_da_uf(ctx: ContextoRegra):
    cmun = exigir(ctx.doc.texto("n:emit/n:enderEmit/n:cMun"))
    uf = exigir(ctx.doc.texto("n:emit/n:enderEmit/n:UF"))
    cuf = exigir(ctx.tabelas.uf_para_cuf(uf))
    if cmun[:2] != cuf:
        yield ctx.achado(f"Município do emitente ({cmun}) não pertence à UF {uf}",
                         ctx.doc.todos("n:emit/n:enderEmit/n:cMun")[0])


@regra(id="NFE-EMIT-CMUN-EXISTE", codigo_rejeicao=None, documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="Tabela IBGE de municípios", severidade=Severidade.AVISO, ordem=411)
def municipio_existe(ctx: ContextoRegra):
    cmun = exigir(ctx.doc.texto("n:emit/n:enderEmit/n:cMun"))
    if not ctx.tabelas.municipio_existe(cmun):
        yield ctx.achado(f"Município do emitente {cmun} não encontrado na tabela do IBGE",
                         ctx.doc.todos("n:emit/n:enderEmit/n:cMun")[0])

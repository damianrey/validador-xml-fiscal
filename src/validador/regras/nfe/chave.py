"""Regras da chave de acesso e do CNPJ do emitente (NF-e/NFC-e)."""
from __future__ import annotations

from datetime import date

from ...core.digitos import cnpj_valido, dv_chave
from ..motor import ContextoRegra, exigir, regra

_VIG = (date(2010, 1, 1), None)
_DOCS, _MODELOS = {"nfe"}, {55, 65}


def _z(valor: str | None, n: int) -> str | None:
    return valor.zfill(n) if valor else None


@regra(id="NFE-CHAVE-DV", codigo_rejeicao="236", documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – chave de acesso (cDV)", ordem=100)
def dv_da_chave(ctx: ContextoRegra):
    chave = exigir(ctx.doc.info.chave)
    exigir(len(chave) == 44 and chave.isalnum() or None)
    calculado = str(dv_chave(chave[:43]))
    if chave[43] != calculado:
        yield ctx.achado(
            f"Dígito verificador da chave de acesso inválido "
            f"(informado {chave[43]}, calculado {calculado})", ctx.doc.info.elemento_inf)
    cdv = ctx.doc.texto("n:ide/n:cDV")
    if cdv is not None and cdv != chave[43]:
        yield ctx.achado(
            f"Dígito verificador (cDV={cdv}) diferente do último dígito da chave ({chave[43]})",
            ctx.doc.todos("n:ide/n:cDV")[0])


@regra(id="NFE-CHAVE-CAMPOS", codigo_rejeicao="502", documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – Id × campos da chave", ordem=110)
def chave_x_campos(ctx: ContextoRegra):
    chave = exigir(ctx.doc.info.chave)
    exigir(len(chave) == 44 or None)
    d = ctx.doc
    cpf = d.texto("n:emit/n:CPF")
    emit = d.texto("n:emit/n:CNPJ") or (cpf.zfill(14) if cpf else None)
    dh = d.info.dh_emi
    esperados = [
        ("cUF", chave[0:2], d.texto("n:ide/n:cUF"), "n:ide/n:cUF"),
        ("AAMM", chave[2:6], dh.strftime("%y%m") if dh else None, "n:ide/n:dhEmi"),
        ("CNPJ/CPF do emitente", chave[6:20], emit, "n:emit"),
        ("mod", chave[20:22], _z(d.texto("n:ide/n:mod"), 2), "n:ide/n:mod"),
        ("serie", chave[22:25], _z(d.texto("n:ide/n:serie"), 3), "n:ide/n:serie"),
        ("nNF", chave[25:34], _z(d.texto("n:ide/n:nNF"), 9), "n:ide/n:nNF"),
        ("tpEmis", chave[34], d.texto("n:ide/n:tpEmis"), "n:ide/n:tpEmis"),
        ("cNF", chave[35:43], d.texto("n:ide/n:cNF"), "n:ide/n:cNF"),
    ]
    for nome, na_chave, no_xml, caminho in esperados:
        if no_xml is not None and na_chave != no_xml:
            yield ctx.achado(
                f"Chave de acesso não corresponde ao campo {nome}: chave={na_chave}, XML={no_xml}",
                d.todos(caminho)[0])


@regra(id="NFE-EMIT-CNPJ", codigo_rejeicao="207", documentos=_DOCS, modelos=_MODELOS,
       vigencia=_VIG, fonte="MOC 7.0 Anexo I – CNPJ do emitente", ordem=200)
def cnpj_emitente(ctx: ContextoRegra):
    cnpj = exigir(ctx.doc.texto("n:emit/n:CNPJ"))
    if not cnpj_valido(cnpj):
        yield ctx.achado(f"CNPJ do emitente inválido: {cnpj}", ctx.doc.todos("n:emit/n:CNPJ")[0])

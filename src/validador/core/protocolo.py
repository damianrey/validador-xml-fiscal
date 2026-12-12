"""Coerência do protocolo de autorização (protNFe/protCTe) com a nota e a assinatura.

Nenhum achado daqui recebe código de rejeição: protocolo é resposta da SEFAZ, não regra de
validação da nota.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from lxml import etree

from .achado import Achado, Camada, Severidade
from .assinatura import DSIG, ResultadoAssinatura, verificar_signature
from .deteccao import InfoDocumento, TipoDocumento

FONTE = "MOC 7.0 – protocolo de autorização"
_SEM_FUSO = timezone(timedelta(hours=-3))
_AUTORIZADOS = {"100", "150"}


def _a(sev: Severidade, msg: str, el: etree._Element | None = None) -> Achado:
    return Achado(sev, Camada.PROTOCOLO, msg, FONTE,
                  linha=el.sourceline if el is not None else None, regra_id="PROT-COERENCIA")


def _dt(texto: str | None) -> datetime | None:
    try:
        d = datetime.fromisoformat((texto or "").strip())
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=_SEM_FUSO)


def verificar_protocolo(info: InfoDocumento, ass: ResultadoAssinatura) -> list[Achado]:
    t = info.tipo
    if t == TipoDocumento.ENVI_NFE:
        return []
    if t in (TipoDocumento.NFE, TipoDocumento.CTE):
        if ass.presente:
            return [_a(Severidade.AVISO,
                       "XML sem protocolo de autorização (a maioria dos ERPs não importa)")]
        return []

    ns = etree.QName(info.raiz).namespace
    nome_prot, nome_ch = (("protNFe", "chNFe") if info.documento == "nfe"
                          else ("protCTe", "chCTe"))
    prot = info.raiz.find(f"{{{ns}}}{nome_prot}")
    if prot is None:
        return [_a(Severidade.ERRO, f"{info.raiz.tag.split('}')[-1]} sem protocolo de autorização",
                   info.raiz)]
    inf = prot.find(f"{{{ns}}}infProt")
    if inf is None:
        return [_a(Severidade.ERRO, "Protocolo sem o grupo infProt", prot)]

    def txt(nome: str) -> str:
        el = inf.find(f"{{{ns}}}{nome}")
        return (el.text or "").strip() if el is not None else ""

    achados: list[Achado] = []
    ch = txt(nome_ch)
    if ch != (info.chave or ""):
        achados.append(_a(Severidade.ERRO,
                          f"Protocolo pertence a outra nota (chave {ch or '(vazia)'} no "
                          f"protocolo, {info.chave} no documento)", inf))
    dig_val = txt("digVal")
    if ass.presente and ass.digest_informado and dig_val != ass.digest_informado:
        achados.append(_a(Severidade.ERRO,
                          "Digest do protocolo (digVal) difere do digest da assinatura: "
                          "o XML foi alterado depois de autorizado", inf))
    if not ass.presente:
        achados.append(_a(Severidade.AVISO, "Documento autorizado sem assinatura do emitente",
                          info.elemento_doc))
    c_stat = txt("cStat")
    if c_stat not in _AUTORIZADOS:
        achados.append(_a(Severidade.AVISO,
                          f"Protocolo com cStat {c_stat or '(vazio)'} ({txt('xMotivo')}): "
                          "documento não autorizado", inf))
    if not re.fullmatch(r"\d{15}", txt("nProt")):
        achados.append(_a(Severidade.AVISO,
                          f"Número do protocolo (nProt) inválido: {txt('nProt') or '(vazio)'}",
                          inf))
    recebido, emitido = _dt(txt("dhRecbto")), info.dh_emi
    if emitido is not None and emitido.tzinfo is None:
        emitido = emitido.replace(tzinfo=_SEM_FUSO)
    if recebido and emitido and recebido < emitido:
        achados.append(_a(Severidade.AVISO,
                          "dhRecbto anterior à emissão (dhEmi) da nota", inf))

    sig = prot.find(f"{{{DSIG}}}Signature")
    if sig is not None:
        _, problemas = verificar_signature(sig, inf, inf.get("Id") or "", FONTE, None, None)
        if problemas:
            achados.append(_a(Severidade.AVISO, "Assinatura do protocolo não confere", sig))
    return achados

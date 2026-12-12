"""Leitura segura do XML a partir de bytes."""
from __future__ import annotations

import re
from io import BytesIO

from lxml import etree

from .achado import Achado, Camada, Severidade

FONTE = "Leitura do arquivo"
_BOM = b"\xef\xbb\xbf"
_RE_ENC = re.compile(rb"^\s*<\?xml[^>]*?encoding\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE)


def _erro(msg: str, linha: int | None = None, detalhe: str | None = None) -> Achado:
    return Achado(Severidade.ERRO, Camada.LEITURA, msg, FONTE, linha=linha, detalhe=detalhe)


def ler_xml(conteudo: bytes) -> tuple[etree._ElementTree | None, list[Achado]]:
    achados: list[Achado] = []
    if not conteudo.strip():
        return None, [_erro("Arquivo vazio")]

    corpo = conteudo
    if corpo.startswith(_BOM):
        achados.append(Achado(Severidade.INFO, Camada.LEITURA,
                              "Arquivo com BOM UTF-8 (alguns sistemas recusam)", FONTE))
        corpo = corpo[len(_BOM):]

    if b"<!DOCTYPE" in corpo.upper() or b"<!ENTITY" in corpo.upper():
        achados.append(_erro("XML contém DOCTYPE/entidades, não permitido em documento fiscal"))
        return None, achados

    declarado = None
    m = _RE_ENC.match(corpo)
    if m:
        declarado = m.group(1).decode("ascii", "replace")
    nome = (declarado or "utf-8").lower().replace("_", "-")
    eh_utf8 = nome in ("utf-8", "utf8")

    try:
        corpo.decode("utf-8")
        utf8_valido = True
    except UnicodeDecodeError:
        utf8_valido = False

    if declarado is not None:
        if eh_utf8 and not utf8_valido:
            achados.append(_erro(
                f"Encoding declarado ({declarado}) não corresponde ao conteúdo: "
                "os bytes não são UTF-8 válido"))
            return None, achados
        if not eh_utf8:
            if utf8_valido and any(b > 127 for b in corpo):
                achados.append(_erro(
                    f"Encoding declarado ({declarado}) não corresponde ao conteúdo: "
                    "o arquivo foi gravado em UTF-8"))
            else:
                achados.append(Achado(
                    Severidade.AVISO, Camada.LEITURA,
                    f"Documentos fiscais devem usar UTF-8 (encoding declarado: {declarado})",
                    "MOC 7.0 – padrão de mensagens"))

    parser = etree.XMLParser(no_network=True, resolve_entities=False,
                             huge_tree=False, remove_blank_text=False)
    try:
        arvore = etree.parse(BytesIO(corpo), parser)
    except etree.XMLSyntaxError as e:
        linha = e.lineno or (e.position[0] if e.position else None)
        achados.append(_erro(f"XML mal formado: {e.msg}", linha=linha, detalhe=str(e)))
        return None, achados
    return arvore, achados

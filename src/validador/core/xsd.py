"""Validação contra os XSDs oficiais, com mensagens traduzidas."""
from __future__ import annotations

import re
from functools import lru_cache

from lxml import etree

from ..base.pacote import PacoteSchemas
from .achado import Achado, Camada, Severidade
from .deteccao import InfoDocumento
from .documento import xpath_legivel

_NS = re.compile(r"\{https?://[^}]*\}")


@lru_cache(maxsize=16)
def _schema(caminho: str) -> etree.XMLSchema:
    parser = etree.XMLParser(no_network=True, resolve_entities=False)
    return etree.XMLSchema(etree.parse(caminho, parser))


def _campo(msg: str) -> str:
    m = re.match(r"Element '([^']+)'", msg)
    return f"Campo '{m.group(1)}': " if m else ""


def traduzir_erro_xsd(msg: str) -> str:
    limpa = _NS.sub("", msg)
    if m := re.search(r"Element '([^']+)': This element is not expected\. "
                      r"Expected is (one of )?\( (.+?) \)", limpa):
        esperado = "esperado um destes" if m.group(2) else "esperado"
        return f"Elemento '{m.group(1)}' não esperado nesta posição; {esperado}: {m.group(3)}"
    if m := re.search(r"Element '([^']+)': Missing child element\(s\)\. "
                      r"Expected is (one of )?\( (.+?) \)", limpa):
        um = " (um destes)" if m.group(2) else ""
        return f"Elemento '{m.group(1)}': Falta elemento obrigatório{um}: {m.group(3)}"
    if m := re.search(r"The attribute '([^']+)' is required but missing", limpa):
        return f"{_campo(limpa)}Atributo obrigatório ausente: {m.group(1)}"
    if m := re.search(r"\[facet 'pattern'\] The value '(.*)' is not accepted by the pattern '(.*)'",
                      limpa):
        return f"{_campo(limpa)}Valor '{m.group(1)}' não atende ao formato exigido ({m.group(2)})"
    if m := re.search(r"\[facet 'maxLength'\] The value has a length of '(\d+)'; "
                      r"this exceeds the allowed maximum length of '(\d+)'", limpa):
        return f"{_campo(limpa)}Valor com {m.group(1)} caracteres excede o máximo de {m.group(2)}"
    if m := re.search(r"\[facet 'enumeration'\] The value '(.*)' is not an element of the set "
                      r"\{(.*)\}", limpa):
        return f"{_campo(limpa)}Valor '{m.group(1)}' não é um dos permitidos: {m.group(2)}"
    if "is not a valid value of the atomic type" in limpa:
        return f"{_campo(limpa)}Valor inválido para o tipo do campo"
    return limpa


_DSIG = "{http://www.w3.org/2000/09/xmldsig#}Signature"
_SO_ASSINATURA = re.compile(r"Missing child element\(s\)\. Expected is (?:one of )?\( (.+?) \)")
_ESPERADO_PRE_ASSINATURA = {"Signature", "infNFeSupl", "infCTeSupl"}


def falta_so_assinatura(mensagem: str) -> bool:
    """True se o erro do XSD é só a ausência de Signature (e do Supl, que a antecede no schema)."""
    m = _SO_ASSINATURA.search(_NS.sub("", mensagem))
    if not m:
        return False
    esperados = {x.split(":")[-1].strip() for x in m.group(1).split(",")}
    return "Signature" in esperados and esperados <= _ESPERADO_PRE_ASSINATURA


def validar_xsd(arvore: etree._ElementTree, info: InfoDocumento,
                pacote: PacoteSchemas) -> list[Achado]:
    arquivo = pacote.xsd_raiz.get(info.mensagem_xsd)
    if arquivo is None:
        return [Achado(Severidade.AVISO, Camada.XSD,
                       f"Schema para {info.mensagem_xsd} não disponível no pacote {pacote.pl_id}",
                       f"Pacote {pacote.pl_id}")]
    schema = _schema(str((pacote.diretorio / arquivo).resolve()))
    schema.validate(arvore)
    achados = []
    sem_assinatura = next(arvore.getroot().iter(_DSIG), None) is None
    for err in schema.error_log:
        xpath = None
        try:
            achados_el = arvore.xpath(err.path) if err.path else []
            if achados_el:
                xpath = xpath_legivel(achados_el[0])
        except etree.XPathError:
            pass
        if sem_assinatura and falta_so_assinatura(err.message):
            # XML ainda não assinado (uso antes da transmissão): informativo, não é rejeição
            achados.append(Achado(
                Severidade.INFO, Camada.XSD,
                "Assinatura digital (e infNFeSupl/infCTeSupl) ainda ausente: esperado antes da assinatura e da transmissão",
                f"{arquivo} ({pacote.pl_id})", detalhe=err.message, xpath=xpath, linha=err.line))
            continue
        achados.append(Achado(
            Severidade.ERRO, Camada.XSD, traduzir_erro_xsd(err.message),
            f"{arquivo} ({pacote.pl_id})", codigo_rejeicao="225", detalhe=err.message,
            xpath=xpath, linha=err.line))
    return achados

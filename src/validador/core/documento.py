"""Acesso tipado ao XML de um documento fiscal."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

from lxml import etree

from .deteccao import InfoDocumento, NS_CTE, NS_NFE


def xpath_legivel(el: etree._Element) -> str:
    """Caminho legível, ex.: /NFe/infNFe/det[2]/prod/vProd."""
    partes = []
    atual = el
    while atual is not None:
        nome = etree.QName(atual).localname
        pai = atual.getparent()
        if pai is not None:
            irmaos = [s for s in pai if s.tag == atual.tag]
            if len(irmaos) > 1:
                nome += f"[{irmaos.index(atual) + 1}]"
        partes.append(nome)
        atual = pai
    return "/" + "/".join(reversed(partes))


def chaves_elementos(raiz: etree._Element) -> dict[etree._Element, str]:
    """Mesmo resultado de xpath_legivel para cada elemento, em uma passada."""
    saida: dict[etree._Element, str] = {}
    pilha = [(raiz, "/" + etree.QName(raiz).localname)]
    while pilha:
        el, caminho = pilha.pop()
        saida[el] = caminho
        filhos = [f for f in el if isinstance(f.tag, str)]
        total: dict[str, int] = {}
        for f in filhos:
            total[f.tag] = total.get(f.tag, 0) + 1
        visto: dict[str, int] = {}
        for f in filhos:
            nome = etree.QName(f).localname
            if total[f.tag] > 1:
                visto[f.tag] = visto.get(f.tag, 0) + 1
                nome += f"[{visto[f.tag]}]"
            pilha.append((f, f"{caminho}/{nome}"))
    return saida


class DocumentoFiscal:
    def __init__(self, info: InfoDocumento):
        self.info = info
        ns = NS_NFE if info.documento == "nfe" else NS_CTE
        self._ns = {"n": ns}

    def todos(self, xpath: str) -> list[etree._Element]:
        return self.info.elemento_inf.xpath(xpath, namespaces=self._ns)

    def texto(self, xpath: str) -> str | None:
        for el in self.todos(xpath):
            t = el.text
            return t.strip() if t and t.strip() else None
        return None

    def decimal(self, xpath: str) -> Decimal | None:
        t = self.texto(xpath)
        if t is None:
            return None
        try:
            return Decimal(t)
        except InvalidOperation:
            return None

    def xpath_de(self, el: etree._Element) -> str:
        return xpath_legivel(el)

    def linha_de(self, el: etree._Element) -> int | None:
        return el.sourceline

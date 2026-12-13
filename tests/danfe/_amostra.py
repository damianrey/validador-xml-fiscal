"""Amostras de NF-e para os testes do DANFE (copiadas de tests/test_espelho.py)."""
from lxml import etree

from tests.fabrica import montar_nfe

NS = "http://www.portalfiscal.inf.br/nfe"
N = {"n": NS}


def _e(pai, nome, texto=None):
    el = etree.SubElement(pai, f"{{{NS}}}{nome}")
    if texto is not None:
        el.text = texto
    return el


def _inserir_apos(raiz, xpath_ref, el):
    ref = raiz.xpath(xpath_ref, namespaces=N)[0]
    ref.addnext(el)


def _completa(**kw) -> bytes:
    """NF-e da fábrica + destinatário, ICMS00 no item, transporte, pagamento e infAdic."""
    raiz = etree.fromstring(montar_nfe(**kw))
    dest = etree.Element(f"{{{NS}}}dest")
    _e(dest, "CPF", "12345678909")
    _e(dest, "xNome", "CLIENTE FINAL")
    end = _e(dest, "enderDest")
    for t, v in (("xLgr", "Rua B"), ("nro", "2"), ("xBairro", "Vila"), ("cMun", "3550308"),
                 ("xMun", "Sao Paulo"), ("UF", "SP"), ("CEP", "01310100")):
        _e(end, t, v)
    _e(dest, "indIEDest", "9")
    _inserir_apos(raiz, "//n:emit", dest)
    for imp in raiz.xpath("//n:det/n:imposto", namespaces=N):
        icms = _e(_e(imp, "ICMS"), "ICMS00")
        for t, v in (("orig", "0"), ("CST", "00"), ("modBC", "3"), ("vBC", "20.00"),
                     ("pICMS", "18.00"), ("vICMS", "3.60")):
            _e(icms, t, v)
    transp = etree.Element(f"{{{NS}}}transp")
    _e(transp, "modFrete", "9")
    pag = etree.Element(f"{{{NS}}}pag")
    dp = _e(pag, "detPag")
    _e(dp, "tPag", "17")
    _e(dp, "vPag", "20.00")
    inf = etree.Element(f"{{{NS}}}infAdic")
    _e(inf, "infCpl", "Obrigado pela preferencia")
    _inserir_apos(raiz, "//n:total", transp)
    transp.addnext(pag)
    pag.addnext(inf)
    return etree.tostring(raiz, xml_declaration=True, encoding="UTF-8")

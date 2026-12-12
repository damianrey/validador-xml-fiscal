from decimal import Decimal

from lxml import etree

from tests.fabrica import montar_nfe
from validador.core.deteccao import detectar
from validador.core.documento import DocumentoFiscal


def _doc(**kw):
    info, _ = detectar(etree.ElementTree(etree.fromstring(montar_nfe(**kw))))
    return DocumentoFiscal(info)


def test_texto_e_decimal():
    d = _doc()
    assert d.texto("n:ide/n:nNF") == "123"
    assert d.decimal("n:total/n:ICMSTot/n:vProd") == Decimal("20.00")


def test_campo_ausente_none():
    d = _doc()
    assert d.texto("n:ide/n:naoexiste") is None
    assert d.decimal("n:ide/n:naoexiste") is None


def test_xpath_de_segundo_item():
    itens = ((Decimal("1"), Decimal("1.00"), Decimal("1.00"), "5102"),) * 2
    d = _doc(itens=itens)
    el = d.todos("n:det/n:prod/n:vProd")[1]
    assert d.xpath_de(el).endswith("det[2]/prod/vProd")
    assert d.xpath_de(el).startswith("/NFe/infNFe/")
    assert isinstance(d.linha_de(el), int)

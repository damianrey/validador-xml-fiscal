import hashlib
import time
from decimal import Decimal
from pathlib import Path

from lxml import etree

from tests.fabrica import montar_nfe
from validador.core.documento import chaves_elementos, xpath_legivel
from validador.validador import validar_bytes


def _nota_grande() -> etree._Element:
    itens = tuple((Decimal("1"), Decimal("1.00"), Decimal("1.00"), "5102") for _ in range(990))
    return etree.fromstring(montar_nfe(itens=itens, v_prod=Decimal("990.00"),
                                       v_nf=Decimal("990.00")))


def _elementos(raiz):
    return [e for e in raiz.iter() if isinstance(e.tag, str)]


def test_chaves_iguais_a_xpath_legivel_em_nota_grande():
    raiz = _nota_grande()
    ch = chaves_elementos(raiz)
    for el in _elementos(raiz):
        assert ch[el] == xpath_legivel(el)


def test_chaves_rapido():
    raiz = _nota_grande()
    t0 = time.perf_counter()
    chaves_elementos(raiz)
    assert time.perf_counter() - t0 < 0.3


def test_chaves_ignora_comentario_e_pi():
    raiz = etree.fromstring(b"<a><!--c--><?p x?><b/><b/></a>")
    assert set(chaves_elementos(raiz).values()) == {"/a", "/a/b[1]", "/a/b[2]"}


def test_nfeproc_comeca_em_nfeproc():
    raiz = etree.fromstring(montar_nfe(proc=True))
    vnf = [e for e in _elementos(raiz) if etree.QName(e).localname == "vNF"][0]
    c = chaves_elementos(raiz)[vnf]
    assert c.startswith("/nfeProc/NFe/infNFe") and c.endswith("/total/ICMSTot/vNF")


def test_resultado_tem_sha256(amb):
    r = validar_bytes(b"<x", Path("a.xml"), amb)
    assert r.sha256 == hashlib.sha256(b"<x").hexdigest()
    assert r.para_dict()["sha256"] == r.sha256

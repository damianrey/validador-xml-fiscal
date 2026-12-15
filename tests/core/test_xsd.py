from datetime import date
from pathlib import Path

import pytest
from lxml import etree

from tests.fabrica import montar_nfe
from validador.base.pacote import PacoteSchemas
from validador.core.achado import Camada, Severidade
from validador.core.deteccao import detectar
from validador.core.xsd import traduzir_erro_xsd, validar_xsd

MINI = Path(__file__).resolve().parents[1] / "dados" / "mini_xsd"
NS = "{http://www.portalfiscal.inf.br/nfe}"


def _pacote(raiz=None):
    return PacoteSchemas("PL_MINI", "nfe", "4.00", MINI, date(2026, 1, 1), None, True,
                         raiz or {"NFe": "nfe_v4.00.xsd", "nfeProc": "procNFe_v4.00.xsd"},
                         "importada")


def _validar(dados: bytes, pacote=None):
    arv = etree.ElementTree(etree.fromstring(dados))
    info, _ = detectar(arv)
    return validar_xsd(arv, info, pacote or _pacote())


def test_valido_sem_achados():
    assert _validar(montar_nfe()) == []


def test_valido_nfe_proc():
    assert _validar(montar_nfe(proc=True)) == []


def test_pattern_traduzido():
    ach = _validar(montar_nfe(nnf="0"))
    a = ach[0]
    assert a.codigo_rejeicao == "225" and a.camada == Camada.XSD and a.severidade == Severidade.ERRO
    assert "não atende ao formato" in a.mensagem and a.linha is not None
    assert a.xpath.endswith("ide/nNF") and "nfe_v4.00.xsd" in a.fonte and "PL_MINI" in a.fonte
    assert "[facet 'pattern']" in a.detalhe


def test_tamanho_traduzido():
    ach = _validar(montar_nfe().replace(b"EMPRESA TESTE LTDA", b"X" * 61))
    assert "Valor com 61 caracteres excede o máximo de 60" in ach[0].mensagem


def test_elemento_inesperado_e_faltando():
    dados = montar_nfe()
    a = _validar(dados.replace(b"<nNF>123</nNF>", b""))[0]
    assert "Elemento 'dhEmi' não esperado nesta posição; esperado: nNF" in a.mensagem
    b = _validar(dados.replace(b"<verProc>teste</verProc>", b""))[0]
    assert "Falta elemento obrigatório: verProc" in b.mensagem


def test_atributo_obrigatorio():
    a = _validar(montar_nfe().replace(b'versao="4.00" ', b""))[0]
    assert "Atributo obrigatório ausente: versao" in a.mensagem


def test_mensagem_sem_schema_no_pacote():
    arv = etree.ElementTree(etree.fromstring(montar_nfe(envi=True)))
    info, _ = detectar(arv)
    ach = validar_xsd(arv, info, _pacote())
    assert [a.severidade for a in ach] == [Severidade.AVISO]
    assert "enviNFe" in ach[0].mensagem and "PL_MINI" in ach[0].mensagem


@pytest.mark.parametrize("bruto,esperado", [
    (f"Element '{NS}infNFe': This element is not expected. Expected is ( {NS}ide ).",
     "Elemento 'infNFe' não esperado nesta posição; esperado: ide"),
    (f"Element '{NS}ide': Missing child element(s). Expected is one of ( {NS}a, {NS}b ).",
     "Falta elemento obrigatório (um destes): a, b"),
    (f"Element '{NS}x': [facet 'pattern'] The value 'Z' is not accepted by the pattern '[0-9]+'.",
     "Valor 'Z' não atende ao formato exigido ([0-9]+)"),
    (f"Element '{NS}x': [facet 'maxLength'] The value has a length of '9'; this exceeds the allowed maximum length of '5'.",
     "Valor com 9 caracteres excede o máximo de 5"),
    (f"Element '{NS}x': [facet 'enumeration'] The value 'Z' is not an element of the set {{'A', 'B'}}.",
     "Valor 'Z' não é um dos permitidos: 'A', 'B'"),
    (f"Element '{NS}x': 'Z' is not a valid value of the atomic type '{NS}T'.",
     "Valor inválido para o tipo do campo"),
    (f"Element '{NS}infNFe': This element is not expected. Expected is one of ( {NS}x, {NS}y ).",
     "Elemento 'infNFe' não esperado nesta posição; esperado um destes: x, y"),
    (f"Mensagem {NS}desconhecida do libxml2", "Mensagem desconhecida do libxml2"),
])
def test_traduzir_erro_xsd(bruto, esperado):
    assert esperado in traduzir_erro_xsd(bruto)


def test_falta_so_a_assinatura_nao_e_erro():
    from validador.core.xsd import falta_so_assinatura
    base = "Element '{http://www.portalfiscal.inf.br/nfe}NFe': Missing child element(s). Expected is "
    assert falta_so_assinatura(base + "one of ( {http://www.portalfiscal.inf.br/nfe}infNFeSupl, {http://www.w3.org/2000/09/xmldsig#}Signature ).")
    assert falta_so_assinatura(base + "( {http://www.w3.org/2000/09/xmldsig#}Signature ).")
    # outro elemento obrigatório faltando continua sendo erro
    assert not falta_so_assinatura(base.replace("NFe", "ide") + "( {http://www.portalfiscal.inf.br/nfe}cUF ).")
    assert not falta_so_assinatura("Element 'x': This element is not expected.")

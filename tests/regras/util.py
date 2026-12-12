from lxml import etree

from validador.base.tabelas import Tabelas
from validador.core.deteccao import detectar
from validador.core.documento import DocumentoFiscal
from validador.regras import motor
from validador.regras.motor import carregar_regras, executar_regras
from tests.base.test_tabelas import PASTA

carregar_regras()


def rodar(dados: bytes, *ids: str):
    """Executa só as regras cujo id começa com algum dos prefixos dados."""
    info, _ = detectar(etree.ElementTree(etree.fromstring(dados)))
    sel = [r for r in motor.REGRAS if r[0].id.startswith(ids)]
    assert sel, f"nenhuma regra com prefixo {ids}"
    return executar_regras(DocumentoFiscal(info), Tabelas(PASTA), sel)

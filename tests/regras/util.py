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


def com(dados: bytes, *trocas: tuple[str, str]) -> bytes:
    """Troca trechos do XML (cada um deve existir exatamente uma vez)."""
    s = dados.decode("utf-8")
    for a, b in trocas:
        assert s.count(a) == 1, (a, s.count(a))
        s = s.replace(a, b)
    return s.encode("utf-8")


def ide_mais(dados: bytes, trecho: str) -> bytes:
    """Acrescenta elementos ao final de <ide>."""
    return com(dados, ("</ide>", trecho + "</ide>"))


def codigos(achados) -> list[str]:
    return sorted(a.codigo_rejeicao for a in achados)

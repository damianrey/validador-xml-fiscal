from decimal import Decimal as D

from tests.fabrica import montar_nfe
from tests.regras.util import rodar
from validador.core.achado import Severidade

IDS = ("NFE-CFOP", "NFE-EMIT-CMUN")


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *IDS) == []


def test_cfop_de_saida_em_nota_de_entrada():
    ach = rodar(montar_nfe(tp_nf="0"), *IDS)  # CFOP 5102 com tpNF=0
    assert len(ach) == 1 and ach[0].regra_id == "NFE-CFOP-TPNF"
    assert ach[0].codigo_rejeicao is None and ach[0].severidade == Severidade.AVISO
    assert "Item 1" in ach[0].mensagem and "saída" in ach[0].mensagem


def test_cfop_de_entrada_em_nota_de_saida():
    itens = ((D("1"), D("1.00"), D("1.00"), "1102"),)
    ach = rodar(montar_nfe(tp_nf="1", itens=itens), *IDS)
    assert len(ach) == 1 and ach[0].codigo_rejeicao is None and "entrada" in ach[0].mensagem


def test_municipio_de_outra_uf_273():
    ach = rodar(montar_nfe(uf_emit="RJ", cmun_emit="3550308"), *IDS)
    a = [a for a in ach if a.codigo_rejeicao == "273"]
    assert len(a) == 1 and "3550308" in a[0].mensagem and "RJ" in a[0].mensagem


def test_municipio_inexistente_aviso_sem_codigo():
    ach = rodar(montar_nfe(cmun_emit="3599999"), *IDS)
    a = [a for a in ach if a.regra_id == "NFE-EMIT-CMUN-EXISTE"]
    assert len(a) == 1 and a[0].severidade == Severidade.AVISO and a[0].codigo_rejeicao is None

from decimal import Decimal as D

from tests.fabrica import montar_nfe
from tests.regras.util import rodar

IDS = ("NFE-TOT", "NFE-ITEM")


def _cods(ach):
    return sorted(a.codigo_rejeicao for a in ach)


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *IDS) == []


def test_total_produtos_diferente_564():
    ach = rodar(montar_nfe(v_prod=D("21.00")), *IDS)
    assert _cods(ach) == ["564"]
    assert "vProd=21.00" in ach[0].mensagem and "20.00" in ach[0].mensagem
    assert ach[0].xpath.endswith("total/ICMSTot/vProd")


def test_vnf_diferente_610():
    ach = rodar(montar_nfe(v_nf=D("19.99")), *IDS)
    assert _cods(ach) == ["610"] and "19.99" in ach[0].mensagem


def test_vnf_considera_frete_e_desconto():
    dados = montar_nfe(v_nf=D("25.00")).replace(
        b"<vFrete>0.00</vFrete>", b"<vFrete>7.00</vFrete>").replace(
        b"<vDesc>0.00</vDesc>", b"<vDesc>2.00</vDesc>")
    assert rodar(dados, *IDS) == []  # 20 - 2 + 7 = 25


def test_item_dentro_da_tolerancia_sem_629():
    itens = ((D("3"), D("3.333"), D("10.00"), "5102"),)
    assert rodar(montar_nfe(itens=itens), *IDS) == []


def test_item_vprod_diferente_629():
    ach = rodar(montar_nfe(itens=((D("2"), D("10.00"), D("20.02"), "5102"),)), *IDS)
    assert _cods(ach) == ["629"] and "Item 1" in ach[0].mensagem
    assert ach[0].xpath.endswith("det/prod/vProd")


def test_629_aponta_o_item_correto():
    itens = ((D("1"), D("5.00"), D("5.00"), "5102"), (D("2"), D("10.00"), D("20.50"), "5102"))
    ach = rodar(montar_nfe(itens=itens), *IDS)
    assert _cods(ach) == ["629"] and "Item 2" in ach[0].mensagem
    assert "det[2]/prod/vProd" in ach[0].xpath


def test_ind_tot_zero_fora_da_soma():
    itens = ((D("1"), D("10.00"), D("10.00"), "5102"), (D("1"), D("5.00"), D("5.00"), "5102", 0))
    assert rodar(montar_nfe(itens=itens), *IDS) == []


def test_icms_desonerado_nao_gera_610_com_codigo():
    dados = montar_nfe().replace(b"<vICMSDeson>0.00</vICMSDeson>", b"<vICMSDeson>5.00</vICMSDeson>")
    ach = rodar(dados, *IDS)  # fórmula antiga daria 15.00 ≠ 20.00
    assert [a.codigo_rejeicao for a in ach] == [None]
    assert ach[0].severidade.value == "AVISO" and "conferência manual" in ach[0].mensagem


def test_nota_com_servicos_nao_gera_564_nem_610_com_codigo():
    dados = montar_nfe(v_prod=D("21.00"), v_nf=D("40.00")).replace(
        b"</total>", b"<ISSQNtot><vServ>10.00</vServ></ISSQNtot></total>")
    ach = rodar(dados, *IDS)
    assert ach and all(a.codigo_rejeicao is None and a.severidade.value == "AVISO" for a in ach)

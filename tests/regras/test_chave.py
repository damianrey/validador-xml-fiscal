from decimal import Decimal

from tests.fabrica import montar_chave, montar_nfe
from tests.regras.util import rodar
from validador.core.achado import Severidade

IDS = ("NFE-CHAVE", "NFE-EMIT-CNPJ")


def _codigos(ach):
    return [(a.codigo_rejeicao, a.regra_id) for a in ach]


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *IDS) == []


def test_dv_trocado_236():
    c = montar_chave()
    ruim = c[:-1] + str((int(c[-1]) + 1) % 10)
    ach = rodar(montar_nfe(chave=ruim), *IDS)
    assert [a for a in ach if a.codigo_rejeicao == "236"]
    assert "Dígito verificador" in ach[0].mensagem and ach[0].severidade == Severidade.ERRO


def test_cdv_diferente_do_id_236():
    dv = montar_chave()[-1]
    outro = str((int(dv) + 1) % 10)
    dados = montar_nfe().replace(f"<cDV>{dv}</cDV>".encode(), f"<cDV>{outro}</cDV>".encode())
    ach = rodar(dados, *IDS)
    assert any(a.codigo_rejeicao == "236" and "cDV" in a.mensagem for a in ach)


def test_numero_diferente_da_chave_502():
    ach = rodar(montar_nfe(nnf="124", chave=montar_chave(nnf="123")), *IDS)
    a = [a for a in ach if a.codigo_rejeicao == "502"]
    assert len(a) == 1 and "nNF" in a[0].mensagem and a[0].xpath.endswith("ide/nNF")


def test_aamm_diferente_502():
    chave = montar_chave(dh_emi="2026-11-10T10:00:00-03:00")
    ach = rodar(montar_nfe(dh_emi="2026-12-05T10:00:00-03:00", chave=chave), *IDS)
    assert any(a.codigo_rejeicao == "502" and "AAMM" in a.mensagem for a in ach)


def test_cnpj_invalido_207():
    ach = rodar(montar_nfe(cnpj="11222333000182"), *IDS)
    assert _codigos(ach) == [("207", "NFE-EMIT-CNPJ")]


def test_cnpj_alfanumerico_sem_falso_positivo():
    assert rodar(montar_nfe(cnpj="12ABC34501DE35"), *IDS) == []


def test_campo_ausente_nao_gera_502_falso():
    dados = montar_nfe().replace(b"<nNF>123</nNF>", b"").replace(b"<CNPJ>11222333000181</CNPJ>", b"")
    assert [a for a in rodar(dados, *IDS) if a.codigo_rejeicao == "502"] == []

import pytest

from validador.core.digitos import cnpj_valido, cpf_valido


@pytest.mark.parametrize("cnpj,ok", [
    ("11222333000181", True),
    ("11222333000182", False),
    ("11111111111111", False),
    ("12ABC34501DE35", True),   # exemplo oficial do CNPJ alfanumérico
    ("12ABC34501DE34", False),
    ("1122233300018", False),
    ("12abc34501de35", False),  # minúsculas não são válidas
])
def test_cnpj(cnpj, ok):
    assert cnpj_valido(cnpj) is ok


@pytest.mark.parametrize("cpf,ok", [
    ("52998224725", True), ("52998224726", False), ("11111111111", False), ("123", False),
])
def test_cpf(cpf, ok):
    assert cpf_valido(cpf) is ok

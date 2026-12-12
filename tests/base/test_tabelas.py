from pathlib import Path

import pytest

from validador.base.tabelas import Tabelas

PASTA = Path(__file__).resolve().parents[2] / "base_embutida" / "tabelas"


@pytest.fixture(scope="module")
def t():
    return Tabelas(PASTA)


def test_uf(t):
    assert t.cuf_para_uf("35") == "SP"
    assert t.uf_para_cuf("RS") == "43"
    assert t.cuf_para_uf("00") is None and t.uf_para_cuf("XX") is None
    assert t.uf_para_cuf("EX") == "99"


def test_municipios(t):
    assert t.municipio_existe("3550308")
    assert t.uf_do_municipio("3550308") == "SP"
    assert t.municipio_existe("3599999") is False
    assert t.uf_do_municipio("3599999") is None


def test_tabela_municipios_completa(t):
    assert len(t._municipios) > 5500

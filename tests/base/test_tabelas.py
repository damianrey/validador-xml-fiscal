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
    assert t.total("municipios") > 5500


def test_ncm_e_utrib(t):
    assert t.ncm_existe("01012100") and not t.ncm_existe("12345678")
    assert t.ncm_existe("01012100", "20270101") and not t.ncm_existe("01012100", "20200101")
    assert t.utrib_exportacao("01012100") == "UN" and t.utrib_exportacao("00000000") is None


def test_db_embutido_esta_atualizado_com_os_csv(tmp_path):
    from validador.base.tabelas import construir_db
    construir_db(PASTA, tmp_path / "tabelas.db")
    emb = Tabelas(PASTA)
    ext = Tabelas(PASTA, db_externo=tmp_path / "tabelas.db")
    assert emb.fontes() == ext.fontes()
    assert any(f[0] == "ncm" and f[2] == "2026-12-13" for f in ext.fontes())
    assert ext.uf_do_municipio("3550308") == "SP"


def test_db_embutido_nao_esta_defasado_em_relacao_aos_csv():
    """Se falhar: rode `python tools/gerar_tabelas_db.py` e commite o tabelas.db."""
    import csv
    emb = {tab: n for tab, _f, _v, n in Tabelas(PASTA).fontes()}
    for arq in PASTA.glob("*.csv"):
        with arq.open(encoding="utf-8", newline="") as f:
            linhas = sum(1 for _ in csv.reader(f, delimiter=";")) - 1
        assert emb.get(arq.stem) == linhas, arq.name

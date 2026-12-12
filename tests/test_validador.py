import shutil
from datetime import date
from decimal import Decimal as D
from pathlib import Path

import pytest

from tests.base.test_tabelas import PASTA
from tests.fabrica import montar_nfe
from validador import validador as v
from validador.base.pacote import PacoteSchemas
from validador.base.registro import RegistroBase
from validador.base.tabelas import Tabelas
from validador.core.achado import Camada, Severidade

MINI = Path(__file__).resolve().parent / "dados" / "mini_xsd"


@pytest.fixture()
def amb(tmp_path):
    d = tmp_path / "base" / "PL_MINI"
    d.mkdir(parents=True)
    for f in MINI.glob("*.xsd"):
        shutil.copy(f, d)
    PacoteSchemas("PL_MINI", "nfe", "4.00", d, date(2026, 1, 1), None, True,
                  {"NFe": "nfe_v4.00.xsd", "nfeProc": "procNFe_v4.00.xsd"}, "importada").salvar()
    return v.Ambiente(RegistroBase([tmp_path / "base"]), Tabelas(PASTA))


def test_nfe_padrao_sem_erro(amb):
    r = v.validar_bytes(montar_nfe(), Path("a.xml"), amb)
    assert not r.tem_erro and r.provavel_rejeicao is None
    assert (r.tipo, r.modelo, r.pacote_id) == ("NFE", 55, "PL_MINI")
    assert r.emitente == "EMPRESA TESTE LTDA" and r.versao_regras and len(r.chave) == 44


def test_vprod_errado_aponta_564(amb):
    r = v.validar_bytes(montar_nfe(v_prod=D("21.00")), Path("a.xml"), amb)
    assert r.tem_erro and r.provavel_rejeicao.codigo_rejeicao == "564"


def test_xsd_e_regras_juntos_xsd_primeiro(amb):
    dados = montar_nfe(nnf="0", v_prod=D("21.00"))
    r = v.validar_bytes(dados, Path("a.xml"), amb)
    assert r.provavel_rejeicao.codigo_rejeicao == "225"
    assert {a.camada for a in r.achados} >= {Camada.XSD, Camada.REGRA}


@pytest.mark.parametrize("dh", ["2026-11-10T10:00:00", "2026-11-10T10:00:00-02:00",
                                "2026-11-10T10:00:00+00:00"])
def test_fusos_diferentes_nao_quebram(amb, dh):
    r = v.validar_bytes(montar_nfe(dh_emi=dh), Path("a.xml"), amb)
    assert r.pacote_id == "PL_MINI" and not any("Erro interno" in a.mensagem for a in r.achados)


def test_excecao_inesperada_vira_achado(amb, monkeypatch):
    def quebra(*a, **k):
        raise RuntimeError("boom")
    monkeypatch.setattr(v, "executar_regras", quebra)
    r = v.validar_bytes(montar_nfe(), Path("a.xml"), amb)
    assert any(a.severidade == Severidade.ERRO and "Erro interno: RuntimeError: boom" in a.mensagem
               for a in r.achados)


def test_validar_arquivo_inexistente(amb, tmp_path):
    r = v.validar_arquivo(tmp_path / "nao_existe.xml", amb)
    assert r.tem_erro and "Não foi possível ler o arquivo" in r.achados[0].mensagem


def test_pasta_com_arquivos_ruins_continua(amb, tmp_path):
    p = tmp_path / "lote"
    (p / "sub").mkdir(parents=True)
    (p / "ok.xml").write_bytes(montar_nfe())
    (p / "vazio.xml").write_bytes(b"")
    (p / "evento.xml").write_bytes(b'<procEventoNFe xmlns="http://www.portalfiscal.inf.br/nfe"/>')
    (p / "texto.xml").write_bytes("isto não é xml".encode())
    (p / "sub" / "fundo.XML").write_bytes(montar_nfe())
    (p / "ignorar.txt").write_text("x")
    res = list(v.validar_pasta(p, amb))
    assert [r.caminho.name for r in res] == ["evento.xml", "ok.xml", "texto.xml", "vazio.xml"]
    por = {r.caminho.name: r for r in res}
    assert not por["ok.xml"].tem_erro
    assert "não suportado" in por["evento.xml"].achados[0].mensagem
    assert por["texto.xml"].achados[0].camada == Camada.LEITURA
    assert por["vazio.xml"].achados[0].camada == Camada.LEITURA
    rec = [r.caminho.name for r in v.validar_pasta(p, amb, recursivo=True)]
    assert "fundo.XML" in rec and len(rec) == 5

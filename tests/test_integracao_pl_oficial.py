"""Integração contra os XSDs oficiais embutidos (PLs baixados dos portais NF-e/CT-e)."""
from datetime import date
from pathlib import Path

import pytest

from tests.fabrica import montar_nfe
from validador import validador as v
from validador.base.paths import pasta_embutida
from validador.base.registro import RegistroBase
from validador.base.tabelas import Tabelas
from validador.core.achado import Camada, Severidade

SCHEMAS = pasta_embutida() / "schemas"
pytestmark = pytest.mark.skipif(not any(SCHEMAS.glob("*/nfe_v4.00.xsd")),
                                reason="PL oficial de NF-e não embutido")
DH = "2026-12-10T10:00:00-03:00"


@pytest.fixture(scope="module")
def amb():
    return v.Ambiente(RegistroBase([SCHEMAS]), Tabelas(pasta_embutida() / "tabelas"))


def test_nfe_minima_roda_sem_excecao_e_com_mensagens_legiveis(amb):
    r = v.validar_bytes(montar_nfe(dh_emi=DH), Path("a.xml"), amb)
    xsd = [a for a in r.achados if a.camada == Camada.XSD]
    assert r.pacote_id == "PL_010i_v1.02"
    assert xsd, "a NF-e mínima da fábrica não é válida no schema oficial; esperado ao menos um erro"
    erros = [a for a in xsd if a.severidade == Severidade.ERRO]
    assert erros and all(a.mensagem and a.linha and a.codigo_rejeicao == "225" for a in erros)
    # ausência de Signature/infNFeSupl (XML pré-assinatura) é só informativa, sem código de rejeição
    assert all(a.severidade == Severidade.INFO and a.codigo_rejeicao is None for a in xsd if a not in erros)
    assert not any("Erro interno" in a.mensagem for a in r.achados)
    assert any("vigência não confirmada" in a.mensagem for a in r.achados)


def test_nnf_zero_gera_erro_xsd_traduzido(amb):
    r = v.validar_bytes(montar_nfe(nnf="0", dh_emi=DH), Path("a.xml"), amb)
    a = [a for a in r.achados if a.camada == Camada.XSD and (a.xpath or "").endswith("ide/nNF")]
    assert a and a[0].severidade == Severidade.ERRO
    assert "não atende ao formato" in a[0].mensagem


def test_schema_de_nfe_proc_e_envi_disponiveis(amb):
    for kw in ({"proc": True}, {"envi": True}):
        r = v.validar_bytes(montar_nfe(dh_emi=DH, **kw), Path("a.xml"), amb)
        assert not any("não disponível no pacote" in a.mensagem for a in r.achados), kw


def test_pacote_de_cte_compilado_e_selecionavel(amb):
    pac, ach = amb.registro.selecionar("cte", "4.00", date(2026, 12, 10))
    assert pac is not None and set(pac.xsd_raiz) == {"CTe", "cteProc"}
    assert (pac.diretorio / pac.xsd_raiz["CTe"]).exists()


def test_regras_ignoradas_por_vigencia_sao_listadas_e_dh_emi_simula(amb):
    from datetime import datetime, timedelta, timezone
    xml = montar_nfe(dh_emi="2026-12-15T10:00:00-03:00")
    r = v.validar_bytes(xml, Path("a.xml"), amb)
    ign = [a for a in r.achados if "não foram aplicadas" in a.mensagem]
    assert len(ign) == 1 and ign[0].severidade == Severidade.INFO
    assert "NFE-RTC-VNFTOT (a partir de 2027-04-26" in ign[0].detalhe and "1094" in ign[0].detalhe
    # simulando 2027-06-01 as regras RTC entram e não há mais a regra de 26/04/2027 na lista
    sim = datetime(2027, 6, 1, 12, tzinfo=timezone(timedelta(hours=-3)))
    r2 = v.validar_bytes(xml, Path("a.xml"), amb, dh_emi=sim)
    assert any("dhEmi simulada" in a.mensagem for a in r2.achados) and r2.dh_emi == sim
    det2 = next((a.detalhe for a in r2.achados if "não foram aplicadas" in a.mensagem), "") or ""
    assert "NFE-RTC-VNFTOT" not in det2

from pathlib import Path

import pytest
from lxml import etree

from tests.fabrica import montar_nfe
from tests.pki import gerar_pki
from validador import cli
from validador import validador as v
from validador.base.cadeia_icp import CadeiaICP
from validador.core.achado import Camada, Severidade
from validador.core.assinatura import DSIG
from validador.validador import Ambiente

PKI = gerar_pki()


@pytest.fixture()
def amb_ass(amb):
    amb.cadeia = CadeiaICP([PKI.raiz], [PKI.intermediaria])
    return amb


def _msgs(r, sev=None):
    return [a.mensagem for a in r.achados if sev is None or a.severidade == sev]


def test_nfeproc_assinado_sem_erros_e_com_info_de_assinatura(amb_ass):
    r = v.validar_bytes(montar_nfe(proc=True, assinar=PKI), Path("a.xml"), amb_ass)
    assert not r.tem_erro and r.contagem[Severidade.AVISO] == 0, _msgs(r)
    info = [a for a in r.achados if a.camada == Camada.ASSINATURA]
    assert len(info) == 1 and info[0].severidade == Severidade.INFO
    assert "Assinatura do emitente íntegra (titular: EMPRESA TESTE LTDA" in info[0].mensagem
    assert "11222333000181" in info[0].mensagem


def test_xml_alterado_apos_assinar_aponta_297_como_provavel_rejeicao(amb_ass):
    xml = montar_nfe(assinar=PKI).replace(b"<xProd>Produto 1", b"<xProd>Produto X")
    r = v.validar_bytes(xml, Path("a.xml"), amb_ass)
    assert r.tem_erro and r.provavel_rejeicao is not None
    assert r.provavel_rejeicao.codigo_rejeicao == "297"


def test_nfe_nao_assinada_gera_apenas_info(amb_ass):
    r = v.validar_bytes(montar_nfe(), Path("a.xml"), amb_ass)
    assert not r.tem_erro and r.contagem[Severidade.AVISO] == 0
    assert "Documento não assinado" in _msgs(r, Severidade.INFO)


def test_cadeia_vazia_no_ambiente_gera_aviso_nao_erro(amb):
    assert amb.cadeia.sem_raizes
    r = v.validar_bytes(montar_nfe(assinar=PKI), Path("a.xml"), amb)
    assert not r.tem_erro
    assert any("cadeia não verificada" in m for m in _msgs(r, Severidade.AVISO))


def test_cli_mostra_assinatura(monkeypatch, amb_ass, tmp_path, capsys):
    f = tmp_path / "assinado.xml"
    f.write_bytes(montar_nfe(proc=True, assinar=PKI))
    monkeypatch.setattr(Ambiente, "padrao", classmethod(lambda cls: amb_ass))
    assert cli.main(["validar", str(f)]) == 0
    assert "Assinatura do emitente íntegra" in capsys.readouterr().out


@pytest.mark.parametrize("lixo", ["!!!lixo!!!", "QUJDRA=="])
def test_pipeline_nunca_levanta_com_assinatura_corrompida(amb_ass, lixo):
    r0 = etree.fromstring(montar_nfe(assinar=PKI))
    r0.find(f".//{{{DSIG}}}SignatureValue").text = lixo
    r = v.validar_bytes(etree.tostring(r0), Path("a.xml"), amb_ass)
    assert r.tem_erro and not any("Erro interno" in m for m in _msgs(r))
    assert r.provavel_rejeicao.codigo_rejeicao == "297"

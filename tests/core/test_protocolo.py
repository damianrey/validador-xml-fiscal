from lxml import etree

from tests.assinar import assinar_elemento
from tests.fabrica import montar_cte, montar_nfe
from tests.pki import gerar_pki
from validador.core.achado import Camada, Severidade
from validador.core.assinatura import DSIG, verificar_assinatura
from validador.core.deteccao import detectar
from validador.core.protocolo import verificar_protocolo

PKI = gerar_pki()


def _rodar(xml: bytes):
    info, _ = detectar(etree.ElementTree(etree.fromstring(xml)))
    ass, _ = verificar_assinatura(info)
    return verificar_protocolo(info, ass)


def _msgs(ach):
    return " | ".join(a.mensagem for a in ach)


def _sev(ach, sev):
    return [a for a in ach if a.severidade == sev]


def _mut(xml: bytes, fn) -> bytes:
    r = etree.fromstring(xml)
    fn(r)
    return etree.tostring(r)


def test_nfeproc_assinado_e_coerente_sem_achados():
    assert _rodar(montar_nfe(proc=True, assinar=PKI)) == []


def test_cteproc_coerente_sem_achados():
    assert _rodar(montar_cte(proc=True, assinar=PKI)) == []


def test_nfe_assinada_sem_protocolo_aviso():
    ach = _rodar(montar_nfe(assinar=PKI))
    assert [a.severidade for a in ach] == [Severidade.AVISO]
    assert "sem protocolo" in ach[0].mensagem and ach[0].camada == Camada.PROTOCOLO


def test_nfe_sem_assinatura_nem_protocolo_nada():
    assert _rodar(montar_nfe()) == []
    assert _rodar(montar_cte()) == []


def test_envinfe_nao_verifica_protocolo():
    assert _rodar(montar_nfe(envi=True, assinar=PKI)) == []


def test_protocolo_de_outra_chave_erro():
    xml = _mut(montar_nfe(proc=True, assinar=PKI),
               lambda r: r.find(".//{*}chNFe").__setattr__("text", "3" * 44))
    erros = _sev(_rodar(xml), Severidade.ERRO)
    assert len(erros) == 1 and "outra nota" in erros[0].mensagem


def test_digval_diferente_do_digest_erro():
    erros = _sev(_rodar(montar_nfe(proc=True, assinar=PKI, digval="XXXX")), Severidade.ERRO)
    assert len(erros) == 1 and "alterado depois de autorizado" in erros[0].mensagem


def test_cstat_nao_autorizado_aviso():
    xml = _mut(montar_nfe(proc=True, assinar=PKI),
               lambda r: r.find(".//{*}cStat").__setattr__("text", "110"))
    ach = _rodar(xml)
    assert _sev(ach, Severidade.ERRO) == [] and "cStat 110" in _msgs(ach)


def test_nprot_invalido_e_dhrecbto_anterior_aviso():
    def f(r):
        r.find(".//{*}nProt").text = "123"
        r.find(".//{*}dhRecbto").text = "2026-11-09T10:00:00-03:00"
    ach = _rodar(_mut(montar_nfe(proc=True, assinar=PKI), f))
    assert "nProt" in _msgs(ach) and "dhRecbto anterior" in _msgs(ach)
    assert _sev(ach, Severidade.ERRO) == []


def test_proc_sem_prot_erro():
    def f(r):
        r.remove(r.find("{*}protNFe"))
    erros = _sev(_rodar(_mut(montar_nfe(proc=True, assinar=PKI), f)), Severidade.ERRO)
    assert len(erros) == 1 and "sem protocolo" in erros[0].mensagem


def test_proc_sem_assinatura_aviso():
    ach = _rodar(montar_nfe(proc=True))
    assert "sem assinatura do emitente" in _msgs(ach) and _sev(ach, Severidade.ERRO) == []


def _com_assinatura_no_protocolo(adulterar: bool) -> bytes:
    r = etree.fromstring(montar_nfe(proc=True, assinar=PKI))
    prot = r.find("{*}protNFe")
    prot.find("{*}infProt").set("Id", "ID135260000000001")
    assinar_elemento(prot, PKI)
    if adulterar:
        prot.find(".//{*}xMotivo").text = "Outro motivo"
    return etree.tostring(r)


def test_assinatura_do_protocolo_valida_sem_achados():
    assert _rodar(_com_assinatura_no_protocolo(False)) == []
    assert etree.fromstring(_com_assinatura_no_protocolo(False)).find(
        f"{{*}}protNFe/{{{DSIG}}}Signature") is not None


def test_assinatura_do_protocolo_adulterada_aviso():
    ach = _rodar(_com_assinatura_no_protocolo(True))
    assert "Assinatura do protocolo não confere" in _msgs(ach)
    assert _sev(ach, Severidade.ERRO) == []


def test_nenhum_achado_de_protocolo_tem_codigo():
    casos = [montar_nfe(proc=True, assinar=PKI, digval="XXXX"), montar_nfe(assinar=PKI),
             montar_nfe(proc=True), _com_assinatura_no_protocolo(True)]
    for xml in casos:
        for a in _rodar(xml):
            assert a.codigo_rejeicao is None and a.camada == Camada.PROTOCOLO
            assert a.fonte == "MOC 7.0 – protocolo de autorização"

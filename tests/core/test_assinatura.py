from copy import deepcopy

import pytest
from lxml import etree

from tests.assinar import assinar_xml
from tests.fabrica import montar_cte, montar_nfe
from tests.pki import gerar_pki
from validador.core.achado import Camada, Severidade
from validador.core.assinatura import DSIG, verificar_assinatura
from validador.core.deteccao import detectar

PKI = gerar_pki()


def _info(xml: bytes):
    info, _ = detectar(etree.ElementTree(etree.fromstring(xml)))
    assert info is not None
    return info


def _mut(xml: bytes, fn) -> bytes:
    r = etree.fromstring(xml)
    fn(r)
    return etree.tostring(r)


def _q(r, nome):
    return r.find(f".//{{{DSIG}}}{nome}")


def _codigos(ach):
    return [a.codigo_rejeicao for a in ach if a.severidade == Severidade.ERRO]


def test_documento_sem_assinatura_info():
    res, ach = verificar_assinatura(_info(montar_nfe()))
    assert not res.presente and not res.integra
    assert [a.severidade for a in ach] == [Severidade.INFO]
    assert "não assinado" in ach[0].mensagem and ach[0].camada == Camada.ASSINATURA


@pytest.mark.parametrize("algo", ["sha1", "sha256"])
@pytest.mark.parametrize("fab", [montar_nfe, montar_cte])
def test_assinatura_integra_nfe_cte(algo, fab):
    res, ach = verificar_assinatura(_info(fab(assinar=PKI, algoritmo_assinatura=algo)
                                          if fab is montar_cte else
                                          fab(assinar=PKI, algoritmo_assinatura=algo)))
    assert res.presente and res.integra and ach == []
    assert res.certificado == PKI.folha
    assert res.digest_informado == res.digest_calculado


def test_valor_alterado_apos_assinar_gera_297():
    xml = montar_nfe(assinar=PKI).replace(b"<xProd>Produto 1", b"<xProd>Produto X")
    res, ach = verificar_assinatura(_info(xml))
    assert not res.integra and _codigos(ach) == ["297"]
    assert "alterado depois de assinado" in ach[0].mensagem
    assert res.digest_informado != res.digest_calculado


def test_espaco_extra_dentro_do_infnfe_gera_297():
    xml = montar_nfe(assinar=PKI).replace(b"<ide>", b"<ide> ", 1)
    res, ach = verificar_assinatura(_info(xml))
    assert not res.integra and _codigos(ach) == ["297"]


def test_referencia_para_outro_id_gera_298():
    xml = _mut(montar_nfe(assinar=PKI), lambda r: _q(r, "Reference").set("URI", "#NFe000"))
    res, ach = verificar_assinatura(_info(xml))
    assert not res.integra and _codigos(ach) == ["298"]


def test_duas_assinaturas_gera_298():
    def f(r):
        r.append(deepcopy(r.find(f"{{{DSIG}}}Signature")))
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(assinar=PKI), f)))
    assert not res.integra and _codigos(ach) == ["298"]


def test_assinatura_fora_do_documento_gera_298():
    def f(r):
        nfe = r.find("{*}NFe")
        sig = nfe.find(f"{{{DSIG}}}Signature")
        nfe.remove(sig)
        r.append(sig)
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(envi=True, assinar=PKI), f)))
    assert not res.integra and _codigos(ach) == ["298"]


def test_assinatura_dentro_do_infnfe_gera_298():
    def f(r):
        sig = r.find(f"{{{DSIG}}}Signature")
        r.remove(sig)
        r[0].append(sig)
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(assinar=PKI), f)))
    assert not res.integra and _codigos(ach) == ["298"]


def test_dois_infnfe_com_mesmo_id_gera_298():
    def f(r):
        r.append(deepcopy(r[0]))
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(assinar=PKI), f)))
    assert not res.integra and "298" in _codigos(ach)


def test_assinatura_com_prefixo_ds_tambem_integra():
    xml = assinar_xml(montar_nfe(), PKI, prefixo="ds")
    assert b"<ds:Signature" in xml
    res, ach = verificar_assinatura(_info(xml))
    assert res.integra and ach == []


@pytest.mark.parametrize("kw", [{"proc": True}, {"envi": True}])
def test_assinatura_em_nfeproc_e_envinfe_integra(kw):
    res, ach = verificar_assinatura(_info(montar_nfe(assinar=PKI, **kw)))
    assert res.integra and ach == []


def test_cte_proc_integra():
    res, ach = verificar_assinatura(_info(montar_cte(assinar=PKI, proc=True)))
    assert res.integra and ach == []


def test_algoritmo_fora_do_padrao_gera_298():
    xml = _mut(montar_nfe(assinar=PKI), lambda r: _q(r, "SignatureMethod").set(
        "Algorithm", "http://www.w3.org/2001/04/xmldsig-more#rsa-sha512"))
    res, ach = verificar_assinatura(_info(xml))
    assert not res.integra and _codigos(ach) == ["298"]


@pytest.mark.parametrize("lixo", ["!!!não é base64!!!", "QUJDRA=="])
def test_signaturevalue_corrompido_gera_297_sem_excecao(lixo):
    def f(r):
        _q(r, "SignatureValue").text = lixo
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(assinar=PKI), f)))
    assert not res.integra and _codigos(ach) == ["297"]


def test_signaturevalue_truncado_gera_297():
    def f(r):
        sv = _q(r, "SignatureValue")
        sv.text = sv.text[:40]
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(assinar=PKI), f)))
    assert not res.integra and _codigos(ach) == ["297"]


@pytest.mark.parametrize("modo", ["ausente", "lixo"])
def test_x509certificate_ausente_ou_lixo_gera_298(modo):
    def f(r):
        if modo == "ausente":
            ki = _q(r, "KeyInfo")
            ki.getparent().remove(ki)
        else:
            _q(r, "X509Certificate").text = "AAAA"
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(assinar=PKI), f)))
    assert not res.integra and _codigos(ach) == ["298"]


def test_digestvalue_vazio_gera_erro_sem_excecao():
    def f(r):
        _q(r, "DigestValue").text = ""
    res, ach = verificar_assinatura(_info(_mut(montar_nfe(assinar=PKI), f)))
    assert not res.integra and set(_codigos(ach)) <= {"297", "298"} and _codigos(ach)


def test_assinatura_adulterada_so_no_signedinfo_gera_297():
    xml = _mut(montar_nfe(assinar=PKI), lambda r: _q(r, "Reference").set("Id", "x"))
    res, ach = verificar_assinatura(_info(xml))
    assert not res.integra and _codigos(ach) == ["297"]
    assert res.digest_informado == res.digest_calculado


def test_achados_de_assinatura_tem_fonte_e_nenhum_outro_codigo():
    xml = montar_nfe(assinar=PKI).replace(b"Produto 1", b"Produto X")
    _, ach = verificar_assinatura(_info(xml))
    assert all(a.fonte.startswith("MOC 7.0 – assinatura digital") for a in ach)
    assert {a.codigo_rejeicao for a in ach} <= {"297", "298", None}


XSI = b' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'


def _proc_com_ns_extra(xml: bytes) -> bytes:
    return xml.replace(b"<nfeProc ", b"<nfeProc" + XSI + b" ", 1)


def test_nfeproc_com_namespaces_extras_no_envelope_vira_aviso_nao_297():
    xml = _proc_com_ns_extra(montar_nfe(proc=True, assinar=PKI))
    assert XSI in xml
    res, ach = verificar_assinatura(_info(xml))
    assert res.integra and _codigos(ach) == []
    assert [a.severidade for a in ach] == [Severidade.AVISO]
    assert ach[0].codigo_rejeicao is None and "namespaces extras" in ach[0].mensagem


def test_nfeproc_com_ns_extra_e_conteudo_alterado_continua_297():
    xml = _proc_com_ns_extra(montar_nfe(proc=True, assinar=PKI)).replace(
        b"<xProd>Produto 1", b"<xProd>Produto X")
    res, ach = verificar_assinatura(_info(xml))
    assert not res.integra and "297" in _codigos(ach)


def test_chave_publica_de_tipo_desconhecido_gera_298_sem_excecao(monkeypatch):
    from cryptography.exceptions import UnsupportedAlgorithm

    class Falso:
        def public_key(self):
            raise UnsupportedAlgorithm("Unknown key type")
    monkeypatch.setattr("validador.core.assinatura.x509.load_der_x509_certificate",
                        lambda _b: Falso())
    res, ach = verificar_assinatura(_info(montar_nfe(assinar=PKI)))
    assert not res.integra and _codigos(ach) == ["298"]

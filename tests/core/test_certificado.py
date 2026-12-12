from datetime import datetime, timezone

from lxml import etree

from tests.fabrica import montar_nfe
from tests.pki import gerar_pki
from validador.base.cadeia_icp import CadeiaICP
from validador.core.achado import Camada, Severidade
from validador.core.certificado import (achados_certificado, cnpj_do_certificado,
                                        titular_do_certificado)
from validador.core.deteccao import detectar

UTC = timezone.utc


def _info(**kw):
    info, _ = detectar(etree.ElementTree(etree.fromstring(montar_nfe(**kw))))
    return info


def _cadeia(pki):
    return CadeiaICP([pki.raiz], [pki.intermediaria])


def test_cnpj_do_certificado_via_san_e_fallback_cn():
    pki = gerar_pki("11222333000181")
    assert cnpj_do_certificado(pki.folha) == "11222333000181"
    assert titular_do_certificado(pki.folha) == "EMPRESA TESTE LTDA"
    sem = gerar_pki(com_cnpj=False)
    assert cnpj_do_certificado(sem.folha) is None


def test_fallback_cn_quando_sem_san():
    pki = gerar_pki("11222333000181", com_cnpj=False, nome="EMPRESA:11222333000181")
    assert cnpj_do_certificado(pki.folha) == "11222333000181"


def test_certificado_sem_cnpj_gera_aviso_sem_excecao():
    pki = gerar_pki(com_cnpj=False)
    ach = achados_certificado(pki.folha, _info(), _cadeia(pki))
    assert [a.mensagem for a in ach if "CNPJ" in a.mensagem and "identificar" in a.mensagem]


def test_validade_avaliada_na_data_de_emissao():
    pki = gerar_pki()  # válido 2026-01-01..2027-01-01
    cad = _cadeia(pki)
    assert achados_certificado(pki.folha, _info(dh_emi="2026-11-10T10:00:00-03:00"), cad) == []
    fora = achados_certificado(pki.folha, _info(dh_emi="2025-06-01T10:00:00-03:00"), cad)
    assert any("fora da validade" in a.mensagem for a in fora)
    # vencido HOJE (2026-12-12) mas válido na emissão: sem aviso de validade
    pki2 = gerar_pki(fim=datetime(2026, 12, 1, tzinfo=UTC))
    assert achados_certificado(pki2.folha, _info(dh_emi="2026-11-10T10:00:00-03:00"),
                               _cadeia(pki2)) == []


def test_titular_diferente_do_emitente_gera_aviso():
    pki = gerar_pki("11222333000181")
    ach = achados_certificado(pki.folha, _info(cnpj="99888777000155"), _cadeia(pki))
    assert any("outro titular" in a.mensagem and "99888777000155" in a.mensagem for a in ach)


def test_mesma_raiz_de_cnpj_filial_nao_gera_aviso():
    pki = gerar_pki("11222333000181")
    assert achados_certificado(pki.folha, _info(cnpj="11222333000262"), _cadeia(pki)) == []


def test_cadeia_vazia_e_cadeia_invalida_geram_aviso():
    pki, outra = gerar_pki(), gerar_pki()
    vazia = achados_certificado(pki.folha, _info(), CadeiaICP.vazia())
    assert any("cadeia não verificada" in a.mensagem for a in vazia)
    invalida = achados_certificado(pki.folha, _info(), _cadeia(outra))
    assert any("não validada pela ICP-Brasil" in a.mensagem for a in invalida)


def test_tudo_ok_sem_achados_e_todos_aviso_sem_codigo():
    pki = gerar_pki()
    assert achados_certificado(pki.folha, _info(), _cadeia(pki)) == []
    ach = achados_certificado(pki.folha, _info(cnpj="99888777000155"), CadeiaICP.vazia())
    assert ach and all(a.severidade == Severidade.AVISO and a.codigo_rejeicao is None
                       and a.camada == Camada.ASSINATURA for a in ach)


def test_certificado_com_extensao_duplicada_nao_levanta():
    from cryptography import x509

    class Falso:
        subject = gerar_pki("11222333000181", com_cnpj=False,
                            nome="EMPRESA:11222333000181").folha.subject

        @property
        def extensions(self):
            raise x509.DuplicateExtension("duplicada", x509.oid.ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
    # extensões ilegíveis: não levanta e cai no CNPJ do CN
    assert cnpj_do_certificado(Falso()) == "11222333000181"

from datetime import datetime, timezone

from cryptography.hazmat.primitives import serialization

from tests.pki import cert_pem, gerar_pki
from validador.base.cadeia_icp import CadeiaICP

EM = datetime(2026, 11, 10, 10, 0, tzinfo=timezone.utc)
UTC = timezone.utc


def test_cadeia_valida_raiz_intermediaria_folha():
    pki = gerar_pki()
    assert CadeiaICP([pki.raiz], [pki.intermediaria]).verificar(pki.folha, EM) is None


def test_sem_intermediaria_na_base_falha_com_razao():
    pki = gerar_pki()
    razao = CadeiaICP([pki.raiz], []).verificar(pki.folha, EM)
    assert razao and "AC emissora não encontrada" in razao


def test_folha_assinada_por_outra_ac_falha():
    a, b = gerar_pki(), gerar_pki()  # mesmos nomes de AC, chaves diferentes
    razao = CadeiaICP([a.raiz], [a.intermediaria]).verificar(b.folha, EM)
    assert razao and "não confere" in razao


def test_ac_vencida_na_data_de_emissao():
    pki = gerar_pki(ac_fim=datetime(2026, 6, 1, tzinfo=UTC))
    razao = CadeiaICP([pki.raiz], [pki.intermediaria]).verificar(pki.folha, EM)
    assert razao and "vencida" in razao


def test_carregar_pasta_der_e_pem_ignora_lixo(tmp_path):
    pki = gerar_pki()
    (tmp_path / "raiz.crt").write_bytes(pki.raiz.public_bytes(serialization.Encoding.DER))
    (tmp_path / "inter.pem").write_bytes(cert_pem(pki.intermediaria))
    (tmp_path / "ruim.cer").write_bytes(b"isto nao e certificado")
    (tmp_path / "leia.txt").write_text("ignorado")
    c = CadeiaICP.carregar(tmp_path)
    assert len(c.raizes) == 1 and len(c.intermediarias) == 1
    assert len(c.erros) == 1 and "ruim.cer" in c.erros[0]
    assert c.verificar(pki.folha, EM) is None


def test_carregar_pem_com_varios_certificados_no_mesmo_arquivo(tmp_path):
    pki = gerar_pki()
    (tmp_path / "tudo.pem").write_bytes(cert_pem(pki.raiz) + cert_pem(pki.intermediaria))
    c = CadeiaICP.carregar(tmp_path)
    assert len(c.raizes) == 1 and len(c.intermediarias) == 1


def test_vazia():
    c = CadeiaICP.vazia()
    assert c.sem_raizes and c.raizes == [] and c.intermediarias == []
    assert CadeiaICP.carregar(__import__("pathlib").Path("pasta_que_nao_existe")).sem_raizes

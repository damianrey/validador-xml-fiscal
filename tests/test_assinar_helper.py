import base64
from datetime import datetime, timezone

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from lxml import etree

from tests.assinar import assinar_xml
from tests.fabrica import montar_cte, montar_nfe
from tests.pki import cert_pem, gerar_pki
from validador.core.digitos import dv_chave

DS = "http://www.w3.org/2000/09/xmldsig#"


def test_pki_folha_tem_cnpj_no_cn_e_cadeia_coerente():
    pki = gerar_pki("11222333000181")
    assert "11222333000181" in pki.folha.subject.rfc4514_string()
    assert pki.folha.issuer == pki.intermediaria.subject
    assert pki.intermediaria.issuer == pki.raiz.subject
    assert pki.raiz.issuer == pki.raiz.subject


def test_pki_validade_configuravel():
    ini = datetime(2020, 1, 1, tzinfo=timezone.utc)
    fim = datetime(2021, 1, 1, tzinfo=timezone.utc)
    pki = gerar_pki(inicio=ini, fim=fim)
    assert pki.folha.not_valid_before_utc == ini
    assert pki.folha.not_valid_after_utc == fim


def _verificar_a_mao(xml: bytes, pki, algoritmo: str) -> None:
    """Verificador de terceiros minimalista (hashlib/cryptography), independente de src/."""
    raiz = etree.fromstring(xml)
    sig = raiz.find(f"{{*}}Signature")
    assert sig is not None and sig.getparent() is raiz
    ref = sig.find(f".//{{{DS}}}Reference")
    alvo = raiz.xpath("//*[@Id=$i]", i=ref.get("URI")[1:])[0]
    h = hashes.SHA1() if algoritmo == "sha1" else hashes.SHA256()
    dig = hashes.Hash(h)
    dig.update(etree.tostring(etree.fromstring(etree.tostring(alvo)), method="c14n"))
    assert base64.b64encode(dig.finalize()).decode() == ref.find(f"{{{DS}}}DigestValue").text
    si = sig.find(f"{{{DS}}}SignedInfo")
    valor = base64.b64decode(sig.find(f"{{{DS}}}SignatureValue").text)
    pki.folha.public_key().verify(
        valor, etree.tostring(etree.fromstring(etree.tostring(si)), method="c14n"),
        padding.PKCS1v15(), h)


def test_assinador_gera_assinatura_conferivel_sha1_e_sha256():
    pki = gerar_pki()
    for algo in ("sha1", "sha256"):
        _verificar_a_mao(assinar_xml(montar_nfe(), pki, algoritmo=algo), pki, algo)


def test_assinatura_fica_apos_infnfe_sem_prefixo_e_com_certificado():
    pki = gerar_pki()
    raiz = etree.fromstring(assinar_xml(montar_nfe(), pki))
    filhos = [etree.QName(c).localname for c in raiz]
    assert filhos == ["infNFe", "Signature"]
    sig = raiz[1]
    assert sig.prefix is None
    der = base64.b64decode(sig.find(f".//{{{DS}}}X509Certificate").text)
    assert der == pki.folha.public_bytes(__import__("cryptography").hazmat.primitives.serialization.Encoding.DER)
    assert cert_pem(pki.folha).startswith(b"-----BEGIN CERTIFICATE-----")


def test_montar_cte_tem_chave_modelo_57_e_dv_correto():
    raiz = etree.fromstring(montar_cte())
    inf = raiz[0]
    chave = inf.get("Id")[3:]
    assert len(chave) == 44 and chave[20:22] == "57"
    assert chave[-1] == str(dv_chave(chave[:43]))


def test_nfe_e_cte_assinados_e_proc_com_digval():
    pki = gerar_pki()
    nfe = assinar_xml(montar_nfe(), pki)
    _verificar_a_mao(nfe, pki, "sha1")
    _verificar_a_mao(assinar_xml(montar_cte(), pki), pki, "sha1")
    proc = etree.fromstring(montar_nfe(proc=True, assinar=pki))
    dv = proc.find(".//{*}digVal").text
    assert dv == proc.find(f".//{{{DS}}}DigestValue").text
    assert etree.fromstring(montar_nfe(proc=True, digval="XXXX")).find(".//{*}digVal").text == "XXXX"


def test_assinatura_confere_para_verificador_de_terceiros_signxml():
    from signxml import XMLVerifier
    pki = gerar_pki()
    xml = assinar_xml(montar_nfe(), pki, algoritmo="sha256")  # signxml recusa SHA-1 por padrão
    res = XMLVerifier().verify(etree.fromstring(xml), x509_cert=pki.folha, expect_references=1)
    assert res.signed_xml.tag.endswith("infNFe")

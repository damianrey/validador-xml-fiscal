"""PKI de teste gerada em memória (AC raiz -> intermediária -> folha). Nenhuma chave real."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID, ObjectIdentifier

OID_CNPJ = ObjectIdentifier("2.16.76.1.3.3")
_UTC = timezone.utc


@dataclass
class Pki:
    raiz: x509.Certificate
    raiz_chave: rsa.RSAPrivateKey
    intermediaria: x509.Certificate
    inter_chave: rsa.RSAPrivateKey
    folha: x509.Certificate
    folha_chave: rsa.RSAPrivateKey


def _nome(cn: str) -> x509.Name:
    return x509.Name([x509.NameAttribute(NameOID.COUNTRY_NAME, "BR"),
                      x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def _emitir(sujeito, chave_pub, emissor, chave_emissor, inicio, fim, *, ca, extras=()):
    b = (x509.CertificateBuilder().subject_name(sujeito).issuer_name(emissor)
         .public_key(chave_pub).serial_number(x509.random_serial_number())
         .not_valid_before(inicio).not_valid_after(fim)
         .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True))
    for ext in extras:
        b = b.add_extension(ext, critical=False)
    return b.sign(chave_emissor, hashes.SHA256())


def _der_utf8(texto: str) -> bytes:
    dados = texto.encode()
    return bytes([0x0C, len(dados)]) + dados


def gerar_pki(cnpj: str = "11222333000181", *, nome: str = "EMPRESA TESTE LTDA",
              inicio: datetime = datetime(2026, 1, 1, tzinfo=_UTC),
              fim: datetime = datetime(2027, 1, 1, tzinfo=_UTC),
              com_cnpj: bool = True,
              ac_fim: datetime = datetime(2100, 1, 1, tzinfo=_UTC)) -> Pki:
    def nova():
        return rsa.generate_private_key(public_exponent=65537, key_size=2048)

    k_raiz, k_int, k_folha = nova(), nova(), nova()
    amplo_ini, amplo_fim = datetime(2000, 1, 1, tzinfo=_UTC), ac_fim
    n_raiz, n_int = _nome("AC RAIZ TESTE"), _nome("AC INTERMEDIARIA TESTE")
    raiz = _emitir(n_raiz, k_raiz.public_key(), n_raiz, k_raiz, amplo_ini, amplo_fim, ca=True)
    inter = _emitir(n_int, k_int.public_key(), n_raiz, k_raiz, amplo_ini, amplo_fim, ca=True)
    cn = f"{nome}:{cnpj}" if com_cnpj else nome
    extras = ()
    if com_cnpj:
        extras = (x509.SubjectAlternativeName(
            [x509.OtherName(OID_CNPJ, _der_utf8(cnpj))]),)
    folha = _emitir(_nome(cn), k_folha.public_key(), n_int, k_int, inicio, fim,
                    ca=False, extras=extras)
    return Pki(raiz, k_raiz, inter, k_int, folha, k_folha)


def cert_pem(c: x509.Certificate) -> bytes:
    return c.public_bytes(serialization.Encoding.PEM)

"""Cadeia de certificação ICP-Brasil offline (ACs raiz e intermediárias embutidas).

Não consulta CRL/OCSP: revogação não é verificada.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from cryptography import x509
from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm

_MAX_NIVEIS = 8
_EXT = {".crt", ".cer", ".pem"}


def _nome(c: x509.Certificate) -> str:
    return c.subject.rfc4514_string()


def _auto_assinado(c: x509.Certificate) -> bool:
    if c.subject != c.issuer:
        return False
    try:
        c.verify_directly_issued_by(c)
        return True
    except (InvalidSignature, ValueError, TypeError, UnsupportedAlgorithm):
        return False


class CadeiaICP:
    def __init__(self, raizes: list[x509.Certificate],
                 intermediarias: list[x509.Certificate]) -> None:
        self.raizes = list(raizes)
        self.intermediarias = list(intermediarias)
        self.erros: list[str] = []

    @classmethod
    def vazia(cls) -> CadeiaICP:
        return cls([], [])

    @classmethod
    def carregar(cls, pasta: Path) -> CadeiaICP:
        cadeia = cls.vazia()
        if not pasta.is_dir():
            return cadeia
        for arq in sorted(pasta.iterdir()):
            if not arq.is_file() or arq.suffix.lower() not in _EXT:
                continue
            try:
                dados = arq.read_bytes()
                if b"-----BEGIN" in dados:
                    certs = x509.load_pem_x509_certificates(dados)
                else:
                    certs = [x509.load_der_x509_certificate(dados)]
            except (OSError, ValueError) as e:
                cadeia.erros.append(f"{arq.name}: {e}")
                continue
            for c in certs:
                (cadeia.raizes if _auto_assinado(c) else cadeia.intermediarias).append(c)
        return cadeia

    @property
    def sem_raizes(self) -> bool:
        return not self.raizes

    def verificar(self, cert: x509.Certificate, em: datetime) -> str | None:
        """None se a cadeia chega a uma raiz carregada; senão a razão, em português."""
        return self._subir(cert, em, 0)

    def _subir(self, atual: x509.Certificate, em: datetime, nivel: int) -> str | None:
        if nivel >= _MAX_NIVEIS:
            return f"cadeia com mais de {_MAX_NIVEIS} níveis"
        candidatas = [c for c in self.intermediarias + self.raizes if c.subject == atual.issuer]
        if not candidatas:
            return f"AC emissora não encontrada na base ({atual.issuer.rfc4514_string()})"
        razao = ""
        for ac in candidatas:
            try:
                atual.verify_directly_issued_by(ac)
            except (InvalidSignature, ValueError, TypeError, UnsupportedAlgorithm):
                razao = razao or f"assinatura da AC {_nome(ac)} não confere"
                continue
            if not ac.not_valid_before_utc <= em <= ac.not_valid_after_utc:
                razao = (f"AC {_nome(ac)} vencida em {ac.not_valid_after_utc:%d/%m/%Y} "
                         "(fora da validade na emissão)")
                continue
            if ac in self.raizes:
                return None
            r = self._subir(ac, em, nivel + 1)
            if r is None:
                return None
            razao = r
        return razao

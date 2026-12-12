"""Script do mantenedor: extrai as ACs da ICP-Brasil de um zip público (ITI) para a base do app.

Uso: python tools/atualizar_certificados.py <zip> [--destino base_embutida/certificados/icp-brasil]

Aceita .crt/.cer/.pem (DER ou PEM, vários por arquivo) e zips aninhados (até 2 níveis). Grava um
.crt (DER) por certificado, nomeado pelo fingerprint: nunca usa nomes de dentro do zip.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from cryptography import x509  # noqa: E402
from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm  # noqa: E402
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.x509.oid import NameOID  # noqa: E402

DESTINO_PADRAO = REPO / "base_embutida" / "certificados" / "icp-brasil"
_EXT = (".crt", ".cer", ".pem")
_MAX_MEMBRO = 5_000_000
_MAX_MEMBROS = 5000


def _certificados(dados: bytes) -> list[x509.Certificate]:
    try:
        if b"-----BEGIN" in dados:
            return x509.load_pem_x509_certificates(dados)
        return [x509.load_der_x509_certificate(dados)]
    except ValueError:
        return []


def _varrer(zf: zipfile.ZipFile, nivel: int, achados: list[x509.Certificate]) -> None:
    for info in zf.infolist()[:_MAX_MEMBROS]:
        if info.is_dir() or info.file_size > _MAX_MEMBRO:
            continue
        nome = info.filename.lower()
        if nome.endswith(_EXT):
            achados.extend(_certificados(zf.read(info)))
        elif nome.endswith(".zip") and nivel < 2:
            try:
                with zipfile.ZipFile(io.BytesIO(zf.read(info))) as interno:
                    _varrer(interno, nivel + 1, achados)
            except zipfile.BadZipFile:
                continue


def _auto_assinado(c: x509.Certificate) -> bool:
    if c.subject != c.issuer:
        return False
    try:
        c.verify_directly_issued_by(c)
        return True
    except (InvalidSignature, ValueError, TypeError, UnsupportedAlgorithm):
        return False


def atualizar(origem: Path, destino: Path) -> tuple[int, int]:
    """Extrai os certificados do zip para `destino`; devolve (raízes, intermediárias)."""
    achados: list[x509.Certificate] = []
    with zipfile.ZipFile(origem) as zf:
        _varrer(zf, 0, achados)
    unicos = {c.fingerprint(hashes.SHA256()): c for c in achados}
    if not unicos:
        raise ValueError(f"nenhum certificado válido encontrado em {origem.name}")
    destino.mkdir(parents=True, exist_ok=True)
    raizes = inter = 0
    for fp, c in unicos.items():
        cn = c.subject.get_attributes_for_oid(NameOID.COMMON_NAME)
        slug = re.sub(r"[^A-Za-z0-9]+", "-", str(cn[0].value) if cn else "ac").strip("-")[:40]
        (destino / f"{slug}_{fp.hex()[:8]}.crt").write_bytes(
            c.public_bytes(serialization.Encoding.DER))
        if _auto_assinado(c):
            raizes += 1
        else:
            inter += 1
    return raizes, inter


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", type=Path)
    ap.add_argument("--destino", type=Path, default=DESTINO_PADRAO)
    a = ap.parse_args()
    raizes, inter = atualizar(a.zip, a.destino)
    print(f"{raizes} raízes e {inter} intermediárias gravadas em {a.destino}")


if __name__ == "__main__":
    main()

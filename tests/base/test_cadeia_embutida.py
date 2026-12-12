import io
import zipfile
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization

from tests.pki import cert_pem, gerar_pki
from tools.atualizar_certificados import atualizar
from validador.base.cadeia_icp import CadeiaICP

EMBUTIDA = Path(__file__).resolve().parents[2] / "base_embutida" / "certificados" / "icp-brasil"


def _zip(membros: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for k, v in membros.items():
            zf.writestr(k, v)
    return buf.getvalue()


def test_atualizar_extrai_certificados_validos_e_ignora_o_resto(tmp_path):
    pki = gerar_pki()
    der = pki.raiz.public_bytes(serialization.Encoding.DER)
    interno = _zip({"sub/inter.pem": cert_pem(pki.intermediaria)})
    z = tmp_path / "ACs.zip"
    z.write_bytes(_zip({"a/raiz.crt": der, "../../fuga.crt": der, "x/leia.txt": b"x",
                        "lixo.cer": b"nao e cert", "aninhado.zip": interno,
                        "duplicado.crt": der}))
    destino = tmp_path / "saida"
    raizes, inter = atualizar(z, destino)
    assert (raizes, inter) == (1, 1)
    assert all(p.parent == destino for p in destino.iterdir())  # sem path traversal
    c = CadeiaICP.carregar(destino)
    assert len(c.raizes) == 1 and len(c.intermediarias) == 1 and c.erros == []


def test_atualizar_zip_sem_certificado_valido_levanta(tmp_path):
    z = tmp_path / "vazio.zip"
    z.write_bytes(_zip({"leia.txt": b"x"}))
    with pytest.raises(ValueError, match="nenhum certificado"):
        atualizar(z, tmp_path / "saida")


@pytest.mark.skipif(not EMBUTIDA.is_dir(), reason="certificados ICP-Brasil ainda não embutidos")
def test_base_embutida_tem_raizes_e_intermediarias_validas():
    c = CadeiaICP.carregar(EMBUTIDA)
    assert len(c.raizes) >= 1 and len(c.intermediarias) >= 1
    for r in c.raizes:
        r.verify_directly_issued_by(r)  # raiz é mesmo auto-assinada e a assinatura confere
    assert c.erros == []

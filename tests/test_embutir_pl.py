import zipfile
from datetime import date
from pathlib import Path

from tools.embutir_pl import embutir
from validador.base.catalogo import carregar_catalogo
from validador.base.registro import RegistroBase

MINI = Path(__file__).resolve().parent / "dados" / "mini_xsd"


def test_embutir_grava_pacote_e_catalogo(tmp_path):
    z = tmp_path / "PL_X.zip"
    with zipfile.ZipFile(z, "w") as zf:
        for f in ("nfe_v4.00.xsd", "tiposBasico_v4.00.xsd"):
            zf.write(MINI / f, f)
    raiz = tmp_path / "emb"
    p = embutir(z, date(2026, 7, 1), "NT teste", raiz)
    assert p.origem == "embutida" and p.confirmada
    cat = carregar_catalogo(raiz / "catalogo_pl.json")
    assert cat[0].pl_id == "PL_X" and cat[0].nt == "NT teste" and len(cat[0].hashes) == 2
    pac, ach = RegistroBase([raiz / "schemas"]).selecionar("nfe", "4.00", date(2026, 8, 1))
    assert pac.pl_id == "PL_X" and ach == []


def _zip_com(destino: Path, membros: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(destino, "w") as zf:
        for k, v in membros.items():
            zf.writestr(k, v)
    return destino


def test_embutir_com_complemento_e_vigencia_provisoria(tmp_path):
    z = _zip_com(tmp_path / "PL_Y.zip", {
        "PL_Y/NFe/nfe_v4.00.xsd": (MINI / "nfe_v4.00.xsd").read_bytes(),
        "PL_Y/NFe/tiposBasico_v4.00.xsd": (MINI / "tiposBasico_v4.00.xsd").read_bytes()})
    comp = _zip_com(tmp_path / "PL_OLD.zip", {
        "PL_OLD/procNFe_v4.00.xsd": (MINI / "procNFe_v4.00.xsd").read_bytes(),
        "PL_OLD/outro.xsd": b"<x/>"})
    raiz = tmp_path / "emb"
    p = embutir(z, date(2026, 12, 7), "NT teste", raiz, complemento=comp, provisoria=True)
    assert p.xsd_raiz == {"NFe": "nfe_v4.00.xsd", "nfeProc": "procNFe_v4.00.xsd"}
    assert not (p.diretorio / "outro.xsd").exists()  # só os wrappers listados
    assert p.confirmada is False
    cat = carregar_catalogo(raiz / "catalogo_pl.json")
    assert cat[0].confirmada is False and "procNFe_v4.00.xsd" in cat[0].hashes
    pac, ach = RegistroBase([raiz / "schemas"]).selecionar("nfe", "4.00", date(2026, 12, 20))
    assert any("vigência não confirmada" in a.mensagem for a in ach)

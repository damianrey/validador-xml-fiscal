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

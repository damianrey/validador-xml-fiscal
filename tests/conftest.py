import shutil
from datetime import date
from pathlib import Path

import pytest

from tests.base.test_tabelas import PASTA
from validador import validador as v
from validador.base.pacote import PacoteSchemas
from validador.base.registro import RegistroBase
from validador.base.tabelas import Tabelas

MINI = Path(__file__).resolve().parent / "dados" / "mini_xsd"


@pytest.fixture()
def amb(tmp_path):
    d = tmp_path / "base" / "PL_MINI"
    d.mkdir(parents=True)
    for f in MINI.glob("*.xsd"):
        shutil.copy(f, d)
    PacoteSchemas("PL_MINI", "nfe", "4.00", d, date(2026, 1, 1), None, True,
                  {"NFe": "nfe_v4.00.xsd", "nfeProc": "procNFe_v4.00.xsd"}, "importada").salvar()
    return v.Ambiente(RegistroBase([tmp_path / "base"]), Tabelas(PASTA))

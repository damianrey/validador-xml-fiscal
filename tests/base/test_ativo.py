import zipfile
from datetime import date
from pathlib import Path

import pytest

from tests.base.test_tabelas import PASTA
from validador.base.importador import ErroImportacao
from validador.base.pacote import PacoteSchemas
from validador.base.registro import RegistroBase
from validador.base.tabelas import Tabelas
from validador.core.achado import Camada, Severidade
from validador.validador import Ambiente, indicador_base

MINI = Path(__file__).resolve().parents[1] / "dados" / "mini_xsd"


def _pl(raiz: Path, pl_id, ini, ativo=True):
    d = raiz / pl_id
    d.mkdir(parents=True)
    PacoteSchemas(pl_id, "nfe", "4.00", d, ini, None, True, {"NFe": "nfe_v4.00.xsd"},
                  "importada", ativo=ativo).salvar()


def test_ativo_ida_e_volta_e_json_antigo(tmp_path):
    d = tmp_path / "X"
    d.mkdir()
    p = PacoteSchemas("X", "nfe", "4.00", d, date(2026, 1, 1), None, True, {}, "importada",
                      ativo=False)
    p.salvar()
    assert PacoteSchemas.carregar(d).ativo is False
    import json
    dados = json.loads((d / "pacote.json").read_text(encoding="utf-8"))
    del dados["ativo"]
    (d / "pacote.json").write_text(json.dumps(dados), encoding="utf-8")
    assert PacoteSchemas.carregar(d).ativo is True


def test_pacote_inativo_e_ignorado(tmp_path):
    _pl(tmp_path, "PL_A", date(2026, 1, 1))
    _pl(tmp_path, "PL_B", date(2026, 6, 1), ativo=False)
    pac, _ = RegistroBase([tmp_path]).selecionar("nfe", "4.00", date(2026, 7, 1))
    assert pac.pl_id == "PL_A"


def test_so_inativos_gera_erro_nenhum_schema(tmp_path):
    _pl(tmp_path, "PL_A", date(2026, 1, 1), ativo=False)
    pac, ach = RegistroBase([tmp_path]).selecionar("nfe", "4.00", date(2026, 7, 1))
    assert pac is None and ach[0].severidade == Severidade.ERRO
    assert ach[0].camada == Camada.BASE and "Nenhum schema instalado" in ach[0].mensagem


def test_definir_ativo_persiste_e_desconhecido_levanta(tmp_path):
    _pl(tmp_path, "PL_A", date(2026, 1, 1))
    r = RegistroBase([tmp_path])
    r.definir_ativo("PL_A", False)
    assert r.pacotes[0].ativo is False
    assert PacoteSchemas.carregar(tmp_path / "PL_A").ativo is False
    with pytest.raises(KeyError):
        r.definir_ativo("PL_Z", True)


def _ambiente(dados: Path) -> Ambiente:
    (dados / "pacotes").mkdir(parents=True)
    (dados / "base").mkdir()
    return Ambiente(RegistroBase([dados / "base"]), Tabelas(PASTA), dados=dados, catalogo=[])


def _zip_novo(dados: Path, nome="PL_NOVO.zip"):
    with zipfile.ZipFile(dados / "pacotes" / nome, "w") as zf:
        for f in ("nfe_v4.00.xsd", "tiposBasico_v4.00.xsd"):
            zf.writestr(f, (MINI / f).read_bytes())


def test_recarregar_base_importa_zip_novo(tmp_path):
    amb = _ambiente(tmp_path)
    assert indicador_base(amb) == "Base: 0 pacotes"
    _zip_novo(tmp_path)
    assert "1 zips novos" in indicador_base(amb)
    res = amb.recarregar_base(lambda nome: date(2026, 5, 1))
    assert len(res) == 1 and isinstance(res[0][1], PacoteSchemas)
    assert [p.pl_id for p in amb.registro.pacotes] == ["PL_NOVO"]
    assert indicador_base(amb) == "Base: 1 pacotes"


def test_recarregar_base_devolve_erros_e_nao_importa_pela_metade(tmp_path):
    amb = _ambiente(tmp_path)
    (tmp_path / "pacotes" / "ruim.zip").write_bytes(b"isto nao e zip")
    res = amb.recarregar_base(lambda nome: date(2026, 5, 1))
    assert isinstance(res[0][1], ErroImportacao) and amb.registro.pacotes == []
    _zip_novo(tmp_path)
    amb.recarregar_base(lambda nome: None)  # usuário cancelou a vigência
    assert [p.pl_id for p in amb.registro.pacotes] == []
    assert not (tmp_path / "base" / "PL_NOVO").exists()


def test_recarregar_sem_dados_devolve_vazio():
    amb = Ambiente(RegistroBase([]), Tabelas(PASTA))
    assert amb.recarregar_base(lambda n: None) == [] and indicador_base(amb) == "Base: 0 pacotes"

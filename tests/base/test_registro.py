import json
from datetime import date
from pathlib import Path

from validador.base.catalogo import carregar_catalogo
from validador.base.pacote import PacoteSchemas
from validador.base.registro import RegistroBase
from validador.core.achado import Camada, Severidade


def _pl(raiz: Path, pl_id, ini, fim, confirmada, doc="nfe", origem="importada"):
    d = raiz / pl_id
    d.mkdir(parents=True)
    PacoteSchemas(pl_id, doc, "4.00", d, ini, fim, confirmada, {"NFe": "nfe_v4.00.xsd"}, origem).salvar()


def _registro(tmp_path, *pls):
    for p in pls:
        _pl(tmp_path, *p)
    return RegistroBase([tmp_path])


def test_pacote_roundtrip(tmp_path):
    d = tmp_path / "X"
    d.mkdir()
    p = PacoteSchemas("X", "nfe", "4.00", d, date(2026, 1, 1), None, False,
                      {"NFe": "a.xsd"}, "importada", divergente=True)
    p.salvar()
    q = PacoteSchemas.carregar(d)
    assert q == p


def test_vigencia_normal(tmp_path):
    r = _registro(tmp_path,
                  ("PL_A", date(2024, 1, 1), date(2025, 12, 31), True),
                  ("PL_B", date(2026, 1, 1), None, True),
                  ("PL_C", date(2026, 6, 1), None, False))
    pac, ach = r.selecionar("nfe", "4.00", date(2026, 3, 1))
    assert pac.pl_id == "PL_B" and ach == []
    pac, ach = r.selecionar("nfe", "4.00", date(2026, 7, 1))
    assert pac.pl_id == "PL_B" and ach == []  # confirmada vence


def test_nao_confirmada_gera_aviso(tmp_path):
    r = _registro(tmp_path, ("PL_C", date(2026, 6, 1), None, False))
    pac, ach = r.selecionar("nfe", "4.00", date(2026, 7, 1))
    assert pac.pl_id == "PL_C"
    assert [a.severidade for a in ach] == [Severidade.AVISO]
    assert "vigência não confirmada" in ach[0].mensagem and ach[0].camada == Camada.BASE


def test_fora_da_vigencia_usa_mais_proximo(tmp_path):
    r = _registro(tmp_path,
                  ("PL_A", date(2024, 1, 1), date(2025, 12, 31), True),
                  ("PL_B", date(2026, 1, 1), None, True))
    pac, ach = r.selecionar("nfe", "4.00", date(2023, 1, 1))
    assert pac.pl_id == "PL_A"
    assert any("fora da vigência" in a.mensagem for a in ach)


def test_sem_pacote_para_documento(tmp_path):
    r = _registro(tmp_path, ("PL_A", date(2024, 1, 1), None, True))
    pac, ach = r.selecionar("cte", "4.00", date(2026, 1, 1))
    assert pac is None and ach[0].severidade == Severidade.ERRO


def test_carregar_catalogo(tmp_path):
    f = tmp_path / "c.json"
    f.write_text(json.dumps({"versao": "1", "pls": [{
        "pl_id": "PL_X", "documento": "nfe", "layout": "4.00", "nt": "NT 1",
        "vigencia_inicio": "2026-01-01", "vigencia_fim": None,
        "xsd_raiz": {"NFe": "nfe_v4.00.xsd"}, "hashes": {}}]}), encoding="utf-8")
    c = carregar_catalogo(f)
    assert c[0].pl_id == "PL_X" and c[0].vigencia_inicio == date(2026, 1, 1)
    assert c[0].vigencia_fim is None


def test_divergente_gera_aviso(tmp_path):
    d = tmp_path / "PL_D"
    d.mkdir()
    PacoteSchemas("PL_D", "nfe", "4.00", d, date(2026, 1, 1), None, True,
                  {"NFe": "a.xsd"}, "importada", divergente=True).salvar()
    pac, ach = RegistroBase([tmp_path]).selecionar("nfe", "4.00", date(2026, 3, 1))
    assert pac.pl_id == "PL_D"
    assert any("diferem do pacote oficial conhecido" in a.mensagem for a in ach)


def test_prefere_pacote_que_tem_o_schema_da_mensagem(tmp_path):
    def pl(pl_id, raiz, origem):
        d = tmp_path / pl_id
        d.mkdir()
        PacoteSchemas(pl_id, "nfe", "4.00", d, date(2026, 1, 1), None, True, raiz, origem).salvar()
    pl("PL_E", {"NFe": "a.xsd", "nfeProc": "p.xsd"}, "embutida")
    pl("PL_I", {"NFe": "a.xsd"}, "importada")
    r = RegistroBase([tmp_path])
    assert r.selecionar("nfe", "4.00", date(2026, 3, 1))[0].pl_id == "PL_I"
    assert r.selecionar("nfe", "4.00", date(2026, 3, 1), "nfeProc")[0].pl_id == "PL_E"
    assert r.selecionar("nfe", "4.00", date(2026, 3, 1), "NFe")[0].pl_id == "PL_I"
    assert r.selecionar("nfe", "4.00", date(2026, 3, 1), "enviNFe")[0].pl_id == "PL_I"  # ninguém tem

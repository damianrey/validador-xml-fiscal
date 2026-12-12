import json
from decimal import Decimal as D

from tests.fabrica import montar_nfe
from validador import cli
from validador.validador import Ambiente


def _main(monkeypatch, amb, *args):
    monkeypatch.setattr(Ambiente, "padrao", classmethod(lambda cls: amb))
    return cli.main(list(args))


def test_arquivo_ok_retorna_0(monkeypatch, amb, tmp_path, capsys):
    f = tmp_path / "ok.xml"
    f.write_bytes(montar_nfe())
    assert _main(monkeypatch, amb, "validar", str(f)) == 0
    out = capsys.readouterr().out
    assert "✔ ok.xml" in out and "1 arquivos, 0 com erro" in out


def test_arquivo_com_erro_retorna_1(monkeypatch, amb, tmp_path, capsys):
    f = tmp_path / "ruim.xml"
    f.write_bytes(montar_nfe(v_prod=D("21.00")))
    assert _main(monkeypatch, amb, "validar", str(f)) == 1
    out = capsys.readouterr().out
    assert "✖ ruim.xml" in out and "564" in out and "1 com erro" in out


def test_formato_json(monkeypatch, amb, tmp_path, capsys):
    f = tmp_path / "ruim.xml"
    f.write_bytes(montar_nfe(v_prod=D("21.00")))
    _main(monkeypatch, amb, "validar", str(f), "--formato", "json")
    dados = json.loads(capsys.readouterr().out)
    assert dados[0]["achados"][0]["codigo_rejeicao"] == "564"
    assert dados[0]["provavel_rejeicao"]["codigo_rejeicao"] == "564"


def test_pasta_recursiva(monkeypatch, amb, tmp_path, capsys):
    (tmp_path / "s").mkdir()
    (tmp_path / "a.xml").write_bytes(montar_nfe())
    (tmp_path / "s" / "b.xml").write_bytes(montar_nfe())
    assert _main(monkeypatch, amb, "validar", str(tmp_path), "--recursivo") == 0
    assert "2 arquivos" in capsys.readouterr().out


def test_alvo_inexistente_retorna_2(monkeypatch, amb, tmp_path, capsys):
    assert _main(monkeypatch, amb, "validar", str(tmp_path / "nao.xml")) == 2
    assert "não encontrado" in capsys.readouterr().err


def test_subcomando_base(monkeypatch, amb, capsys):
    assert _main(monkeypatch, amb, "base") == 0
    assert "PL_MINI" in capsys.readouterr().out


def test_texto_mostra_pacote_e_versao_das_regras(monkeypatch, amb, tmp_path, capsys):
    f = tmp_path / "ok.xml"
    f.write_bytes(montar_nfe())
    _main(monkeypatch, amb, "validar", str(f))
    out = capsys.readouterr().out
    assert "schemas: PL_MINI" in out and "regras 1.0.0" in out

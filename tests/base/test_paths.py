from validador.base import paths


def test_pasta_dados_portatil(tmp_path):
    pasta, portatil = paths.pasta_dados(tmp_path)
    assert portatil is True and pasta == tmp_path
    for sub in ("pacotes", "base", "logs"):
        assert (tmp_path / sub).is_dir()


def test_pasta_dados_fallback(monkeypatch, tmp_path):
    monkeypatch.setattr(paths, "_gravavel", lambda p: False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    pasta, portatil = paths.pasta_dados(tmp_path / "app")
    assert portatil is False
    assert pasta == tmp_path / "local" / "ValidadorXMLFiscal"
    assert (pasta / "pacotes").is_dir()

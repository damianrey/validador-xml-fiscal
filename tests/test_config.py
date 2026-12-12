from pathlib import Path

from validador.config import Config


def test_ida_e_volta(tmp_path):
    c = Config(ultima_pasta="C:/xmls", pasta_rede="//srv/pl", recursivo=False,
               filtro_severidades=["ERRO"], filtro_camadas=["XSD", "REGRA"])
    assert c.salvar(tmp_path) is True
    assert Config.carregar(tmp_path) == c


def test_arquivo_ausente_usa_padrao(tmp_path):
    c = Config.carregar(tmp_path)
    assert c == Config() and c.recursivo is True
    assert c.filtro_severidades == ["ERRO", "AVISO", "INFO"] and c.filtro_camadas == []


def test_config_corrompido_usa_padrao_sem_excecao(tmp_path):
    for conteudo in (b"\x00\xff\xfe binario", b"[outra]\nx=1\n", b"[geral]\nrecursivo = talvez\n",
                     b"[geral\nlixo"):
        (tmp_path / "config.ini").write_bytes(conteudo)
        c = Config.carregar(tmp_path)
        assert c.recursivo is True and c.filtro_severidades == ["ERRO", "AVISO", "INFO"]


def test_chave_invalida_afeta_so_ela(tmp_path):
    (tmp_path / "config.ini").write_text(
        "[geral]\nrecursivo = talvez\nultima_pasta = C:/x\n", encoding="utf-8")
    c = Config.carregar(tmp_path)
    assert c.recursivo is True and c.ultima_pasta == "C:/x"


def test_salvar_sem_permissao_devolve_false(tmp_path, monkeypatch):
    def falha(self, *a, **k):
        raise OSError("somente leitura")
    monkeypatch.setattr(Path, "write_text", falha)
    assert Config().salvar(tmp_path) is False
    assert Config().salvar(tmp_path / "nao" / "existe") is False


def test_config_corrompido_preenche_problema(tmp_path):
    (tmp_path / "config.ini").write_bytes(b"\xff\xfe\x00 isto nao e ini [[[")
    assert "config.ini" in Config.carregar(tmp_path).problema


def test_config_ausente_ou_valido_nao_tem_problema(tmp_path):
    assert Config.carregar(tmp_path).problema == ""
    Config(ultima_pasta="x").salvar(tmp_path)
    assert Config.carregar(tmp_path).problema == ""

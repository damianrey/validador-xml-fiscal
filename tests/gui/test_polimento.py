from pathlib import Path

from validador.base.importador import ErroImportacao
from validador.config import Config
from validador.gui.janela import JanelaPrincipal


def _janela(qtbot, amb, config=None, pasta_config=None):
    j = JanelaPrincipal(amb, config or Config(), pasta_config,
                        fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    j.avisos = []
    j.avisar = j.avisos.append
    return j


def test_avisos_iniciais_listam_config_e_zips_ruins(qtbot, amb):
    amb.erros_importacao = [(Path("ruim.zip"), ErroImportacao("zip corrompido"))]
    j = _janela(qtbot, amb, Config(problema="config.ini ilegível"))
    msgs = j.mostrar_avisos_iniciais()
    assert len(msgs) == 2 and "config.ini" in msgs[0]
    assert "ruim.zip" in msgs[1] and "zip corrompido" in msgs[1]
    assert len(j.avisos) == 1 and "config.ini" in j.avisos[0] and "ruim.zip" in j.avisos[0]


def test_sem_problemas_nao_avisa(qtbot, amb):
    amb.erros_importacao = []
    j = _janela(qtbot, amb)
    assert j.mostrar_avisos_iniciais() == [] and j.avisos == []


def test_falha_ao_salvar_config_avisa_ao_fechar(qtbot, amb, tmp_path):
    inexistente = tmp_path / "nao" / "existe"
    j = _janela(qtbot, amb, Config(), inexistente)
    j.close()
    assert len(j.avisos) == 1 and str(inexistente) in j.avisos[0]

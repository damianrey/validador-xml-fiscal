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


def _amb_com(dados, *pacotes):
    from datetime import date

    from tests.base.test_tabelas import PASTA
    from validador.base.pacote import PacoteSchemas
    from validador.base.registro import RegistroBase
    from validador.base.tabelas import Tabelas
    from validador.validador import Ambiente
    (dados / "pacotes").mkdir(parents=True)
    (dados / "base").mkdir()
    for pl_id, confirmada in pacotes:
        d = dados / "base" / pl_id
        d.mkdir()
        PacoteSchemas(pl_id, "nfe", "4.00", d, date(2026, 1, 1), None, confirmada,
                      {"NFe": "nfe_v4.00.xsd"}, "importada").salvar()
    return Ambiente(RegistroBase([dados / "base"]), Tabelas(__import__("tests.base.test_tabelas", fromlist=["PASTA"]).PASTA),
                    dados=dados, catalogo=[])


def test_estado_vazio_orienta(qtbot, tmp_path):
    j = _janela(qtbot, _amb_com(tmp_path / "d", ("PL_A", False)))
    t = j.cabecalho.text()
    assert "Abrir arquivo" in t and "arraste" in t.lower()
    assert "Base: 1 pacotes" in t and "vigência não confirmada" in t


def test_estado_vazio_sem_pacotes_diz_como_importar(qtbot, tmp_path):
    j = _janela(qtbot, _amb_com(tmp_path / "d"))
    t = j.cabecalho.text()
    assert "Gerenciar base" in t and "zip oficial" in t


def test_rotulo_exportar_indica_quantidade(qtbot, amb, tmp_path):
    from tests.fabrica import montar_nfe
    j = _janela(qtbot, amb)
    assert j.acao_exportar.text() == "Exportar relatório"
    for n in (1, 2):
        (tmp_path / f"n{n}.xml").write_bytes(montar_nfe(nnf=str(100 + n)))
    j.abrir_caminhos([tmp_path / "n1.xml"])
    j.aguardar_lote()
    assert j.acao_exportar.text() == "Exportar relatório (1 arquivo)"
    j.abrir_caminhos([tmp_path])
    j.aguardar_lote()
    assert j.acao_exportar.text() == "Exportar relatório (2 arquivos)"


def test_progresso_mostra_x_de_y(qtbot, amb):
    j = _janela(qtbot, amb)
    assert "%v de %m" in j.barra_progresso.format()
    assert j.btn_cancelar.text().startswith("Cancelar")


def test_cabecalho_nao_interpreta_html(qtbot, amb, tmp_path):
    from PySide6.QtCore import Qt

    from tests.fabrica import montar_nfe
    f = tmp_path / "h.xml"
    f.write_bytes(montar_nfe().replace(b"EMPRESA TESTE LTDA", b"&lt;b&gt;X&lt;/b&gt;&lt;img src=x&gt;"))
    j = _janela(qtbot, amb)
    j.abrir_caminhos([f])
    j.aguardar_lote()
    assert j.cabecalho.textFormat() == Qt.PlainText
    assert "<b>X</b>" in j.cabecalho.text()

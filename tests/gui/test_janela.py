import time
from decimal import Decimal as D
from pathlib import Path

from PySide6.QtCore import QMimeData, QPoint, Qt, QUrl
from PySide6.QtGui import QDropEvent
from PySide6.QtWidgets import QApplication

from tests.fabrica import montar_nfe
from validador import lote
from validador.config import Config
from validador.gui.janela import JanelaPrincipal


def _janela(qtbot, amb, config=None, pasta_config=None):
    j = JanelaPrincipal(amb, config or Config(), pasta_config,
                        fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    return j


def _xml(pasta: Path, nome="a.xml", **kw) -> Path:
    f = pasta / nome
    f.write_bytes(montar_nfe(**kw))
    return f


def _validar(j, *caminhos):
    j.abrir_caminhos(list(caminhos))
    j.aguardar_lote()


def _lento(monkeypatch, espera=0.05):
    real = lote.validar_arquivo

    def lento(caminho, a):
        time.sleep(espera)
        return real(caminho, a)
    monkeypatch.setattr(lote, "validar_arquivo", lento)


def test_abrir_arquivo_valida_e_mostra_resultado(qtbot, amb, tmp_path):
    j = _janela(qtbot, amb)
    _validar(j, _xml(tmp_path, v_prod=D("21.00")))
    m = j.lista_arquivos.model()
    assert m.rowCount() == 1 and m.data(m.index(0)).startswith("✖ a.xml")
    cab = j.cabecalho.text()
    assert "564" in cab and "PL_MINI" in cab and "1.0.0" in cab
    assert j.acao_exportar.isEnabled()


def test_selecionar_achado_mostra_detalhe_e_trecho_com_linha_destacada(qtbot, amb, tmp_path):
    j = _janela(qtbot, amb)
    _validar(j, _xml(tmp_path, v_prod=D("21.00")))
    j.tabela_achados.selectRow(0)
    txt = j.detalhe.toPlainText()
    assert "Fonte" in txt and "/NFe/infNFe/total" in txt and "Linha 1" in txt
    assert "<?xml" in txt and "…" in txt  # XML de linha única: trecho truncado
    assert "bgcolor" in j.detalhe.toHtml().lower() or "background" in j.detalhe.toHtml().lower()


def test_filtros_por_severidade_e_camada(qtbot, amb, tmp_path):
    j = _janela(qtbot, amb)
    _validar(j, _xml(tmp_path, v_prod=D("21.00")))
    total = j.tabela_achados.model().rowCount()
    j.filtros_sev["ERRO"].setChecked(False)
    assert j.tabela_achados.model().rowCount() < total
    j.filtros_sev["ERRO"].setChecked(True)
    assert j.tabela_achados.model().rowCount() == total
    j.filtro_camada.setCurrentText("REGRA")
    m = j.tabela_achados.model()
    assert 0 < m.rowCount() <= total
    assert all(m.index(i, 1).data() == "REGRA" for i in range(m.rowCount()))


def test_abrir_pasta_recursiva_e_progresso(qtbot, amb, tmp_path):
    (tmp_path / "s1" / "s2").mkdir(parents=True)
    for i, pasta in enumerate((tmp_path, tmp_path / "s1", tmp_path / "s1" / "s2")):
        _xml(pasta, f"n{i}.xml", nnf=str(100 + i))
    j = _janela(qtbot, amb)
    _validar(j, tmp_path)
    assert j.lista_arquivos.model().rowCount() == 3
    assert j.barra_progresso.value() == j.barra_progresso.maximum() == 3
    assert j.acao_exportar.isEnabled() and not j.btn_cancelar.isVisible()


def test_pasta_sem_xml_avisa_na_barra_de_status(qtbot, amb, tmp_path):
    (tmp_path / "x.txt").write_text("x")
    j = _janela(qtbot, amb)
    j.abrir_caminhos([tmp_path])
    j.aguardar_lote()
    assert "Nenhum XML" in j.statusBar().currentMessage()
    assert j.lista_arquivos.model().rowCount() == 0


def test_trecho_indisponivel_quando_arquivo_foi_removido(qtbot, amb, tmp_path):
    f = _xml(tmp_path, v_prod=D("21.00"))
    j = _janela(qtbot, amb)
    _validar(j, f)
    f.unlink()
    j.tabela_achados.selectRow(0)
    assert "Trecho indisponível" in j.detalhe.toPlainText()


def test_copiar_achado_vai_para_a_area_de_transferencia(qtbot, amb, tmp_path):
    j = _janela(qtbot, amb)
    _validar(j, _xml(tmp_path, v_prod=D("21.00")))
    j.tabela_achados.selectRow(0)
    j.copiar_achado()
    texto = QApplication.clipboard().text()
    assert "564" in texto and "Total dos produtos" in texto


def test_abrir_outra_pasta_durante_lote_cancela_o_anterior(qtbot, amb, tmp_path, monkeypatch):
    _lento(monkeypatch)
    a, b = tmp_path / "A", tmp_path / "B"
    a.mkdir(), b.mkdir()
    for i in range(30):
        _xml(a, f"a{i:02d}.xml", nnf=str(100 + i))
    for i in range(2):
        _xml(b, f"b{i}.xml", nnf=str(200 + i))
    j = _janela(qtbot, amb)
    j.abrir_caminhos([a])
    j.abrir_caminhos([b])
    j.aguardar_lote()
    m = j.lista_arquivos.model()
    assert [m.resultado(i).caminho.name for i in range(m.rowCount())] == ["b0.xml", "b1.xml"]


def test_fechar_a_janela_durante_o_lote_nao_deixa_thread_viva(qtbot, amb, tmp_path, monkeypatch):
    _lento(monkeypatch)
    for i in range(30):
        _xml(tmp_path, f"a{i:02d}.xml", nnf=str(100 + i))
    j = _janela(qtbot, amb)
    j.abrir_caminhos([tmp_path])
    j.close()
    assert j._thread is None or not j._thread.isRunning()


def test_drop_de_arquivos_chama_abrir_caminhos(qtbot, amb, tmp_path, monkeypatch):
    j = _janela(qtbot, amb)
    recebidos = []
    monkeypatch.setattr(j, "abrir_caminhos", recebidos.append)
    mime = QMimeData()
    f = _xml(tmp_path)
    mime.setUrls([QUrl.fromLocalFile(str(f)), QUrl.fromLocalFile(str(tmp_path))])
    ev = QDropEvent(QPoint(5, 5), Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier)
    j.dropEvent(ev)
    assert recebidos == [[f, tmp_path]]


def test_janela_nao_bloqueia_durante_validacao(qtbot, amb, tmp_path, monkeypatch):
    _lento(monkeypatch)
    for i in range(10):
        _xml(tmp_path, f"a{i:02d}.xml", nnf=str(100 + i))
    j = _janela(qtbot, amb)
    t0 = time.monotonic()
    j.abrir_caminhos([tmp_path])
    assert time.monotonic() - t0 < 0.4 and j.lista_arquivos.model().rowCount() < 10
    j.aguardar_lote()
    assert j.lista_arquivos.model().rowCount() == 10


def test_salva_filtros_e_ultima_pasta_no_config(qtbot, amb, tmp_path):
    cfg = Config()
    j = _janela(qtbot, amb, cfg, tmp_path)
    _validar(j, _xml(tmp_path))
    j.filtros_sev["INFO"].setChecked(False)
    j.close()
    lido = Config.carregar(tmp_path)
    assert lido.ultima_pasta == str(tmp_path) and "INFO" not in lido.filtro_severidades

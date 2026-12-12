from pathlib import Path

from PySide6.QtCore import QModelIndex, Qt

from validador.core.achado import Achado, Camada, ResultadoArquivo, Severidade
from validador.gui.modelos import FiltroAchados, ModeloAchados, ModeloArquivos


def _a(sev, cam, msg="m", cod=None):
    return Achado(sev, cam, msg, "fonte", codigo_rejeicao=cod)


def _res(nome, *achados):
    return ResultadoArquivo(Path("C:/x") / nome, list(achados), tipo="NFE")


def test_modelo_arquivos_texto_e_tooltip(qtbot):
    m = ModeloArquivos()
    m.adicionar(_res("ruim.xml", _a(Severidade.ERRO, Camada.XSD), _a(Severidade.AVISO, Camada.REGRA)))
    m.adicionar(_res("ok.xml", _a(Severidade.INFO, Camada.ASSINATURA)))
    m.adicionar(_res("aviso.xml", _a(Severidade.AVISO, Camada.REGRA)))
    assert m.rowCount() == 3
    assert m.data(m.index(0), Qt.DisplayRole) == "ruim.xml  2"
    assert m.data(m.index(1), Qt.DisplayRole) == "ok.xml"
    assert m.data(m.index(2), Qt.DisplayRole) == "aviso.xml  1"
    assert m.data(m.index(0), Qt.ToolTipRole).endswith("ruim.xml")
    assert m.resultado(1).caminho.name == "ok.xml" and len(m.todos()) == 3
    m.limpar()
    assert m.rowCount() == 0 and m.todos() == []


def test_modelo_achados(qtbot):
    m = ModeloAchados()
    assert m.rowCount() == 0 and m.columnCount() == 4
    m.definir(_res("a.xml", _a(Severidade.ERRO, Camada.REGRA, "Total difere", "564"),
                   _a(Severidade.INFO, Camada.ASSINATURA, "ok")))
    assert m.rowCount() == 2
    assert [m.headerData(i, Qt.Horizontal) for i in range(4)] == ["Sev.", "Camada", "Código", "Mensagem"]
    assert m.data(m.index(0, 0)) == "" and m.data(m.index(1, 0)) == ""
    assert m.data(m.index(0, 0), Qt.ToolTipRole) == "ERRO"
    assert m.data(m.index(1, 0), Qt.ToolTipRole) == "INFO"
    assert not m.data(m.index(0, 0), Qt.DecorationRole).isNull()
    assert m.data(m.index(0, 1)) == "REGRA" and m.data(m.index(0, 2)) == "564"
    assert m.data(m.index(1, 2)) == "" and m.data(m.index(0, 3)) == "Total difere"
    assert m.achado(0).codigo_rejeicao == "564"
    m.definir(None)
    assert m.rowCount() == 0


def _proxy():
    m = ModeloAchados()
    m.definir(_res("a.xml", _a(Severidade.ERRO, Camada.XSD), _a(Severidade.ERRO, Camada.REGRA),
                   _a(Severidade.AVISO, Camada.REGRA), _a(Severidade.INFO, Camada.ASSINATURA)))
    p = FiltroAchados()
    p.setSourceModel(m)
    return m, p


def test_filtro_por_severidade_e_camada(qtbot):
    _, p = _proxy()
    todas = {"ERRO", "AVISO", "INFO"}
    p.definir_filtros(todas, set())
    assert p.rowCount() == 4
    p.definir_filtros({"ERRO"}, set())
    assert p.rowCount() == 2
    p.definir_filtros(todas, {"XSD"})
    assert p.rowCount() == 1
    p.definir_filtros({"ERRO", "AVISO"}, {"REGRA"})
    assert p.rowCount() == 2
    p.definir_filtros(set(), set())
    assert p.rowCount() == 0


def test_filtro_mapeia_para_o_achado_original(qtbot):
    m, p = _proxy()
    p.definir_filtros({"INFO"}, set())
    origem = p.mapToSource(p.index(0, 0)).row()
    assert m.achado(origem).camada == Camada.ASSINATURA


def test_arquivos_tem_icone_por_estado(qtbot):
    m = ModeloArquivos()
    m.adicionar(_res("ruim.xml", _a(Severidade.ERRO, Camada.XSD)))
    m.adicionar(_res("aviso.xml", _a(Severidade.AVISO, Camada.REGRA)))
    m.adicionar(_res("ok.xml", _a(Severidade.INFO, Camada.ASSINATURA)))
    imgs = []
    for i in range(3):
        ic = m.data(m.index(i), Qt.DecorationRole)
        assert not ic.isNull()
        imgs.append(ic.pixmap(16, 16).toImage())
    assert imgs[0] != imgs[1] != imgs[2] and imgs[0] != imgs[2]

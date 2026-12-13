import time
from decimal import Decimal

from lxml import etree
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtTest import QTest

from tests.danfe._amostra import N, _completa
from tests.fabrica import montar_nfe
from validador.danfe.modelo import montar_danfe
from validador.gui.widget_danfe import COR_ACHADO, COR_HOVER, WidgetDanfe


def _w(qtbot, dados: bytes | None = None, largura=800, altura=600):
    w = WidgetDanfe()
    qtbot.addWidget(w)
    w.resize(largura, altura)
    w.show()
    w.carregar(montar_danfe(dados or _completa()))
    return w


def _nota(n, desc=None):
    dados = montar_nfe(itens=tuple((Decimal(1), Decimal(10), Decimal(10), "5102")
                                   for _ in range(n)))
    if desc is not None:
        raiz = etree.fromstring(dados)
        for x in raiz.xpath("//n:xProd", namespaces=N):
            x.text = desc
        dados = etree.tostring(raiz)
    return dados


def _chave_vnf(dados=None):
    return montar_danfe(dados or _completa()).campos["w_nf"].chave


def test_pagina_renderiza_nao_vazia(qtbot):
    w = _w(qtbot)
    img = w.pagina_para_imagem(0)
    assert (img.width(), img.height()) == (840, 1188)
    cores = {img.pixelColor(x, y).rgb() for x in range(0, 840, 7) for y in range(0, 1188, 7)}
    assert len(cores) > 1 and img.pixelColor(2, 2) == QColor("#ffffff")


def test_hit_test_devolve_chave(qtbot):
    w = _w(qtbot)
    chave = _chave_vnf()
    ponto = w.posicao_de(chave)
    assert ponto is not None and w.chave_em(ponto) == chave
    assert w.chave_em(QPoint(1, 1)) is None  # margem entre a borda e a página


def test_hover_emite_sinal_uma_vez(qtbot):
    w = _w(qtbot)
    ponto = w.posicao_de(_chave_vnf())
    emitidos = []
    w.hover_mudou.connect(emitidos.append)
    QTest.mouseMove(w.viewport(), ponto)
    QTest.mouseMove(w.viewport(), ponto + QPoint(1, 0))
    assert emitidos == [_chave_vnf()]
    QTest.mouseMove(w.viewport(), QPoint(1, 1))
    assert emitidos == [_chave_vnf(), None]


def test_destaque_pinta_cor(qtbot):
    w = _w(qtbot)
    chave = _chave_vnf()
    # pixel à esquerda do valor (texto é alinhado à direita), abaixo do rótulo
    px, py = round((167.5 + 2) * 4), round((136.3 + 7) * 4)
    assert w.pagina_para_imagem(0).pixelColor(px, py) == QColor("#ffffff")
    w.set_destaques({chave}, set())
    assert w.pagina_para_imagem(0).pixelColor(px, py) == QColor(COR_HOVER)
    w.set_destaques(set(), {chave})
    assert w.pagina_para_imagem(0).pixelColor(px, py) == QColor(COR_ACHADO)


def test_rolar_ate_outra_pagina(qtbot):
    dados = _nota(300)
    w = _w(qtbot, dados)
    m = montar_danfe(dados)
    chave = m.itens[290][1].chave
    assert w.verticalScrollBar().value() == 0
    w.rolar_ate(chave)
    assert w.verticalScrollBar().value() > 0
    ponto = w.posicao_de(chave)
    assert 0 <= ponto.y() <= w.viewport().height()


def test_990_itens_pinta_so_visiveis(qtbot):
    dados = _nota(990)
    inicio = time.monotonic()
    w = _w(qtbot, dados, 700, 600)
    w.grab()
    assert time.monotonic() - inicio < 5
    assert w.paginas_pintadas <= 2


def test_texto_hostil_e_puro(qtbot):
    hostil = "<b>x</b> & \u202e [[]] {0}"  # XML não admite controle; o resto é literal
    dados = _nota(1, desc=hostil)
    w = _w(qtbot, dados)
    chave = montar_danfe(dados).itens[0][1].chave
    assert w.tooltip_para(chave).startswith(chave)
    w.grab()
    w.pagina_para_imagem(0)  # não levanta
    assert w.chave_em(w.posicao_de(chave)) == chave


def test_zoom_limites(qtbot):
    w = _w(qtbot)
    w.definir_zoom(100)
    assert w.fator() == 4.0
    w.definir_zoom(0.001)
    assert w.fator() == 0.25
    w.definir_zoom(None)
    w.resize(0, 0)
    w.grab()
    assert w.fator() > 0


def test_ctrl_roda_muda_zoom(qtbot):
    w = _w(qtbot)
    antes = w.fator()
    QTest.mouseMove(w.viewport(), QPoint(50, 50))
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QWheelEvent
    ev = QWheelEvent(QPointF(50, 50), QPointF(50, 50), QPoint(0, 0), QPoint(0, 120),
                     Qt.NoButton, Qt.ControlModifier, Qt.NoScrollPhase, False)
    w.wheelEvent(ev)
    assert w.fator() > antes


def test_tema_escuro_papel_branco(qtbot):
    w = _w(qtbot)
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor("#202020"))
    pal.setColor(QPalette.Text, QColor("#f0f0f0"))
    pal.setColor(QPalette.Mid, QColor("#303030"))
    w.setPalette(pal)
    img = w.pagina_para_imagem(0)
    assert img.pixelColor(2, 2) == QColor("#ffffff")
    escuros = sum(1 for x in range(0, 840, 3) for y in range(0, 1188, 3)
                  if img.pixelColor(x, y).lightness() < 60)
    assert escuros > 50


def test_final_rolar_ate_nao_mexe_se_ja_visivel(qtbot):  # Important 4
    w = _w(qtbot, None, 900, 800)
    w.definir_zoom(1.0)
    chave = _chave_vnf()
    ponto = w.posicao_de(chave)
    assert 0 <= ponto.y() <= w.viewport().height()
    w.rolar_ate(chave)
    assert w.verticalScrollBar().value() == 0 and w.horizontalScrollBar().value() == 0


def test_roda_do_mouse_rola_rapido(qtbot):
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QWheelEvent
    w = _w(qtbot, _nota(300), 800, 600)
    ev = QWheelEvent(QPointF(50, 50), QPointF(50, 50), QPoint(0, 0), QPoint(0, -120),
                     Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False)
    w.wheelEvent(ev)
    assert w.verticalScrollBar().value() >= 90  # ~1/6 da altura do viewport por clique
    assert w.verticalScrollBar().singleStep() >= 30

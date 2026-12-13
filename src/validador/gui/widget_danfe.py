"""Widget que desenha o DANFE (páginas A4 em memória) com hit-test por quadro."""
from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (QColor, QFont, QFontMetricsF, QImage, QPainter, QPalette, QPen,
                           QWheelEvent)
from PySide6.QtWidgets import QAbstractScrollArea, QToolTip

from ..danfe.codigo_barras import modulos_code128c
from ..danfe.leiaute import (LEIAUTES, Estilo, Pagina, Retangulo, escolher_leiaute,
                             medir_aproximado, paginar)
from ..danfe.modelo import DanfeModelo

COR_HOVER = "#ffe9a8"
COR_ACHADO = "#f8d0d6"
COR_FIXO = "#bcd9ff"
PX_POR_MM = 96 / 25.4  # zoom 1.0
_MARGEM_PX = 12
_ESPACO_MM = 4.0
_U = 10.0  # unidades de desenho por mm (décimos de mm): fontes inteiras com boa resolução
_PT_U = 0.3528 * _U  # 1 pt em unidades de desenho
_FAMILIAS = ["Arial", "Liberation Sans", "DejaVu Sans"]
ZOOM_MIN, ZOOM_MAX = 0.25, 4.0


@lru_cache(maxsize=64)
def _fonte(pt: float, negrito: bool) -> QFont:
    f = QFont()
    f.setFamilies(_FAMILIAS)
    f.setPixelSize(max(1, round(pt * _PT_U)))
    f.setBold(negrito)
    return f


def _medir_qt(texto: str, largura_mm: float, fonte_pt: float, negrito: bool) -> int:
    if len(texto) > 5000:
        return medir_aproximado(texto, largura_mm, fonte_pt, negrito)
    fm = QFontMetricsF(_fonte(fonte_pt, negrito))
    caixa = fm.boundingRect(QRectF(0, 0, max(largura_mm, 1.0) * _U, 1e7),
                            int(Qt.TextWordWrap), texto)
    return max(1, round(caixa.height() / fm.lineSpacing()))


class WidgetDanfe(QAbstractScrollArea):
    hover_mudou = Signal(object)
    clicado = Signal(object)  # chave do quadro clicado (None = área vazia)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._paginas: list[Pagina] = []
        self._rects_chave: list[list[Retangulo]] = []
        self._por_chave: dict[str, list[tuple[int, Retangulo]]] = {}
        self._zoom: float | None = None
        self._hover: set[str] = set()
        self._achado: set[str] = set()
        self._fixo: set[str] = set()
        self._chave_hover: str | None = None
        self.paginas_pintadas = 0
        self.viewport().setMouseTracking(True)
        self.setAccessibleName("DANFE da nota")

    # ---------- conteúdo ----------
    @staticmethod
    def paginar_modelo(modelo: DanfeModelo | None) -> list[Pagina]:
        """Pagina com a métrica de fonte real; separado para o chamador poder guardar em cache."""
        if modelo is None:
            return []
        return paginar(modelo, LEIAUTES[escolher_leiaute(modelo)], _medir_qt)

    def carregar(self, modelo: DanfeModelo | None) -> None:
        self.definir_paginas(self.paginar_modelo(modelo))

    def definir_paginas(self, paginas: list[Pagina]) -> None:
        self._paginas = paginas
        self._rects_chave = []
        self._por_chave = {}
        self._hover = set()
        self._achado = set()
        self._fixo = set()
        self._chave_hover = None
        for i, pag in enumerate(self._paginas):
            com = [r for r in pag.itens if r.chave and r.tipo != "marca"]
            self._rects_chave.append(com)
            for r in com:
                self._por_chave.setdefault(r.chave, []).append((i, r))
        self._atualizar()

    def chaves_presentes(self) -> set[str]:
        return set(self._por_chave)

    def set_destaques(self, hover: set[str], achado: set[str], fixo: set[str] = frozenset()) -> None:
        self._hover = set(hover)
        self._achado = set(achado)
        self._fixo = set(fixo)
        self.viewport().update()

    # ---------- zoom e geometria ----------
    def definir_zoom(self, fator: float | None) -> None:
        self._zoom = None if fator is None else min(ZOOM_MAX, max(ZOOM_MIN, fator))
        self._atualizar()

    def fator(self) -> float:
        if self._zoom is not None:
            return self._zoom
        larg = self.viewport().width() - 2 * _MARGEM_PX
        if larg <= 0:
            return 1.0
        return min(ZOOM_MAX, max(ZOOM_MIN, larg / (210.0 * PX_POR_MM)))

    def _s(self) -> float:
        return PX_POR_MM * self.fator()

    def _altura_total(self) -> float:
        n = len(self._paginas)
        return 2 * _MARGEM_PX + n * 297.0 * self._s() + max(0, n - 1) * _ESPACO_MM * self._s()

    def _origem(self, i: int) -> QPointF:
        s = self._s()
        larg_pag = 210.0 * s
        ox = max(float(_MARGEM_PX), (self.viewport().width() - larg_pag) / 2)
        ox -= self.horizontalScrollBar().value()
        oy = _MARGEM_PX + i * (297.0 + _ESPACO_MM) * s - self.verticalScrollBar().value()
        return QPointF(ox, oy)

    def _atualizar(self) -> None:
        vp = self.viewport()
        self.verticalScrollBar().setRange(0, max(0, int(self._altura_total() - vp.height())))
        self.verticalScrollBar().setPageStep(max(1, vp.height()))
        self.verticalScrollBar().setSingleStep(40)  # a roda rola 3 passos (120 px) por clique
        self.horizontalScrollBar().setSingleStep(40)
        larg = 210.0 * self._s() + 2 * _MARGEM_PX
        self.horizontalScrollBar().setRange(0, max(0, int(larg - vp.width())))
        self.horizontalScrollBar().setPageStep(max(1, vp.width()))
        vp.update()

    def resizeEvent(self, ev) -> None:  # noqa: N802
        super().resizeEvent(ev)
        self._atualizar()

    def scrollContentsBy(self, dx: int, dy: int) -> None:  # noqa: N802
        self.viewport().update()

    def wheelEvent(self, ev: QWheelEvent) -> None:  # noqa: N802
        if ev.modifiers() & Qt.ControlModifier:
            passos = ev.angleDelta().y() / 120.0
            self.definir_zoom(self.fator() * (1.1 ** passos))
            ev.accept()
            return
        super().wheelEvent(ev)

    # ---------- consulta ----------
    def _ponto_mm(self, pos: QPoint) -> tuple[int, float, float] | None:
        s = self._s()
        for i in range(len(self._paginas)):
            o = self._origem(i)
            x, y = (pos.x() - o.x()) / s, (pos.y() - o.y()) / s
            if 0 <= x <= 210.0 and 0 <= y <= 297.0:
                return i, x, y
        return None

    def chave_em(self, pos: QPoint) -> str | None:
        alvo = self._ponto_mm(pos)
        if alvo is None:
            return None
        i, x, y = alvo
        melhor, area = None, float("inf")
        for r in self._rects_chave[i]:
            if r.x <= x <= r.x + r.w and r.y <= y <= r.y + r.h and r.w * r.h < area:
                melhor, area = r, r.w * r.h
        return melhor.chave if melhor else None

    def tooltip_para(self, chave: str) -> str:
        achados = self._por_chave.get(chave)
        dica = achados[0][1].dica if achados else ""
        return f"{chave}\n{dica}" if dica else chave

    def posicao_de(self, chave: str) -> QPoint | None:
        """Centro, em coordenadas do viewport, do primeiro quadro da chave (testes e rolagem)."""
        achados = self._por_chave.get(chave)
        if not achados:
            return None
        i, r = achados[0]
        o, s = self._origem(i), self._s()
        return QPoint(round(o.x() + (r.x + r.w / 2) * s), round(o.y() + (r.y + r.h / 2) * s))

    def rolar_ate(self, chave: str) -> None:
        achados = self._por_chave.get(chave)
        if not achados:
            return
        i, r = achados[0]
        s, o, vp = self._s(), self._origem(i), self.viewport()
        topo = o.y() + r.y * s
        esq = o.x() + r.x * s
        if topo < 0 or topo + r.h * s > vp.height():  # só rola se o quadro não estiver à vista
            sb = self.verticalScrollBar()
            sb.setValue(max(0, sb.value() + int(topo - vp.height() / 3)))
        if esq < 0 or esq + r.w * s > vp.width():
            sb = self.horizontalScrollBar()
            sb.setValue(max(0, sb.value() + int(esq - vp.width() / 3)))

    # ---------- mouse ----------
    def mouseMoveEvent(self, ev) -> None:  # noqa: N802
        chave = self.chave_em(ev.position().toPoint())
        if chave != self._chave_hover:
            self._chave_hover = chave
            self.hover_mudou.emit(chave)
        if chave:
            QToolTip.showText(ev.globalPosition().toPoint(), self.tooltip_para(chave),
                              self.viewport())
        else:
            QToolTip.hideText()

    def mousePressEvent(self, ev) -> None:  # noqa: N802
        if ev.button() == Qt.LeftButton:
            self.clicado.emit(self.chave_em(ev.position().toPoint()))
        super().mousePressEvent(ev)

    def leaveEvent(self, ev) -> None:  # noqa: N802
        if self._chave_hover is not None:
            self._chave_hover = None
            self.hover_mudou.emit(None)
        super().leaveEvent(ev)

    # ---------- pintura ----------
    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self.viewport())
        p.fillRect(self.viewport().rect(), self.palette().color(QPalette.Mid))
        s = self._s()
        self.paginas_pintadas = 0
        visivel = self.viewport().rect()
        for i, pag in enumerate(self._paginas):
            o = self._origem(i)
            if o.y() > visivel.bottom() or o.y() + 297.0 * s < visivel.top():
                continue
            self.paginas_pintadas += 1
            self._pintar_pagina(p, pag, o.x(), o.y(), s)
        p.end()

    def pagina_para_imagem(self, indice: int, px_por_mm: float = 4) -> QImage:
        img = QImage(round(210 * px_por_mm), round(297 * px_por_mm), QImage.Format_RGB32)
        img.fill(Qt.white)
        p = QPainter(img)
        self._pintar_pagina(p, self._paginas[indice], 0.0, 0.0, px_por_mm)
        p.end()
        return img

    def _pintar_pagina(self, p: QPainter, pag: Pagina, ox: float, oy: float, s: float) -> None:
        p.save()
        p.translate(ox, oy)
        p.scale(s / _U, s / _U)
        p.fillRect(QRectF(0, 0, 210 * _U, 297 * _U), Qt.white)
        for r in pag.itens:
            self._pintar_retangulo(p, r)
        p.restore()

    def _cor_destaque(self, r: Retangulo) -> str | None:
        if r.chave and r.chave in self._hover:
            return COR_HOVER
        if r.chave and r.chave in self._achado:
            return COR_ACHADO
        if r.chave and r.chave in self._fixo:
            return COR_FIXO
        return None

    def _pintar_retangulo(self, p: QPainter, r: Retangulo) -> None:
        caixa = QRectF(r.x * _U, r.y * _U, r.w * _U, r.h * _U)
        est: Estilo = r.estilo
        preto = QColor("#000000")
        if r.tipo == "marca":
            p.save()
            p.translate(caixa.center())
            p.rotate(-25)
            cor = QColor("#808080")
            cor.setAlpha(100)
            p.setPen(cor)
            p.setFont(_fonte(est.fonte_pt, True))
            p.drawText(QRectF(-caixa.width() / 2, -caixa.height() / 2, caixa.width(),
                              caixa.height()), int(Qt.AlignCenter | Qt.TextSingleLine), r.texto)
            p.restore()
            return
        if r.tipo == "linha":
            p.setPen(QPen(preto, 2))
            p.drawLine(QPointF(caixa.x(), caixa.y()), QPointF(caixa.x(), caixa.bottom()))
            return
        cor = self._cor_destaque(r)
        if cor:
            p.fillRect(caixa, QColor(cor))
        if r.tipo in ("campo", "tabela_cab", "barras") and r.tipo != "barras":
            p.setPen(QPen(preto, 2))
            p.drawRect(caixa)
        if r.tipo == "barras":
            self._barras(p, caixa, r.texto)
            return
        topo = 0.0
        if r.rotulo and r.tipo == "campo":
            p.setPen(QColor("#000000"))
            p.setFont(_fonte(5.0, False))
            p.drawText(caixa.adjusted(4, 3, -4, 0), int(Qt.AlignLeft | Qt.AlignTop |
                                                        Qt.TextSingleLine), r.rotulo.upper())
            topo = 2.4 * _U
        if not r.texto:
            return
        p.setPen(QColor(est.cor) if est.cor else preto)
        p.setFont(_fonte(est.fonte_pt if r.tipo != "titulo" else 5.0,
                         est.negrito or r.tipo == "titulo"))
        alinh = {"e": Qt.AlignLeft, "d": Qt.AlignRight, "c": Qt.AlignHCenter}[est.alinhamento]
        vert = Qt.AlignTop if est.multilinha or r.tipo in ("texto", "tabela_cab") else Qt.AlignVCenter
        if r.tipo == "tabela_cab":
            vert = Qt.AlignVCenter
        flags = int(alinh | vert | (Qt.TextWordWrap if est.multilinha else Qt.TextSingleLine))
        area = caixa.adjusted(6, topo, -6, 0)
        p.save()
        p.setClipRect(caixa)
        p.drawText(area, flags, r.texto)
        p.restore()

    @staticmethod
    def _barras(p: QPainter, caixa: QRectF, chave: str) -> None:
        try:
            modulos = modulos_code128c(chave)
        except ValueError:
            return
        largura = caixa.width() / len(modulos)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#000000"))
        i = 0
        while i < len(modulos):
            if modulos[i] == "1":
                j = i
                while j < len(modulos) and modulos[j] == "1":
                    j += 1
                p.drawRect(QRectF(caixa.x() + i * largura, caixa.y(), (j - i) * largura,
                                  caixa.height()))
                i = j
            else:
                i += 1
        p.setBrush(Qt.NoBrush)

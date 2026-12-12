"""Ícones desenhados por código (sem depender de glifos da fonte nem de arquivos)."""
from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF

from ..core.achado import ResultadoArquivo, Severidade

_COR = {"erro": "#b00020", "aviso": "#9a6700", "info": "#1f5fbf", "ok": "#2e7d32"}
_CACHE: dict[str, QIcon] = {}


def _desenhar(tipo: str) -> QIcon:
    pm = QPixmap(16, 16)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    cor = QColor(_COR[tipo])
    p.setBrush(cor)
    p.setPen(Qt.NoPen)
    branco = QPen(QColor("white"), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    if tipo == "aviso":
        p.drawPolygon(QPolygonF([QPointF(8, 1.5), QPointF(15, 14), QPointF(1, 14)]))
        p.setPen(branco)
        p.drawLine(QPointF(8, 6), QPointF(8, 10))
        p.drawPoint(QPointF(8, 12.2))
    else:
        p.drawEllipse(1, 1, 14, 14)
        p.setPen(branco)
        if tipo == "erro":
            p.drawLine(QPointF(5.2, 5.2), QPointF(10.8, 10.8))
            p.drawLine(QPointF(10.8, 5.2), QPointF(5.2, 10.8))
        elif tipo == "ok":
            p.drawPolyline(QPolygonF([QPointF(4.5, 8.5), QPointF(7, 11), QPointF(11.5, 5.5)]))
        else:  # info
            p.drawLine(QPointF(8, 7), QPointF(8, 11.5))
            p.drawPoint(QPointF(8, 4.8))
    p.end()
    return QIcon(pm)


def _icone(tipo: str) -> QIcon:
    if tipo not in _CACHE:
        _CACHE[tipo] = _desenhar(tipo)
    return _CACHE[tipo]


def icone_estado(res: ResultadoArquivo) -> QIcon:
    if res.tem_erro:
        return _icone("erro")
    return _icone("aviso" if res.contagem[Severidade.AVISO] else "ok")


def icone_severidade(s: Severidade) -> QIcon:
    return _icone({Severidade.ERRO: "erro", Severidade.AVISO: "aviso"}.get(s, "info"))

"""Aba "Espelho e XML": hover nos dois sentidos e destaque de achado."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (QLabel, QSplitter, QTextBrowser, QTextEdit, QToolTip, QVBoxLayout,
                               QWidget)

from ..espelho import html_espelho, montar_espelho, xml_formatado

COR_HOVER = "#ffe9a8"
COR_ACHADO = "#f8d0d6"
LADOS = ("espelho", "xml")


def _casa(chave: str, alvo: str) -> bool:
    return chave == alvo or chave.startswith(alvo + "/")


class AbaEspelho(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.aviso = QLabel()
        self.aviso.setTextFormat(Qt.PlainText)
        self.aviso.setWordWrap(True)
        self.aviso.setStyleSheet("color:#9a6700")
        self.aviso.hide()
        self.espelho = QTextBrowser()
        self.xml = QTextBrowser()
        self.espelho.setAccessibleName("Espelho da nota")
        self.xml.setAccessibleName("XML formatado")
        self._browsers = {"espelho": self.espelho, "xml": self.xml}
        for lado, b in self._browsers.items():
            b.setOpenLinks(False)
            b.setOpenExternalLinks(False)
            b.viewport().setMouseTracking(True)
            b.viewport().installEventFilter(self)
            b.viewport().setProperty("lado", lado)
        div = QSplitter()
        div.addWidget(self.espelho)
        div.addWidget(self.xml)
        div.setSizes([600, 600])
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.aviso)
        lay.addWidget(div, 1)
        self._chaves: dict[str, list[str]] = {"espelho": [], "xml": []}
        self._mapa: dict[str, dict[str, list[tuple[int, int]]]] = {"espelho": {}, "xml": {}}
        self._dicas: dict[str, str] = {}
        self._hover: str | None = None
        self._achado: str | None = None

    # ---------- conteúdo ----------
    def mostrar_aviso(self, texto: str) -> None:
        self.aviso.setText(texto)
        self.aviso.setVisible(bool(texto))

    def mostrar(self, conteudo: bytes | None, mensagem: str = "") -> None:
        self._hover = self._achado = None
        self._dicas = {}
        h_xml, ch_xml = xml_formatado(conteudo) if conteudo else ("", [])
        if not h_xml:
            for b in self._browsers.values():
                b.clear()
            self._chaves = {"espelho": [], "xml": []}
            self._mapa = {"espelho": {}, "xml": {}}
            self.mostrar_aviso(mensagem or "Não foi possível ler o XML.")
            return
        esp = montar_espelho(conteudo)
        if esp is None:
            h_esp, ch_esp = ("<p>Espelho disponível só para NF-e e NFC-e.</p>", [])
        else:
            h_esp, ch_esp = html_espelho(esp)
            for b in esp.blocos:
                for c in b.campos + [c for linha in (b.tabela or []) for c in linha]:
                    if c.chave and c.dica:
                        self._dicas[c.chave] = c.dica
        self.espelho.setHtml(h_esp)
        self.xml.setHtml(h_xml)
        self._chaves = {"espelho": ch_esp, "xml": ch_xml}
        self._mapa = {lado: self._mapear(lado) for lado in LADOS}
        self.mostrar_aviso(mensagem)
        self._pintar()

    def _mapear(self, lado: str) -> dict[str, list[tuple[int, int]]]:
        chaves = self._chaves[lado]
        mapa: dict[str, list[tuple[int, int]]] = {}
        bloco = self._browsers[lado].document().begin()
        while bloco.isValid():
            it = bloco.begin()
            while not it.atEnd():
                frag = it.fragment()
                href = frag.charFormat().anchorHref()
                if href.startswith("k:"):
                    try:
                        chave = chaves[int(href[2:])]
                    except (ValueError, IndexError):
                        chave = None
                    if chave:
                        ini = frag.position()
                        lst = mapa.setdefault(chave, [])
                        if lst and lst[-1][1] == ini:
                            lst[-1] = (lst[-1][0], ini + frag.length())
                        else:
                            lst.append((ini, ini + frag.length()))
                it += 1
            bloco = bloco.next()
        return mapa

    # ---------- consulta ----------
    def intervalos(self, lado: str, chave: str) -> list[tuple[int, int]]:
        return list(self._mapa[lado].get(chave, []))

    def chave_em(self, lado: str, pos: QPoint) -> str | None:
        href = self._browsers[lado].anchorAt(pos)
        if not href.startswith("k:"):
            return None
        try:
            return self._chaves[lado][int(href[2:])]
        except (ValueError, IndexError):
            return None

    def _alvos(self, lado: str, alvo: str | None) -> list[str]:
        if not alvo:
            return []
        return [c for c in self._mapa[lado] if _casa(c, alvo)]

    def destaques(self, lado: str, tipo: str) -> set[str]:
        return set(self._alvos(lado, self._hover if tipo == "hover" else self._achado))

    def tooltip_para(self, lado: str, chave: str) -> str:
        if lado == "espelho":
            dica = self._dicas.get(chave, "")
            return f"{chave}\n{dica}" if dica else chave
        if not self._alvos("espelho", chave):
            return f"{chave} — não exibido no espelho"
        return chave

    # ---------- destaque ----------
    def passar_mouse(self, chave: str | None, origem: str | None = None) -> None:
        self._hover = chave
        self._pintar()
        if chave:
            for lado in LADOS:
                if lado != origem:
                    self._rolar_ate(lado, chave)

    def destacar_achado(self, xpath: str | None) -> str:
        self._achado = None
        msg = ""
        if xpath:
            alvo = xpath
            while alvo and not (self._alvos("xml", alvo) or self._alvos("espelho", alvo)):
                alvo = alvo.rsplit("/", 1)[0]
            ultimo = xpath.rsplit("/", 1)[-1]
            if not alvo:
                msg = "Campo ausente no XML"
            else:
                self._achado = alvo
                if alvo != xpath:
                    msg = f"Campo {ultimo} ausente; destacado o grupo {alvo}"
                for lado in LADOS:
                    self._rolar_ate(lado, alvo)
        self.mostrar_aviso(msg)
        self._pintar()
        return msg

    def _rolar_ate(self, lado: str, alvo: str) -> None:
        alvos = self._alvos(lado, alvo)
        if not alvos:
            return
        ini = min(self._mapa[lado][c][0][0] for c in alvos)
        b = self._browsers[lado]
        cur = QTextCursor(b.document())
        cur.setPosition(ini)
        b.setTextCursor(cur)
        b.ensureCursorVisible()

    def _pintar(self) -> None:
        for lado, b in self._browsers.items():
            sels = []
            for alvo, cor in ((self._achado, COR_ACHADO), (self._hover, COR_HOVER)):
                fmt = QTextCharFormat()
                fmt.setBackground(QColor(cor))
                for c in self._alvos(lado, alvo):
                    for ini, fim in self._mapa[lado][c]:
                        s = QTextEdit.ExtraSelection()
                        cur = QTextCursor(b.document())
                        cur.setPosition(ini)
                        cur.setPosition(fim, QTextCursor.KeepAnchor)
                        s.cursor = cur
                        s.format = fmt
                        sels.append(s)
            b.setExtraSelections(sels)

    # ---------- mouse ----------
    def eventFilter(self, obj: QObject, ev: QEvent) -> bool:
        lado = obj.property("lado") if hasattr(obj, "property") else None
        if lado in LADOS:
            if ev.type() == QEvent.MouseMove:
                pos = ev.position().toPoint()
                chave = self.chave_em(lado, pos)
                if chave != self._hover:
                    self.passar_mouse(chave, origem=lado)
                if chave:
                    QToolTip.showText(ev.globalPosition().toPoint(),
                                      self.tooltip_para(lado, chave), obj)
                else:
                    QToolTip.hideText()
            elif ev.type() == QEvent.Leave and self._hover is not None:
                self.passar_mouse(None)
        return super().eventFilter(obj, ev)

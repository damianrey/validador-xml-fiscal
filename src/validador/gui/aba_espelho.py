"""Aba "Espelho e XML": hover nos dois sentidos e destaque de achado."""
from __future__ import annotations

import hashlib
from collections import OrderedDict

from PySide6.QtCore import QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QColor, QPalette, QTextCharFormat, QTextCursor, QTextDocument
from PySide6.QtWidgets import (QLabel, QSplitter, QTextBrowser, QTextEdit, QToolTip, QVBoxLayout,
                               QWidget)

from ..espelho import html_espelho, montar_espelho, xml_formatado

COR_HOVER = "#ffe9a8"
COR_ACHADO = "#f8d0d6"
COR_AVISO = "#d08b00"
LADOS = ("espelho", "xml")
_CACHE_MAX = 8
_MAX_HOVER_GRUPO = 200  # hover em grupo enorme destaca só a própria tag


def _casa(chave: str, alvo: str) -> bool:
    return chave == alvo or chave.startswith(alvo + "/")


class AbaEspelho(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.aviso = QLabel()
        self.aviso.setTextFormat(Qt.PlainText)
        self.aviso.setWordWrap(True)
        self.aviso.setStyleSheet(f"color:{COR_AVISO}")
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
        div.setStretchFactor(0, 3)
        div.setStretchFactor(1, 2)
        div.setSizes([600, 400])  # o espelho tem a tabela larga
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.aviso)
        lay.addWidget(div, 1)
        self._chaves: dict[str, list[str]] = {"espelho": [], "xml": []}
        self._mapa: dict[str, dict[str, list[tuple[int, int]]]] = {"espelho": {}, "xml": {}}
        self._dicas: dict[str, str] = {}
        self._hover: str | None = None
        self._achado: str | None = None
        self._cache: OrderedDict = OrderedDict()

    # ---------- conteúdo ----------
    def mostrar_aviso(self, texto: str) -> None:
        self.aviso.setText(texto)
        self.aviso.setVisible(bool(texto))

    def mostrar(self, conteudo: bytes | None, mensagem: str = "") -> None:
        self._hover = self._achado = None
        estado = self._estado(conteudo) if conteudo else None
        if estado is None:
            for b in self._browsers.values():
                b.setDocument(QTextDocument(b))
            self._chaves = {"espelho": [], "xml": []}
            self._mapa = {"espelho": {}, "xml": {}}
            self._dicas = {}
            self.mostrar_aviso(mensagem or "Não foi possível ler o XML.")
            return
        docs, self._chaves, self._mapa, self._dicas = estado
        for lado in LADOS:
            self._browsers[lado].setDocument(docs[lado])
        self.mostrar_aviso(mensagem)
        self._pintar()

    def _estado(self, conteudo: bytes):
        chave = hashlib.sha256(conteudo).hexdigest() + self._css()
        if chave in self._cache:
            self._cache.move_to_end(chave)
            return self._cache[chave]
        h_xml, ch_xml = xml_formatado(conteudo)
        if not h_xml:
            return None
        dicas: dict[str, str] = {}
        try:
            esp = montar_espelho(conteudo)
        except Exception:  # noqa: BLE001 — o espelho nunca derruba a aba
            esp = None
            h_esp, ch_esp = ("<p>Não foi possível montar o espelho desta nota.</p>", [])
        else:
            if esp is None:
                h_esp, ch_esp = ("<p>Espelho disponível só para NF-e e NFC-e.</p>", [])
            else:
                h_esp, ch_esp = html_espelho(esp)
                for b in esp.blocos:
                    for c in b.campos + [c for linha in (b.tabela or []) for c in linha]:
                        if c.chave and c.dica:
                            dicas[c.chave] = c.dica
        docs = {}
        css = self._css()
        chaves = {"espelho": ch_esp, "xml": ch_xml}
        for lado, html in (("espelho", h_esp), ("xml", h_xml)):
            doc = QTextDocument(self)  # montado fora do widget: muito mais rápido
            doc.setDefaultStyleSheet(css)
            doc.setHtml(html)
            docs[lado] = doc
        mapa = {lado: self._mapear(docs[lado], chaves[lado]) for lado in LADOS}
        estado = (docs, chaves, mapa, dicas)
        self._cache[chave] = estado
        while len(self._cache) > _CACHE_MAX:
            antigos, *_ = self._cache.popitem(last=False)[1]
            for d in antigos.values():
                if all(b.document() is not d for b in self._browsers.values()):
                    d.deleteLater()
        return estado

    def _css(self) -> str:
        """Cores do tema atual (claro ou escuro) no lugar de cores fixas no HTML."""
        p = self.palette()
        texto = p.color(QPalette.Text).name()
        fraco = p.color(QPalette.PlaceholderText).name()
        cab = p.color(QPalette.AlternateBase).name()
        borda = p.color(QPalette.Mid).name()
        return (f"a {{ color: {texto}; text-decoration: none; }} "
                f".rot, .com {{ color: {fraco}; }} "
                f"th.cab {{ background-color: {cab}; color: {texto}; }} "
                f"table.itens {{ border-color: {borda}; border-collapse: collapse; }} "
                f".aviso {{ color: {COR_AVISO}; }}")

    @staticmethod
    def _mapear(doc: QTextDocument, chaves: list[str]) -> dict[str, list[tuple[int, int]]]:
        mapa: dict[str, list[tuple[int, int]]] = {}
        bloco = doc.begin()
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
                if lado != origem and len(self._alvos(lado, chave)) <= _MAX_HOVER_GRUPO:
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
                fmt.setForeground(QColor("#000000"))  # contraste no tema claro e no escuro
                alvos = self._alvos(lado, alvo)
                if cor == COR_HOVER and len(alvos) > _MAX_HOVER_GRUPO:
                    alvos = [c for c in alvos if c == alvo]
                for c in alvos:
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

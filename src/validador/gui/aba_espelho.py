"""Aba "Espelho e XML": hover nos dois sentidos e destaque de achado."""
from __future__ import annotations

import hashlib
from bisect import bisect_left
from collections import OrderedDict

from PySide6.QtCore import QEvent, QObject, QPoint, Qt, Signal
from PySide6.QtGui import QColor, QPalette, QTextCharFormat, QTextCursor, QTextDocument
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QPushButton, QSplitter, QStackedWidget, QTextBrowser, QTextEdit,
                               QToolTip, QVBoxLayout, QWidget)

from ..danfe.modelo import montar_danfe
from ..espelho import html_espelho, montar_espelho, xml_formatado
from .widget_danfe import WidgetDanfe

COR_HOVER = "#ffe9a8"
COR_ACHADO = "#f8d0d6"
COR_HOVER_ESCURO = "#6b5500"
COR_ACHADO_ESCURO = "#7a2a3a"
COR_FIXO_ESCURO = "#1f4f7a"
COR_FIXO = "#bcd9ff"


def cores_destaque(p: QPalette) -> tuple[str, str, str, str]:
    """(hover, achado, fixo, texto) para o tema da paleta: fundo escolhido para contrastar."""
    texto = p.color(QPalette.Text)
    if texto.lightness() > 128:  # texto claro = tema escuro
        return COR_HOVER_ESCURO, COR_ACHADO_ESCURO, COR_FIXO_ESCURO, texto.name()
    return COR_HOVER, COR_ACHADO, COR_FIXO, texto.name()
COR_AVISO = "#d08b00"
LADOS = ("espelho", "xml", "danfe")
_CACHE_MAX = 8
_MAX_HOVER_GRUPO = 200  # hover em grupo enorme destaca só a própria tag


def _casa(chave: str, alvo: str) -> bool:
    return chave == alvo or chave.startswith(alvo + "/")


class AbaEspelho(QWidget):
    modo_mudou = Signal(str)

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
        self.danfe = WidgetDanfe()
        self.danfe.hover_mudou.connect(lambda ch: self.passar_mouse(ch, origem="danfe"))
        self.danfe.clicado.connect(lambda ch: self.alternar_fixo(ch, origem="danfe"))
        self.esq = QStackedWidget()
        self.esq.addWidget(self.espelho)
        self.esq.addWidget(self.danfe)
        div = QSplitter()
        div.addWidget(self.esq)
        div.addWidget(self.xml)
        div.setStretchFactor(0, 3)
        div.setStretchFactor(1, 2)
        div.setSizes([600, 400])  # o espelho tem a tabela larga
        self.btn_limpar = QPushButton()
        self.btn_limpar.setToolTip("Solta todos os destaques fixados (Esc)")
        self.btn_limpar.clicked.connect(self.limpar_fixos)
        self.btn_limpar.setAccessibleName("Limpar fixações")
        self.btn_limpar.hide()
        linha = QHBoxLayout()
        linha.addWidget(self.aviso, 1)
        linha.addWidget(self.btn_limpar)
        for w in (self.danfe, self.xml, self.espelho):
            w.installEventFilter(self)  # Esc solta todas as fixações
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addLayout(linha)
        lay.addWidget(div, 1)
        self._chaves: dict[str, list[str]] = {"espelho": [], "xml": []}
        self._mapa: dict[str, dict[str, list[tuple[int, int]]]] = {"espelho": {}, "xml": {}}
        self._dicas: dict[str, str] = {}
        self._chaves_danfe: set[str] = set()
        self._ordenadas: dict[str, list[str]] = {}
        self.modo = "danfe"
        self._hover: str | None = None
        self._fixos: list[str] = []
        self._achado: str | None = None
        self._cache: OrderedDict = OrderedDict()

    # ---------- conteúdo ----------
    def mostrar_aviso(self, texto: str) -> None:
        self.aviso.setText(texto)
        self.aviso.setVisible(bool(texto))

    def mostrar(self, conteudo: bytes | None, mensagem: str = "") -> None:
        self._hover = self._achado = None
        self._fixos = []
        self._atualizar_botao()
        estado = self._estado(conteudo) if conteudo else None
        if estado is None:
            for b in self._browsers.values():
                b.setDocument(QTextDocument(b))
            self._chaves = {"espelho": [], "xml": []}
            self._mapa = {"espelho": {}, "xml": {}}
            self._dicas = {}
            self.danfe.carregar(None)
            self._chaves_danfe = set()
            self._ordenadas = {}
            self._definir_modo("danfe")
            self.mostrar_aviso(mensagem or "Não foi possível ler o XML.")
            return
        docs, self._chaves, self._mapa, self._dicas, paginas = estado
        for lado in ("espelho", "xml"):
            self._browsers[lado].setDocument(docs[lado])
        self.danfe.definir_paginas(paginas)
        self._chaves_danfe = self.danfe.chaves_presentes()
        self._ordenadas = {"espelho": sorted(self._mapa["espelho"]), "xml": sorted(self._mapa["xml"]),
                           "danfe": sorted(self._chaves_danfe)}
        self._definir_modo("danfe" if paginas else "espelho")
        self.mostrar_aviso(mensagem)
        self._pintar()

    def _definir_modo(self, modo: str) -> None:
        self.esq.setCurrentWidget(self.danfe if modo == "danfe" else self.espelho)
        if modo != self.modo:
            self.modo = modo
            self.modo_mudou.emit(modo)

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
        try:
            paginas = WidgetDanfe.paginar_modelo(montar_danfe(conteudo))
        except Exception:  # noqa: BLE001 — o DANFE nunca derruba a aba
            paginas = []
        docs = {}
        css = self._css()
        chaves = {"espelho": ch_esp, "xml": ch_xml}
        for lado, html in (("espelho", h_esp), ("xml", h_xml)):
            doc = QTextDocument(self)  # montado fora do widget: muito mais rápido
            doc.setDefaultStyleSheet(css)
            doc.setHtml(html)
            docs[lado] = doc
        mapa = {lado: self._mapear(docs[lado], chaves[lado]) for lado in ("espelho", "xml")}
        estado = (docs, chaves, mapa, dicas, paginas)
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
        escuro = p.color(QPalette.Text).lightness() > 128
        tg, at, av, vl = (("#569cd6", "#9cdcfe", "#ce9178", "#b5cea8") if escuro
                          else ("#800000", "#c50f1f", "#0000ff", "#1a6b1a"))
        return (f"a {{ color: {texto}; text-decoration: none; }} "
                f".tg {{ color: {tg}; }} .at {{ color: {at}; }} .av {{ color: {av}; }} "
                f".vl {{ color: {vl}; }} "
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
        return list(self._mapa.get(lado, {}).get(chave, []))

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
        lst = self._ordenadas.get(lado, [])
        achados = lst[bisect_left(lst, alvo + "/"):bisect_left(lst, alvo + "0")]
        k = bisect_left(lst, alvo)
        if k < len(lst) and lst[k] == alvo:
            achados.insert(0, alvo)
        return achados

    def _lados_ativos(self) -> tuple[str, ...]:
        return ("danfe", "xml") if self.modo == "danfe" else ("espelho", "xml")

    def destaques(self, lado: str, tipo: str) -> set[str]:
        if tipo == "fixo":
            return set(self._alvos_fixos(lado))
        return set(self._alvos(lado, self._hover if tipo == "hover" else self._achado))

    def _alvos_fixos(self, lado: str) -> list[str]:
        """União dos alvos de todas as fixações (grupo enorme: só a própria tag)."""
        out: list[str] = []
        for f in self._fixos:
            alvos = self._alvos(lado, f)
            out += [c for c in alvos if c == f] if len(alvos) > _MAX_HOVER_GRUPO else alvos
        return out

    def tooltip_para(self, lado: str, chave: str) -> str:
        if lado == "danfe":
            return self.danfe.tooltip_para(chave)
        if lado == "espelho":
            dica = self._dicas.get(chave, "")
            return f"{chave}\n{dica}" if dica else chave
        visivel = "danfe" if self.modo == "danfe" else "espelho"
        if not self._alvos(visivel, chave):
            return f"{chave} — não exibido no {'DANFE' if visivel == 'danfe' else 'espelho'}"
        return chave

    # ---------- destaque ----------
    def passar_mouse(self, chave: str | None, origem: str | None = None) -> None:
        self._hover = chave
        self._pintar()
        if chave:
            for lado in self._lados_ativos():
                if lado != origem and len(self._alvos(lado, chave)) <= _MAX_HOVER_GRUPO:
                    self._rolar_ate(lado, chave)

    def alternar_fixo(self, chave: str | None, origem: str | None = None) -> None:
        """Clique num campo/grupo fixa o destaque (várias fixações); no mesmo de novo solta só ele.
        Clique em área vazia não solta nada (Esc ou o botão soltam todas)."""
        if chave is None:
            return
        if chave in self._fixos:
            self._fixos.remove(chave)
            novo = None
        else:
            self._fixos.append(chave)
            novo = chave
        self._atualizar_botao()
        self._pintar()
        if novo:
            for lado in self._lados_ativos():
                if lado != origem and len(self._alvos(lado, novo)) <= _MAX_HOVER_GRUPO:
                    self._rolar_ate(lado, novo)

    def limpar_fixos(self) -> None:
        self._fixos = []
        self._atualizar_botao()
        self._pintar()

    def _atualizar_botao(self) -> None:
        self.btn_limpar.setText(f"Limpar fixações ({len(self._fixos)})")
        self.btn_limpar.setVisible(bool(self._fixos))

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
                for lado in self._lados_ativos():
                    self._rolar_ate(lado, alvo)
        self.mostrar_aviso(msg)
        self._pintar()
        return msg

    def _rolar_ate(self, lado: str, alvo: str) -> None:
        alvos = self._alvos(lado, alvo)
        if not alvos:
            return
        if lado == "danfe":
            self.danfe.rolar_ate(min(alvos))
            return
        ini = min(self._mapa[lado][c][0][0] for c in alvos)
        b = self._browsers[lado]
        cur = QTextCursor(b.document())
        cur.setPosition(ini)
        b.setTextCursor(cur)
        b.ensureCursorVisible()

    def _pintar(self) -> None:
        cor_hover, cor_achado, cor_fixo, nome_texto = cores_destaque(self.palette())
        texto = QColor(nome_texto)
        for lado, b in self._browsers.items():
            sels = []
            for alvo, cor, limitar in ((None, cor_fixo, False), (self._achado, cor_achado, False),
                                       (self._hover, cor_hover, True)):
                fmt = QTextCharFormat()
                fmt.setBackground(QColor(cor))
                fmt.setForeground(texto)  # a cor do tema, com fundo escolhido para contrastar
                alvos = self._alvos_fixos(lado) if alvo is None and cor == cor_fixo \
                    else self._alvos(lado, alvo)
                if limitar and len(alvos) > _MAX_HOVER_GRUPO:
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
        hover = self._alvos("danfe", self._hover)
        if len(hover) > _MAX_HOVER_GRUPO:
            hover = [c for c in hover if c == self._hover]
        self.danfe.set_destaques(set(hover), set(self._alvos("danfe", self._achado)),
                                 set(self._alvos_fixos("danfe")))

    # ---------- mouse ----------
    def eventFilter(self, obj: QObject, ev: QEvent) -> bool:
        if ev.type() == QEvent.KeyPress and ev.key() == Qt.Key_Escape and \
                obj in (self.danfe, self.xml, self.espelho):
            self.limpar_fixos()
            return False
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
            elif ev.type() == QEvent.MouseButtonPress and ev.button() == Qt.LeftButton:
                self.alternar_fixo(self.chave_em(lado, ev.position().toPoint()), origem=lado)
            elif ev.type() == QEvent.Leave and self._hover is not None:
                self.passar_mouse(None)
        return super().eventFilter(obj, ev)

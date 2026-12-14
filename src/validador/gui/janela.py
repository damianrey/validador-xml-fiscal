"""Janela principal (spec 9): lista de arquivos, achados, detalhe e trecho do XML."""
from __future__ import annotations

import hashlib
import shutil
import time
from collections.abc import Callable
from datetime import date, datetime
from html import escape
from pathlib import Path

from PySide6.QtCore import QSize, QCoreApplication, QModelIndex, Qt, QThread
from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices, QAction, QKeySequence, QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFileDialog, QHBoxLayout,
                               QLabel, QListView, QMainWindow, QProgressBar, QPushButton,
                               QMessageBox, QSplitter, QTabWidget, QTableView, QTextBrowser, QToolBar, QVBoxLayout,
                               QWidget)

from ..config import Config
from ..core.achado import Achado, Camada, ResultadoArquivo, Severidade
from ..relatorio import gerar_html, trecho_xml
from ..versao import VERSAO_APP
from ..validador import Ambiente, indicador_base
from ..base.importador import ErroImportacao
from .aba_espelho import AbaEspelho, cores_destaque
from .dialogos import DialogoSobre, GerenciarBase, caixa_aviso, perguntar_vigencia
from .exportar import exportar_html, exportar_pdf
from .modelos import FiltroAchados, ModeloAchados, ModeloArquivos
from .trabalhador import LoteThread

_SEVERIDADES = ("ERRO", "AVISO", "INFO")


class JanelaPrincipal(QMainWindow):
    def __init__(self, amb: Ambiente, config: Config, pasta_config: Path | None = None,
                 fabrica_ambiente: Callable[[], Ambiente] | None = None,
                 trabalhadores: int | None = None) -> None:
        super().__init__()
        self.amb, self.config, self.pasta_config = amb, config, pasta_config
        self._fabrica, self._trabalhadores = fabrica_ambiente, trabalhadores
        self._thread: LoteThread | None = None
        self._gen = 0
        self._lote_ativo = False
        self._bytes: dict[Path, bytes] = {}
        self._espelho_de: Path | None = None
        self._espelho_mudou = False
        self.avisar: Callable[[str], None] = lambda msg: caixa_aviso(
            self, "Validador XML Fiscal", msg).exec()
        self.perguntar_vigencia: Callable[[str], date | None] = (
            lambda nome: perguntar_vigencia(self, nome))
        self.setWindowTitle("Validador XML Fiscal")
        self.resize(1200, 760)
        self.setAcceptDrops(True)
        self._montar_ui()
        self._carregar_filtros()
        self.atualizar_rotulo_base()
        self.cabecalho.setText(self.texto_estado_vazio())

    # ---------- construção ----------
    def _montar_ui(self) -> None:
        barra = QToolBar("Principal")
        barra.setMovable(False)
        self.addToolBar(barra)
        self.acao_arquivo = QAction("Abrir arquivo", self)
        self.acao_pasta = QAction("Abrir pasta", self)
        self.acao_exportar = QAction("Exportar relatório", self)
        self.acao_exportar.setEnabled(False)
        for a in (self.acao_arquivo, self.acao_pasta, self.acao_exportar):
            barra.addAction(a)
        self.acao_arquivo.triggered.connect(self._escolher_arquivos)
        self.acao_pasta.triggered.connect(self._escolher_pasta)
        self.acao_exportar.triggered.connect(lambda: self.exportar_relatorio())
        self.acao_base = QAction("Gerenciar base", self)
        self.acao_recarregar = QAction("Recarregar base", self)
        self.acao_sobre = QAction("Sobre", self)
        for a in (self.acao_base, self.acao_recarregar, self.acao_sobre):
            barra.addAction(a)
        self.acao_base.triggered.connect(self.gerenciar_base)
        self.acao_recarregar.triggered.connect(self.recarregar_base)
        self.acao_sobre.triggered.connect(lambda: DialogoSobre(self.amb, self).exec())
        self.acao_copiar = QAction("Copiar achado", self)
        self.acao_copiar.setShortcut(QKeySequence.Copy)
        self.acao_copiar.triggered.connect(self.copiar_achado)
        self.addAction(self.acao_copiar)
        self.chk_recursivo = QCheckBox("Incluir subpastas")
        self.chk_recursivo.setChecked(self.config.recursivo)
        self.chk_recursivo.toggled.connect(lambda v: setattr(self.config, "recursivo", v))
        barra.addWidget(self.chk_recursivo)
        self.rotulo_base = QLabel()
        barra.addSeparator()
        barra.addWidget(self.rotulo_base)

        self.modelo_arquivos = ModeloArquivos(self)
        self.modelo_achados = ModeloAchados(self)
        self.proxy = FiltroAchados(self)
        self.proxy.setSourceModel(self.modelo_achados)

        self.lista_arquivos = QListView()
        self.lista_arquivos.setModel(self.modelo_arquivos)
        self.lista_arquivos.selectionModel().currentChanged.connect(self._arquivo_selecionado)

        self.cabecalho = QLabel()
        self.cabecalho.setTextFormat(Qt.PlainText)
        self.cabecalho.setWordWrap(True)
        self.cabecalho.setTextInteractionFlags(Qt.TextSelectableByMouse)

        self.filtros_sev: dict[str, QCheckBox] = {}
        linha_filtros = QHBoxLayout()
        for s in _SEVERIDADES:
            cb = QCheckBox(s)
            cb.setChecked(True)
            cb.toggled.connect(self._filtros_mudaram)
            self.filtros_sev[s] = cb
            linha_filtros.addWidget(cb)
        self.filtro_camada = QComboBox()
        self.filtro_camada.addItem("Todas as camadas")
        self.filtro_camada.addItems([str(c) for c in Camada])
        self.filtro_camada.currentIndexChanged.connect(self._filtros_mudaram)
        linha_filtros.addWidget(self.filtro_camada)
        linha_filtros.addStretch()

        self.tabela_achados = QTableView()
        self.tabela_achados.setModel(self.proxy)
        self.tabela_achados.setSelectionBehavior(QTableView.SelectRows)
        self.tabela_achados.setSelectionMode(QTableView.SingleSelection)
        self.tabela_achados.setEditTriggers(QTableView.NoEditTriggers)
        self.tabela_achados.verticalHeader().hide()
        self.tabela_achados.horizontalHeader().setStretchLastSection(True)
        self.tabela_achados.selectionModel().selectionChanged.connect(self._achado_selecionado)

        self.detalhe = QTextBrowser()

        direita = QWidget()
        lay = QVBoxLayout(direita)
        lay.addWidget(self.cabecalho)
        lay.addLayout(linha_filtros)
        lay.addWidget(self.tabela_achados, 3)
        lay.addWidget(self.detalhe, 2)
        divisor = QSplitter()
        divisor.addWidget(self.lista_arquivos)
        self.abas = QTabWidget()
        self.abas.setAccessibleName("Abas do arquivo selecionado")
        self.abas.addTab(direita, "Achados")
        self.aba_espelho = AbaEspelho()
        self.abas.addTab(self.aba_espelho, "DANFE e XML")
        self.aba_espelho.modo_mudou.connect(
            lambda m: self.abas.setTabText(1, "DANFE e XML" if m == "danfe" else "Espelho e XML"))
        self.abas.currentChanged.connect(lambda _i: self._atualizar_espelho())
        divisor.addWidget(self.abas)
        divisor.setStretchFactor(1, 1)
        divisor.setSizes([300, 900])
        self.setCentralWidget(divisor)

        self.barra_progresso = QProgressBar()
        self.barra_progresso.setMaximumWidth(260)
        self.barra_progresso.setFormat("%v de %m arquivos")
        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.clicked.connect(self.cancelar_lote)
        self.statusBar().addPermanentWidget(self.barra_progresso)
        self.statusBar().addPermanentWidget(self.btn_cancelar)
        self.barra_progresso.hide()
        self.btn_cancelar.hide()
        self._acessibilidade()

    def _acessibilidade(self) -> None:
        self.lista_arquivos.setAccessibleName("Arquivos validados")
        self.tabela_achados.setAccessibleName("Achados do arquivo selecionado")
        self.detalhe.setAccessibleName("Detalhe do achado e trecho do XML")
        self.barra_progresso.setAccessibleName("Progresso da validação")
        self.btn_cancelar.setAccessibleName("Cancelar a validação em andamento")
        self.chk_recursivo.setAccessibleName("Incluir subpastas ao abrir uma pasta")
        self.filtro_camada.setAccessibleName("Filtrar achados por camada")
        for s, cb in self.filtros_sev.items():
            cb.setAccessibleName(f"Mostrar achados de severidade {s}")
        for v in (self.lista_arquivos, self.tabela_achados):
            v.setIconSize(QSize(16, 16))
        ordem = [self.lista_arquivos, *self.filtros_sev.values(), self.filtro_camada,
                 self.tabela_achados, self.detalhe]
        for a, b in zip(ordem, ordem[1:]):
            self.setTabOrder(a, b)

    def _carregar_filtros(self) -> None:
        for s, cb in self.filtros_sev.items():
            cb.blockSignals(True)
            cb.setChecked(s in self.config.filtro_severidades)
            cb.blockSignals(False)
        if self.config.filtro_camadas:
            i = self.filtro_camada.findText(self.config.filtro_camadas[0])
            if i >= 0:
                self.filtro_camada.blockSignals(True)
                self.filtro_camada.setCurrentIndex(i)
                self.filtro_camada.blockSignals(False)
        self._aplicar_filtros()

    def texto_estado_vazio(self) -> str:
        linhas = ["Use Abrir arquivo ou Abrir pasta, ou arraste XMLs e pastas para esta janela.",
                  indicador_base(self.amb)]
        pacotes = self.amb.registro.pacotes
        if not pacotes:
            linhas.append("Nenhum schema instalado: use Gerenciar base ou arraste o zip oficial "
                          "da PL para esta janela.")
        elif any(not p.confirmada for p in pacotes):
            linhas.append("Há pacotes com vigência não confirmada (veja Gerenciar base).")
        return "\n".join(linhas)

    def _rotular_exportar(self) -> None:
        n = self.modelo_arquivos.rowCount()
        self.acao_exportar.setText(
            "Exportar relatório" if n == 0
            else f"Exportar relatório ({n} arquivo{'s' if n != 1 else ''})")

    def mostrar_avisos_iniciais(self) -> list[str]:
        msgs: list[str] = []
        if self.config.problema:
            msgs.append(self.config.problema)
        for caminho, erro in self.amb.erros_importacao:
            msgs.append(f"Não foi possível importar {caminho.name}: {erro}")
        if msgs:
            self.avisar("\n".join(msgs))
        return msgs

    def atualizar_rotulo_base(self) -> None:
        self.rotulo_base.setText("  " + indicador_base(self.amb))
        if self.modelo_arquivos.rowCount() == 0 and not self._lote_ativo:
            self.cabecalho.setText(self.texto_estado_vazio())

    # ---------- filtros ----------
    def _aplicar_filtros(self) -> None:
        sev = {s for s, cb in self.filtros_sev.items() if cb.isChecked()}
        cam = set() if self.filtro_camada.currentIndex() == 0 else {self.filtro_camada.currentText()}
        self.proxy.definir_filtros(sev, cam)
        self.config.filtro_severidades = [s for s in _SEVERIDADES if s in sev]
        self.config.filtro_camadas = sorted(cam)

    def _filtros_mudaram(self, *_args) -> None:
        self._aplicar_filtros()

    # ---------- abrir ----------
    def _escolher_arquivos(self) -> None:
        arqs, _ = QFileDialog.getOpenFileNames(self, "Abrir XML", self.config.ultima_pasta,
                                               "XML (*.xml);;Todos (*)")
        if arqs:
            self.abrir_caminhos([Path(a) for a in arqs])

    def _escolher_pasta(self) -> None:
        pasta = QFileDialog.getExistingDirectory(self, "Abrir pasta", self.config.ultima_pasta)
        if pasta:
            self.abrir_caminhos([Path(pasta)])

    def dragEnterEvent(self, ev: QDragEnterEvent) -> None:
        if ev.mimeData().hasUrls():
            ev.acceptProposedAction()

    def dropEvent(self, ev: QDropEvent) -> None:
        caminhos = [Path(u.toLocalFile()) for u in ev.mimeData().urls() if u.isLocalFile()]
        if caminhos:
            self.abrir_caminhos(caminhos)
            ev.acceptProposedAction()

    def gerenciar_base(self) -> None:
        GerenciarBase(self.amb, lambda p: QDesktopServices.openUrl(QUrl.fromLocalFile(str(p))),
                      self).exec()
        self.atualizar_rotulo_base()

    def recarregar_base(self) -> None:
        msgs = self._erros_importacao(self.amb.recarregar_base(self.perguntar_vigencia), set())
        if msgs:
            self.avisar("\n".join(msgs))
        self.atualizar_rotulo_base()

    @staticmethod
    def _erros_importacao(resultados, copias: set[Path]) -> list[str]:
        msgs = []
        for caminho, r in resultados:
            if isinstance(r, ErroImportacao):
                msgs.append(f"Não foi possível importar {caminho.name}: {r}")
                if caminho in copias:
                    caminho.unlink(missing_ok=True)
        return msgs

    def _importar_zips(self, zips: list[Path]) -> None:
        if self.amb.dados is None:
            self.avisar("Pasta de dados indisponível: não é possível importar pacotes.")
            return
        pacotes = self.amb.dados / "pacotes"
        msgs: list[str] = []
        for z in zips:
            destino = pacotes / z.name
            if (self.amb.dados / "base" / z.stem).exists() or any(
                    p.pl_id == z.stem for p in self.amb.registro.pacotes):
                msgs.append(f"{z.stem} já está na base; {z.name} não foi importado de novo.")
                continue
            if destino.exists():
                msgs.append(f"Pacote {z.name} já existe em {pacotes}; "
                            "renomeie ou remova o antigo.")
                continue
            try:
                shutil.copy2(z, destino)
            except OSError as e:
                msgs.append(f"Não foi possível copiar {z.name} para {pacotes}: {e}")
                continue
            msgs += self._erros_importacao(
                self.amb.recarregar_base(self.perguntar_vigencia), {destino})
        if msgs:
            self.avisar("\n".join(msgs))
        self.atualizar_rotulo_base()

    def abrir_caminhos(self, caminhos: list[Path]) -> None:
        zips = [c for c in caminhos if c.is_file() and c.suffix.lower() == ".zip"]
        if zips:
            self._importar_zips(zips)
        resto = [c for c in caminhos if c not in zips]
        ignorados = [c for c in resto if not (c.is_dir() or c.suffix.lower() == ".xml")]
        caminhos = [c for c in resto if c not in ignorados]
        if ignorados:
            nomes = ", ".join(c.name for c in ignorados)
            self.statusBar().showMessage(f"Arquivo ignorado (não é XML, pasta nem zip): {nomes}", 10000)
        if not caminhos:
            return
        self._parar_lote()
        self._bytes.clear()
        self._espelho_de = None
        self.modelo_arquivos.limpar()
        self.modelo_achados.definir(None)
        self.cabecalho.setText("")
        self.detalhe.clear()
        self.acao_exportar.setEnabled(False)
        self._rotular_exportar()
        pai = caminhos[0] if caminhos[0].is_dir() else caminhos[0].parent
        self.config.ultima_pasta = str(pai)
        self._gen += 1
        gen = self._gen
        self.barra_progresso.setRange(0, 0)  # indeterminada até a listagem terminar
        self.barra_progresso.setValue(0)
        self.barra_progresso.show()
        self.btn_cancelar.show()
        self._lote_ativo = True
        t = LoteThread([], self, self._fabrica, self._trabalhadores, list(caminhos),
                       self.config.recursivo)
        t.listado.connect(lambda n, g=gen: self._ao_listado(n, g))
        t.resultado.connect(lambda r, g=gen: self._ao_resultado(r, g))
        t.progresso.connect(lambda f, n, g=gen: self._ao_progresso(f, n, g))
        t.falhou.connect(lambda m, g=gen: self.avisar(m) if g == self._gen else None)
        t.concluido.connect(lambda c, g=gen: self._ao_concluido(c, g))
        self._thread = t
        t.start()

    def _parar_lote(self) -> None:
        self._gen += 1  # resultados atrasados do lote antigo passam a ser ignorados
        t, self._thread = self._thread, None
        if t is not None:
            t.cancelar()
            t.wait(5000)
            t.deleteLater()
        self._lote_ativo = False

    def cancelar_lote(self) -> None:
        if self._thread is not None:
            self._thread.cancelar()

    def aguardar_lote(self, timeout_ms: int = 30000) -> None:
        fim = time.monotonic() + timeout_ms / 1000
        while self._lote_ativo:
            if time.monotonic() > fim:
                raise TimeoutError("lote não terminou a tempo")
            QCoreApplication.processEvents()
            QThread.msleep(5)
        QCoreApplication.processEvents()

    # ---------- lote ----------
    def _ao_listado(self, n: int, gen: int) -> None:
        if gen != self._gen:
            return
        if n == 0:
            self.statusBar().showMessage("Nenhum XML encontrado no que foi selecionado.", 8000)
            self.cabecalho.setText(self.texto_estado_vazio())
        self.barra_progresso.setRange(0, n)
        self.barra_progresso.setValue(0)

    def _ao_resultado(self, res: ResultadoArquivo, gen: int) -> None:
        if gen != self._gen:
            return
        self.modelo_arquivos.adicionar(res)
        if self.modelo_arquivos.rowCount() == 1:
            self.lista_arquivos.setCurrentIndex(self.modelo_arquivos.index(0))

    def _ao_progresso(self, feitos: int, total: int, gen: int) -> None:
        if gen != self._gen:
            return
        self.barra_progresso.setMaximum(total)
        self.barra_progresso.setValue(feitos)

    def _ao_concluido(self, cancelado: bool, gen: int) -> None:
        if gen != self._gen:
            return
        self._lote_ativo = False
        self.btn_cancelar.hide()
        self.barra_progresso.hide()
        n = self.modelo_arquivos.rowCount()
        if n == 0:
            self.cabecalho.setText(self.texto_estado_vazio())
            if not cancelado:
                return
        self.acao_exportar.setEnabled(n > 0)
        self._rotular_exportar()
        self.statusBar().showMessage(
            f"Lote cancelado: {n} arquivos validados." if cancelado else f"{n} arquivos validados.",
            8000)

    # ---------- seleção ----------
    def _pacote_nao_confirmado(self, pl_id: str | None) -> bool:
        return any(p.pl_id == pl_id and not p.confirmada for p in self.amb.registro.pacotes)

    def _arquivo_selecionado(self, atual: QModelIndex, _anterior: QModelIndex) -> None:
        self.detalhe.clear()
        if not atual.isValid():
            self.modelo_achados.definir(None)
            self.cabecalho.setText("")
            return
        res = self.modelo_arquivos.resultado(atual.row())
        self.modelo_achados.definir(res)
        linhas = [f"{res.tipo or 'Tipo não identificado'}"
                  + (f" {res.modelo}" if res.modelo else "")
                  + f" · {res.chave or '—'} · Emit: {res.emitente or '—'}"]
        nc = " (vigência não confirmada)" if self._pacote_nao_confirmado(res.pacote_id) else ""
        linhas.append(f"Schemas: {res.pacote_id or '—'}{nc} · regras {res.versao_regras}")
        if res.provavel_rejeicao is not None:
            p = res.provavel_rejeicao
            linhas.append(f"Provável retorno SEFAZ: {p.codigo_rejeicao} – {p.mensagem}")
        self.cabecalho.setText("\n".join(linhas))
        self._espelho_de = None
        self._atualizar_espelho()

    def _achado_atual(self) -> tuple[ResultadoArquivo, Achado] | None:
        sel = self.tabela_achados.selectionModel().selectedRows()
        arq = self.lista_arquivos.currentIndex()
        if not sel or not arq.isValid():
            return None
        origem = self.proxy.mapToSource(sel[0]).row()
        return self.modelo_arquivos.resultado(arq.row()), self.modelo_achados.achado(origem)

    def _resultado_atual(self) -> ResultadoArquivo | None:
        idx = self.lista_arquivos.currentIndex()
        return self.modelo_arquivos.resultado(idx.row()) if idx.isValid() else None

    def _atualizar_espelho(self) -> None:
        if self.abas.currentIndex() != 1:
            return
        res = self._resultado_atual()
        if res is None:
            self._espelho_de = None
            self.aba_espelho.mostrar(None, "Nenhum arquivo selecionado.")
            return
        if self._espelho_de != res.caminho:
            self._espelho_de = res.caminho
            dados = self._bytes.get(res.caminho)
            if dados is None:
                try:
                    dados = res.caminho.read_bytes()
                except OSError:
                    self.aba_espelho.mostrar(None, "O arquivo não está mais disponível em disco.")
                    self._espelho_mudou = True
                    return
                self._bytes[res.caminho] = dados
            self._espelho_mudou = bool(res.sha256) and \
                hashlib.sha256(dados).hexdigest() != res.sha256
            self.aba_espelho.mostrar(dados, (
                "O arquivo mudou desde a validação; revalide para ligar os achados ao espelho."
                if self._espelho_mudou else ""))
        if not self._espelho_mudou:
            par = self._achado_atual()
            self.aba_espelho.destacar_achado(par[1].xpath if par else None)

    def _achado_selecionado(self, *_args) -> None:
        self._atualizar_espelho()
        par = self._achado_atual()
        if par is None:
            return
        res, a = par
        partes = [f"<p><b>{escape(a.mensagem)}</b></p>",
                  f"<p>Severidade: {escape(str(a.severidade))} · Camada: {escape(str(a.camada))}"
                  + (f" · Código: {escape(a.codigo_rejeicao)}" if a.codigo_rejeicao else "") + "</p>",
                  f"<p>Fonte: {escape(a.fonte)}</p>"]
        if a.xpath:
            partes.append(f"<p>Caminho: {escape(a.xpath)}</p>")
        if a.detalhe:
            partes.append(f"<p>Detalhe: {escape(a.detalhe)}</p>")
        if a.linha:
            partes.append(f"<p>Linha {a.linha}</p>" + self._html_trecho(res.caminho, a.linha))
        self.detalhe.setHtml("".join(partes))

    def _html_trecho(self, caminho: Path, linha: int) -> str:
        try:
            trecho = trecho_xml(caminho.read_bytes(), linha)
        except OSError:
            trecho = []
        if not trecho:
            return "<p><i>Trecho indisponível (arquivo alterado ou removido).</i></p>"
        destaque, _achado, _fixo, texto = cores_destaque(self.palette())
        corpo = "".join(
            f'<tr><td align="right">{n}&nbsp;</td>'
            + (f'<td bgcolor="{destaque}"><font color="{texto}"><span style="white-space:pre">{escape(t)}</span></font></td></tr>'
               if d else f'<td><span style="white-space:pre">{escape(t)}</span></td></tr>')
            for n, t, d in trecho)
        return f'<table cellspacing="0" cellpadding="2">{corpo}</table>'

    def copiar_achado(self) -> None:
        par = self._achado_atual()
        if par is None:
            return
        _, a = par
        cod = f" {a.codigo_rejeicao}" if a.codigo_rejeicao else ""
        texto = f"[{a.severidade}][{a.camada}{cod}] {a.mensagem} ({a.fonte})"
        if a.xpath:
            texto += f" {a.xpath}"
        if a.linha:
            texto += f" linha {a.linha}"
        QApplication.clipboard().setText(texto)

    def exportar_relatorio(self, destino: Path | None = None) -> Path | None:
        resultados = self.modelo_arquivos.todos()
        if not resultados:
            return None
        if destino is None:
            nome, filtro = QFileDialog.getSaveFileName(
                self, "Exportar relatório", self.config.ultima_pasta,
                "HTML (*.html);;PDF (*.pdf)")
            if not nome:
                return None
            destino = Path(nome)
            if destino.suffix.lower() not in (".html", ".pdf"):
                destino = destino.with_suffix(".pdf" if "PDF" in filtro else ".html")
        conteudos: dict[Path, bytes] = {}
        for r in resultados:
            try:
                conteudos[r.caminho] = r.caminho.read_bytes()
            except OSError:
                pass  # sem trecho: o relatório marca "trecho indisponível"
        html = gerar_html(resultados, conteudos, self.amb.registro.pacotes, VERSAO_APP,
                          datetime.now())
        try:
            (exportar_pdf if destino.suffix.lower() == ".pdf" else exportar_html)(html, destino)
        except OSError as e:
            self.avisar(f"Não foi possível gravar o relatório em {destino}: {e}")
            return None
        self.statusBar().showMessage(f"Relatório gravado em {destino}", 8000)
        return destino

    # ---------- fechar ----------
    def closeEvent(self, ev) -> None:
        self._parar_lote()
        if self.pasta_config is not None:
            self._aplicar_filtros()
            if not self.config.salvar(self.pasta_config):
                self.avisar(f"Não foi possível salvar as preferências em {self.pasta_config}")
        super().closeEvent(ev)

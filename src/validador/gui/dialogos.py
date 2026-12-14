"""Diálogos: vigência de PL desconhecida, gerenciar base, sobre."""
from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (QDateEdit, QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
                               QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from ..regras.motor import VERSAO_REGRAS
from ..validador import Ambiente
from ..versao import VERSAO_APP


def caixa_aviso(pai: QWidget | None, titulo: str, msg: str) -> QMessageBox:
    """Aviso em texto puro: a mensagem pode trazer nomes vindos de zips/XMLs de terceiros (sem rich text)."""
    caixa = QMessageBox(QMessageBox.Icon.Warning, titulo, msg, QMessageBox.StandardButton.Ok, pai)
    caixa.setTextFormat(Qt.TextFormat.PlainText)
    return caixa


def perguntar_vigencia(parent: QWidget | None, pl_id: str) -> date | None:
    dlg = QDialog(parent)
    dlg.setWindowTitle("Vigência do pacote")
    lay = QVBoxLayout(dlg)
    lay.addWidget(QLabel(f"O pacote {pl_id} não consta do catálogo.\n"
                         "Informe a data de início da vigência (ficará como não confirmada):"))
    campo = QDateEdit(QDate.currentDate())
    campo.setCalendarPopup(True)
    campo.setDisplayFormat("dd/MM/yyyy")
    lay.addWidget(campo)
    botoes = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    botoes.accepted.connect(dlg.accept)
    botoes.rejected.connect(dlg.reject)
    lay.addWidget(botoes)
    if dlg.exec() != QDialog.Accepted:
        return None
    return campo.date().toPython()


class GerenciarBase(QDialog):
    def __init__(self, amb: Ambiente, abrir_pasta: Callable[[Path], None],
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.amb = amb
        self._abrir_pasta = abrir_pasta
        self.avisar: Callable[[str], None] = lambda msg: caixa_aviso(
            self, "Validador XML Fiscal", msg).exec()
        self.setWindowTitle("Gerenciar base de schemas")
        self.resize(900, 360)
        lay = QVBoxLayout(self)
        self.tabela = QTableWidget(0, 7)
        self.tabela.setHorizontalHeaderLabels(
            ["PL", "Documento", "Layout", "Vigência", "Situação", "Origem", "Ativo"])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        lay.addWidget(self.tabela)
        linha = QHBoxLayout()
        self.btn_abrir_pasta = QPushButton("Abrir pasta de pacotes")
        self.btn_abrir_pasta.setEnabled(amb.dados is not None)
        self.btn_abrir_pasta.clicked.connect(self._clicou_abrir)
        linha.addWidget(self.btn_abrir_pasta)
        linha.addStretch()
        lay.addLayout(linha)
        self._popular()
        self.tabela.itemChanged.connect(self._item_mudou)

    def _clicou_abrir(self) -> None:
        if self.amb.dados is not None:
            self._abrir_pasta(self.amb.dados / "pacotes")

    def _popular(self) -> None:
        pacotes = self.amb.registro.pacotes
        self.tabela.blockSignals(True)
        self.tabela.setRowCount(len(pacotes))
        for i, p in enumerate(pacotes):
            fim = p.vigencia_fim.strftime("%d/%m/%Y") if p.vigencia_fim else "em vigor"
            textos = [p.pl_id, p.documento, p.layout,
                      f"{p.vigencia_inicio.strftime('%d/%m/%Y')} – {fim}",
                      "confirmada" if p.confirmada else "vigência não confirmada",
                      p.origem + (" (divergente)" if p.divergente else "")]
            for c, t in enumerate(textos):
                self.tabela.setItem(i, c, QTableWidgetItem(t))
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            chk.setCheckState(Qt.Checked if p.ativo else Qt.Unchecked)
            self.tabela.setItem(i, 6, chk)
        self.tabela.blockSignals(False)
        self.tabela.resizeColumnsToContents()

    def _item_mudou(self, item: QTableWidgetItem) -> None:
        if item.column() != 6:
            return
        pacote = self.amb.registro.pacotes[item.row()]
        novo = item.checkState() == Qt.Checked
        antigo, pacote.ativo = pacote.ativo, novo
        try:
            pacote.salvar()
        except OSError as e:
            pacote.ativo = antigo
            self.tabela.blockSignals(True)
            item.setCheckState(Qt.Checked if antigo else Qt.Unchecked)
            self.tabela.blockSignals(False)
            self.avisar(f"Não foi possível gravar a alteração de {pacote.pl_id}: {e}")


class DialogoSobre(QDialog):
    def __init__(self, amb: Ambiente, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Sobre")
        lay = QVBoxLayout(self)
        onde = (f"{amb.dados} (modo portátil)" if amb.portatil else
                f"{amb.dados} (em %LOCALAPPDATA%: sem permissão de gravação ao lado do programa)")
        self.texto = QLabel(
            f"Validador XML Fiscal {VERSAO_APP}\n"
            f"Regras: {VERSAO_REGRAS}\n"
            f"Pacotes de schemas: {len(amb.registro.pacotes)}\n"
            f"Pasta de dados: {onde}\n\n"
            "Validação offline de NF-e/NFC-e/CT-e 4.00 contra os XSD oficiais.")
        self.texto.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.texto)
        botoes = QDialogButtonBox(QDialogButtonBox.Close)
        botoes.rejected.connect(self.reject)
        lay.addWidget(botoes)

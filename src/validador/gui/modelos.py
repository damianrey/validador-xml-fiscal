"""Modelos Qt finos sobre ResultadoArquivo/Achado."""
from __future__ import annotations

from PySide6.QtCore import (QAbstractListModel, QAbstractTableModel, QModelIndex, QObject, Qt,
                            QSortFilterProxyModel)

from ..core.achado import Achado, ResultadoArquivo, Severidade
from .icones import icone_estado, icone_severidade

_ICONE = {Severidade.ERRO: "✖", Severidade.AVISO: "⚠", Severidade.INFO: "ℹ"}
_CORES = {Severidade.ERRO: "#b00020", Severidade.AVISO: "#9a6700", Severidade.INFO: "#1f5fbf"}
COLUNAS = ("Sev.", "Camada", "Código", "Mensagem")


def simbolo(res: ResultadoArquivo) -> str:
    if res.tem_erro:
        return "✖"
    return "⚠" if res.contagem[Severidade.AVISO] else "✔"


class ModeloArquivos(QAbstractListModel):
    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._itens: list[ResultadoArquivo] = []

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: B008
        return 0 if parent.isValid() else len(self._itens)

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._itens):
            return None
        res = self._itens[index.row()]
        if role == Qt.DisplayRole:
            n = res.contagem[Severidade.ERRO] + res.contagem[Severidade.AVISO]
            return res.caminho.name + (f"  {n}" if n else "")
        if role == Qt.DecorationRole:
            return icone_estado(res)
        if role == Qt.AccessibleTextRole:
            estado = ("com erros" if res.tem_erro
                      else "com avisos" if res.contagem[Severidade.AVISO] else "sem problemas")
            return f"{res.caminho.name}, {estado}"
        if role == Qt.ToolTipRole:
            return str(res.caminho)
        return None

    def adicionar(self, res: ResultadoArquivo) -> None:
        n = len(self._itens)
        self.beginInsertRows(QModelIndex(), n, n)
        self._itens.append(res)
        self.endInsertRows()

    def limpar(self) -> None:
        self.beginResetModel()
        self._itens = []
        self.endResetModel()

    def resultado(self, linha: int) -> ResultadoArquivo:
        return self._itens[linha]

    def todos(self) -> list[ResultadoArquivo]:
        return list(self._itens)


class ModeloAchados(QAbstractTableModel):
    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._achados: list[Achado] = []

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: B008
        return 0 if parent.isValid() else len(self._achados)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: B008
        return 0 if parent.isValid() else len(COLUNAS)

    def headerData(self, secao: int, orientacao: Qt.Orientation, role: int = Qt.DisplayRole):
        if role == Qt.DisplayRole and orientacao == Qt.Horizontal:
            return COLUNAS[secao]
        return None

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if not index.isValid():
            return None
        a = self._achados[index.row()]
        if role == Qt.DisplayRole:
            return ("", str(a.camada), a.codigo_rejeicao or "", a.mensagem)[index.column()]
        if index.column() == 0 and role == Qt.DecorationRole:
            return icone_severidade(a.severidade)
        if index.column() == 0 and role in (Qt.ToolTipRole, Qt.AccessibleTextRole):
            return str(a.severidade)
        if role == Qt.ForegroundRole and index.column() == 0:
            from PySide6.QtGui import QColor
            return QColor(_CORES[a.severidade])
        return None

    def definir(self, res: ResultadoArquivo | None) -> None:
        self.beginResetModel()
        self._achados = list(res.achados) if res is not None else []
        self.endResetModel()

    def achado(self, linha_origem: int) -> Achado:
        return self._achados[linha_origem]


class FiltroAchados(QSortFilterProxyModel):
    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._sev: set[str] = {"ERRO", "AVISO", "INFO"}
        self._cam: set[str] = set()

    def definir_filtros(self, severidades: set[str], camadas: set[str]) -> None:
        self._sev, self._cam = set(severidades), set(camadas)
        self.invalidateFilter()

    def filterAcceptsRow(self, linha: int, pai: QModelIndex) -> bool:
        a = self.sourceModel().achado(linha)
        return str(a.severidade) in self._sev and (not self._cam or str(a.camada) in self._cam)

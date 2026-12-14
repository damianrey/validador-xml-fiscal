"""Thread que roda o lote fora da thread da interface."""
from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal

from ..lote import executar_lote, listar_xmls
from ..validador import Ambiente


class LoteThread(QThread):
    progresso = Signal(int, int)
    resultado = Signal(object)
    listado = Signal(int)
    concluido = Signal(bool)  # True se foi cancelado
    falhou = Signal(str)  # erro inesperado que interrompeu o lote (emitido antes de concluido)

    def __init__(self, arquivos: list[Path], parent: QObject | None = None,
                 fabrica_ambiente: Callable[[], Ambiente] | None = None,
                 trabalhadores: int | None = None, alvos: list[Path] | None = None,
                 recursivo: bool = True) -> None:
        super().__init__(parent)
        self._arquivos = list(arquivos)
        self._fabrica = fabrica_ambiente
        self._trabalhadores = trabalhadores
        self._alvos, self._recursivo = alvos, recursivo
        self._cancelar = threading.Event()

    def cancelar(self) -> None:
        self._cancelar.set()

    def run(self) -> None:
        def ao_concluir(feitos: int, total: int, res) -> None:
            self.resultado.emit(res)
            self.progresso.emit(feitos, total)

        try:
            if self._alvos is not None:
                self._arquivos = listar_xmls(self._alvos, self._recursivo)
                self.listado.emit(len(self._arquivos))
            executar_lote(self._arquivos, cancelar=self._cancelar, ao_concluir=ao_concluir,
                          trabalhadores=self._trabalhadores, fabrica_ambiente=self._fabrica)
        except Exception as e:  # noqa: BLE001 — a thread não pode morrer calada: a janela mostra o erro
            self.falhou.emit(f"A validação foi interrompida por um erro inesperado: {type(e).__name__}: {e}")
        finally:
            self.concluido.emit(self._cancelar.is_set())

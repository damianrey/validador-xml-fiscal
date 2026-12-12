"""Validação em lote: um arquivo por worker (processo), com progresso e cancelamento."""
from __future__ import annotations

import os
import threading
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

from .core.achado import Achado, Camada, ResultadoArquivo, Severidade
from .regras.motor import VERSAO_REGRAS
from .validador import Ambiente, validar_arquivo

_AMB: Ambiente | None = None
_MAX_WORKERS = 4


def listar_xmls(alvos: list[Path], recursivo: bool) -> list[Path]:
    achados: dict[str, Path] = {}
    for alvo in alvos:
        if alvo.is_file() and alvo.suffix.lower() == ".xml":
            achados[str(alvo)] = alvo
        elif alvo.is_dir():
            varre = alvo.rglob("*") if recursivo else alvo.glob("*")
            for p in varre:
                if p.is_file() and p.suffix.lower() == ".xml":
                    achados[str(p)] = p
    return sorted(achados.values(), key=lambda p: str(p).lower())


def _ambiente(fabrica: Callable[[], Ambiente] | None) -> Ambiente:
    return fabrica() if fabrica is not None else Ambiente.padrao(importar=False)


def _iniciar_worker(fabrica: Callable[[], Ambiente] | None) -> None:
    global _AMB
    _AMB = _ambiente(fabrica)


def _validar_no_worker(caminho: str) -> ResultadoArquivo:
    assert _AMB is not None
    return validar_arquivo(Path(caminho), _AMB)


def _erro(caminho: Path, msg: str) -> ResultadoArquivo:
    return ResultadoArquivo(caminho, [Achado(Severidade.ERRO, Camada.LEITURA, msg, "Validador")],
                            versao_regras=VERSAO_REGRAS)


def executar_lote(arquivos: list[Path], *, cancelar: threading.Event,
                  ao_concluir: Callable[[int, int, ResultadoArquivo], None],
                  trabalhadores: int | None = None,
                  fabrica_ambiente: Callable[[], Ambiente] | None = None
                  ) -> list[ResultadoArquivo]:
    total = len(arquivos)
    if total == 0 or cancelar.is_set():
        return []
    resultados: dict[int, ResultadoArquivo] = {}

    def registrar(i: int, res: ResultadoArquivo) -> None:
        resultados[i] = res
        ao_concluir(len(resultados), total, res)

    if trabalhadores == 0 or total == 1:
        amb = _ambiente(fabrica_ambiente)
        for i, arq in enumerate(arquivos):
            if cancelar.is_set():
                break
            registrar(i, validar_arquivo(arq, amb))
        return [resultados[i] for i in sorted(resultados)]

    n = min(trabalhadores or os.cpu_count() or 1, _MAX_WORKERS, total)
    morreu = "Processo de validação encerrou inesperadamente"
    with ProcessPoolExecutor(max_workers=n, initializer=_iniciar_worker,
                             initargs=(fabrica_ambiente,)) as pool:
        futuros = {}
        try:
            for i, arq in enumerate(arquivos):
                futuros[pool.submit(_validar_no_worker, str(arq))] = i
        except BrokenProcessPool:
            for i in range(len(futuros), total):
                registrar(i, _erro(arquivos[i], morreu))
        pendentes = set(futuros)
        while pendentes:
            prontos, pendentes = wait(pendentes, timeout=0.2, return_when=FIRST_COMPLETED)
            for f in prontos:
                if f.cancelled():
                    continue
                i = futuros[f]
                try:
                    registrar(i, f.result())
                except BrokenProcessPool:
                    registrar(i, _erro(arquivos[i], morreu))
                except Exception as e:  # noqa: BLE001 — um arquivo nunca derruba o lote
                    registrar(i, _erro(arquivos[i], f"Erro interno: {type(e).__name__}: {e}"))
            if cancelar.is_set():
                procs = list((getattr(pool, "_processes", None) or {}).values())
                pool.shutdown(wait=False, cancel_futures=True)
                for proc in procs:
                    proc.terminate()  # não espera arquivos gigantes já em andamento
                break
    return [resultados[i] for i in sorted(resultados)]

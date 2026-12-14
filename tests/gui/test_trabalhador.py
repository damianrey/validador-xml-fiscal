import time
from pathlib import Path

from tests.fabrica import montar_nfe
from validador import lote
from validador.gui.trabalhador import LoteThread


def _arqs(pasta: Path, n: int) -> list[Path]:
    out = []
    for i in range(n):
        f = pasta / f"n{i:02d}.xml"
        f.write_bytes(montar_nfe(nnf=str(100 + i)))
        out.append(f)
    return out


def test_lote_thread_emite_resultados_e_progresso(qtbot, tmp_path, amb):
    t = LoteThread(_arqs(tmp_path, 3), fabrica_ambiente=lambda: amb, trabalhadores=0)
    res, prog = [], []
    t.resultado.connect(res.append)
    t.progresso.connect(lambda f, n: prog.append((f, n)))
    with qtbot.waitSignal(t.concluido, timeout=30000) as sinal:
        t.start()
    t.wait()
    assert sinal.args == [False]
    assert len(res) == 3 and prog[-1] == (3, 3)


def test_cancelar_para_o_lote(qtbot, tmp_path, amb, monkeypatch):
    real = lote.validar_arquivo

    def lento(caminho, a):
        time.sleep(0.05)
        return real(caminho, a)
    monkeypatch.setattr(lote, "validar_arquivo", lento)
    t = LoteThread(_arqs(tmp_path, 40), fabrica_ambiente=lambda: amb, trabalhadores=0)
    res = []
    t.resultado.connect(lambda r: (res.append(r), t.cancelar()))
    with qtbot.waitSignal(t.concluido, timeout=30000) as sinal:
        t.start()
    t.wait()
    assert sinal.args == [True] and 1 <= len(res) < 40


def test_erro_inesperado_no_lote_e_sinalizado(qtbot, tmp_path, amb, monkeypatch):
    def quebra(*a, **k):
        raise RuntimeError("base corrompida")
    monkeypatch.setattr("validador.gui.trabalhador.executar_lote", quebra)
    t = LoteThread(_arqs(tmp_path, 1), fabrica_ambiente=lambda: amb, trabalhadores=0)
    erros = []
    t.falhou.connect(erros.append)
    with qtbot.waitSignal(t.concluido, timeout=30000):
        t.start()
    t.wait()
    assert erros and "base corrompida" in erros[0]

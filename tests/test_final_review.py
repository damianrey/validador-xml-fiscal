import os
import threading
import time
from datetime import date

from tests.fabrica import montar_nfe
from validador.base import paths
from validador.base.pacote import PacoteSchemas
from validador.base.registro import RegistroBase
from validador.lote import executar_lote


def test_cancelar_com_workers_lentos_retorna_rapido(tmp_path):  # Important 1
    from tests.lote_util import lento
    arqs = []
    for i in range(4):
        f = tmp_path / f"n{i}.xml"
        f.write_bytes(montar_nfe(nnf=str(100 + i)))
        arqs.append(f)
    ev = threading.Event()
    threading.Timer(1.0, ev.set).start()
    t0 = time.monotonic()
    executar_lote(arqs, cancelar=ev, trabalhadores=2, fabrica_ambiente=lento,
                  ao_concluir=lambda *a: None)
    assert time.monotonic() - t0 < 15


def test_gravavel_usa_nome_unico_por_processo(tmp_path, monkeypatch):  # Important 3
    vistos = []
    real = paths.Path.write_text

    def espia(self, *a, **k):
        vistos.append(self.name)
        return real(self, *a, **k)
    monkeypatch.setattr(paths.Path, "write_text", espia)
    assert paths._gravavel(tmp_path)
    assert vistos and str(os.getpid()) in vistos[0]


def _pl(raiz, nome, pl_id="PL_A"):
    d = raiz / nome
    d.mkdir(parents=True)
    PacoteSchemas(pl_id, "nfe", "4.00", d, date(2026, 1, 1), None, True, {}, "importada").salvar()


def test_salvar_pacote_e_atomico_sem_tmp_sobrando(tmp_path):  # Important 4
    _pl(tmp_path, "X")
    assert sorted(p.name for p in (tmp_path / "X").iterdir()) == ["pacote.json"]


def test_dialogo_ativo_identifica_pela_linha_nao_pelo_pl_id(qtbot, tmp_path):  # Important 4
    from PySide6.QtCore import Qt
    from tests.base.test_tabelas import PASTA
    from validador.base.tabelas import Tabelas
    from validador.gui.dialogos import GerenciarBase
    from validador.validador import Ambiente
    _pl(tmp_path, "emb", "PL_A")
    _pl(tmp_path, "imp", "PL_A")
    amb = Ambiente(RegistroBase([tmp_path]), Tabelas(PASTA))
    dlg = GerenciarBase(amb, abrir_pasta=lambda p: None)
    qtbot.addWidget(dlg)
    linha = [p.diretorio.name for p in amb.registro.pacotes].index("imp")
    dlg.tabela.item(linha, 6).setCheckState(Qt.Unchecked)
    ativos = {p.diretorio.name: p.ativo for p in amb.registro.pacotes}
    assert ativos == {"emb": True, "imp": False}


def test_dialogo_falha_ao_gravar_reverte_e_avisa(qtbot, tmp_path, monkeypatch):  # Important 4
    from PySide6.QtCore import Qt
    from tests.base.test_tabelas import PASTA
    from validador.base.tabelas import Tabelas
    from validador.gui.dialogos import GerenciarBase
    from validador.validador import Ambiente
    _pl(tmp_path, "emb")
    amb = Ambiente(RegistroBase([tmp_path]), Tabelas(PASTA))
    dlg = GerenciarBase(amb, abrir_pasta=lambda p: None)
    qtbot.addWidget(dlg)
    avisos = []
    dlg.avisar = avisos.append

    def falha(self):
        raise PermissionError("somente leitura")
    monkeypatch.setattr(PacoteSchemas, "salvar", falha)
    dlg.tabela.item(0, 6).setCheckState(Qt.Unchecked)
    assert amb.registro.pacotes[0].ativo is True
    assert dlg.tabela.item(0, 6).checkState() == Qt.Checked and len(avisos) == 1


def _janela(qtbot, amb):
    from validador.config import Config
    from validador.gui.janela import JanelaPrincipal
    j = JanelaPrincipal(amb, Config(), None, fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    return j


def test_listagem_nao_bloqueia_a_ui(qtbot, amb, tmp_path, monkeypatch):  # Important 2
    from validador.gui import trabalhador
    (tmp_path / "a.xml").write_bytes(montar_nfe())
    real = trabalhador.listar_xmls

    def lenta(*a, **k):
        time.sleep(0.6)
        return real(*a, **k)
    monkeypatch.setattr(trabalhador, "listar_xmls", lenta)
    j = _janela(qtbot, amb)
    t0 = time.monotonic()
    j.abrir_caminhos([tmp_path])
    assert time.monotonic() - t0 < 0.3
    j.aguardar_lote()
    assert j.lista_arquivos.model().rowCount() == 1


def test_checkbox_subpastas_altera_config(qtbot, amb):  # Important 5
    j = _janela(qtbot, amb)
    assert j.chk_recursivo.isChecked() is True
    j.chk_recursivo.setChecked(False)
    assert j.config.recursivo is False


def test_acao_copiar_tem_atalho_e_copia(qtbot, amb, tmp_path):  # Important 5
    from decimal import Decimal as D

    from PySide6.QtGui import QKeySequence
    from PySide6.QtWidgets import QApplication
    f = tmp_path / "a.xml"
    f.write_bytes(montar_nfe(v_prod=D("21.00")))
    j = _janela(qtbot, amb)
    j.abrir_caminhos([f])
    j.aguardar_lote()
    j.tabela_achados.selectRow(0)
    assert j.acao_copiar.shortcut() == QKeySequence.Copy
    j.acao_copiar.trigger()
    assert "564" in QApplication.clipboard().text()

import zipfile
from datetime import date
from pathlib import Path

from PySide6.QtCore import Qt

from tests.base.test_tabelas import PASTA
from validador.base.pacote import PacoteSchemas
from validador.base.registro import RegistroBase
from validador.base.tabelas import Tabelas
from validador.config import Config
from validador.gui.dialogos import DialogoSobre, GerenciarBase, perguntar_vigencia
from validador.gui.janela import JanelaPrincipal
from validador.validador import Ambiente
from validador.versao import VERSAO_APP

MINI = Path(__file__).resolve().parents[1] / "dados" / "mini_xsd"


def _amb(dados: Path, *pacotes) -> Ambiente:
    (dados / "pacotes").mkdir(parents=True)
    (dados / "base").mkdir()
    for pl_id, confirmada in pacotes:
        d = dados / "base" / pl_id
        d.mkdir()
        PacoteSchemas(pl_id, "nfe", "4.00", d, date(2026, 1, 1), None, confirmada,
                      {"NFe": "nfe_v4.00.xsd"}, "importada").salvar()
    return Ambiente(RegistroBase([dados / "base"]), Tabelas(PASTA), dados=dados, catalogo=[])


def _janela(qtbot, amb, vigencia=date(2026, 5, 1)):
    j = JanelaPrincipal(amb, Config(), None, fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    j.avisos = []
    j.avisar = j.avisos.append
    j.perguntar_vigencia = lambda nome: vigencia
    return j


def _zip_ok(pasta: Path, nome="PL_NOVO.zip") -> Path:
    z = pasta / nome
    with zipfile.ZipFile(z, "w") as zf:
        for f in ("nfe_v4.00.xsd", "tiposBasico_v4.00.xsd"):
            zf.writestr(f, (MINI / f).read_bytes())
    return z


def test_gerenciar_base_lista_pacotes_e_marca_nao_confirmada(qtbot, tmp_path):
    amb = _amb(tmp_path / "d", ("PL_A", True), ("PL_B", False))
    dlg = GerenciarBase(amb, abrir_pasta=lambda p: None)
    qtbot.addWidget(dlg)
    assert dlg.tabela.rowCount() == 2
    por = {dlg.tabela.item(i, 0).text(): dlg.tabela.item(i, 4).text() for i in range(2)}
    assert "não confirmada" in por["PL_B"] and "não confirmada" not in por["PL_A"]


def test_desativar_pacote_pela_tabela_persiste(qtbot, tmp_path):
    amb = _amb(tmp_path / "d", ("PL_A", True))
    dlg = GerenciarBase(amb, abrir_pasta=lambda p: None)
    qtbot.addWidget(dlg)
    dlg.tabela.item(0, 6).setCheckState(Qt.Unchecked)
    assert amb.registro.pacotes[0].ativo is False
    assert PacoteSchemas.carregar(tmp_path / "d" / "base" / "PL_A").ativo is False


def test_botao_abrir_pasta_de_pacotes_chama_o_callback(qtbot, tmp_path):
    amb = _amb(tmp_path / "d")
    aberto = []
    dlg = GerenciarBase(amb, abrir_pasta=aberto.append)
    qtbot.addWidget(dlg)
    dlg.btn_abrir_pasta.click()
    assert aberto == [tmp_path / "d" / "pacotes"]


def test_sobre_mostra_versoes_e_pasta_de_dados_portatil_ou_fallback(qtbot, tmp_path):
    amb = _amb(tmp_path / "d", ("PL_A", True))
    amb.portatil = True
    d = DialogoSobre(amb)
    qtbot.addWidget(d)
    assert VERSAO_APP in d.texto.text() and "1.0.0" in d.texto.text()
    assert str(tmp_path / "d") in d.texto.text() and "portátil" in d.texto.text().lower()
    amb.portatil = False
    d2 = DialogoSobre(amb)
    qtbot.addWidget(d2)
    assert "LOCALAPPDATA" in d2.texto.text()


def test_perguntar_vigencia_dialogo_padrao_e_cancelar(qtbot, monkeypatch):
    from PySide6.QtWidgets import QDialog
    monkeypatch.setattr(QDialog, "exec", lambda self: QDialog.Accepted)
    assert perguntar_vigencia(None, "PL_X") == date.today()
    monkeypatch.setattr(QDialog, "exec", lambda self: QDialog.Rejected)
    assert perguntar_vigencia(None, "PL_X") is None


def test_soltar_zip_oficial_copia_para_pacotes_e_importa(qtbot, tmp_path):
    amb = _amb(tmp_path / "d")
    j = _janela(qtbot, amb)
    z = _zip_ok(tmp_path)
    j.abrir_caminhos([z])
    assert (tmp_path / "d" / "pacotes" / "PL_NOVO.zip").exists()
    assert [p.pl_id for p in amb.registro.pacotes] == ["PL_NOVO"]
    assert "Base: 1" in j.rotulo_base.text() and j.avisos == []


def test_soltar_zip_ruim_nao_importa_nada_e_mostra_erro_claro(qtbot, tmp_path):
    amb = _amb(tmp_path / "d")
    j = _janela(qtbot, amb)
    corrompido = tmp_path / "corrompido.zip"
    corrompido.write_bytes(b"isto nao e um zip")
    com_exe = tmp_path / "com_exe.zip"
    with zipfile.ZipFile(com_exe, "w") as zf:
        zf.writestr("virus.exe", b"MZ")
    for z in (corrompido, com_exe):
        j.abrir_caminhos([z])
    assert amb.registro.pacotes == [] and list((tmp_path / "d" / "base").iterdir()) == []
    assert list((tmp_path / "d" / "pacotes").iterdir()) == []  # cópias recusadas removidas
    assert len(j.avisos) == 2 and "corrompido.zip" in j.avisos[0]


def test_arquivo_que_nao_e_xml_nem_zip_e_ignorado(qtbot, tmp_path):
    amb = _amb(tmp_path / "d")
    j = _janela(qtbot, amb)
    txt = tmp_path / "x.txt"
    txt.write_text("x")
    j.abrir_caminhos([txt])
    j.aguardar_lote()
    assert "gnorado" in j.statusBar().currentMessage() and j.avisos == []
    assert list((tmp_path / "d" / "pacotes").iterdir()) == []


def test_vigencia_cancelada_pelo_usuario_nao_importa_pela_metade(qtbot, tmp_path):
    amb = _amb(tmp_path / "d")
    j = _janela(qtbot, amb, vigencia=None)
    j.abrir_caminhos([_zip_ok(tmp_path)])
    assert amb.registro.pacotes == [] and list((tmp_path / "d" / "base").iterdir()) == []
    assert list((tmp_path / "d" / "pacotes").iterdir()) == []
    assert j.avisos and "cancelada" in j.avisos[0]


def test_soltar_zip_com_nome_ja_existente_nao_sobrescreve(qtbot, tmp_path):
    amb = _amb(tmp_path / "d")
    existente = tmp_path / "d" / "pacotes" / "PL_NOVO.zip"
    existente.write_bytes(b"conteudo original")
    j = _janela(qtbot, amb)
    j.abrir_caminhos([_zip_ok(tmp_path)])
    assert existente.read_bytes() == b"conteudo original"
    assert j.avisos and "já existe" in j.avisos[0]


def test_recarregar_base_importa_zip_colocado_na_pasta(qtbot, tmp_path):
    amb = _amb(tmp_path / "d")
    j = _janela(qtbot, amb)
    _zip_ok(tmp_path / "d" / "pacotes")
    assert "1 zips novos" in (j.atualizar_rotulo_base() or j.rotulo_base.text())
    j.recarregar_base()
    assert [p.pl_id for p in amb.registro.pacotes] == ["PL_NOVO"]
    assert "Base: 1 pacotes" in j.rotulo_base.text() and "zips novos" not in j.rotulo_base.text()


def test_caixa_de_aviso_nao_interpreta_html(qtbot):
    from PySide6.QtCore import Qt
    from validador.gui.dialogos import caixa_aviso
    caixa = caixa_aviso(None, "t", '<img src="//atacante/x.png">')
    qtbot.addWidget(caixa)
    assert caixa.textFormat() == Qt.TextFormat.PlainText

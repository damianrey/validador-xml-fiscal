import tempfile
from decimal import Decimal
from pathlib import Path

from tests.fabrica import montar_nfe
from validador.config import Config
from validador.gui.janela import JanelaPrincipal


def _janela(qtbot, amb):
    j = JanelaPrincipal(amb, Config(), None, fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    j.avisos = []
    j.avisar = j.avisos.append
    j.resize(1300, 800)
    j.show()
    return j


def _validar(j, *caminhos):
    j.abrir_caminhos(list(caminhos))
    j.aguardar_lote()


def _selecionar(j, linha):
    m = j.lista_arquivos.model()
    j.lista_arquivos.setCurrentIndex(m.index(linha))


def test_aba_so_monta_quando_visivel(qtbot, amb, tmp_path):
    f = tmp_path / "a.xml"
    f.write_bytes(montar_nfe())
    j = _janela(qtbot, amb)
    _validar(j, f)
    assert j.abas.tabText(0) == "Achados" and j.abas.tabText(1) == "Espelho e XML"
    assert j.aba_espelho.xml.toPlainText() == ""
    j.abas.setCurrentIndex(1)
    assert j.aba_espelho.xml.toPlainText().strip()


def test_cache_por_arquivo(qtbot, amb, tmp_path, monkeypatch):
    for n in (1, 2):
        (tmp_path / f"n{n}.xml").write_bytes(montar_nfe(nnf=str(100 + n)))
    j = _janela(qtbot, amb)
    _validar(j, tmp_path)
    leituras = []
    real = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda self: (leituras.append(self.name), real(self))[1])
    j.abas.setCurrentIndex(1)
    for linha in (0, 1, 0, 1):
        _selecionar(j, linha)
    assert sorted(leituras) == ["n1.xml", "n2.xml"]


def test_achado_selecionado_destaca_no_espelho(qtbot, amb, tmp_path):
    f = tmp_path / "ruim.xml"
    f.write_bytes(montar_nfe(v_prod=Decimal("21.00")))
    g = tmp_path / "ok.xml"
    g.write_bytes(montar_nfe(nnf="200"))
    j = _janela(qtbot, amb)
    _validar(j, tmp_path)
    m = j.lista_arquivos.model()
    linha = next(i for i in range(m.rowCount()) if m.resultado(i).caminho.name == "ruim.xml")
    _selecionar(j, linha)
    tab = j.tabela_achados.model()
    alvo = next(i for i in range(tab.rowCount()) if tab.index(i, 2).data() == "564")
    j.tabela_achados.selectRow(alvo)
    j.abas.setCurrentIndex(1)
    assert any("/total" in c for c in j.aba_espelho.destaques("espelho", "achado"))
    _selecionar(j, 1 - linha)
    assert j.aba_espelho.destaques("espelho", "achado") == set()


def test_arquivo_alterado_avisa_e_desliga_destaque(qtbot, amb, tmp_path):
    f = tmp_path / "ruim.xml"
    f.write_bytes(montar_nfe(v_prod=Decimal("21.00")))
    j = _janela(qtbot, amb)
    _validar(j, f)
    j.tabela_achados.selectRow(0)
    f.write_bytes(montar_nfe(nnf="999"))
    j.abas.setCurrentIndex(1)
    assert "mudou desde a validação" in j.aba_espelho.aviso.text()
    assert j.aba_espelho.destaques("xml", "achado") == set()


def test_arquivo_apagado(qtbot, amb, tmp_path):
    f = tmp_path / "a.xml"
    f.write_bytes(montar_nfe())
    j = _janela(qtbot, amb)
    _validar(j, f)
    f.unlink()
    j.abas.setCurrentIndex(1)
    assert "não está mais disponível" in j.aba_espelho.aviso.text()


def test_nenhum_arquivo_temporario(qtbot, amb, tmp_path):
    pasta = tmp_path / "x"
    pasta.mkdir()
    for n in range(3):
        (pasta / f"n{n}.xml").write_bytes(montar_nfe(nnf=str(300 + n)))
    antes = set(Path(tempfile.gettempdir()).iterdir())
    j = _janela(qtbot, amb)
    _validar(j, pasta)
    j.abas.setCurrentIndex(1)
    for linha in range(3):
        _selecionar(j, linha)
    assert set(Path(tempfile.gettempdir()).iterdir()) - antes == set()

from datetime import datetime
from decimal import Decimal as D
from pathlib import Path

import pytest

from tests.fabrica import montar_nfe
from validador.config import Config
from validador.gui.exportar import exportar_html, exportar_pdf
from validador.gui.janela import JanelaPrincipal
from validador.relatorio import gerar_html


def _janela(qtbot, amb):
    j = JanelaPrincipal(amb, Config(), None, fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    j.avisos = []
    j.avisar = j.avisos.append
    return j


def _validar(j, f: Path):
    j.abrir_caminhos([f])
    j.aguardar_lote()


def test_exportar_html_grava_e_relê_igual(tmp_path):
    exportar_html("<html><body>olá ção</body></html>", tmp_path / "r.html")
    assert (tmp_path / "r.html").read_text(encoding="utf-8") == "<html><body>olá ção</body></html>"


def test_exportar_pdf_gera_pdf_valido(qtbot, tmp_path):
    from tests.test_relatorio import _ach, _pacote, _res
    html = gerar_html([_res(achados=[_ach()])], {}, [_pacote()], "0.3.0", datetime(2026, 12, 12))
    destino = tmp_path / "r.pdf"
    exportar_pdf(html, destino)
    dados = destino.read_bytes()
    assert dados.startswith(b"%PDF-") and len(dados) > 1024


def test_exportar_pdf_em_pasta_inexistente_levanta_oserror(qtbot, tmp_path):
    with pytest.raises(OSError):
        exportar_pdf("<p>x</p>", tmp_path / "nao" / "existe" / "r.pdf")


def test_janela_exporta_html_com_achado_e_trecho(qtbot, amb, tmp_path):
    f = tmp_path / "ruim.xml"
    f.write_bytes(montar_nfe(v_prod=D("21.00")))
    j = _janela(qtbot, amb)
    _validar(j, f)
    destino = j.exportar_relatorio(tmp_path / "r.html")
    html = destino.read_text(encoding="utf-8")
    assert "ruim.xml" in html and "564" in html and "Trecho da linha 1" in html
    assert "PL_MINI" in html and j.avisos == []


def test_janela_exporta_pdf(qtbot, amb, tmp_path):
    f = tmp_path / "ruim.xml"
    f.write_bytes(montar_nfe(v_prod=D("21.00")))
    j = _janela(qtbot, amb)
    _validar(j, f)
    destino = j.exportar_relatorio(tmp_path / "r.pdf")
    assert destino.read_bytes().startswith(b"%PDF-")


def test_conteudo_hostil_no_xml_nao_aparece_cru_no_relatorio(qtbot, amb, tmp_path):
    f = tmp_path / "hostil.xml"
    f.write_bytes(montar_nfe().replace(b"Produto 1", b"<script>alert(1)</script>"))
    j = _janela(qtbot, amb)
    _validar(j, f)
    html = j.exportar_relatorio(tmp_path / "r.html").read_text(encoding="utf-8")
    assert "<script" not in html.lower()


def test_destino_nao_gravavel_avisa_e_janela_continua(qtbot, amb, tmp_path):
    f = tmp_path / "a.xml"
    f.write_bytes(montar_nfe())
    j = _janela(qtbot, amb)
    _validar(j, f)
    assert j.exportar_relatorio(tmp_path / "pasta" / "inexistente" / "r.html") is None
    assert len(j.avisos) == 1 and "Não foi possível gravar" in j.avisos[0]
    assert j.lista_arquivos.model().rowCount() == 1


def test_exportar_sem_resultados_nao_faz_nada(qtbot, amb, tmp_path):
    j = _janela(qtbot, amb)
    assert j.exportar_relatorio(tmp_path / "r.html") is None and not (tmp_path / "r.html").exists()


def test_arquivo_removido_antes_de_exportar_gera_relatorio_sem_trecho(qtbot, amb, tmp_path):
    f = tmp_path / "ruim.xml"
    f.write_bytes(montar_nfe(v_prod=D("21.00")))
    j = _janela(qtbot, amb)
    _validar(j, f)
    f.unlink()
    html = j.exportar_relatorio(tmp_path / "r.html").read_text(encoding="utf-8")
    assert "trecho indisponível" in html

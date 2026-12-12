from pathlib import Path

from validador.base.importador import ErroImportacao
from validador.config import Config
from validador.gui.janela import JanelaPrincipal


def _janela(qtbot, amb, config=None, pasta_config=None):
    j = JanelaPrincipal(amb, config or Config(), pasta_config,
                        fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    j.avisos = []
    j.avisar = j.avisos.append
    return j


def test_avisos_iniciais_listam_config_e_zips_ruins(qtbot, amb):
    amb.erros_importacao = [(Path("ruim.zip"), ErroImportacao("zip corrompido"))]
    j = _janela(qtbot, amb, Config(problema="config.ini ilegível"))
    msgs = j.mostrar_avisos_iniciais()
    assert len(msgs) == 2 and "config.ini" in msgs[0]
    assert "ruim.zip" in msgs[1] and "zip corrompido" in msgs[1]
    assert len(j.avisos) == 1 and "config.ini" in j.avisos[0] and "ruim.zip" in j.avisos[0]


def test_sem_problemas_nao_avisa(qtbot, amb):
    amb.erros_importacao = []
    j = _janela(qtbot, amb)
    assert j.mostrar_avisos_iniciais() == [] and j.avisos == []


def test_falha_ao_salvar_config_avisa_ao_fechar(qtbot, amb, tmp_path):
    inexistente = tmp_path / "nao" / "existe"
    j = _janela(qtbot, amb, Config(), inexistente)
    j.close()
    assert len(j.avisos) == 1 and str(inexistente) in j.avisos[0]


def _amb_com(dados, *pacotes):
    from datetime import date

    from tests.base.test_tabelas import PASTA
    from validador.base.pacote import PacoteSchemas
    from validador.base.registro import RegistroBase
    from validador.base.tabelas import Tabelas
    from validador.validador import Ambiente
    (dados / "pacotes").mkdir(parents=True)
    (dados / "base").mkdir()
    for pl_id, confirmada in pacotes:
        d = dados / "base" / pl_id
        d.mkdir()
        PacoteSchemas(pl_id, "nfe", "4.00", d, date(2026, 1, 1), None, confirmada,
                      {"NFe": "nfe_v4.00.xsd"}, "importada").salvar()
    return Ambiente(RegistroBase([dados / "base"]), Tabelas(__import__("tests.base.test_tabelas", fromlist=["PASTA"]).PASTA),
                    dados=dados, catalogo=[])


def test_estado_vazio_orienta(qtbot, tmp_path):
    j = _janela(qtbot, _amb_com(tmp_path / "d", ("PL_A", False)))
    t = j.cabecalho.text()
    assert "Abrir arquivo" in t and "arraste" in t.lower()
    assert "Base: 1 pacotes" in t and "vigência não confirmada" in t


def test_estado_vazio_sem_pacotes_diz_como_importar(qtbot, tmp_path):
    j = _janela(qtbot, _amb_com(tmp_path / "d"))
    t = j.cabecalho.text()
    assert "Gerenciar base" in t and "zip oficial" in t


def test_rotulo_exportar_indica_quantidade(qtbot, amb, tmp_path):
    from tests.fabrica import montar_nfe
    j = _janela(qtbot, amb)
    assert j.acao_exportar.text() == "Exportar relatório"
    for n in (1, 2):
        (tmp_path / f"n{n}.xml").write_bytes(montar_nfe(nnf=str(100 + n)))
    j.abrir_caminhos([tmp_path / "n1.xml"])
    j.aguardar_lote()
    assert j.acao_exportar.text() == "Exportar relatório (1 arquivo)"
    j.abrir_caminhos([tmp_path])
    j.aguardar_lote()
    assert j.acao_exportar.text() == "Exportar relatório (2 arquivos)"


def test_progresso_mostra_x_de_y(qtbot, amb):
    j = _janela(qtbot, amb)
    assert "%v de %m" in j.barra_progresso.format()
    assert j.btn_cancelar.text().startswith("Cancelar")


def test_cabecalho_nao_interpreta_html(qtbot, amb, tmp_path):
    from PySide6.QtCore import Qt

    from tests.fabrica import montar_nfe
    f = tmp_path / "h.xml"
    f.write_bytes(montar_nfe().replace(b"EMPRESA TESTE LTDA", b"&lt;b&gt;X&lt;/b&gt;&lt;img src=x&gt;"))
    j = _janela(qtbot, amb)
    j.abrir_caminhos([f])
    j.aguardar_lote()
    assert j.cabecalho.textFormat() == Qt.PlainText
    assert "<b>X</b>" in j.cabecalho.text()


def _zip_ok(pasta, nome="PL_NOVO.zip"):
    import zipfile
    mini = Path(__file__).resolve().parents[1] / "dados" / "mini_xsd"
    z = pasta / nome
    with zipfile.ZipFile(z, "w") as zf:
        for f in ("nfe_v4.00.xsd", "tiposBasico_v4.00.xsd"):
            zf.writestr(f, (mini / f).read_bytes())
    return z


def test_soltar_nao_xml_preserva_resultados(qtbot, amb, tmp_path):
    from tests.fabrica import montar_nfe
    (tmp_path / "a.xml").write_bytes(montar_nfe())
    pdf = tmp_path / "manual.pdf"
    pdf.write_bytes(b"%PDF-1.4")
    j = _janela(qtbot, amb)
    j.abrir_caminhos([tmp_path / "a.xml"])
    j.aguardar_lote()
    j.abrir_caminhos([pdf])
    j.aguardar_lote()
    assert j.lista_arquivos.model().rowCount() == 1
    msg = j.statusBar().currentMessage()
    assert "ignorado" in msg and "manual.pdf" in msg


def test_varios_zips_ruins_uma_unica_mensagem(qtbot, tmp_path):
    amb = _amb_com(tmp_path / "d")
    j = _janela(qtbot, amb)
    ruins = []
    for nome in ("a.zip", "b.zip"):
        z = tmp_path / nome
        z.write_bytes(b"nao e zip")
        ruins.append(z)
    j.abrir_caminhos(ruins)
    assert len(j.avisos) == 1 and "a.zip" in j.avisos[0] and "b.zip" in j.avisos[0]


def test_zip_cujo_pl_ja_esta_na_base_diz_isso(qtbot, tmp_path):
    amb = _amb_com(tmp_path / "d")
    j = _janela(qtbot, amb)
    j.perguntar_vigencia = lambda nome: __import__("datetime").date(2026, 5, 1)
    z = _zip_ok(tmp_path)
    j.abrir_caminhos([z])
    assert [p.pl_id for p in amb.registro.pacotes] == ["PL_NOVO"] and j.avisos == []
    (tmp_path / "d" / "pacotes" / "PL_NOVO.zip").unlink()
    j.abrir_caminhos([z])
    assert len(j.avisos) == 1 and "PL_NOVO" in j.avisos[0] and "já está na base" in j.avisos[0]
    assert not (tmp_path / "d" / "pacotes" / "PL_NOVO.zip").exists()


def _ancestrais(w):
    while w.parent() is not None:
        w = w.parent()
        yield w


def test_controles_tem_nome_acessivel(qtbot, amb):
    from PySide6.QtWidgets import (QCheckBox, QComboBox, QListView, QProgressBar, QPushButton,
                                   QTableView, QTextBrowser)
    j = _janela(qtbot, amb)
    for tipo in (QPushButton, QCheckBox, QComboBox, QListView, QTableView, QTextBrowser,
                 QProgressBar):
        for w in j.findChildren(tipo):
            interno = any(isinstance(a, QComboBox) for a in _ancestrais(w))
            assert interno or w.accessibleName(), f"{tipo.__name__} sem accessibleName"


def test_ordem_de_tab(qtbot, amb):
    j = _janela(qtbot, amb)
    j.show()
    ordem, w = [], j.lista_arquivos
    for _ in range(40):
        ordem.append(w)
        w = w.nextInFocusChain()
    pos = {x: i for i, x in enumerate(ordem)}
    assert pos[j.lista_arquivos] < pos[j.filtros_sev["ERRO"]] < pos[j.filtro_camada] \
        < pos[j.tabela_achados] < pos[j.detalhe]


def test_barra_de_progresso_some_ao_concluir(qtbot, amb, tmp_path):
    from tests.fabrica import montar_nfe
    (tmp_path / "a.xml").write_bytes(montar_nfe())
    j = _janela(qtbot, amb)
    j.show()
    j.abrir_caminhos([tmp_path / "a.xml"])
    j.aguardar_lote()
    assert not j.barra_progresso.isVisible()


def test_final_zip_de_pl_embutido_diz_que_ja_esta_na_base(qtbot, tmp_path):  # Important 1
    from datetime import date

    from tests.base.test_tabelas import PASTA
    from validador.base.pacote import PacoteSchemas
    from validador.base.registro import RegistroBase
    from validador.base.tabelas import Tabelas
    from validador.validador import Ambiente
    emb = tmp_path / "emb"
    (emb / "PL_EMB").mkdir(parents=True)
    PacoteSchemas("PL_EMB", "nfe", "4.00", emb / "PL_EMB", date(2026, 1, 1), None, True,
                  {}, "embutida").salvar()
    dados = tmp_path / "d"
    (dados / "pacotes").mkdir(parents=True)
    (dados / "base").mkdir()
    amb = Ambiente(RegistroBase([emb, dados / "base"]), Tabelas(PASTA), dados=dados, catalogo=[])
    j = _janela(qtbot, amb)
    j.perguntar_vigencia = lambda nome: None  # nunca deve abrir diálogo modal no teste
    j.abrir_caminhos([_zip_ok(tmp_path, "PL_EMB.zip")])
    assert len(j.avisos) == 1 and "PL_EMB" in j.avisos[0] and "já está na base" in j.avisos[0]
    assert list((dados / "pacotes").iterdir()) == [] and list((dados / "base").iterdir()) == []


def test_final_estado_vazio_volta_apos_cancelar_sem_resultados(qtbot, amb, tmp_path, monkeypatch):  # Important 2
    import time

    from tests.fabrica import montar_nfe
    from validador import lote
    real = lote.validar_arquivo
    monkeypatch.setattr(lote, "validar_arquivo", lambda c, a: (time.sleep(0.3), real(c, a))[1])
    for i in range(5):
        (tmp_path / f"a{i}.xml").write_bytes(montar_nfe(nnf=str(100 + i)))
    j = _janela(qtbot, amb)
    j.abrir_caminhos([tmp_path])
    j.cancelar_lote()
    j.aguardar_lote()
    if j.lista_arquivos.model().rowCount() == 0:
        assert "Abrir arquivo" in j.cabecalho.text()


def test_final_texto_acessivel_de_estado_e_severidade(qtbot):  # Important 3 (acessibilidade)
    from validador.core.achado import Achado, Camada, ResultadoArquivo, Severidade
    from validador.gui.modelos import ModeloAchados, ModeloArquivos
    from PySide6.QtCore import Qt
    r = ResultadoArquivo(Path("C:/x/ruim.xml"), [Achado(Severidade.ERRO, Camada.XSD, "m", "f")],
                         tipo="NFE")
    m = ModeloArquivos()
    m.adicionar(r)
    assert "erro" in m.data(m.index(0), Qt.AccessibleTextRole).lower()
    a = ModeloAchados()
    a.definir(r)
    assert a.data(a.index(0, 0), Qt.AccessibleTextRole) == "ERRO"

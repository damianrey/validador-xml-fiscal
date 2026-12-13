import os
from decimal import Decimal

from tests.danfe._amostra import _completa
from tests.fabrica import montar_cte, montar_nfe
from validador.danfe.modelo import montar_danfe
from validador.gui.aba_espelho import COR_HOVER, AbaEspelho
from validador.gui.janela import JanelaPrincipal
from validador.config import Config
from PySide6.QtGui import QColor


def _aba(qtbot, conteudo=None):
    a = AbaEspelho()
    qtbot.addWidget(a)
    a.resize(1300, 800)
    a.show()
    if conteudo is not None:
        a.mostrar(conteudo)
    return a


def _vnf(dados):
    return montar_danfe(dados).campos["w_nf"].chave


def test_nfe55_usa_danfe_e_outros_nao(qtbot):
    a = _aba(qtbot, _completa())
    modos = []
    a.modo_mudou.connect(modos.append)
    assert a.modo == "danfe" and a.esq.currentWidget() is a.danfe
    a.mostrar(montar_nfe(modelo="65"))
    assert a.modo == "espelho" and a.esq.currentWidget() is a.espelho and modos == ["espelho"]
    a.mostrar(montar_cte())
    assert a.modo == "espelho" and "só para NF-e e NFC-e" in a.espelho.toPlainText()
    a.mostrar(_completa())
    assert a.modo == "danfe" and modos == ["espelho", "danfe"]


def test_hover_danfe_acende_xml(qtbot):
    dados = _completa()
    a = _aba(qtbot, dados)
    chave = _vnf(dados)
    a.danfe.hover_mudou.emit(chave)
    assert a.intervalos("xml", chave) and chave in a.destaques("xml", "hover")
    assert chave in a.destaques("danfe", "hover")


def test_hover_xml_acende_danfe(qtbot):
    dados = _completa()
    a = _aba(qtbot, dados)
    chave = _vnf(dados)
    a.passar_mouse(chave, origem="xml")
    assert chave in a.destaques("danfe", "hover")
    px, py = round((167.5 + 2) * 4), round((136.3 + 7) * 4)
    assert a.danfe.pagina_para_imagem(0).pixelColor(px, py) == QColor(COR_HOVER)


def test_achado_destaca_danfe_e_sobe_ao_pai(qtbot):
    dados = _completa()
    a = _aba(qtbot, dados)
    chave = _vnf(dados)
    assert a.destacar_achado(chave) == "" and chave in a.destaques("danfe", "achado")
    msg = a.destacar_achado("/NFe/infNFe/total/ICMSTot/vFCPUFDest")
    assert msg == "Campo vFCPUFDest ausente; destacado o grupo /NFe/infNFe/total/ICMSTot"
    assert chave in a.destaques("danfe", "achado")


def test_cache_por_sha_e_nada_em_disco(qtbot):
    antes = sorted(os.listdir("."))
    a = _aba(qtbot)
    dados = _completa()
    a.mostrar(dados)
    a.mostrar(dados)
    assert len(a._cache) == 1
    assert sorted(os.listdir(".")) == antes


def test_janela_titulo_da_aba(qtbot, amb, tmp_path):
    (tmp_path / "a.xml").write_bytes(_completa())
    (tmp_path / "b.xml").write_bytes(montar_nfe(modelo="65", nnf="9"))
    j = JanelaPrincipal(amb, Config(), None, fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    j.avisar = lambda *_a, **_k: None
    j.resize(1300, 800)
    j.show()
    j.abrir_caminhos([tmp_path / "a.xml", tmp_path / "b.xml"])
    j.aguardar_lote()
    j.abas.setCurrentIndex(1)
    m = j.lista_arquivos.model()
    nomes = {m.index(i).data() for i in range(m.rowCount())}
    assert len(nomes) == 2
    for i in range(m.rowCount()):
        j.lista_arquivos.setCurrentIndex(m.index(i))
        esperado = "DANFE e XML" if j.aba_espelho.modo == "danfe" else "Espelho e XML"
        assert j.abas.tabText(1) == esperado


def test_final_busca_de_alvos_em_nota_grande_e_rapida(qtbot):  # Important 3
    import time
    dados = montar_nfe(itens=tuple((Decimal(1), Decimal(10), Decimal(10), "5102")
                                   for _ in range(990)))
    a = _aba(qtbot, dados)
    m = montar_danfe(dados)
    chave = m.itens[500][8].chave
    t0 = time.perf_counter()
    for _ in range(200):
        for lado in ("xml", "danfe", "espelho"):
            a._alvos(lado, chave)
            a._alvos(lado, "/NFe/infNFe/det[500]")
    assert time.perf_counter() - t0 < 0.1
    assert a._alvos("xml", "/NFe/infNFe/det[500]") and chave in a._alvos("danfe", chave)
    assert not a._alvos("xml", "/NFe/infNFe/det[5")  # prefixo textual não é ancestral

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


def _contraste(c1, c2):
    def lum(c):
        def f(v):
            v /= 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(c.red()) + 0.7152 * f(c.green()) + 0.0722 * f(c.blue())
    a, b = sorted((lum(c1), lum(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def test_destaque_legivel_em_tema_claro_e_escuro(qtbot):
    from PySide6.QtGui import QPalette
    from PySide6.QtWidgets import QApplication
    dados = _completa()
    chave = _vnf(dados)
    for texto, base in (("#e8e8e8", "#1e1e1e"), ("#202020", "#ffffff")):
        pal = QPalette(QApplication.palette())
        pal.setColor(QPalette.Text, QColor(texto))
        pal.setColor(QPalette.Base, QColor(base))
        a = AbaEspelho()
        qtbot.addWidget(a)
        a.setPalette(pal)
        a.resize(1300, 800)
        a.show()
        a.mostrar(dados)
        a.passar_mouse(chave, origem="danfe")
        for browser in (a.xml, a.espelho):
            sels = browser.extraSelections()
            assert sels
            for s in sels:
                fmt = s.format
                assert fmt.foreground().color() == QColor(texto)
                assert _contraste(fmt.foreground().color(), fmt.background().color()) >= 4.5


def test_xml_usa_a_fonte_do_programa(qtbot):
    a = _aba(qtbot, _completa())
    assert a.xml.font().family() == a.espelho.font().family()
    assert a.xml.document().defaultFont().family() == a.font().family()
    from validador.espelho import xml_formatado
    html, _ = xml_formatado(_completa())
    assert "<pre" not in html and "Consolas" not in html and "monospace" not in html


def test_xml_com_cores_diferentes_para_tags_e_valores(qtbot):
    for texto, base in (("#e8e8e8", "#1e1e1e"), ("#202020", "#ffffff")):
        from PySide6.QtGui import QPalette
        from PySide6.QtWidgets import QApplication
        pal = QPalette(QApplication.palette())
        pal.setColor(QPalette.Text, QColor(texto))
        pal.setColor(QPalette.Base, QColor(base))
        a = AbaEspelho()
        qtbot.addWidget(a)
        a.setPalette(pal)
        a.mostrar(_completa())
        bloco = a.xml.document().begin()
        cores = None
        while bloco.isValid():
            if "<vNF>" in bloco.text():
                it, cores = bloco.begin(), []
                while not it.atEnd():
                    if it.fragment().text().strip():
                        cores.append(it.fragment().charFormat().foreground().color().name())
                    it += 1
                break
            bloco = bloco.next()
        assert cores and len(set(cores)) >= 2  # tag e valor em cores diferentes
        tag, valor = cores[0], cores[1]
        assert tag != valor
        for cor in (tag, valor):
            assert _contraste(QColor(cor), QColor(base)) >= 3.0, (cor, base)


def test_fixar_destaque_por_clique_nos_dois_lados(qtbot):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    dados = _completa()
    a = _aba(qtbot, dados)
    chave = _vnf(dados)
    # clique no DANFE fixa, e o destaque continua depois do mouse sair
    a.danfe.clicado.emit(chave)
    assert chave in a.destaques("xml", "fixo") and chave in a.destaques("danfe", "fixo")
    a.passar_mouse(None)
    assert chave in a.destaques("xml", "fixo")
    px, py = round((167.5 + 2) * 4), round((136.3 + 7) * 4)
    assert a.danfe.pagina_para_imagem(0).pixelColor(px, py) == QColor("#bcd9ff")
    # novo clique no mesmo campo desafixa; cliques em outros acumulam (fixações múltiplas)
    a.danfe.clicado.emit(chave)
    assert not a.destaques("xml", "fixo")
    outra = montar_danfe(dados).campos["w_prod"].chave
    a.danfe.clicado.emit(chave)
    a.danfe.clicado.emit(outra)
    assert a.destaques("xml", "fixo") == {chave, outra}
    assert a.destaques("danfe", "fixo") == {chave, outra}
    a.danfe.clicado.emit(None)  # clique em área vazia não solta nada
    assert a.destaques("xml", "fixo") == {chave, outra}
    a.danfe.clicado.emit(chave)  # desafixa só esse
    assert a.destaques("xml", "fixo") == {outra}
    a.limpar_fixos()
    assert not a.destaques("xml", "fixo") and not a.destaques("danfe", "fixo")
    # clique no XML (grupo) fixa o grupo inteiro
    from PySide6.QtGui import QTextCursor
    total = next(c for c in a._mapa["xml"] if c.endswith("/infNFe/total"))
    ini, _ = a.intervalos("xml", total)[0]
    cur = QTextCursor(a.xml.document())
    cur.setPosition(ini + 2)
    a.xml.setTextCursor(cur)
    ponto = a.xml.cursorRect(cur).center()
    QTest.mouseClick(a.xml.viewport(), Qt.LeftButton, pos=ponto)
    assert total in a.destaques("xml", "fixo") and chave in a.destaques("danfe", "fixo")
    assert a.btn_limpar.isVisibleTo(a) and "(1)" in a.btn_limpar.text()  # o grupo clicado, 1 fixação
    a.mostrar(_completa())
    assert not a.destaques("xml", "fixo") and not a.btn_limpar.isVisibleTo(a)  # nova nota solta tudo


def test_trecho_do_detalhe_legivel_no_tema_escuro(qtbot, amb, tmp_path):
    from PySide6.QtGui import QPalette
    from validador.config import Config
    f = tmp_path / "a.xml"
    f.write_bytes(montar_nfe())
    j = JanelaPrincipal(amb, Config(), None, fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    pal = QPalette(j.palette())
    pal.setColor(QPalette.Text, QColor("#e8e8e8"))
    pal.setColor(QPalette.Base, QColor("#1e1e1e"))
    j.setPalette(pal)
    html = j._html_trecho(f, 1)
    assert "#ffe9a8" not in html.lower() and 'color="#e8e8e8"' in html.lower()
    claro = QPalette(j.palette())
    claro.setColor(QPalette.Text, QColor("#202020"))
    j.setPalette(claro)
    assert "#ffe9a8" in j._html_trecho(f, 1).lower()


def test_trecho_do_detalhe_usa_a_fonte_do_programa(qtbot, amb, tmp_path):
    from validador.config import Config
    f = tmp_path / "a.xml"
    f.write_bytes(montar_nfe())
    j = JanelaPrincipal(amb, Config(), None, fabrica_ambiente=lambda: amb, trabalhadores=0)
    qtbot.addWidget(j)
    html = j._html_trecho(f, 1)
    assert "<tt>" not in html and "monospace" not in html.lower() and "white-space:pre" in html


def test_varias_fixacoes_botao_limpar_e_esc(qtbot):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    dados = _completa()
    a = _aba(qtbot, dados)
    m = montar_danfe(dados)
    c1, c2, c3 = (m.campos[k].chave for k in ("w_nf", "w_prod", "emit_nome"))
    for c in (c1, c2, c3):
        a.alternar_fixo(c, origem="xml")
    assert a.destaques("danfe", "fixo") == {c1, c2, c3}
    assert a.btn_limpar.isVisibleTo(a) and "(3)" in a.btn_limpar.text()
    px, py = round((167.5 + 2) * 4), round((136.3 + 7) * 4)
    assert a.danfe.pagina_para_imagem(0).pixelColor(px, py) == QColor("#bcd9ff")
    a.btn_limpar.click()
    assert not a.destaques("danfe", "fixo") and not a.btn_limpar.isVisibleTo(a)
    a.alternar_fixo(c1)
    a.alternar_fixo(c2)
    a.danfe.setFocus()
    QTest.keyClick(a.danfe, Qt.Key_Escape)
    assert not a.destaques("xml", "fixo")

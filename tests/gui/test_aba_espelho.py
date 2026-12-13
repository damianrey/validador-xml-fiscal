from PySide6.QtGui import QTextCursor

from tests.fabrica import montar_cte, montar_nfe
from validador.gui.aba_espelho import AbaEspelho


def _aba(qtbot, conteudo=None):
    a = AbaEspelho()
    qtbot.addWidget(a)
    a.resize(1200, 800)
    a.show()
    if conteudo is not None:
        a.mostrar(conteudo)
    return a


def _chave(a, lado, fim):
    return next(c for c in a._mapa[lado] if c.endswith(fim))


def _pos(a, lado, chave):
    b = a.espelho if lado == "espelho" else a.xml
    ini, fim = a.intervalos(lado, chave)[0]
    cur = QTextCursor(b.document())
    cur.setPosition(ini + 1)
    b.setTextCursor(cur)
    b.ensureCursorVisible()
    return b.cursorRect(cur).center()


def test_mostrar_nfe_preenche_os_dois_paineis(qtbot):
    a = _aba(qtbot, montar_nfe())
    assert a.espelho.toPlainText().strip() and a.xml.toPlainText().strip()
    assert not a.aviso.isVisible()


def test_hover_no_espelho_destaca_tag_no_xml(qtbot):
    a = _aba(qtbot, montar_nfe())
    vnf = _chave(a, "espelho", "/ICMSTot/vNF")
    assert a.chave_em("espelho", _pos(a, "espelho", vnf)) == vnf
    a.passar_mouse(vnf, origem="espelho")
    assert a.destaques("xml", "hover") == {vnf}


def test_hover_no_xml_destaca_valor_no_espelho(qtbot):
    a = _aba(qtbot, montar_nfe())
    vnf = _chave(a, "xml", "/ICMSTot/vNF")
    assert a.chave_em("xml", _pos(a, "xml", vnf)) == vnf
    a.passar_mouse(vnf, origem="xml")
    assert a.destaques("espelho", "hover") == {vnf}


def test_hover_em_grupo_destaca_descendentes(qtbot):
    a = _aba(qtbot, montar_nfe())
    total = _chave(a, "xml", "/infNFe/total")
    a.passar_mouse(total, origem="xml")
    d = a.destaques("espelho", "hover")
    assert any(c.endswith("/ICMSTot/vNF") for c in d) and any(c.endswith("/ICMSTot/vProd") for c in d)


def test_tooltip_nao_exibido(qtbot):
    a = _aba(qtbot, montar_nfe())
    cnf = _chave(a, "xml", "/infNFe/ide/cNF")
    assert a.tooltip_para("xml", cnf).endswith("não exibido no DANFE")


def test_destacar_achado_existente_e_ausente(qtbot):
    a = _aba(qtbot, montar_nfe())
    vnf = _chave(a, "xml", "/ICMSTot/vNF")
    assert a.destacar_achado(vnf) == "" and vnf in a.destaques("espelho", "achado")
    grupo = vnf.rsplit("/", 1)[0]
    msg = a.destacar_achado(grupo + "/vFCPInexistente")
    assert msg == f"Campo vFCPInexistente ausente; destacado o grupo {grupo}"
    assert vnf in a.destaques("xml", "achado") and a.aviso.isVisible()
    a.destacar_achado(None)
    assert a.destaques("xml", "achado") == set()


def test_cte_mostra_mensagem_e_xml(qtbot):
    a = _aba(qtbot, montar_cte())
    assert "Espelho disponível só para NF-e e NFC-e." in a.espelho.toPlainText()
    assert a.xml.toPlainText().strip()


def test_ilegivel(qtbot):
    a = _aba(qtbot, b"<a")
    assert a.aviso.text() == "Não foi possível ler o XML."


def _grande():
    from decimal import Decimal
    itens = tuple((Decimal("1"), Decimal("1.00"), Decimal("1.00"), "5102") for _ in range(990))
    return montar_nfe(itens=itens, v_prod=Decimal("990.00"), v_nf=Decimal("990.00"))


def test_final_nota_grande_mostra_rapido_e_cacheia(qtbot):  # Important 3
    import time
    a = _aba(qtbot)
    x = _grande()
    t0 = time.perf_counter()
    a.mostrar(x)
    assert time.perf_counter() - t0 < 3.0  # inclui espelho, XML e DANFE; folga p/ suíte inteira em paralelo
    a.mostrar(montar_nfe())
    t0 = time.perf_counter()
    a.mostrar(x)
    assert time.perf_counter() - t0 < 0.3


def test_final_hover_na_raiz_rapido(qtbot):  # Important 3
    import time
    a = _aba(qtbot, _grande())
    raiz = min(a._mapa["xml"], key=len)
    t0 = time.perf_counter()
    a.passar_mouse(raiz, origem="xml")
    assert time.perf_counter() - t0 < 0.3  # XML agora tem spans de cor (mais fragmentos)


def test_final_valor_nao_finito_nao_deixa_nota_anterior(qtbot):  # Important 1
    a = _aba(qtbot, montar_nfe(nnf="111"))
    a.mostrar(montar_nfe(nnf="222").replace(b"<vNF>20.00</vNF>", b"<vNF>NaN</vNF>"))
    assert "<nNF>222</nNF>" in a.xml.toPlainText()


def test_cores_seguem_a_paleta_e_destaque_usa_a_cor_do_texto(qtbot):
    from PySide6.QtGui import QColor, QPalette
    a = AbaEspelho()
    qtbot.addWidget(a)
    pal = a.palette()
    pal.setColor(QPalette.Text, QColor("#e0e0e0"))
    pal.setColor(QPalette.Base, QColor("#1e1e1e"))
    a.setPalette(pal)
    a.mostrar(montar_nfe())
    for b in (a.espelho, a.xml):
        assert "#e0e0e0" in b.document().defaultStyleSheet().lower()
    vnf = _chave(a, "xml", "/ICMSTot/vNF")
    a.passar_mouse(vnf, origem="xml")
    sels = a.xml.extraSelections()
    assert sels and all(s.format.foreground().color().name() == "#e0e0e0" for s in sels)


def test_espelho_ocupa_mais_largura_que_o_xml(qtbot):
    a = _aba(qtbot, montar_nfe())
    assert a.espelho.width() > a.xml.width()

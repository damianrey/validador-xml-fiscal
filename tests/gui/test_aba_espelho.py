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
    assert a.tooltip_para("xml", cnf).endswith("não exibido no espelho")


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

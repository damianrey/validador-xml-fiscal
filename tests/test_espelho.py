from decimal import Decimal

from lxml import etree

from tests.fabrica import montar_cte, montar_nfe
from validador.espelho import montar_espelho

NS = "http://www.portalfiscal.inf.br/nfe"
N = {"n": NS}


def _e(pai, nome, texto=None):
    el = etree.SubElement(pai, f"{{{NS}}}{nome}")
    if texto is not None:
        el.text = texto
    return el


def _inserir_apos(raiz, xpath_ref, el):
    ref = raiz.xpath(xpath_ref, namespaces=N)[0]
    ref.addnext(el)


def _completa(**kw) -> bytes:
    """NF-e da fábrica + destinatário, ICMS00 no item, transporte, pagamento e infAdic."""
    raiz = etree.fromstring(montar_nfe(**kw))
    dest = etree.Element(f"{{{NS}}}dest")
    _e(dest, "CPF", "12345678909")
    _e(dest, "xNome", "CLIENTE FINAL")
    end = _e(dest, "enderDest")
    for t, v in (("xLgr", "Rua B"), ("nro", "2"), ("xBairro", "Vila"), ("cMun", "3550308"),
                 ("xMun", "Sao Paulo"), ("UF", "SP"), ("CEP", "01310100")):
        _e(end, t, v)
    _e(dest, "indIEDest", "9")
    _inserir_apos(raiz, "//n:emit", dest)
    for imp in raiz.xpath("//n:det/n:imposto", namespaces=N):
        icms = _e(_e(imp, "ICMS"), "ICMS00")
        for t, v in (("orig", "0"), ("CST", "00"), ("modBC", "3"), ("vBC", "20.00"),
                     ("pICMS", "18.00"), ("vICMS", "3.60")):
            _e(icms, t, v)
    transp = etree.Element(f"{{{NS}}}transp")
    _e(transp, "modFrete", "9")
    pag = etree.Element(f"{{{NS}}}pag")
    dp = _e(pag, "detPag")
    _e(dp, "tPag", "17")
    _e(dp, "vPag", "20.00")
    inf = etree.Element(f"{{{NS}}}infAdic")
    _e(inf, "infCpl", "Obrigado pela preferencia")
    _inserir_apos(raiz, "//n:total", transp)
    transp.addnext(pag)
    pag.addnext(inf)
    return etree.tostring(raiz, xml_declaration=True, encoding="UTF-8")


def _bloco(esp, titulo):
    return next((b for b in esp.blocos if b.titulo == titulo), None)


def _campo(bloco, rotulo):
    return next(c for c in bloco.campos if c.rotulo == rotulo)


def test_blocos_na_ordem_e_valores_literais():
    esp = montar_espelho(_completa())
    assert [b.titulo for b in esp.blocos] == [
        "Identificação", "Emitente", "Destinatário", "Itens", "Totais", "Transporte",
        "Pagamento", "Informações adicionais"]
    vnf = _campo(_bloco(esp, "Totais"), "Valor total da nota")
    assert vnf.bruto == "20.00" and vnf.exibido == "20,00"
    assert vnf.chave.endswith("/total/ICMSTot/vNF")


def test_cnpj_e_data_formatados_com_dica():
    esp = montar_espelho(_completa())
    assert _campo(_bloco(esp, "Emitente"), "CNPJ").exibido == "11.222.333/0001-81"
    assert _campo(_bloco(esp, "Destinatário"), "CPF").exibido == "123.456.789-09"
    emi = _campo(_bloco(esp, "Identificação"), "Emissão")
    assert emi.exibido == "10/11/2026 10:00" and "-03:00" in emi.dica
    assert _campo(_bloco(esp, "Pagamento"), "Meio de pagamento").exibido == "17 - PIX"


def test_itens_tabela_com_chaves_por_linha():
    itens = ((Decimal("1"), Decimal("5.00"), Decimal("5.00"), "5102"),
             (Decimal("3"), Decimal("5.00"), Decimal("15.00"), "5102"))
    esp = montar_espelho(_completa(itens=itens))
    b = _bloco(esp, "Itens")
    assert len(b.tabela) == 2
    col = b.colunas.index("Vl. total")
    assert b.tabela[1][col].chave.endswith("/det[2]/prod/vProd")
    assert b.tabela[1][col].exibido == "15,00"


def test_icms_qualquer_variante():
    raiz = etree.fromstring(montar_nfe())
    icms = _e(_e(raiz.xpath("//n:det/n:imposto", namespaces=N)[0], "ICMS"), "ICMSSN102")
    _e(icms, "orig", "0")
    _e(icms, "CSOSN", "102")
    b = _bloco(montar_espelho(etree.tostring(raiz)), "Itens")
    cel = b.tabela[0][b.colunas.index("CST/CSOSN")]
    assert cel.exibido == "102" and "ICMSSN102" in cel.dica


def test_ibscbs_por_item_e_totais():
    raiz = etree.fromstring(montar_nfe())
    ibs = _e(raiz.xpath("//n:det/n:imposto", namespaces=N)[0], "IBSCBS")
    _e(ibs, "CST", "000")
    g = _e(ibs, "gIBSCBS")
    _e(g, "vBC", "10.00")
    _e(_e(g, "gIBSUF"), "vIBSUF", "0.10")
    _e(_e(g, "gCBS"), "vCBS", "0.90")
    tot = _e(raiz.xpath("//n:total", namespaces=N)[0], "IBSCBSTot")
    _e(tot, "vBCIBSCBS", "10.00")
    esp = montar_espelho(etree.tostring(raiz))
    b = _bloco(esp, "Itens")
    assert b.colunas[-4:] == ("CST IBS/CBS", "BC IBS/CBS", "Vl. IBS", "Vl. CBS")
    assert b.tabela[0][b.colunas.index("Vl. CBS")].exibido == "0,90"
    assert any(c.chave.endswith("/IBSCBSTot/vBCIBSCBS") for c in _bloco(esp, "Totais").campos)


def test_campo_ausente_nao_aparece():
    esp = montar_espelho(montar_nfe())
    assert _bloco(esp, "Transporte") is None and _bloco(esp, "Pagamento") is None
    todos = [c for b in esp.blocos for c in b.campos] + [
        c for b in esp.blocos for linha in (b.tabela or []) for c in linha]
    assert all(c.bruto != "" or c.exibido == "" for c in todos)
    b = _bloco(esp, "Itens")
    assert b.tabela[0][b.colunas.index("Vl. ICMS")].exibido == ""  # sem ICMS no XML


def test_nfce_sem_destinatario():
    esp = montar_espelho(montar_nfe(modelo="65"))
    assert esp.modelo == 65 and _bloco(esp, "Destinatário") is None


def test_protocolo_em_nfeproc():
    esp = montar_espelho(montar_nfe(proc=True))
    p = _bloco(esp, "Protocolo")
    assert _campo(p, "Protocolo").bruto == "135260000000001"
    assert _campo(p, "Chave de acesso").chave.endswith("/protNFe/infProt/chNFe")


def test_cte_e_ilegivel_devolvem_none():
    assert montar_espelho(montar_cte()) is None
    assert montar_espelho(b"<a") is None and montar_espelho(b"") is None


def test_valores_hostis_preservados_no_modelo():
    xml = montar_nfe().replace(b"Produto 1", b"&lt;script&gt;alert(1)&lt;/script&gt;")
    b = _bloco(montar_espelho(xml), "Itens")
    cel = b.tabela[0][b.colunas.index("Descrição")]
    assert cel.bruto == "<script>alert(1)</script>" == cel.exibido


def test_html_espelho_links_e_escape():
    import re
    from validador.espelho import html_espelho
    xml = _completa().replace(b"Produto 1", b"&lt;script&gt;x&lt;/script&gt;")
    h, chaves = html_espelho(montar_espelho(xml))
    assert "<script" not in h
    idx = [int(i) for i, t in re.findall(r'<a href="k:(\d+)"[^>]*>(.*?)</a>', h) if t == "20,00"]
    assert any(chaves[i].endswith("/ICMSTot/vNF") for i in idx)


def test_nota_grande_rapida():
    import time
    from validador.espelho import html_espelho, xml_formatado
    itens = tuple((Decimal("1"), Decimal("1.00"), Decimal("1.00"), "5102") for _ in range(990))
    xml = montar_nfe(itens=itens, v_prod=Decimal("990.00"), v_nf=Decimal("990.00"))
    t0 = time.perf_counter()
    html_espelho(montar_espelho(xml))
    xml_formatado(xml)
    assert time.perf_counter() - t0 < 1.0


def test_final_decimal_nao_finito_e_expoente_enorme_nao_quebram():  # Important 1 e 2
    import time
    for valor in (b"NaN", b"Infinity", b"sNaN", b"1E+50000000", b"1E-999999999"):
        xml = montar_nfe().replace(b"<vNF>20.00</vNF>", b"<vNF>" + valor + b"</vNF>")
        t0 = time.perf_counter()
        esp = montar_espelho(xml)
        assert time.perf_counter() - t0 < 0.5
        vnf = _campo(_bloco(esp, "Totais"), "Valor total da nota")
        assert vnf.exibido == vnf.bruto == valor.decode()


def test_final_itens_limitados_no_html_com_aviso():
    from validador.espelho import html_espelho
    itens = tuple((Decimal("1"), Decimal("1.00"), Decimal("1.00"), "5102") for _ in range(250))
    esp = montar_espelho(montar_nfe(itens=itens, v_prod=Decimal("250.00"), v_nf=Decimal("250.00")))
    h, chaves = html_espelho(esp)
    assert "Mostrando 100 de 250 itens" in h
    assert any(c.endswith("/det[100]/prod/vProd") for c in chaves)
    assert not any("/det[101]/" in c for c in chaves)


def test_html_sem_cores_fixas_e_colunas_sem_quebra():
    import re
    from validador.espelho import html_espelho, xml_formatado
    h, _ = html_espelho(montar_espelho(_completa()))
    hx, _ = xml_formatado(_completa())
    for html in (h, hx):
        assert "bgcolor" not in html and not re.search(r"color:\s*#", html)
    cab = re.findall(r"<th([^>]*)>([^<]*)</th>", h)
    desc = next(a for a, t in cab if t == "Descrição")
    assert "nowrap" not in desc and 'width="' in desc
    assert all('width="' not in a for a, t in cab if t in ("Código", "NCM", "Vl. total"))
    assert re.search(r'<td style="white-space:nowrap">(<a [^>]*>)?20,00', h)

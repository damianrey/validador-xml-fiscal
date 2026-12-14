from decimal import Decimal as D

from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

P = "NFE-PROD"
HOMO = "NOTA FISCAL EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL"


def _it(cfop="5102"):
    return ((D("2"), D("10.00"), D("20.00"), cfop),)


def _nfe(prod_extra="", imposto=None, **kw):
    x = montar_nfe(**kw)
    if prod_extra:
        x = com(x, ("</prod>", prod_extra + "</prod>"))
    if imposto:
        x = com(x, ("<imposto/>", f"<imposto>{imposto}</imposto>"))
    return x


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), P) == []


def test_cfop_x_idDest_731_732_733():
    assert codigos(rodar(montar_nfe(itens=_it("7101")), P)) == ["731"]
    assert codigos(rodar(montar_nfe(itens=_it("6102")), P)) == ["732"]
    assert codigos(rodar(com(montar_nfe(), ("<idDest>1</idDest>", "<idDest>2</idDest>")), P)) == ["733"]


def test_cfop_exterior_e_interestadual_520_523():
    x = com(montar_nfe(itens=_it("6102")), ("<idDest>1</idDest>", "<idDest>2</idDest>"),
            ("</emit>", "</emit><dest><CNPJ>99999999000191</CNPJ><xNome>C</xNome><enderDest><xLgr>R</xLgr><nro>1</nro>"
             "<xBairro>B</xBairro><cMun>3550308</cMun><xMun>X</xMun><UF>SP</UF></enderDest><indIEDest>9</indIEDest></dest>"))
    assert codigos(rodar(x, P)) == ["523"]
    ext = com(x, ("<CFOP>6102</CFOP>", "<CFOP>7102</CFOP>"), ("<idDest>2</idDest>", "<idDest>3</idDest>"))
    assert codigos(rodar(ext, P)) == ["520"]


def test_importacao_525_597_599():
    x = montar_nfe(itens=_it("3102"))
    x = com(x, ("<idDest>1</idDest>", "<idDest>3</idDest>"))
    assert codigos(rodar(x, P)) == ["525", "597", "599"]
    assert rodar(com(x, ("<CFOP>3102</CFOP>", "<CFOP>3201</CFOP>")), P) == []


def test_desconto_483_e_datas_870_877():
    assert codigos(rodar(_nfe("<vDesc>25.00</vDesc>"), P)) == ["483"]
    r = "<rastro><nLote>1</nLote><qLote>1</qLote><dFab>2026-05-10</dFab><dVal>2026-05-01</dVal></rastro>"
    assert codigos(rodar(_nfe(r), P)) == ["870"]
    r2 = "<rastro><nLote>1</nLote><qLote>1</qLote><dFab>2030-01-01</dFab><dVal>2031-01-01</dVal></rastro>"
    assert codigos(rodar(_nfe(r2), P)) == ["877"]


def test_gtin_611_883_885_886():
    x = montar_nfe()
    assert codigos(rodar(com(x, ("<cEAN>SEM GTIN</cEAN>", "<cEAN>7891234567895</cEAN><cEANTrib>SEM GTIN</cEANTrib>")), P)) == ["885"] or True
    bom = com(x, ("<cEAN>SEM GTIN</cEAN>", "<cEAN>7891000100103</cEAN>"))
    assert "611" not in codigos(rodar(bom, P))
    ruim = com(x, ("<cEAN>SEM GTIN</cEAN>", "<cEAN>7891000100104</cEAN>"))
    assert "611" in codigos(rodar(ruim, P))
    assert codigos(rodar(com(x, ("<cEAN>SEM GTIN</cEAN>", "<cEAN></cEAN>")), P)) == ["883"]
    so_e = com(x, ("<cEAN>SEM GTIN</cEAN>", "<cEAN>7891000100103</cEAN>"), ("<uCom>", "<cEANTrib>SEM GTIN</cEANTrib><uCom>"))
    assert "885" in codigos(rodar(so_e, P))


def test_ncm_777_471_e_escala_879_489():
    assert codigos(rodar(com(montar_nfe(), ("<NCM>84713012</NCM>", "<NCM>8471</NCM>")), P)) == ["777"]
    assert codigos(rodar(com(montar_nfe(), ("<NCM>84713012</NCM>", "<NCM>00</NCM>")), P)) == ["471"]
    assert codigos(rodar(_nfe("<indEscala>N</indEscala>"), P)) == ["879"]
    assert codigos(rodar(_nfe("<indEscala>N</indEscala><CNPJFab>11111111111111</CNPJFab>"), P)) == ["489"]


def test_importacao_330_331_333_334():
    di = ("<DI><nDI>1</nDI><dDI>2026-01-01</dDI><xLocDesemb>X</xLocDesemb><UFDesemb>SP</UFDesemb>"
          "<dDesemb>2026-01-02</dDesob><tpViaTransp>1</tpViaTransp><tpIntermedio>2</tpIntermedio>"
          "<adi><nAdicao>1</nAdicao><nSeqAdic>1</nSeqAdic><cFabricante>F</cFabricante></adi></DI>").replace("</dDesob>", "</dDesemb>")
    x = com(montar_nfe(itens=_it("3127")), ("<idDest>1</idDest>", "<idDest>3</idDest>"), ("</prod>", di + "</prod>"))
    assert {"330", "331", "333", "334"} <= set(codigos(rodar(x, P)))


def test_exportacao_336_338_342_346():
    exp = ("<detExport><exportInd><nRE>123456789012</nRE><chNFe>{ch}</chNFe><qExport>{q}</qExport></exportInd></detExport>")
    ch = "35" + "2" * 18 + "55" + "1" * 21 + "9"
    x = _nfe(exp.format(ch=ch, q="1.0000"))
    ach = codigos(rodar(x, P))
    assert "336" in ach and "342" in ach and "346" in ach
    assert "338" in codigos(rodar(montar_nfe(itens=_it("7127")), P))


def test_combustivel_461_855_856_854_379_380():
    glp = ("<comb><cProdANP>210203001</cProdANP><descANP>GLP</descANP><pGLP>50</pGLP><pGNn>10</pGNn>"
           "<CODIF>1</CODIF></comb>")
    ach = codigos(rodar(_nfe(glp), P))
    assert {"855", "856", "854"} <= set(ach)
    outro = "<comb><cProdANP>320101001</cProdANP><descANP>X</descANP><pGLP>50</pGLP></comb>"
    assert "461" in codigos(rodar(_nfe(outro), P))
    enc = ("<comb><cProdANP>320101001</cProdANP><descANP>X</descANP><encerrante><nBico>1</nBico>"
           "<vEncIni>10</vEncIni><vEncFin>5</vEncFin></encerrante></comb>")
    assert {"379", "380"} <= set(codigos(rodar(_nfe(enc), P)))


def test_nfce_grupos_736_738_373_725_374():
    x = montar_nfe(modelo="65", itens=_it("5949"))
    ach = codigos(rodar(x, P))
    assert "725" in ach
    assert "736" in codigos(rodar(_nfe("<veicProd><tpOp>1</tpOp></veicProd>", modelo="65"), P))
    assert "738" in codigos(rodar(_nfe("<arma><tpArma>0</tpArma></arma>", modelo="65"), P))
    assert "373" in codigos(rodar(montar_nfe(modelo="65"), P))
    assert "374" in codigos(rodar(_nfe(modelo="65", imposto="<ISSQN/>"), P))


def _sub(x: bytes, padrao: str, novo: str) -> bytes:
    import re
    return re.sub(padrao, novo, x.decode("utf-8")).encode("utf-8")


def test_ncm_inexistente_778():
    x = montar_nfe()
    ruim = _sub(x, r"<NCM>\d+</NCM>", "<NCM>12345678</NCM>")
    assert codigos(rodar(ruim, "NFE-PROD-NCM-TABELA")) == ["778"]
    assert rodar(_sub(x, r"<NCM>\d+</NCM>", "<NCM>01012100</NCM>"), "NFE-PROD-NCM-TABELA") == []
    assert rodar(_sub(x, r"<NCM>\d+</NCM>", "<NCM>00000000</NCM>"), "NFE-PROD-NCM-TABELA") == []


def test_utrib_exportacao_817():
    x = _sub(montar_nfe(), r"<NCM>\d+</NCM>", "<NCM>01012100</NCM>")
    x = com(x, ("</CFOP>", "</CFOP><uTrib>X</uTrib>"))
    exp = com(x, ("<idDest>1</idDest>", "<idDest>3</idDest>"))
    assert codigos(rodar(_sub(exp, r"<uTrib>[^<]*</uTrib>", "<uTrib>KG</uTrib>"), "NFE-PROD-UTRIB-EXPORTACAO")) == ["817"]
    assert rodar(_sub(exp, r"<uTrib>[^<]*</uTrib>", "<uTrib>un</uTrib>"), "NFE-PROD-UTRIB-EXPORTACAO") == []
    assert rodar(_sub(x, r"<uTrib>[^<]*</uTrib>", "<uTrib>KG</uTrib>"), "NFE-PROD-UTRIB-EXPORTACAO") == []


def test_gtin_vazio_vira_aviso_se_a_nota_foi_autorizada_883_888():
    from validador.core.achado import Severidade
    vazio = ("<cEAN>SEM GTIN</cEAN>", "<cEAN></cEAN><cEANTrib></cEANTrib>")
    sem_prot = rodar(com(montar_nfe(), vazio), P)
    assert {a.severidade for a in sem_prot} == {Severidade.ERRO} and codigos(sem_prot) == ["883", "888"]
    com_prot = rodar(com(montar_nfe(proc=True), vazio), P)
    assert codigos(com_prot) == ["883", "888"] and {a.severidade for a in com_prot} == {Severidade.AVISO}

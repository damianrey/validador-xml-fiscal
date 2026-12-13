from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

PART = "NFE-PART"
CNPJ_OK, CPF_OK = "11222333000181", "52998224725"
HOMO = "NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL"


def _dest(corpo, nome=HOMO, ind="1", ie="<IE>123456789</IE>", uf="SP", cmun="3550308", pais="1058"):
    return (f"<dest>{corpo}<xNome>{nome}</xNome><enderDest><xLgr>Rua</xLgr><nro>1</nro><xBairro>B</xBairro>"
            f"<cMun>{cmun}</cMun><xMun>X</xMun><UF>{uf}</UF><CEP>01001000</CEP><cPais>{pais}</cPais></enderDest>"
            f"<indIEDest>{ind}</indIEDest>{ie}</dest>")


def _nfe(dest=None, **kw):
    x = montar_nfe(**kw)
    return com(x, ("</emit>", "</emit>" + dest)) if dest else x


OK = _dest(f"<CNPJ>99999999000191</CNPJ>")


def test_padrao_sem_achados():
    assert rodar(_nfe(), PART) == []
    assert rodar(_nfe(OK), PART) == []


def test_emitente_cpf_e_serie_401_495_337():
    cpf = com(montar_nfe(), (f"<CNPJ>{CNPJ_OK}</CNPJ>", "<CPF>12345678900</CPF>"))
    assert set(codigos(rodar(cpf, PART))) == {"401", "495"}
    ok = com(montar_nfe(serie="890"), (f"<CNPJ>{CNPJ_OK}</CNPJ>", f"<CPF>{CPF_OK}</CPF>"))
    assert rodar(ok, PART) == []
    nfce = com(montar_nfe(modelo="65"), (f"<CNPJ>{CNPJ_OK}</CNPJ>", f"<CPF>{CPF_OK}</CPF>"))
    assert "337" in codigos(rodar(nfce, PART))


def test_emitente_serie_503_ie_229_554_iest_363_347_718():
    assert codigos(rodar(montar_nfe(serie="950"), PART)) == ["503"]
    assert codigos(rodar(com(montar_nfe(), ("<IE>111111111111</IE>", "<IE>000000000</IE>")), PART)) == ["229"]
    assert codigos(rodar(com(montar_nfe(), ("<IE>111111111111</IE>", "<IE>ISENTO</IE>")), PART)) == ["554"]
    iest = com(montar_nfe(), ("</IE>", "</IE><IEST>111111111111</IEST>"))
    assert set(codigos(rodar(iest, PART))) == {"363", "347"}
    nfce = com(montar_nfe(modelo="65"), ("</IE>", "</IE><IEST>999</IEST>"))
    assert codigos(rodar(nfce, PART)) == ["718"]


def test_avulsa_369_403():
    assert codigos(rodar(com(montar_nfe(), ("<procEmi>0</procEmi>", "<procEmi>1</procEmi>")), PART)) == ["369"]
    assert codigos(rodar(com(montar_nfe(), ("</emit>", "</emit><avulsa><CNPJ>1</CNPJ></avulsa>")), PART)) == ["403"]


def test_destinatario_documentos_208_237_220_372_925():
    assert codigos(rodar(_nfe(_dest("<CNPJ>11111111111111</CNPJ>")), PART)) == ["208"]
    assert codigos(rodar(_nfe(_dest("<CPF>11111111111</CPF>")), PART)) == ["237"]
    mesmo = com(_nfe(_dest(f"<CNPJ>{CNPJ_OK}</CNPJ>"), modelo="65"), ("<tpAmb>2</tpAmb>", "<tpAmb>1</tpAmb>"))
    assert "220" in codigos(rodar(mesmo, PART))
    est = _dest("<idEstrangeiro>ab#1</idEstrangeiro>", ind="9", ie="<IE>12</IE>", uf="EX", cmun="9999999", pais="249")
    assert {"372", "925"} <= set(codigos(rodar(com(_nfe(est), ("<idDest>1</idDest>", "<idDest>3</idDest>")), PART)))


def test_destinatario_endereco_274_275_509_727_510_511_926():
    assert codigos(rodar(_nfe(_dest(f"<CNPJ>99999999000191</CNPJ>", cmun="3550309")), PART)) == ["274"]
    assert codigos(rodar(_nfe(_dest(f"<CNPJ>99999999000191</CNPJ>", cmun="3304557")), PART)) == ["275"]
    ex = _dest("<idEstrangeiro></idEstrangeiro>", ind="9", ie="", uf="EX", cmun="3550308", pais="1058")
    ach = codigos(rodar(com(_nfe(ex), ("<idDest>1</idDest>", "<idDest>3</idDest>")), PART))
    assert {"509", "510", "926"} <= set(ach)
    ext = _dest("<CNPJ>99999999000191</CNPJ>", pais="249")
    assert codigos(rodar(_nfe(ext), PART)) == ["511"]
    uf_ok = _dest("<idEstrangeiro>X1</idEstrangeiro>", ind="9", ie="", uf="SP", pais="249")
    assert "727" in codigos(rodar(com(_nfe(uf_ok), ("<idDest>1</idDest>", "<idDest>3</idDest>")), PART))


def test_destinatario_indicadores_728_791_792_790_696_772_773():
    assert codigos(rodar(_nfe(_dest("<CNPJ>99999999000191</CNPJ>", ie="")), PART)) == ["728"]
    assert codigos(rodar(_nfe(_dest("<CNPJ>99999999000191</CNPJ>", ind="2")), PART)) == ["791"]
    nc = _dest("<CNPJ>99999999000191</CNPJ>", ind="9", ie="")
    assert codigos(rodar(com(_nfe(nc), ("<indFinal>1</indFinal>", "<indFinal>0</indFinal>")), PART)) == ["696"]
    interna = com(_nfe(_dest("<CNPJ>99999999000191</CNPJ>", uf="RJ", cmun="3304557")), ("<indFinal>1</indFinal>", "<indFinal>0</indFinal>"))
    assert codigos(rodar(interna, PART)) == ["773"]
    inter = com(_nfe(OK), ("<idDest>1</idDest>", "<idDest>2</idDest>"))
    assert codigos(rodar(inter, PART)) == ["772"]


def test_homologacao_exige_literal_no_nome_598():
    assert codigos(rodar(_nfe(_dest("<CNPJ>99999999000191</CNPJ>", nome="Cliente Real")), PART)) == ["598"]


def test_nfce_destinatario_789_729_730_787_788():
    nfce = lambda d, **k: _nfe(d, modelo="65", **k)  # noqa: E731
    assert "789" in codigos(rodar(nfce(_dest("<CNPJ>99999999000191</CNPJ>", ind="1")), PART))
    assert "787" in codigos(rodar(com(nfce(None), ("<indPres>1</indPres>", "<indPres>4</indPres>")), PART))
    sem_end = com(nfce(_dest("<CNPJ>99999999000191</CNPJ>", ind="9", ie="")), ("<indPres>1</indPres>", "<indPres>4</indPres>"))
    assert "788" not in codigos(rodar(sem_end, PART))  # endereço presente
    isuf = com(nfce(_dest("<CNPJ>99999999000191</CNPJ>", ind="9", ie="")), ("</enderDest>", "</enderDest>"), ("<indIEDest>9</indIEDest>", "<indIEDest>9</indIEDest><ISUF>123456789</ISUF>"))
    assert "730" in codigos(rodar(isuf, PART))


def test_locais_e_autxml():
    loc = ("<{t}><CNPJ>11111111111111</CNPJ><xLgr>R</xLgr><nro>1</nro><xBairro>B</xBairro><cMun>3550309</cMun>"
           "<xMun>X</xMun><UF>SP</UF></{t}>")
    x = com(montar_nfe(), ("</emit>", "</emit>" + loc.format(t="retirada") + loc.format(t="entrega")))
    assert set(codigos(rodar(x, PART))) == {"512", "276", "514", "278"}
    aut = com(_nfe(OK), ("</dest>", "</dest><autXML><CNPJ>11111111111111</CNPJ></autXML>"
                         "<autXML><CNPJ>99999999000191</CNPJ></autXML><autXML><CPF>11111111111</CPF></autXML>"))
    assert set(codigos(rodar(aut, PART))) == {"323", "324", "325"}

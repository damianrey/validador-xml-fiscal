from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

IDS = ("NFE-TRANSP", "NFE-COBR", "NFE-PAG", "NFE-REF", "NFE-EXPORTA", "NFE-GRUPOS", "NFE-RESPTEC")


def _antes_total(x, trecho):
    return com(x, ("<total>", trecho + "<total>"))


def _depois_total(x, trecho):
    return com(x, ("</total>", "</total>" + trecho))


def _ide_mais(x, trecho):
    return com(x, ("</ide>", trecho + "</ide>"))


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *IDS) == []


def test_transportador_542_543_559_868():
    t = "<transp><modFrete>0</modFrete><transporta><CNPJ>11111111111111</CNPJ><CPF>11111111111</CPF><IE>123</IE></transporta>{v}</transp>"
    x = _depois_total(montar_nfe(), t.format(v=""))
    assert set(codigos(rodar(x, *IDS))) == {"542", "543", "559"}
    inter = com(_depois_total(montar_nfe(), "<transp><modFrete>0</modFrete><veicTransp><placa>ABC1234</placa><UF>SP</UF></veicTransp></transp>"),
                ("<idDest>1</idDest>", "<idDest>2</idDest>"))
    assert codigos(rodar(inter, *IDS)) == ["868"]


def test_transporte_nfce():
    t = ("<transp><modFrete>0</modFrete><transporta><xNome>X</xNome></transporta><veicTransp><placa>A</placa><UF>SP</UF></veicTransp>"
         "<vagao>1</vagao><balsa>1</balsa></transp>")
    x = _depois_total(montar_nfe(modelo="65"), t)
    assert set(codigos(rodar(x, *IDS))) == {"753", "754", "756", "758", "759"}
    dom = com(_depois_total(montar_nfe(modelo="65"), "<transp><modFrete>9</modFrete></transp>"),
              ("<indPres>1</indPres>", "<indPres>4</indPres>"))
    assert codigos(rodar(dom, *IDS)) == ["786"]


def test_cobranca():
    cobr = ("<cobr><fat><nFat>1</nFat><vOrig>100.00</vOrig><vDesc>10.00</vDesc><vLiq>90.00</vLiq></fat>"
            "<dup><nDup>001</nDup><dVenc>2026-12-10</dVenc><vDup>40.00</vDup></dup>"
            "<dup><nDup>002</nDup><dVenc>2026-12-20</dVenc><vDup>50.00</vDup></dup></cobr>")
    assert rodar(_depois_total(montar_nfe(), cobr), *IDS) == []
    ruim = ("<cobr><fat><nFat>1</nFat><vOrig>100.00</vOrig><vDesc>110.00</vDesc><vLiq>50.00</vLiq></fat>"
            "<dup><nDup>002</nDup><dVenc>2026-11-01</dVenc><vDup>40.00</vDup></dup>"
            "<dup><nDup>003</nDup><dVenc>2026-10-01</dVenc><vDup>50.00</vDup></dup></cobr>")
    assert set(codigos(rodar(_depois_total(montar_nfe(), ruim), *IDS))) == {"901", "902", "851", "852", "850", "900"}
    uma = "<cobr><fat><nFat>1</nFat><vOrig>10.00</vOrig><vLiq>10.00</vLiq></fat><dup><nDup>001</nDup><dVenc>2026-12-10</dVenc><vDup>10.00</vDup></dup></cobr>"
    assert codigos(rodar(_depois_total(montar_nfe(), uma), *IDS)) == ["853"]
    a_prazo = _depois_total(montar_nfe(), uma + "<pag><detPag><indPag>1</indPag><tPag>15</tPag><vPag>10.00</vPag></detPag></pag>")
    assert "853" not in codigos(rodar(a_prazo, *IDS))  # nota real autorizada: 1 parcela a prazo é válida
    sem_fat = "<cobr><dup><nDup>001</nDup><dVenc>2026-12-10</dVenc><vDup>1</vDup></dup><dup><nDup>002</nDup><dVenc>2026-12-11</dVenc><vDup>1</vDup></dup></cobr>"
    assert "905" in codigos(rodar(_depois_total(montar_nfe(), sem_fat), *IDS))
    assert "760" in codigos(rodar(_depois_total(montar_nfe(modelo="65"), uma), *IDS))


def _pag(det, troco=""):
    return f"<pag>{det}{troco}</pag>"


def _det(tp="01", v="20.00", extra=""):
    return f"<detPag><tPag>{tp}</tPag><vPag>{v}</vPag>{extra}</detPag>"


def test_pagamento_ok_e_troco():
    assert rodar(_depois_total(montar_nfe(), _pag(_det())), *IDS) == []
    assert codigos(rodar(_depois_total(montar_nfe(), _pag(_det(v="30.00"))), *IDS)) == ["866"]
    assert codigos(rodar(_depois_total(montar_nfe(), _pag(_det(v="30.00"), "<vTroco>5.00</vTroco>")), *IDS)) == ["869"]
    assert rodar(_depois_total(montar_nfe(), _pag(_det(v="30.00"), "<vTroco>10.00</vTroco>")), *IDS) == []


def test_pagamento_nfce_865_391_436_857_899_904():
    nf = lambda p: _depois_total(montar_nfe(modelo="65"), p)  # noqa: E731
    assert codigos(rodar(nf(_pag(_det(v="10.00"))), *IDS)) == ["865"]
    assert "391" in codigos(rodar(nf(_pag(_det(tp="03"))), *IDS))
    assert "436" in codigos(rodar(nf(_pag(_det(tp="99"))), *IDS))
    assert "857" in codigos(rodar(nf(_pag(_det(tp="14"))), *IDS))
    assert {"899", "904"} <= set(codigos(rodar(nf(_pag(_det(tp="90", v="5.00"))), *IDS)))


def test_pagamento_437_871():
    card = "<card><tpIntegra>1</tpIntegra><CNPJ>11111111111111</CNPJ></card>"
    assert codigos(rodar(_depois_total(montar_nfe(), _pag(_det(tp="03", extra=card))), *IDS)) == ["437"]
    fin = com(_depois_total(montar_nfe(), _pag(_det())), ("<finNFe>1</finNFe>", "<finNFe>4</finNFe>"))
    assert "871" in codigos(rodar(fin, *IDS))


def test_referenciados():
    ch = lambda uf="35", aa="26", mod="55", serie="001", n="000000123": uf + aa + "05" + "11222333000181" + mod + serie + n + "1" + "12345678" + "0"  # noqa: E731
    ref = lambda c: _ide_mais(montar_nfe(), f"<NFref><refNFe>{c}</refNFe></NFref>")  # noqa: E731
    a = codigos(rodar(ref(ch()), *IDS))
    assert "547" in a and "316" not in a  # DV quase certamente inválido
    assert "524" in codigos(rodar(ref(ch(aa="99")), *IDS))
    assert "679" in codigos(rodar(ref(ch(mod="57")), *IDS))
    assert "683" in codigos(rodar(ref(ch(n="000000000")), *IDS))
    assert "522" in codigos(rodar(ref(ch(uf="98")), *IDS))
    assert "552" in codigos(rodar(ref(ch().replace("11222333000181", "11111111111111")), *IDS))
    nf = "<NFref><refNF><cUF>35</cUF><AAMM>0501</AAMM><CNPJ>11111111111111</CNPJ><mod>01</mod><serie>1</serie><nNF>1</nNF></refNF></NFref>"
    assert set(codigos(rodar(_ide_mais(montar_nfe(), nf), *IDS))) == {"548", "317"}
    p = "<NFref><refNFP><cUF>35</cUF><AAMM>2601</AAMM><CNPJ>11111111111111</CNPJ><CPF>11111111111</CPF><IE>1</IE><mod>04</mod><serie>1</serie><nNF>1</nNF></refNFP></NFref>"
    assert {"549", "550"} <= set(codigos(rodar(_ide_mais(montar_nfe(), p), *IDS)))
    assert codigos(rodar(com(montar_nfe(), ("<indPres>1</indPres>", "<indPres>5</indPres>")), *IDS)) == ["864"]
    assert "708" in codigos(rodar(_ide_mais(montar_nfe(modelo="65"), f"<NFref><refNFe>{ch()}</refNFe></NFref>"), *IDS))


def test_exporta_355_356_814_nfce_grupos_762_763_resptec_973():
    ext = com(montar_nfe(), ("<idDest>1</idDest>", "<idDest>3</idDest>"))
    assert codigos(rodar(ext, *IDS)) == ["355"]
    exp = "<exporta><UFSaidaPais>SP</UFSaidaPais><xLocExporta>Santos</xLocExporta></exporta>"
    assert codigos(rodar(_depois_total(montar_nfe(), exp), *IDS)) == ["356"]
    assert codigos(rodar(_depois_total(montar_nfe(modelo="65"), exp), *IDS)) == ["814"]
    assert set(codigos(rodar(_depois_total(montar_nfe(modelo="65"), "<compra><xPed>1</xPed></compra><cana><safra>2026</safra></cana>"), *IDS))) == {"762", "763"}
    rt = "<infRespTec><CNPJ>11111111111111</CNPJ><xContato>A</xContato><email>a@b.c</email><fone>11999999999</fone></infRespTec>"
    assert codigos(rodar(_depois_total(montar_nfe(), rt), *IDS)) == ["973"]


def _com_pag(vnftot: str | None, vpag: str, vtroco: str = ""):
    x = montar_nfe()  # vNF = 20.00
    if vnftot:
        x = com(x, ("</total>", f"<vNFTot>{vnftot}</vNFTot></total>"))
    pag = f"<pag><detPag><tPag>01</tPag><vPag>{vpag}</vPag></detPag>{vtroco}</pag>"
    return com(x, ("</total>", "</total>" + pag))


def test_pagamento_com_vnftot_compara_com_vnftot_866_869():
    # sem vNFTot: comportamento antigo (compara com vNF)
    assert codigos(rodar(_com_pag(None, "25.00"), "NFE-PAG")) == ["866"]
    # com vNFTot (RTC): vPag = vNFTot não é excesso de pagamento
    assert rodar(_com_pag("25.00", "25.00"), "NFE-PAG") == []
    assert codigos(rodar(_com_pag("25.00", "30.00"), "NFE-PAG")) == ["866"]
    assert rodar(_com_pag("25.00", "30.00", "<vTroco>5.00</vTroco>"), "NFE-PAG") == []
    assert codigos(rodar(_com_pag("25.00", "30.00", "<vTroco>4.00</vTroco>"), "NFE-PAG")) == ["869"]

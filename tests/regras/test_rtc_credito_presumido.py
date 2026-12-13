from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

CP, ZFM, GR = "NFE-RTC-CREDPRES", "NFE-RTC-ZFM", "NFE-RTC-GRUPOS-INDICADOR"
D27 = "2027-02-10T10:00:00-03:00"
G = "<gIBSCBS><vBC>20.00</vBC></gIBSCBS>"
IBS = "<gIBSCredPres><pCredPres>1</pCredPres><vCredPres>1.00</vCredPres></gIBSCredPres>"
CBS = "<gCBSCredPres><pCredPres>1</pCredPres><vCredPres>1.00</vCredPres></gCBSCredPres>"


def _nfe(ibscbs: str, extra_prod: str = "", **kw) -> bytes:
    x = montar_nfe(dh_emi=D27, **kw)
    x = com(x, ("<imposto/>", f"<imposto><IBSCBS>{ibscbs}</IBSCBS></imposto>"))
    return com(x, ("</CFOP>", "</CFOP>" + extra_prod)) if extra_prod else x


DECL = "<xDecPag>Declaro</xDecPag>"


def _cp(cc: str, classe: str, grupos: str, extra_prod: str = "", decl: str = DECL) -> bytes:
    return _nfe(f"<CST>000</CST><cClassTrib>{classe}</cClassTrib>" + G +
                f"<gCredPresOper><vBCCredPres>20.00</vBCCredPres><cCredPres>{cc}</cCredPres>{decl}{grupos}</gCredPresOper>",
                extra_prod)


def test_credito_presumido_valido_sem_achados():
    # 01: apropria via evento (não via NF) -> 1368; 04 via NF, exige IBS e CBS, bem móvel usado
    x = _cp("04", "000001", IBS + CBS, "<indBemMovelUsado>1</indBemMovelUsado>")
    assert codigos(rodar(x, CP)) == []


def test_ccredpres_inexistente_e_nao_permitido_na_nf_1055_1368():
    assert codigos(rodar(_cp("99", "000001", ""), CP)) == ["1055"]
    assert "1368" in codigos(rodar(_cp("01", "410014", IBS + CBS), CP))


def test_classificacao_x_ccredpres_1322_e_bem_usado_1323():
    assert "1322" in codigos(rodar(_cp("04", "410016", IBS + CBS, "<indBemMovelUsado>1</indBemMovelUsado>"), CP))
    assert "1322" not in codigos(rodar(_cp("04", "000001", IBS + CBS, "<indBemMovelUsado>1</indBemMovelUsado>"), CP))
    assert "1323" in codigos(rodar(_cp("04", "000001", IBS + CBS), CP))


def test_grupos_ibs_cbs_conforme_indicadores():
    # 05: IBS não permite (ind_gIBSCredPres=0) e CBS exige
    assert codigos(rodar(_cp("05", "000001", "", decl=""), CP)) == ["1058"]
    assert codigos(rodar(_cp("05", "000001", CBS + IBS, decl=""), CP)) == ["1053"]
    # 08 não via NF; usar 04 para checar IBS/CBS exigidos
    x = _cp("04", "000001", "", "<indBemMovelUsado>1</indBemMovelUsado>")
    assert codigos(rodar(x, CP)) == ["1054", "1058"]


def test_valor_acima_de_vprod_e_condicao_suspensiva():
    alto = "<gIBSCredPres><pCredPres>1</pCredPres><vCredPres>999.00</vCredPres></gIBSCredPres>"
    x = _cp("04", "000001", alto + CBS, "<indBemMovelUsado>1</indBemMovelUsado>")
    assert codigos(rodar(x, CP)) == ["1107"]
    sus = "<gIBSCredPres><pCredPres>1</pCredPres><vCredPresCondSus>1.00</vCredPresCondSus></gIBSCredPres>"
    x2 = _cp("04", "000001", sus + CBS, "<indBemMovelUsado>1</indBemMovelUsado>")
    assert codigos(rodar(x2, CP)) == ["1056"]


def test_declaracao_de_pagamento_ao_fornecedor_1324_1325():
    ex = "<indBemMovelUsado>1</indBemMovelUsado>"
    assert codigos(rodar(_cp("04", "000001", IBS + CBS, ex, decl=""), CP)) == ["1325"]   # 04: indDecPag=1
    assert codigos(rodar(_cp("05", "000001", CBS, decl=DECL), CP)) == ["1324"]           # 05: indDecPag=0


def test_nfce_nao_permite_credito_presumido_1049():
    x = montar_nfe(dh_emi=D27, modelo="65")
    x = com(x, ("<imposto/>", "<imposto><IBSCBS><CST>000</CST><gCredPresOper><cCredPres>04</cCredPres></gCredPresOper></IBSCBS></imposto>"))
    assert codigos(rodar(x, CP)) == ["1049"]


def test_zfm_1158_1159_1160():
    z = "<gCredPresIBSZFM><competApur>2026-11</competApur><tpCredPresIBSZFM>1</tpCredPresIBSZFM></gCredPresIBSZFM>"
    base = "<CST>810</CST><cClassTrib>810001</cClassTrib>" + z
    x = _nfe(base)
    assert codigos(rodar(x, ZFM)) == ["1158"]
    cred = com(x, ("<finNFe>1</finNFe>", "<finNFe>5</finNFe><tpNFCredito>02</tpNFCredito>"))
    assert rodar(cred, ZFM) == []
    sem = com(_nfe("<CST>810</CST><cClassTrib>810001</cClassTrib>"), ("<finNFe>1</finNFe>", "<finNFe>5</finNFe><tpNFCredito>02</tpNFCredito>"))
    assert codigos(rodar(sem, ZFM)) == ["1159"]
    futuro = com(cred, ("2026-11</competApur>", "2099-01</competApur>"))
    assert codigos(rodar(futuro, ZFM)) == ["1160"]


def test_ajuste_estorno_e_transferencia_de_credito():
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G + "<gAjusteCompet/>"), GR)) == ["1169"]
    assert "1170" in codigos(rodar(_nfe("<CST>811</CST><cClassTrib>811001</cClassTrib>"), GR))
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G + "<gEstornoCred/>"), GR)) == ["1172"]
    tr = _nfe("<CST>800</CST><cClassTrib>800001</cClassTrib><gTransfCred><competApur>2026-11</competApur><vIBS>0</vIBS><vCBS>0</vCBS></gTransfCred>")
    assert codigos(rodar(tr, GR)) == ["1129", "1133", "1168"]

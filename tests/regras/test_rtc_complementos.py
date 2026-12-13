from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

D27 = "2027-02-10T10:00:00-03:00"


def _com_prod(x: bytes, extra: str) -> bytes:
    return com(x, ("</CFOP>", "</CFOP>" + extra))


def test_valor_liquido_1279_1282_1283():
    ok = _com_prod(montar_nfe(dh_emi=D27), "<qCom>2.0000</qCom><vUnComLiq>9.0000</vUnComLiq><vProdLiq>18.00</vProdLiq>")
    ok = com(ok, ("</total>", "<vProdLiqTot>18.00</vProdLiqTot></total>"))
    assert rodar(ok, "NFE-RTC-VLIQ") == []
    ruim = com(ok, ("<vProdLiq>18.00</vProdLiq>", "<vProdLiq>17.00</vProdLiq>"))
    assert codigos(rodar(ruim, "NFE-RTC-VLIQ")) == ["1279", "1283"]
    sem_total = _com_prod(montar_nfe(dh_emi=D27), "<vProdLiq>18.00</vProdLiq>")
    assert codigos(rodar(sem_total, "NFE-RTC-VLIQ")) == ["1282"]


def test_total_de_estorno_1176_1177():
    x = com(montar_nfe(dh_emi=D27), ("<imposto/>", "<imposto><IBSCBS><gEstornoCred><vIBSEstCred>5.00</vIBSEstCred>"
                                     "<vCBSEstCred>3.00</vCBSEstCred></gEstornoCred></IBSCBS></imposto>"),
            ("</total>", "<IBSCBSTot><gEstornoCred><vIBSEstCred>5.00</vIBSEstCred><vCBSEstCred>3.00</vCBSEstCred></gEstornoCred></IBSCBSTot></total>"))
    assert rodar(x, "NFE-RTC-ESTORNO-TOTAL") == []
    ruim = com(x, ("<vIBSEstCred>5.00</vIBSEstCred><vCBSEstCred>3.00</vCBSEstCred></gEstornoCred></IBSCBSTot>",
                   "<vIBSEstCred>9.00</vIBSEstCred><vCBSEstCred>1.00</vCBSEstCred></gEstornoCred></IBSCBSTot>"))
    assert codigos(rodar(ruim, "NFE-RTC-ESTORNO-TOTAL")) == ["1176", "1177"]


def test_grupos_proibidos_na_nfce_1006_1280():
    x = montar_nfe(dh_emi=D27, modelo="65")
    x = com(x, ("</ide>", "<gCompraGov><tpEnteGov>1</tpEnteGov><pRedutor>0</pRedutor></gCompraGov></ide>"),
            ("<imposto/>", "<imposto><ICMS><ICMSPrevistoPagtoAntecip/></ICMS></imposto>"))
    assert codigos(rodar(x, "NFE-RTC-NFCE-GRUPOS")) == ["1006", "1280"]


def test_tipo_de_credito_presumido_zfm_repetido_1136():
    item = "<imposto><IBSCBS><gCredPresIBSZFM><tpCredPresIBSZFM>1</tpCredPresIBSZFM></gCredPresIBSZFM></IBSCBS></imposto>"
    x = montar_nfe(dh_emi=D27, itens=((1, 1, 1, "5102"), (1, 1, 1, "5102")))
    x = x.replace(b"<imposto/>", item.encode())
    assert codigos(rodar(x, "NFE-RTC-ZFM-TIPO")) == ["1136"]
    assert rodar(x.replace(b"<tpCredPresIBSZFM>1</tpCredPresIBSZFM></gCredPresIBSZFM></IBSCBS></imposto></det><det", b"<tpCredPresIBSZFM>2</tpCredPresIBSZFM></gCredPresIBSZFM></IBSCBS></imposto></det><det"), "NFE-RTC-ZFM-TIPO") == []


def _imp(inner: str) -> str:
    return f"<imposto><IBSCBS><CST>000</CST><cClassTrib>000001</cClassTrib><gIBSCBS><vBC>100.00</vBC>{inner}</gIBSCBS></IBSCBS></imposto>"


def test_valores_do_tributo_regular_1040_1051_1068():
    ok = ("<gTribRegular><CSTReg>000</CSTReg><cClassTribReg>000001</cClassTribReg><pAliqEfetRegIBSUF>10</pAliqEfetRegIBSUF>"
          "<vTribRegIBSUF>10.00</vTribRegIBSUF><pAliqEfetRegIBSMun>5</pAliqEfetRegIBSMun><vTribRegIBSMun>5.00</vTribRegIBSMun>"
          "<pAliqEfetRegCBS>2</pAliqEfetRegCBS><vTribRegCBS>2.00</vTribRegCBS></gTribRegular>")
    x = com(montar_nfe(dh_emi=D27), ("<imposto/>", _imp(ok)))
    assert rodar(x, "NFE-RTC-TRIB-REGULAR-VALORES") == []
    ruim = x.replace(b"<vTribRegIBSUF>10.00", b"<vTribRegIBSUF>11.00").replace(b"<vTribRegIBSMun>5.00", b"<vTribRegIBSMun>6.00").replace(b"<vTribRegCBS>2.00", b"<vTribRegCBS>3.00")
    assert codigos(rodar(ruim, "NFE-RTC-TRIB-REGULAR-VALORES")) == ["1040", "1051", "1068"]


def test_alc_zfm_cbs_1190_1191_1192_1218():
    alc = ("<gCBS><gALCZFMCBS><tpALCZFMCBS>2</tpALCZFMCBS><nProcSuframa>000</nProcSuframa>"
           "<pAliqEfetRegCBS>2</pAliqEfetRegCBS><vTribRegCBS>5.00</vTribRegCBS></gALCZFMCBS></gCBS>")
    x = com(montar_nfe(dh_emi=D27), ("<imposto/>", _imp(alc)), ("<NCM>84713012</NCM>", "<NCM>93012000</NCM>"))
    assert codigos(rodar(x, "NFE-RTC-ALC-ZFM-CBS")) == ["1190", "1191", "1192", "1218"]


def test_classificacao_zfm_no_item_1165_1166():
    x = com(montar_nfe(dh_emi=D27), ("<NCM>84713012</NCM>", "<NCM>84713012</NCM><tpCredPresIBSZFM>1</tpCredPresIBSZFM>"))
    assert codigos(rodar(x, "NFE-RTC-ZFM-CLASSIFICACAO")) == ["1166"]
    n65 = com(montar_nfe(dh_emi=D27, modelo="65"), ("<NCM>84713012</NCM>", "<NCM>84713012</NCM><tpCredPresIBSZFM>1</tpCredPresIBSZFM>"))
    assert codigos(rodar(n65, "NFE-RTC-ZFM-CLASSIFICACAO")) == ["1165"]


def test_contribuinte_exclusivo_157_158_161_162():
    x = montar_nfe(dh_emi=D27)
    sem_ie = x.replace(b"<IE>", b"<IEST>1234</IEST><IEx>").replace(b"</IE>", b"</IEx>")
    sem_ie = com(sem_ie, ("<imposto/>", "<imposto><ICMS><ICMS40><orig>0</orig><CST>40</CST></ICMS40></ICMS></imposto>"))
    r = codigos(rodar(sem_ie, "NFE-RTC-EXCLUSIVO-IBSCBS"))
    assert r == ["158", "161", "162"]
    assert rodar(x, "NFE-RTC-EXCLUSIVO-IBSCBS") == []
    sem_ibs = x.replace(b"<IE>", b"<IEx>").replace(b"</IE>", b"</IEx>")
    assert codigos(rodar(sem_ibs, "NFE-RTC-EXCLUSIVO-IBSCBS")) == ["162"]


def test_total_credito_presumido_1086_1087():
    item = ("<imposto><IBSCBS><gCredPresOper><gIBSCredPres><vCredPres>4.00</vCredPres></gIBSCredPres>"
            "<gCBSCredPres><vCredPres>2.00</vCredPres></gCBSCredPres></gCredPresOper></IBSCBS></imposto>")
    tot = "<IBSCBSTot><gIBS><vCredPres>{}</vCredPres></gIBS><gCBS><vCredPres>{}</vCredPres></gCBS></IBSCBSTot>"
    x = com(montar_nfe(dh_emi=D27), ("<imposto/>", item), ("</total>", tot.format("4.00", "2.00") + "</total>"))
    assert rodar(x, "NFE-RTC-CREDPRES-TOTAL") == []
    ruim = com(x, ("<gIBS><vCredPres>4.00", "<gIBS><vCredPres>9.00"), ("<gCBS><vCredPres>2.00", "<gCBS><vCredPres>1.00"))
    assert codigos(rodar(ruim, "NFE-RTC-CREDPRES-TOTAL")) == ["1086", "1087"]


def test_trib_compra_gov_sem_grupo_1144():
    x = com(montar_nfe(dh_emi=D27), ("<imposto/>", "<imposto><IBSCBS><gIBSCBS><gIBSUF><gTribCompraGov/></gIBSUF></gIBSCBS></IBSCBS></imposto>"))
    assert codigos(rodar(x, "NFE-RTC-COMPRA-GOV-TRIB")) == ["1144"]

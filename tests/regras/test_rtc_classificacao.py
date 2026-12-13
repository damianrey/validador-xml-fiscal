from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

P = ("NFE-RTC-CST", "NFE-RTC-CCLASSTRIB")
D27 = "2027-02-10T10:00:00-03:00"


def _nfe(ibscbs: str, **kw) -> bytes:
    x = montar_nfe(dh_emi=D27, **kw)
    return com(x, ("<imposto/>", f"<imposto><IBSCBS>{ibscbs}</IBSCBS></imposto>"))


G = "<gIBSCBS><vBC>20.00</vBC></gIBSCBS>"


def test_cst_e_classificacao_validos_sem_achados():
    assert rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G), *P) == []


def test_cst_inexistente_1020():
    assert codigos(rodar(_nfe("<CST>999</CST><cClassTrib>000001</cClassTrib>" + G), "NFE-RTC-CST")) == ["1020"]


def test_grupo_gibscbs_conforme_indicador_1021_1022():
    assert codigos(rodar(_nfe("<CST>400</CST><cClassTrib>400001</cClassTrib>" + G), "NFE-RTC-CST")) == ["1021"]
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>"), "NFE-RTC-CST")) == ["1022"]
    dev = _nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>")
    dev = com(dev, ("<finNFe>1</finNFe>", "<finNFe>4</finNFe>"))
    assert "1022" not in codigos(rodar(dev, "NFE-RTC-CST"))


def test_monofasico_e_transferencia_de_credito():
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G + "<gIBSCBSMono/>"), "NFE-RTC-CST")) == ["1151"]
    assert codigos(rodar(_nfe("<CST>620</CST><cClassTrib>620001</cClassTrib>"), "NFE-RTC-CST")) == ["1116"]
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G + "<gTransfCred/>"), "NFE-RTC-CST")) == ["1131"]
    assert "1132" in codigos(rodar(_nfe("<CST>800</CST><cClassTrib>800001</cClassTrib>"), "NFE-RTC-CST"))


def test_credito_presumido_zfm_1134_1135():
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G + "<gCredPresIBSZFM/>"), "NFE-RTC-CST")) == ["1134"]
    assert "1135" in codigos(rodar(_nfe("<CST>810</CST><cClassTrib>810001</cClassTrib>"), "NFE-RTC-CST"))


def test_cclasstrib_inexistente_incompativel_e_modelo():
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>999999</cClassTrib>" + G), "NFE-RTC-CCLASSTRIB")) == ["1023"]
    assert "1024" in codigos(rodar(_nfe("<CST>200</CST><cClassTrib>000001</cClassTrib>" + G), "NFE-RTC-CCLASSTRIB"))
    # 000002 (exploração de via) não vale para NF-e (indNFe=0)
    assert "1025" in codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000002</cClassTrib>" + G), "NFE-RTC-CCLASSTRIB"))


def test_cclasstrib_x_tipo_de_nota_1200_1201_1202():
    x = _nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G)
    deb = com(x, ("<finNFe>1</finNFe>", "<finNFe>6</finNFe><tpNFDebito>03</tpNFDebito>"))
    assert codigos(rodar(deb, "NFE-RTC-CCLASSTRIB-NOTA")) == ["1200"]
    cred = com(x, ("<finNFe>1</finNFe>", "<finNFe>5</finNFe><tpNFCredito>02</tpNFCredito>"))
    assert codigos(rodar(cred, "NFE-RTC-CCLASSTRIB-NOTA")) == ["1201"]
    comum = _nfe("<CST>410</CST><cClassTrib>410030</cClassTrib>")
    assert "1202" in codigos(rodar(comum, "NFE-RTC-CCLASSTRIB-NOTA"))
    ok = com(comum, ("<finNFe>1</finNFe>", "<finNFe>6</finNFe><tpNFDebito>07</tpNFDebito>"))
    assert rodar(ok, "NFE-RTC-CCLASSTRIB-NOTA") == []


def test_antes_de_2027_nao_se_aplica():
    x = com(montar_nfe(), ("<imposto/>", "<imposto><IBSCBS><CST>999</CST></IBSCBS></imposto>"))
    assert rodar(x, *P) == []


def test_tributacao_regular_1065_e_credito_presumido_na_operacao_1175():
    assert codigos(rodar(_nfe("<CST>200</CST><cClassTrib>200022</cClassTrib>" + G), "NFE-RTC-CCLASSTRIB")) == ["1065"]
    ok = _nfe("<CST>200</CST><cClassTrib>200022</cClassTrib><gIBSCBS><gTribRegular/></gIBSCBS>")
    assert "1065" not in codigos(rodar(ok, "NFE-RTC-CCLASSTRIB"))
    assert codigos(rodar(_nfe("<CST>000</CST><cClassTrib>000001</cClassTrib>" + G + "<gCredPresOper/>"), "NFE-RTC-CCLASSTRIB")) == ["1175"]

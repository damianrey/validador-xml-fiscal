from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

P = "NFE-FIN"
CH55 = "35" + "2601" + "11222333000181" + "55" + "0" * 22


def _ide(x, trecho):
    return com(x, ("</ide>", trecho + "</ide>"))


def _fin(x, fin):
    return com(x, ("<finNFe>1</finNFe>", f"<finNFe>{fin}</finNFe>"))


def _mais_ide(x, trecho):
    return com(x, ("<indFinal>1</indFinal>", "<indFinal>1</indFinal>"), ("<procEmi>", trecho + "<procEmi>"))


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), P, "NFE-IDE-DHCONT") == []


def test_credito_1_3_4_exigem_uma_referencia_254_255():
    x = _fin(_mais_ide(montar_nfe(), "<tpNFCredito>01</tpNFCredito>"), "5")
    assert "254" in codigos(rodar(x, P))
    duas = ("<NFref><refNFe>" + CH55 + "</refNFe></NFref>") * 2
    assert "255" in codigos(rodar(_ide(x, duas), P))


def test_credito_zfm_nao_referencia_1027():
    x = _fin(_mais_ide(montar_nfe(), "<tpNFCredito>02</tpNFCredito>"), "5")
    assert codigos(rodar(_ide(x, "<NFref><refNFe>" + CH55 + "</refNFe></NFref>"), P)) == ["1027"]


def test_credito_referencia_outra_empresa_e_uf_269_678_1003():
    x = _fin(_mais_ide(montar_nfe(), "<tpNFCredito>04</tpNFCredito>"), "5")
    ch = "33" + "2601" + "99999999000191" + "55" + "0" * 22
    ach = codigos(rodar(_ide(x, f"<NFref><refNFe>{ch}</refNFe></NFref>"), P))
    assert {"269", "678"} <= set(ach)
    modelo65 = ch[:20] + "65" + ch[22:]
    assert "1003" in codigos(rodar(_ide(x, f"<NFref><refNFe>{modelo65}</refNFe></NFref>"), P))


def test_debito_e_credito_com_impostos_1001():
    x = _fin(montar_nfe(), "6")
    x = com(x, ("<imposto/>", "<imposto><ICMS><ICMS00><orig>0</orig><CST>00</CST></ICMS00></ICMS></imposto>"))
    assert codigos(rodar(x, P)) == ["1001"]
    isento = _mais_ide(x, "<tpNFDebito>07</tpNFDebito>")
    assert rodar(isento, P) == []


def test_devolucao_sem_referencia_321():
    x = _fin(montar_nfe(), "4")
    assert codigos(rodar(x, P)) == ["321"]
    assert rodar(_ide(x, "<NFref><refNFe>" + CH55 + "</refNFe></NFref>"), P) == []
    assert rodar(com(x, ("<CFOP>5102</CFOP>", "<CFOP>5921</CFOP>")), P) == []


def test_contingencia_atrasada_569():
    x = com(montar_nfe(), ("<tpEmis>1</tpEmis>", "<tpEmis>9</tpEmis>"))
    antigo = _mais_ide(x, "<dhCont>2026-09-01T10:00:00-03:00</dhCont><xJust>queda de energia prolongada</xJust>")
    assert codigos(rodar(antigo, "NFE-IDE-DHCONT")) == ["569"]
    recente = _mais_ide(x, "<dhCont>2026-11-09T10:00:00-03:00</dhCont><xJust>queda de energia prolongada</xJust>")
    assert rodar(recente, "NFE-IDE-DHCONT") == []


def test_recebimento_pagamento_governo_tambem_proibe_impostos_antigos_1001():
    x = com(montar_nfe(), ("<imposto/>", "<imposto><ICMS><ICMS00><orig>0</orig><CST>00</CST></ICMS00></ICMS></imposto>"),
            ("</ide>", "<gCompraGov><tpEnteGov>1</tpEnteGov><pRedutor>0</pRedutor><tpOperGov>2</tpOperGov></gCompraGov></ide>"))
    assert codigos(rodar(x, P)) == ["1001"]


def test_contingencia_com_e_sem_fuso_nao_derruba_a_regra_569():
    x = com(montar_nfe(dh_emi="2026-11-10T10:00:00"), ("<tpEmis>1</tpEmis>", "<tpEmis>9</tpEmis>"))
    antigo = _mais_ide(x, "<dhCont>2026-09-01T10:00:00-03:00</dhCont><xJust>queda de energia prolongada</xJust>")
    assert codigos(rodar(antigo, "NFE-IDE-DHCONT")) == ["569"]

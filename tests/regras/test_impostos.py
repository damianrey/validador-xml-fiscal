from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

IMP = "NFE-IMP"
ICMS = ("<ICMS><ICMS00><orig>0</orig><CST>00</CST><modBC>3</modBC><vBC>20.00</vBC><pICMS>18</pICMS>"
        "<vICMS>3.60</vICMS></ICMS00></ICMS>")
PIS = "<PIS><PISNT><CST>07</CST></PISNT></PIS>"
COF = "<COFINS><COFINSNT><CST>07</CST></COFINSNT></COFINS>"


def _nfe(imposto):
    return com(montar_nfe(), ("<imposto/>", f"<imposto>{imposto}</imposto>"))


def test_padrao_com_pis_e_cofins_sem_achados():
    assert rodar(_nfe(ICMS + PIS + COF), IMP) == []


def test_nfe_sem_pis_745_e_sem_cofins_748():
    assert codigos(rodar(_nfe(ICMS + COF), IMP)) == ["745"]
    assert codigos(rodar(_nfe(ICMS + PIS), IMP)) == ["748"]


def test_devolucao_de_tributos_354_e_390():
    dev = "<impostoDevol><pDevol>10.00</pDevol><IPI><vIPIDevol>1.00</vIPIDevol></IPI></impostoDevol>"
    x = com(_nfe(ICMS + PIS + COF), ("</imposto>", "</imposto>" + dev))
    assert codigos(rodar(x, IMP)) == ["354"]
    assert rodar(com(x, ("<finNFe>1</finNFe>", "<finNFe>4</finNFe>")), IMP) == []


def test_grupos_proibidos_na_nfce():
    nfce = montar_nfe(modelo="65")
    ruim = com(nfce, ("<imposto/>", f"<imposto>{ICMS}<IPI><cEnq>999</cEnq></IPI><II><vBC>1</vBC></II>"
                      f"<PISST><vPIS>0</vPIS></PISST><COFINSST><vCOFINS>0</vCOFINS></COFINSST></imposto>"))
    assert codigos(rodar(ruim, IMP)) == ["742", "743", "746", "749"]


def test_issqn_287_389_530_592():
    iss = ("<ISSQN><vBC>20.00</vBC><vAliq>5</vAliq><vISSQN>1.00</vISSQN><cMunFG>3550309</cMunFG>"
           "<cListServ>01.01</cListServ><indISS>1</indISS><indIncentivo>2</indIncentivo>"
           "<cMun>3550309</cMun></ISSQN>")
    x = _nfe(iss)
    assert codigos(rodar(x, IMP)) == ["287", "389", "530", "592"]
    ok = com(x, ("<cMunFG>3550309</cMunFG>", "<cMunFG>3550308</cMunFG>"), ("<cMun>3550309</cMun></ISSQN>", "<cMun>3550308</cMun></ISSQN>"),
             ("<IE>111111111111</IE>", "<IE>111111111111</IE><IM>123</IM>"), ("<imposto><ISSQN>", "<imposto>" + ICMS + PIS + COF + "<ISSQN>"))
    assert rodar(ok, IMP) == []

from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

SOMA = "NFE-TOT-SOMA"


def _icms(vbc="100.00", vicms="18.00", imp_extra=""):
    return (f"<imposto><ICMS><ICMS00><orig>0</orig><CST>00</CST><modBC>3</modBC><vBC>{vbc}</vBC>"
            f"<pICMS>18.00</pICMS><vICMS>{vicms}</vICMS></ICMS00></ICMS>{imp_extra}</imposto>")


def _nota(vbc_tot="100.00", vicms_tot="18.00", **kw):
    x = montar_nfe(**kw)
    x = com(x, ("<imposto/>", _icms()))
    x = com(x, ("<vBC>0.00</vBC>", f"<vBC>{vbc_tot}</vBC>"), ("<vICMS>0.00</vICMS>", f"<vICMS>{vicms_tot}</vICMS>"))
    return x


def test_padrao_sem_achados():
    assert rodar(_nota(), SOMA) == []


def test_bc_e_icms_diferentes_531_532():
    ach = rodar(_nota(vbc_tot="99.00", vicms_tot="17.00"), SOMA)
    assert codigos(ach) == ["531", "532"]
    assert ach[0].xpath.endswith("total/ICMSTot/vBC") and "soma dos itens 100.00" in ach[0].detalhe


def test_frete_seguro_desconto_outro_ipi_535_a_538_604():
    x = _nota()
    x = com(x, ("<indTot>1</indTot>", "<indTot>1</indTot>"))
    for tag, cod in (("vFrete", "535"), ("vSeg", "536"), ("vDesc", "537"), ("vOutro", "604")):
        ruim = com(x, (f"<{tag}>0.00</{tag}>", f"<{tag}>1.00</{tag}>"))
        assert cod in codigos(rodar(ruim, SOMA)), cod
    ipi = com(_nota(), ("<vIPI>0.00</vIPI>", "<vIPI>3.00</vIPI>"))
    assert codigos(rodar(ipi, SOMA)) == ["538"]


def test_ufdest_com_total_ausente_vale_zero_799():
    com_uf = com(_nota(), ("</ICMS><", "</ICMS><ICMSUFDest><vBCUFDest>1</vBCUFDest><vICMSUFDest>2.00</vICMSUFDest></ICMSUFDest><"))
    assert "799" in codigos(rodar(com_uf, SOMA))


def test_issqn_605_e_607():
    x = montar_nfe()
    x = com(x, ("<imposto/>", "<imposto><ISSQN><vBC>20.00</vBC><vAliq>5</vAliq><vISSQN>1.00</vISSQN>"
                "<vISS>1.00</vISS></ISSQN></imposto>"))
    x = com(x, ("</ICMSTot>", "</ICMSTot><ISSQNtot><vServ>20.00</vServ><vBC>20.00</vBC><vISS>2.00</vISS></ISSQNtot>"))
    assert codigos(rodar(x, SOMA)) == ["607"]

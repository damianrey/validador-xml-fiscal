from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

P = ("NFE-RTC-REDUCAO-BC", "NFE-RTC-AJUSTE-ESTORNO", "NFE-RTC-PERDA-ESTOQUE")


def _imp(corpo):
    return com(montar_nfe(), ("<imposto/>", f"<imposto><IBSCBS><CST>000</CST><cClassTrib>000001</cClassTrib>{corpo}</IBSCBS></imposto>"))


G = "<gIBSCBS><vBC>100.00</vBC>{red}</gIBSCBS>"


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *P) == []
    assert rodar(_imp(G.format(red="")), *P) == []


def test_reducao_de_base_1308_1309_1310_1311_1312():
    assert codigos(rodar(_imp(G.format(red="<gRedBC><vRedBCIBS>10</vRedBCIBS></gRedBC>")), *P)) == ["1308"]
    usado = lambda x: com(x, ("</prod>", "<indBemMovelUsado>2</indBemMovelUsado></prod>"))  # noqa: E731
    assert codigos(rodar(usado(_imp(G.format(red=""))), *P)) == ["1309"]
    assert codigos(rodar(usado(_imp(G.format(red="<gRedBC/>"))), *P)) == ["1310"]
    r = "<gRedBC><vRedBCIBS>150</vRedBCIBS><vRedBCCBS>200</vRedBCCBS></gRedBC>"
    assert codigos(rodar(usado(_imp(G.format(red=r))), *P)) == ["1311", "1312"]


def test_ajuste_e_estorno_1171_1174():
    aj = "<gAjusteCompet><vIBS>0</vIBS><vCBS>0</vCBS></gAjusteCompet>"
    assert codigos(rodar(_imp(aj), *P)) == ["1171"]
    est = "<gEstornoCred><vIBSEstCred>0</vIBSEstCred><vCBSEstCred>0</vCBSEstCred></gEstornoCred>"
    assert "1174" in codigos(rodar(_imp(est), *P))
    assert "1171" not in codigos(rodar(_imp("<gAjusteCompet><vIBS>1</vIBS></gAjusteCompet>"), *P))


def test_perda_em_estoque_1317_a_1321():
    perda = lambda x: com(x, ("<finNFe>1</finNFe>", "<finNFe>6</finNFe><tpNFDebito>07</tpNFDebito>"))  # noqa: E731
    assert codigos(rodar(perda(_imp("<gIBSCBS><vBC>1</vBC></gIBSCBS>")), *P)) == ["1317"]
    sem_data = "<gEstornoCred><vIBSEstCred>1</vIBSEstCred><vCBSEstCred>1</vCBSEstCred></gEstornoCred>"
    assert codigos(rodar(perda(_imp(sem_data)), *P)) == ["1318"]
    antes = "<gEstornoCred><vIBSEstCred>1</vIBSEstCred><vCBSEstCred>1</vCBSEstCred><dPerda>2026-01-15</dPerda></gEstornoCred>"
    assert codigos(rodar(perda(_imp(antes)), *P)) == ["1320"]
    futura = antes.replace("2026-01-15", "2099-01-01")
    assert codigos(rodar(perda(_imp(futura)), *P)) == ["1321"]
    indevida = "<gEstornoCred><vIBSEstCred>1</vIBSEstCred><vCBSEstCred>1</vCBSEstCred><dPerda>2027-02-01</dPerda></gEstornoCred>"
    assert "1319" in codigos(rodar(_imp(indevida), *P))  # 1321 também dispara até 01/01/2027

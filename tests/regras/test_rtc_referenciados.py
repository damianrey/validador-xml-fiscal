from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar
from validador.core.digitos import dv_chave

P = ("NFE-RTC-REF",)


def _chave(cnpj="11222333000181", uf="35", n="000000001"):
    base = uf + "2606" + cnpj + "55" + "001" + n + "1" + "12345678"
    return base + str(dv_chave(base))


def _item(x, *refs, extra=""):
    ref = "".join(f"<DFeReferenciado><chaveAcesso>{c}</chaveAcesso></DFeReferenciado>" for c in refs)
    return com(x, ("</prod>", "</prod>" + extra), ("</det>", ref + "</det>")) if ref else x


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *P) == []
    assert rodar(_item(montar_nfe(), _chave()), *P) == []


def test_item_e_cabecalho_ao_mesmo_tempo_1010():
    x = _item(montar_nfe(), _chave())
    x = com(x, ("</ide>", f"<NFref><refNFe>{_chave()}</refNFe></NFref></ide>"))
    assert codigos(rodar(x, *P)) == ["1010"]


def test_credito_nao_referencia_no_item_1042():
    x = com(_item(montar_nfe(), _chave()), ("<finNFe>1</finNFe>", "<finNFe>5</finNFe>"))
    assert codigos(rodar(x, *P)) == ["1042"]
    seis = com(x, ("<indFinal>1</indFinal>", "<indFinal>1</indFinal><tpNFCredito>6</tpNFCredito>"))
    assert "1042" not in codigos(rodar(seis, *P))


def test_item_exige_referencia_1038_e_devolucao_com_ref_no_item():
    deb = com(montar_nfe(), ("<finNFe>1</finNFe>", "<finNFe>6</finNFe><tpNFDebito>4</tpNFDebito>"))
    assert codigos(rodar(deb, *P)) == ["1038"]
    dev = com(montar_nfe(), ("<finNFe>1</finNFe>", "<finNFe>4</finNFe>"))
    assert codigos(rodar(dev, "NFE-FIN-DEVOLUCAO")) == ["321"]
    assert rodar(_item(dev, _chave()), "NFE-FIN-DEVOLUCAO", *P) == []


def test_chaves_1326_1328_1329_1072_1130():
    assert "1326" in codigos(rodar(_item(montar_nfe(), _chave(), _chave(n="000000002")), *P))
    atual = montar_nfe()
    import re
    ch = re.search(rb'Id="NFe(\d{44})"', atual).group(1).decode()
    assert codigos(rodar(_item(atual, ch), *P)) == ["1328"]
    assert codigos(rodar(_item(montar_nfe(), "123"), *P)) == ["1329"]
    assert "1072" in codigos(rodar(_item(montar_nfe(), _chave(), _chave()), *P))
    assert "1130" in codigos(rodar(_item(montar_nfe(), _chave(), _chave(n="000000002")), *P))
    assert "1130" not in codigos(rodar(_item(montar_nfe(), _chave()), *P))


def test_perda_exige_ind_ref_perda_1327():
    perda = com(montar_nfe(), ("<finNFe>1</finNFe>", "<finNFe>6</finNFe><tpNFDebito>7</tpNFDebito>"),
                ("<imposto/>", "<imposto><IBSCBS><gEstornoCred><vIBSEstCred>1</vIBSEstCred></gEstornoCred></IBSCBS></imposto>"))
    x = _item(perda, _chave())
    assert codigos(rodar(x, "NFE-RTC-REF-CHAVE")) == ["1327"]
    ok = com(x, ("<chaveAcesso>", "<chaveAcesso>"), ("</chaveAcesso></DFeReferenciado>", "</chaveAcesso><indRefPerda>1</indRefPerda></DFeReferenciado>"))
    assert rodar(ok, "NFE-RTC-REF-CHAVE") == []


def _perda(ref_extra: str, imposto: str = "<imposto/>", deb: str = "07") -> bytes:
    x = com(montar_nfe(), ("<finNFe>1</finNFe>", f"<finNFe>6</finNFe><tpNFDebito>{deb}</tpNFDebito>"),
            ("<imposto/>", imposto))
    return com(x, ("</det>", f"<DFeReferenciado><chaveAcesso>{_chave()}</chaveAcesso>{ref_extra}</DFeReferenciado></det>"))


IB = "<imposto><IBSCBS><CST>410</CST><cClassTrib>410030</cClassTrib></IBSCBS></imposto>"
ICMS = "<imposto><ICMS><ICMS00><orig>0</orig><CST>00</CST></ICMS00></ICMS></imposto>"


def test_indicador_de_perda_1331_1332_1039():
    PR = "NFE-RTC-REF-IND-PERDA"
    assert codigos(rodar(_perda("<indRefPerda>1</indRefPerda>", deb="04"), PR)) == ["1331"]
    assert codigos(rodar(_perda(""), PR)) == ["1332"]
    assert codigos(rodar(_perda("<nItem>1</nItem>", deb="03"), PR)) == ["1039"]


def test_indicador_de_perda_x_grupos_1333_a_1337():
    PR = "NFE-RTC-REF-IND-PERDA"
    assert codigos(rodar(_perda("<indRefPerda>1</indRefPerda>"), PR)) == ["1333"]
    assert codigos(rodar(_perda("<indRefPerda>2</indRefPerda>"), PR)) == ["1335"]
    assert rodar(_perda("<indRefPerda>1</indRefPerda>", IB), PR) == []
    assert codigos(rodar(_perda("<indRefPerda>1</indRefPerda>", IB.replace("410030", "410029")), PR)) == ["1334"]
    assert codigos(rodar(_perda("<indRefPerda>2</indRefPerda>", IB), PR)) == ["1335", "1336"]
    assert codigos(rodar(_perda("<indRefPerda>1</indRefPerda>", ICMS), PR)) == ["1333", "1337"]

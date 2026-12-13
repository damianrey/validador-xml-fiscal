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
                ("<imposto/>", "<imposto><IBSCBS><gEstornoCred><vIBS>1</vIBS></gEstornoCred></IBSCBS></imposto>"))
    x = _item(perda, _chave())
    assert codigos(rodar(x, *P)) == ["1327"]
    ok = com(x, ("<chaveAcesso>", "<chaveAcesso>"), ("</chaveAcesso></DFeReferenciado>", "</chaveAcesso><indRefPerda>1</indRefPerda></DFeReferenciado>"))
    assert rodar(ok, *P) == []

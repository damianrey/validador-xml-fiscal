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
    seis = com(x, ("<indFinal>1</indFinal>", "<indFinal>1</indFinal><tpNFCredito>06</tpNFCredito>"))
    assert "1042" not in codigos(rodar(seis, *P))


def test_item_exige_referencia_1038_e_devolucao_com_ref_no_item():
    deb = com(montar_nfe(), ("<finNFe>1</finNFe>", "<finNFe>6</finNFe><tpNFDebito>04</tpNFDebito>"))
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
    perda = com(montar_nfe(), ("<finNFe>1</finNFe>", "<finNFe>6</finNFe><tpNFDebito>07</tpNFDebito>"),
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


def _antecip(*chaves: str, cab: bool = False, modelo: str = "55") -> bytes:
    refs = "".join(f"<gRefNFe><refNFe>{c}</refNFe></gRefNFe>" for c in chaves)
    x = com(montar_nfe(modelo=modelo), ("</det>", f"<gPagAntecipado>{refs}</gPagAntecipado></det>"))
    return com(x, ("</ide>", "<gPagAntecipado><refNFe>" + _chave() + "</refNFe></gPagAntecipado></ide>")) if cab else x


def test_nota_de_antecipacao_1338_a_1342_e_1146():
    PA = "NFE-RTC-REF-ANTECIPACAO"
    assert rodar(_antecip(_chave()), PA) == []
    assert codigos(rodar(_antecip(_chave(), cab=True), PA)) == ["1338"]
    assert codigos(rodar(_antecip(_chave(), _chave()), PA)) == ["1339"]
    assert codigos(rodar(_antecip("123"), PA)) == ["1340"]
    assert codigos(rodar(_antecip(_chave().replace("2606", "2606", 1)[:20] + "65" + _chave()[22:43] + str(dv_chave(_chave()[:20] + "65" + _chave()[22:43]))), PA)) == ["1341"]
    assert codigos(rodar(_antecip(_chave(), modelo="65"), PA)) == ["1146"]


def _gov(tp: str, *chaves: str) -> bytes:
    refs = "".join(f"<refDFeAnt>{c}</refDFeAnt>" for c in chaves)
    return com(montar_nfe(), ("</ide>", f"<gCompraGov><tpEnteGov>1</tpEnteGov><pRedutor>0</pRedutor><tpOperGov>{tp}</tpOperGov>{refs}</gCompraGov></ide>"))


def test_compra_governamental_presenca_da_chave_1195_a_1199():
    G = "NFE-RTC-COMPRA-GOV-REF"
    assert codigos(rodar(_gov("1", _chave()), G)) == ["1195"]
    assert codigos(rodar(_gov("4", _chave()), G)) == ["1199"]
    assert codigos(rodar(_gov("2"), G)) == ["1196"]
    assert codigos(rodar(_gov("2", _chave(), _chave(n="000000002")), G)) == ["1197"]
    assert codigos(rodar(_gov("3"), G)) == ["1198"]
    assert rodar(_gov("3", _chave()), G) == []


def test_compra_governamental_validacao_da_chave_1203_a_1213():
    G = "NFE-RTC-COMPRA-GOV-REF"
    assert codigos(rodar(_gov("3", "123"), G)) == ["1203"]
    ruim_dv = _chave()[:43] + str((int(_chave()[43]) + 1) % 10)
    assert codigos(rodar(_gov("3", ruim_dv), G)) == ["1204"]
    mod65 = _chave()[:20] + "65" + _chave()[22:43]
    assert codigos(rodar(_gov("3", mod65 + str(dv_chave(mod65))), G)) == ["1209"]
    zero = _chave()[:25] + "000000000" + _chave()[34:43]
    assert codigos(rodar(_gov("3", zero + str(dv_chave(zero))), G)) == ["1210"]
    sem_cnpj = _chave(cnpj="11222333000182")
    assert codigos(rodar(_gov("3", sem_cnpj), G)) == ["1208"]


def _cnpj_alfa() -> str:
    from validador.core.digitos import cnpj_valido
    return next(c for c in ("12ABC345000" + "1" + f"{d:02d}" for d in range(100)) if cnpj_valido(c))


def test_chave_com_cnpj_alfanumerico_e_aceita():
    ch = _chave(cnpj=_cnpj_alfa())
    assert rodar(_gov("3", ch), "NFE-RTC-COMPRA-GOV-REF") == []
    assert rodar(_antecip(ch), "NFE-RTC-REF-ANTECIPACAO") == []
    mod65 = ch[:20] + "65" + ch[22:43]
    assert codigos(rodar(_gov("3", mod65 + str(dv_chave(mod65))), "NFE-RTC-COMPRA-GOV-REF")) == ["1209"]

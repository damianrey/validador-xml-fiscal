from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, ide_mais, rodar

IDE = "NFE-IDE"
CHAVE_REF = "35" + "2611" + "11222333000181" + "55" + "001" + "000000123" + "1" + "87654321" + "0"
NFREF = lambda x: f"<NFref>{x}</NFref>"  # noqa: E731


def _padrao():
    return montar_nfe()


def test_padrao_sem_achados():
    assert rodar(_padrao(), IDE) == []


def test_cnf_invalido_897():
    assert codigos(rodar(montar_nfe(cnf="12345678"), IDE)) == ["897"]
    assert codigos(rodar(montar_nfe(cnf="11111111"), IDE)) == ["897"]
    assert codigos(rodar(montar_nfe(cnf="00000123", nnf="123"), IDE)) == ["897"]  # cNF == nNF


def test_procemi_serie_244_451_370():
    base = _padrao()
    assert codigos(rodar(com(base, ("<serie>1</serie>", "<serie>900</serie>")), IDE)) == ["244"]
    com_fisco = com(base, ("<procEmi>0</procEmi>", "<procEmi>1</procEmi>"))
    assert codigos(rodar(com_fisco, IDE)) == ["451"]
    fisco_ok = com(com_fisco, ("<serie>1</serie>", "<serie>900</serie>"))
    assert rodar(fisco_ok, IDE) == []
    fisco_tp = com(fisco_ok, ("<tpEmis>1</tpEmis>", "<tpEmis>2</tpEmis>"))
    assert "370" in codigos(rodar(fisco_tp, IDE))


def test_municipio_fato_gerador_270_271():
    assert codigos(rodar(com(_padrao(), ("<cMunFG>3550308</cMunFG>", "<cMunFG>3550309</cMunFG>")), IDE)) == ["270"]
    assert codigos(rodar(com(_padrao(), ("<cMunFG>3550308</cMunFG>", "<cMunFG>3304557</cMunFG>")), IDE)) == ["271"]


def test_contingencia_556_557():
    normal = ide_mais(_padrao(), "<dhCont>2026-11-10T09:00:00-03:00</dhCont><xJust>queda de energia total</xJust>")
    assert codigos(rodar(normal, IDE)) == ["556"]
    assert codigos(rodar(com(_padrao(), ("<tpEmis>1</tpEmis>", "<tpEmis>9</tpEmis>")), IDE)) == ["557", "711"]


def test_saida_anterior_a_emissao_506():
    ruim = com(_padrao(), ("<tpNF>1</tpNF>", "<tpNF>1</tpNF><dhSaiEnt>2026-11-09T10:00:00-03:00</dhSaiEnt>"))
    assert codigos(rodar(ruim, IDE)) == ["506"]
    bom = com(_padrao(), ("<tpNF>1</tpNF>", "<tpNF>1</tpNF><dhSaiEnt>2026-11-10T10:00:00-03:00</dhSaiEnt>"))
    assert rodar(bom, IDE) == []


def test_previsao_de_entrega_1154_1155_1156_1157():
    def nota(data, fin="1", mod_frete=None):
        x = com(_padrao(), ("<tpNF>1</tpNF>", f"<tpNF>1</tpNF><dPrevEntrega>{data}</dPrevEntrega>"))
        if fin != "1":
            x = com(x, ("<finNFe>1</finNFe>", f"<finNFe>{fin}</finNFe>"))
        if mod_frete:
            x = com(x, ("</total>", f"</total><transp><modFrete>{mod_frete}</modFrete></transp>"))
        return x
    assert rodar(nota("2026-12-10"), IDE) == []
    assert codigos(rodar(nota("2027-02-11"), IDE)) == ["1154"]
    assert codigos(rodar(nota("2026-11-09"), IDE)) == ["1155"]
    assert codigos(rodar(nota("2026-12-10", fin="3"), IDE)) == ["1156"]
    assert codigos(rodar(nota("2026-12-10", mod_frete="9"), IDE)) == ["1157"]


def test_intermediador_434_435():
    sem = com(_padrao(), ("<indPres>1</indPres>", "<indPres>2</indPres>"))
    assert codigos(rodar(sem, IDE)) == ["434"]
    com_ind = ide_mais(_padrao(), "<indIntermed>0</indIntermed>")
    assert codigos(rodar(com_ind, IDE)) == ["435"]
    assert rodar(com(sem, ("</ide>", "<indIntermed>0</indIntermed></ide>")), IDE) == []


def test_indicadores_da_nfe_710_794_864():
    assert codigos(rodar(com(_padrao(), ("<tpImp>1</tpImp>", "<tpImp>4</tpImp>")), IDE)) == ["710"]
    assert codigos(rodar(com(_padrao(), ("<indPres>1</indPres>", "<indPres>4</indPres>")), IDE)) == ["434", "794"]
    pres5 = com(_padrao(), ("<indPres>1</indPres>", "<indPres>5</indPres>"))
    assert codigos(rodar(pres5, "NFE-REF")) == ["864"]
    assert "864" not in codigos(rodar(ide_mais(pres5, NFREF(f"<refNFe>{CHAVE_REF}</refNFe>")), "NFE-REF"))


def test_nfce_705_706_707_709_715_716_717():
    nfce = montar_nfe(modelo="65", cnf="87654321", serie="1")
    assert "705" not in codigos(rodar(nfce, IDE))
    ruim = com(nfce, ("<tpNF>1</tpNF>", "<tpNF>0</tpNF><dhSaiEnt>2026-11-10T10:00:00-03:00</dhSaiEnt>"),
               ("<idDest>1</idDest>", "<idDest>2</idDest>"), ("<tpImp>1</tpImp>", "<tpImp>1</tpImp>"),
               ("<finNFe>1</finNFe>", "<finNFe>2</finNFe>"), ("<indFinal>1</indFinal>", "<indFinal>0</indFinal>"),
               ("<indPres>1</indPres>", "<indPres>2</indPres>"))
    assert {"705", "706", "707", "709", "715", "716", "717"} <= set(codigos(rodar(ruim, IDE)))
    assert codigos(rodar(ide_mais(nfce, "<dPrevEntrega>2026-11-20</dPrevEntrega>"), IDE)) == ["1153"] \
        or "1153" in codigos(rodar(ide_mais(nfce, "<dPrevEntrega>2026-11-20</dPrevEntrega>"), IDE))


def test_complementar_254_255_269_678():
    comp = com(_padrao(), ("<finNFe>1</finNFe>", "<finNFe>2</finNFe>"))
    assert codigos(rodar(comp, IDE)) == ["254"]
    ok = ide_mais(comp, NFREF(f"<refNFe>{CHAVE_REF}</refNFe>"))
    assert rodar(ok, IDE) == []
    dois = ide_mais(ok, NFREF(f"<refNFe>{CHAVE_REF}</refNFe>"))
    assert codigos(rodar(dois, IDE)) == ["255"]
    outro = "35" + "2611" + "99999999000191" + CHAVE_REF[20:]
    assert codigos(rodar(ide_mais(comp, NFREF(f"<refNFe>{outro}</refNFe>")), IDE)) == ["269"]
    outra_uf = "33" + CHAVE_REF[2:]
    assert codigos(rodar(ide_mais(comp, NFREF(f"<refNFe>{outra_uf}</refNFe>")), IDE)) == ["678"]


def test_864_sai_uma_vez_so():
    pres5 = com(_padrao(), ("<indPres>1</indPres>", "<indPres>5</indPres>"))
    assert codigos(rodar(pres5, "NFE-IDE", "NFE-REF")).count("864") == 1

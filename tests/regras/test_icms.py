from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

ICMS = "NFE-ICMS"


def _nfe(grupo, cfop="5102", **kw):
    x = montar_nfe(**kw)
    x = com(x, ("<imposto/>", f"<imposto><ICMS>{grupo}</ICMS></imposto>"), ("<CFOP>5102</CFOP>", f"<CFOP>{cfop}</CFOP>"))
    return x


G00 = "<ICMS00><orig>0</orig><CST>00</CST><modBC>3</modBC><vBC>100.00</vBC><pICMS>18.00</pICMS><vICMS>18.00</vICMS></ICMS00>"
SN102 = "<ICMSSN102><orig>0</orig><CSOSN>102</CSOSN></ICMSSN102>"


def test_padrao_sem_achados():
    assert rodar(_nfe(G00), ICMS) == []


def test_crt_x_cst_590_591():
    assert codigos(rodar(com(_nfe(G00), ("<CRT>3</CRT>", "<CRT>1</CRT>")), ICMS)) == ["590"]
    assert codigos(rodar(_nfe(SN102), ICMS)) == ["591"]
    assert rodar(com(_nfe(SN102), ("<CRT>3</CRT>", "<CRT>1</CRT>")), ICMS) == []


def test_valor_icms_528():
    assert codigos(rodar(_nfe(G00.replace("<vICMS>18.00", "<vICMS>17.00")), ICMS)) == ["528"]
    assert rodar(_nfe(G00.replace("<vICMS>18.00", "<vICMS>18.01")), ICMS) == []  # tolerância


def test_cst51_351_352_353():
    g = ("<ICMS51><orig>0</orig><CST>51</CST><modBC>3</modBC><vBC>100.00</vBC><pICMS>18.00</pICMS>"
         "<vICMSOp>18.00</vICMSOp><pDif>50.00</pDif><vICMSDif>9.00</vICMSDif><vICMS>9.00</vICMS></ICMS51>")
    assert rodar(_nfe(g), ICMS) == []
    assert "351" in codigos(rodar(_nfe(g.replace("<vICMSOp>18.00", "<vICMSOp>10.00")), ICMS))
    assert codigos(rodar(_nfe(g.replace("<vICMSDif>9.00", "<vICMSDif>5.00")), ICMS))[0] == "352"
    assert "353" in codigos(rodar(_nfe(g.replace("<vICMS>9.00</vICMS>", "<vICMS>8.00</vICMS>")), ICMS))


def test_exportacao_527():
    g41 = "<ICMS40><orig>0</orig><CST>41</CST></ICMS40>"
    assert rodar(_nfe(g41, cfop="7101"), ICMS) == []
    assert codigos(rodar(_nfe(G00, cfop="7101"), ICMS)) == ["527"]


def test_desoneracao_625_627():
    g = ("<ICMS20><orig>0</orig><CST>20</CST><modBC>3</modBC><pRedBC>10</pRedBC><vBC>90.00</vBC>"
         "<pICMS>18.00</pICMS><vICMS>16.20</vICMS><vICMSDeson>0.00</vICMSDeson><motDesICMS>7</motDesICMS></ICMS20>")
    assert codigos(rodar(_nfe(g), ICMS)) == ["625", "627"]


def test_mva_st_932_933():
    base = ("<ICMS10><orig>0</orig><CST>10</CST><modBC>3</modBC><vBC>100.00</vBC><pICMS>18.00</pICMS>"
            "<vICMS>18.00</vICMS><modBCST>4</modBCST>{}<vBCST>120.00</vBCST><pICMSST>18.00</pICMSST>"
            "<vICMSST>3.60</vICMSST></ICMS10>")
    assert codigos(rodar(_nfe(base.format("")), ICMS)) == ["932"]
    assert rodar(_nfe(base.format("<pMVAST>20.00</pMVAST>")), ICMS) == []
    assert codigos(rodar(_nfe(base.format("<pMVAST>20.00</pMVAST>").replace("<modBCST>4", "<modBCST>6")), ICMS)) == ["933"]


def test_fcp_zerado_880():
    g = G00.replace("</ICMS00>", "<pFCP>0.00</pFCP></ICMS00>")
    assert codigos(rodar(_nfe(g), ICMS)) == ["880"]


def test_uf_destino_694_695():
    x = com(_nfe(G00), ("<idDest>1</idDest>", "<idDest>2</idDest>"), ("</enderEmit>", "</enderEmit>"))
    x = com(x, ("</emit>", "</emit><dest><CNPJ>99999999000191</CNPJ><xNome>Cliente</xNome><indIEDest>9</indIEDest></dest>"))
    assert codigos(rodar(x, ICMS)) == ["694"]
    uf = ("<ICMSUFDest><vBCUFDest>100</vBCUFDest><pICMSUFDest>18</pICMSUFDest><pICMSInter>12</pICMSInter>"
          "<pICMSInterPart>100</pICMSInterPart><vICMSUFDest>6</vICMSUFDest><vICMSUFRemet>0</vICMSUFRemet></ICMSUFDest>")
    com_uf = com(x, ("</ICMS></imposto>", "</ICMS>" + uf + "</imposto>"))
    assert rodar(com_uf, ICMS) == []
    interna = com(com_uf, ("<idDest>2</idDest>", "<idDest>1</idDest>"))
    assert codigos(rodar(interna, ICMS)) == ["695"]


def test_nfce_382_383_740():
    nfce = montar_nfe(modelo="65")
    x = com(nfce, ("<imposto/>", f"<imposto><ICMS>{G00}</ICMS></imposto>"), ("<CFOP>5102</CFOP>", "<CFOP>5949</CFOP>"))
    assert codigos(rodar(x, ICMS)) == ["382"]
    sn = com(com(nfce, ("<imposto/>", "<imposto><ICMS><ICMSSN101><orig>0</orig><CSOSN>101</CSOSN><pCredSN>1</pCredSN>"
                                      "<vCredICMSSN>0.2</vCredICMSSN></ICMSSN101></ICMS></imposto>")), ("<CRT>3</CRT>", "<CRT>1</CRT>"))
    assert "383" in codigos(rodar(sn, ICMS))


def test_nfce_cst_indevido_766():
    from tests.fabrica import montar_nfe
    x = montar_nfe(modelo="65")
    x = com(x, ("<imposto/>", "<imposto><ICMS><ICMS10><orig>0</orig><CST>10</CST></ICMS10></ICMS></imposto>"))
    assert "766" in codigos(rodar(x, "NFE-ICMS-NFCE"))
    ok = com(montar_nfe(modelo="65"), ("<imposto/>", "<imposto><ICMS><ICMS40><orig>0</orig><CST>40</CST></ICMS40></ICMS></imposto>"))
    assert "766" not in codigos(rodar(ok, "NFE-ICMS-NFCE"))


def test_comentario_dentro_do_grupo_icms_nao_cega_as_regras():
    """Comentário como primeiro filho de <ICMS> fazia _grupos ler o comentário e a regra falhar inteira."""
    from validador.core.deteccao import detectar
    from validador.core.documento import DocumentoFiscal
    from validador.core.leitura import ler_xml
    from validador.regras import motor
    from validador.base.tabelas import Tabelas
    from tests.regras.util import PASTA
    x = com(montar_nfe(modelo="65"),
            ("<imposto/>", "<imposto><ICMS><!-- obs do ERP --><ICMS10><orig>0</orig><CST>10</CST></ICMS10></ICMS></imposto>"))
    arvore, _ = ler_xml(x)
    info, _ = detectar(arvore)
    sel = [r for r in motor.REGRAS if r[0].id == "NFE-ICMS-NFCE"]
    achados = motor.executar_regras(DocumentoFiscal(info), Tabelas(PASTA), sel)
    assert "766" in [a.codigo_rejeicao for a in achados]
    assert not [a for a in achados if "Falha interna" in a.mensagem]

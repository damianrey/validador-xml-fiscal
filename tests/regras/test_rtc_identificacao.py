from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

P = "NFE-RTC-ADIC", "NFE-RTC-EMIT-AREA", "NFE-RTC-CONTRANOTA", "NFE-RTC-DPI"
CNPJ_OK = "11222333000181"


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *P) == []


def test_adicional_emitente_1291_1292_1293_1294():
    cnpj = com(montar_nfe(), ("<IE>", "<gIdentificacaoAdicional><CNPJAdicional>11111111111111</CNPJAdicional></gIdentificacaoAdicional><IE>"))
    assert codigos(rodar(cnpj, *P)) == ["1293", "1294"]
    cpf = com(montar_nfe(), (f"<CNPJ>{CNPJ_OK}</CNPJ><xNome>EMPRESA", "<CPF>52998224725</CPF><xNome>EMPRESA"),
              ("<IE>", "<gIdentificacaoAdicional><CPFAdicional>11111111111</CPFAdicional></gIdentificacaoAdicional><IE>"))
    assert codigos(rodar(cpf, *P)) == ["1291", "1292"]
    ok = com(montar_nfe(), ("<IE>", "<gIdentificacaoAdicional><CNPJAdicional>11222333000181</CNPJAdicional></gIdentificacaoAdicional><IE>"))
    assert codigos(rodar(ok, *P)) == ["1293"]


def test_adicional_destinatario_1299_a_1302():
    d = ("<dest><CPF>52998224725</CPF><xNome>X</xNome><gIdentificacaoAdicional><CPFAdicional>11111111111</CPFAdicional>"
         "</gIdentificacaoAdicional></dest>")
    assert codigos(rodar(com(montar_nfe(), ("</emit>", "</emit>" + d)), *P)) == ["1299", "1300"]
    d2 = d.replace("<CPF>52998224725</CPF>", "<CNPJ>99999999000191</CNPJ>").replace("CPFAdicional", "CNPJAdicional")
    assert codigos(rodar(com(montar_nfe(), ("</emit>", "</emit>" + d2)), *P)) == ["1301", "1302"]


def test_emitente_suframa_municipio_1185():
    x = com(montar_nfe(), ("<IE>", "<ISUFEmit>123456789</ISUFEmit><IE>"))
    assert codigos(rodar(x, *P)) == ["1185"]
    zfm = com(x, ("<cMun>3550308</cMun>", "<cMun>1302603</cMun>"))
    assert rodar(zfm, *P) == []


def test_contranota_1295_1296():
    g = "<gContranotaPR><cIndOpCN>1</cIndOpCN></gContranotaPR>"
    assert codigos(rodar(com(montar_nfe(modelo="65"), ("<IE>", g + "<IE>")), *P)) == ["1295"]
    assert codigos(rodar(com(montar_nfe(), ("<IE>", g + "<IE>")), *P)) == ["1296"]
    ok = com(montar_nfe(tp_nf="0"), ("<IE>", g + "<IE>"))
    assert rodar(ok, *P) == []


def _dpi(v):
    return v


def test_dpi_1303_1304_1305_e_bem_usado_1306():
    from validador.core.digitos import dv_chave
    base = "20260000000012"
    ok = base + str(dv_chave(base))
    x = com(montar_nfe(), ("</prod>", f"<nDPI>{ok}</nDPI></prod>"))
    assert codigos(rodar(x, *P)) == ["1305"]
    com_ii = com(x, ("<imposto/>", "<imposto><II><vBC>1</vBC><vDespAdu>0</vDespAdu><vII>0</vII><vIOF>0</vIOF></II></imposto>"))
    assert rodar(com_ii, *P) == []
    ruim = com(montar_nfe(), ("</prod>", f"<nDPI>{base}{(dv_chave(base) + 1) % 10}</nDPI></prod>"))
    assert "1304" in codigos(rodar(ruim, *P))
    nfce = com(montar_nfe(modelo="65"), ("</prod>", f"<nDPI>{ok}</nDPI><indBemMovelUsado>1</indBemMovelUsado></prod>"))
    assert {"1303", "1306"} <= set(codigos(rodar(nfce, *P)))

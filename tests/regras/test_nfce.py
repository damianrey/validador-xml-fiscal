from decimal import Decimal as D

from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

IDS = ("NFE-NFCE", "NFE-INTERMEDIADOR", "NFE-RTC-VNFTOT")


def _supl(x, qr):
    return com(x, ("</infNFe>", f"</infNFe><infNFeSupl><qrCode><![CDATA[{qr}]]></qrCode><urlChave>http://x</urlChave></infNFeSupl>"))


def _chave(x):
    import re
    return re.search(rb'Id="NFe(\d{44})"', x).group(1).decode()


def test_padrao_sem_achados():
    assert rodar(montar_nfe(), *IDS) == []


def test_qrcode_ausente_e_em_nfe55():
    assert codigos(rodar(montar_nfe(modelo="65"), *IDS)) == ["394"]
    x = _supl(montar_nfe(), "http://q?p=1")
    assert codigos(rodar(x, *IDS)) == ["393"]


def test_qrcode_v3_online_ok_e_divergencias():
    n = montar_nfe(modelo="65")
    ch = _chave(n)
    assert rodar(_supl(n, f"https://h/q?p={ch}|3|2"), *IDS) == []
    assert codigos(rodar(_supl(n, f"https://h/q?p={'1' * 44}|3|2"), *IDS)) == ["397"]
    assert codigos(rodar(_supl(n, f"https://h/q?p={ch}|9|2"), *IDS)) == ["398"]
    assert codigos(rodar(_supl(n, f"https://h/q?p={ch}|3|1"), *IDS)) == ["397"]
    assert codigos(rodar(_supl(n, "https://h/q?p="), *IDS)) == ["396"]
    assert codigos(rodar(_supl(n, f"https://h/q?p={ch}|3|2|assin"), *IDS)) == ["445"]


def test_qrcode_v3_contingencia_exige_assinatura_474():
    n = montar_nfe(modelo="65", tp_emis="9")
    ch = _chave(n)
    assert codigos(rodar(_supl(n, f"https://h/q?p={ch}|3|2|10|20.00||"), *IDS)) == ["474"]
    assert rodar(_supl(n, f"https://h/q?p={ch}|3|2|10|20.00|||ASSINATURA"), *IDS) == []


def test_qrcode_v2_pessoa_fisica_444_e_v1_903():
    n = montar_nfe(modelo="65")
    ch = _chave(n)
    cpf = com(n, ("<CNPJ>11222333000181</CNPJ><xNome>EMPRESA", "<CPF>52998224725</CPF><xNome>EMPRESA"))
    assert "444" in codigos(rodar(_supl(cpf, f"https://h/q?p={ch}|2|2|1|abc"), *IDS))
    v1 = f"https://h/q?chNFe={ch}&nVersao=100&tpAmb=2"
    assert codigos(rodar(_supl(n, v1), *IDS)) == ["903"]


def test_nfce_acima_de_10_mil_sem_destinatario_750_751_752():
    n = montar_nfe(modelo="65", itens=((D("1"), D("12000.00"), D("12000.00"), "5102"),))
    x = _supl(n, f"https://h/q?p={_chave(n)}|3|2")
    assert codigos(rodar(x, *IDS)) == ["750", "751", "752"]


def test_intermediador_438_439_440():
    x = com(montar_nfe(), ("<indPres>1</indPres>", "<indPres>2</indPres><indIntermed>1</indIntermed>"))
    assert codigos(rodar(x, *IDS)) == ["438"]
    y = com(montar_nfe(), ("<indPres>1</indPres>", "<indPres>2</indPres><indIntermed>0</indIntermed>"),
            ("</total>", "</total><infIntermed><CNPJ>11111111111111</CNPJ><idCadIntTran>x</idCadIntTran></infIntermed>"))
    assert codigos(rodar(y, *IDS)) == ["439", "440"]


def test_vnftot_1004_1094():
    base = com(montar_nfe(dh_emi="2027-05-10T10:00:00-03:00"), ("</ICMSTot>", "</ICMSTot><IBSCBSTot><vBCIBSCBS>0</vBCIBSCBS></IBSCBSTot>"))
    assert codigos(rodar(base, *IDS)) == ["1004"]
    ruim = com(base, ("</IBSCBSTot>", "</IBSCBSTot><vNFTot>5.00</vNFTot>"), ("</prod>", "</prod><vItem>20.00</vItem>"))
    assert codigos(rodar(ruim, *IDS)) == ["1094"]

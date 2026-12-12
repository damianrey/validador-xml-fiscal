from validador.core.achado import Camada, Severidade
from validador.core.leitura import ler_xml


def _msgs(achados):
    return " | ".join(a.mensagem for a in achados)


def test_vazio():
    arv, ach = ler_xml(b"   \n")
    assert arv is None
    assert ach[0].severidade == Severidade.ERRO and "vazio" in ach[0].mensagem
    assert ach[0].camada == Camada.LEITURA


def test_bom_utf8_gera_info_e_continua():
    arv, ach = ler_xml(b"\xef\xbb\xbf<?xml version='1.0' encoding='UTF-8'?><a/>")
    assert arv is not None
    assert [a.severidade for a in ach] == [Severidade.INFO]
    assert "BOM" in ach[0].mensagem


def test_iso_declarado_mas_utf8_real_gera_erro():
    dados = '<?xml version="1.0" encoding="ISO-8859-1"?><a>ção</a>'.encode("utf-8")
    arv, ach = ler_xml(dados)
    assert any(a.severidade == Severidade.ERRO and "Encoding declarado" in a.mensagem for a in ach)


def test_utf8_declarado_mas_latin1_real():
    dados = '<?xml version="1.0" encoding="UTF-8"?><a>ção</a>'.encode("latin-1")
    arv, ach = ler_xml(dados)
    assert arv is None
    assert any(a.severidade == Severidade.ERRO and "Encoding declarado" in a.mensagem for a in ach)


def test_latin1_coerente_gera_aviso_utf8():
    dados = '<?xml version="1.0" encoding="ISO-8859-1"?><a>ção</a>'.encode("latin-1")
    arv, ach = ler_xml(dados)
    assert arv is not None
    assert [a.severidade for a in ach] == [Severidade.AVISO]
    assert "UTF-8" in ach[0].mensagem


def test_malformado_informa_linha():
    arv, ach = ler_xml(b"<a>\n<b></a>")
    assert arv is None
    assert ach[0].linha == 2 and "mal formado" in ach[0].mensagem


def test_doctype_recusado():
    dados = b'<?xml version="1.0"?><!DOCTYPE a [<!ENTITY x "y">]><a>&x;</a>'
    arv, ach = ler_xml(dados)
    assert arv is None
    assert "DOCTYPE" in _msgs(ach)


def test_xml_ok_sem_achados():
    arv, ach = ler_xml(b'<?xml version="1.0" encoding="UTF-8"?><a/>')
    assert arv is not None and ach == []

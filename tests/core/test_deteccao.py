from decimal import Decimal

from lxml import etree

from tests.fabrica import NS, montar_chave, montar_nfe
from validador.core.achado import Camada, Severidade
from validador.core.deteccao import TipoDocumento, detectar
from validador.core.digitos import dv_chave


def _soma_pesos(chave43: str) -> int:
    # implementação independente: pesos 2..9 da direita para a esquerda
    soma, peso = 0, 2
    for i in range(len(chave43) - 1, -1, -1):
        soma += (ord(chave43[i]) - 48) * peso
        peso = peso + 1 if peso < 9 else 2
    return soma


def test_dv_chave_confere_com_calculo_independente():
    base = montar_chave()[:43]
    resto = _soma_pesos(base) % 11
    esperado = 0 if resto < 2 else 11 - resto
    assert dv_chave(base) == esperado
    assert montar_chave().endswith(str(esperado))


def test_dv_chave_resto_zero_ou_um_vira_zero():
    for cnf in range(10_000_000, 10_000_200):
        base = montar_chave(cnf=str(cnf))[:43]
        if _soma_pesos(base) % 11 in (0, 1):
            assert dv_chave(base) == 0
            return
    raise AssertionError("não achou chave com resto 0/1")


def test_dv_chave_alfanumerico():
    base = "352611" + "12ABC34501DE35" + "55001000000123112345678"
    assert len(base) == 43
    resto = _soma_pesos(base) % 11
    assert dv_chave(base) == (0 if resto < 2 else 11 - resto)


def _det(dados: bytes):
    return detectar(etree.ElementTree(etree.fromstring(dados)))


def test_nfe():
    info, ach = _det(montar_nfe())
    assert ach == [] and info.tipo == TipoDocumento.NFE and info.documento == "nfe"
    assert info.modelo == 55 and info.versao_layout == "4.00"
    assert info.chave == montar_chave() and info.mensagem_xsd == "NFe"
    assert info.dh_emi.isoformat() == "2026-11-10T10:00:00-03:00"


def test_nfe_proc():
    info, ach = _det(montar_nfe(proc=True))
    assert info.tipo == TipoDocumento.NFE_PROC and info.mensagem_xsd == "nfeProc"
    assert etree.QName(info.elemento_doc).localname == "NFe"


def test_envi_nfe_um_documento():
    info, ach = _det(montar_nfe(envi=True))
    assert info.tipo == TipoDocumento.ENVI_NFE and info.mensagem_xsd == "enviNFe"


def test_envi_nfe_dois_documentos_erro():
    dados = montar_nfe(envi=True).replace(b"</enviNFe>", b"<NFe/></enviNFe>")
    info, ach = _det(dados)
    assert info is None
    assert any("Lote com 2 notas" in a.mensagem for a in ach)


def test_sem_namespace_erro():
    info, ach = _det(b"<NFe><infNFe/></NFe>")
    assert info is None
    assert ach[0].severidade == Severidade.ERRO and ach[0].camada == Camada.DETECCAO
    assert "Namespace" in ach[0].mensagem and NS in ach[0].mensagem


def test_evento_nao_suportado():
    info, ach = _det(f'<procEventoNFe xmlns="{NS}"/>'.encode())
    assert info is None and "não suportado" in ach[0].mensagem


def test_dhemi_sem_fuso_aviso():
    info, ach = _det(montar_nfe(dh_emi="2026-11-10T10:00:00"))
    assert info is not None and info.dh_emi.tzinfo is None
    assert [a.severidade for a in ach] == [Severidade.AVISO]


def test_dhemi_fuso_menos_02():
    info, ach = _det(montar_nfe(dh_emi="2026-11-10T10:00:00-02:00"))
    assert info.dh_emi.utcoffset().total_seconds() == -7200 and ach == []

from datetime import date
from decimal import Decimal

import pytest
from lxml import etree

from tests.fabrica import montar_nfe
from validador.core.achado import Achado, Camada, Severidade
from validador.core.deteccao import detectar
from validador.core.documento import DocumentoFiscal
from validador.regras import motor
from validador.regras.motor import (CampoAusente, ContextoRegra, MetaRegra, exigir,
                                    executar_regras, provavel_rejeicao, regra)


def _doc(**kw):
    info, _ = detectar(etree.ElementTree(etree.fromstring(montar_nfe(**kw))))
    return DocumentoFiscal(info)


def _meta(id="R1", codigo="999", modelos=frozenset({55, 65}), vigencia=(date(2010, 1, 1), None),
          ordem=500, sev=Severidade.ERRO, documentos=frozenset({"nfe"})):
    return MetaRegra(id, codigo, documentos, modelos, vigencia, "fonte teste", sev, ordem)


def _dispara(ctx: ContextoRegra):
    yield ctx.achado("disparou", ctx.doc.todos("n:ide/n:nNF")[0])


def test_achado_preenche_metadados_e_posicao():
    r = executar_regras(_doc(), None, [(_meta(), _dispara)])
    a = r[0]
    assert (a.camada, a.severidade, a.codigo_rejeicao, a.regra_id) == (
        Camada.REGRA, Severidade.ERRO, "999", "R1")
    assert a.fonte == "fonte teste" and a.xpath.endswith("ide/nNF") and a.linha is not None


def test_filtra_por_modelo():
    r = executar_regras(_doc(), None, [(_meta(modelos=frozenset({65})), _dispara)])
    assert r == []


def test_filtra_por_vigencia():
    antiga = _meta(vigencia=(date(2010, 1, 1), date(2025, 12, 31)))
    assert executar_regras(_doc(dh_emi="2026-11-10T10:00:00-03:00"), None, [(antiga, _dispara)]) == []
    assert len(executar_regras(_doc(dh_emi="2025-11-10T10:00:00-03:00"), None, [(antiga, _dispara)])) == 1


def test_filtra_por_documento():
    assert executar_regras(_doc(), None, [(_meta(documentos=frozenset({"cte"})), _dispara)]) == []


def test_campo_ausente_pula_sem_achado():
    def regra_x(ctx):
        exigir(ctx.doc.texto("n:ide/n:naoexiste"))
        yield ctx.achado("nunca")
    assert executar_regras(_doc(), None, [(_meta(), regra_x)]) == []


def test_excecao_generica_vira_aviso():
    def quebra(ctx):
        raise RuntimeError("boom")
        yield
    r = executar_regras(_doc(), None, [(_meta(id="QUEBRA"), quebra)])
    assert len(r) == 1 and r[0].severidade == Severidade.AVISO
    assert "Falha interna ao executar regra QUEBRA" in r[0].mensagem and "boom" in r[0].mensagem


def test_ordem_respeitada():
    def f(txt):
        def _f(ctx):
            yield ctx.achado(txt)
        return _f
    r = executar_regras(_doc(), None, [(_meta("B", ordem=200), f("segunda")),
                                       (_meta("A", ordem=100), f("primeira"))])
    assert [a.mensagem for a in r] == ["primeira", "segunda"]


def test_provavel_rejeicao_prefere_xsd():
    regra_ = Achado(Severidade.ERRO, Camada.REGRA, "r", "f", codigo_rejeicao="564")
    xsd = Achado(Severidade.ERRO, Camada.XSD, "x", "f", codigo_rejeicao="225")
    sem_codigo = Achado(Severidade.ERRO, Camada.REGRA, "s", "f")
    assert provavel_rejeicao([sem_codigo, regra_, xsd]) is xsd
    assert provavel_rejeicao([sem_codigo, regra_]) is regra_
    assert provavel_rejeicao([sem_codigo]) is None


def test_id_duplicado_levanta(monkeypatch):
    monkeypatch.setattr(motor, "REGRAS", [])
    kw = dict(id="DUP", codigo_rejeicao=None, documentos={"nfe"}, modelos={55},
              vigencia=(date(2010, 1, 1), None), fonte="f")
    regra(**kw)(_dispara)
    with pytest.raises(ValueError):
        regra(**kw)(_dispara)


def test_exigir():
    assert exigir(Decimal("1")) == Decimal("1")
    with pytest.raises(CampoAusente):
        exigir(None)


def test_valor_ilegivel_na_soma_nao_vira_zero():
    """Valor malformado ("1,00") não pode ser somado como zero: geraria 535 falso (o XSD já aponta o formato)."""
    from tests.fabrica import montar_nfe
    from tests.regras.util import codigos, rodar
    x = montar_nfe().replace(b"<indTot>", b"<vFrete>1,00</vFrete><indTot>", 1)
    x = x.replace(b"<vFrete>0.00</vFrete>", b"<vFrete>1.00</vFrete>", 1)
    assert b"<vFrete>1.00</vFrete>" in x
    assert "535" not in codigos(rodar(x, "NFE-SOMA-ICMSTOT"))


def test_item_com_nan_nao_impede_conferir_os_outros_629():
    from decimal import Decimal
    from tests.fabrica import montar_nfe
    from tests.regras.util import codigos, rodar
    x = montar_nfe(itens=((Decimal("1"), Decimal("10.00"), Decimal("10.00"), "5102"),) * 2)
    x = x.replace(b"<vProd>10.00</vProd><indTot>", b"<vProd>NaN</vProd><indTot>", 1)
    x = x.replace(b"<vProd>10.00</vProd><indTot>", b"<vProd>99.00</vProd><indTot>", 1)
    assert codigos(rodar(x, "NFE-ITEM-VPROD")) == ["629"]

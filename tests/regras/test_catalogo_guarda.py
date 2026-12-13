from datetime import date

import pytest

from tests.fabrica import montar_nfe
from validador.base.rejeicoes import catalogo_nfe
from validador.cli import main
from validador.core.achado import Severidade
from validador.regras import motor
from validador.regras.motor import regra


def _reg(cod):
    return regra(id=f"T-{cod}", codigo_rejeicao=cod, documentos={"nfe"}, modelos={55},
                 vigencia=(date(2010, 1, 1), None), fonte="t")


def test_codigo_inexistente_no_catalogo_falha_no_registro():
    with pytest.raises(ValueError, match="9999"):
        _reg("9999")(lambda ctx: [])
    assert not any(m.id == "T-9999" for m, _ in motor.REGRAS)


def test_toda_regra_registrada_com_codigo_existe_no_catalogo():
    motor.carregar_regras()
    cat = catalogo_nfe()
    for meta, _ in motor.REGRAS:
        assert meta.codigo_rejeicao is None or meta.codigo_rejeicao in cat, meta.id


def test_mensagem_do_catalogo_substitui_nitem(monkeypatch):
    motor.carregar_regras()
    meta = next(m for m, _ in motor.REGRAS if m.codigo_rejeicao == "629")
    from validador.core.documento import DocumentoFiscal
    from validador.regras.motor import ContextoRegra
    ctx = ContextoRegra(None, None, meta)  # só monta mensagem: sem documento
    a = ctx.achado_rejeicao("629", None, nItem=3)
    assert a.codigo_rejeicao == "629" and "[nItem: 3]" in a.mensagem and "999" not in a.mensagem
    assert a.severidade == Severidade.ERRO


def test_cli_cobertura_imprime_totais_por_estado(capsys):
    assert main(["cobertura"]) == 0
    saida = capsys.readouterr().out
    for estado in ("implementada", "pendente", "fora_do_escopo"):
        assert estado in saida
    assert "total" in saida.lower()

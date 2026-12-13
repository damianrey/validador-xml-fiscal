"""Piso de cobertura das rejeições da NF-e/NFC-e: não pode regredir sem alguém perceber."""
from collections import Counter

from validador.base.rejeicoes import catalogo_nfe, cobertura

PISO_IMPLEMENTADAS = 337


def test_cobertura_minima():
    c = Counter(estado for _, estado in cobertura())
    assert c["implementada"] >= PISO_IMPLEMENTADAS


def test_todo_codigo_fora_do_escopo_nao_e_offline():
    cat = catalogo_nfe()
    for cod, estado in cobertura():
        if estado == "fora_do_escopo":
            assert cat[cod].classe in ("online", "servico"), cod


def test_codigos_implementados_existem_no_catalogo():
    cat = catalogo_nfe()
    assert all(cod in cat for cod, estado in cobertura() if estado == "implementada")


def test_catalogo_tem_todas_as_fontes_do_levantamento():
    fontes = {o.fonte for r in catalogo_nfe().values() for o in r.ocorrencias}
    assert any(f.startswith("MOC 7.0") for f in fontes)
    assert any("2025.002" in f for f in fontes)

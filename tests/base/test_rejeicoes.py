from validador.base.rejeicoes import catalogo_nfe, cobertura

IMPLEMENTADAS = {"207", "225", "236", "273", "297", "298", "502", "564", "610", "629"}


def test_catalogo_tem_codigos_com_mensagem_e_fonte():
    cat = catalogo_nfe()
    assert len(cat) > 900
    for c, r in cat.items():
        assert c.isdigit() and r.codigo == c and r.ocorrencias
        assert r.mensagem and all(o.fonte and o.versao for o in r.ocorrencias)


def test_classe_valida_e_todas_presentes():
    classes = {r.classe for r in catalogo_nfe().values()}
    assert classes == {"offline", "online", "servico"}


def test_reforma_esta_no_catalogo():
    cat = catalogo_nfe()
    assert any(o.fonte.startswith("NT 2025.002") for r in cat.values() for o in r.ocorrencias)
    assert max(int(c) for c in cat) >= 1000


def test_codigos_ja_implementados_existem_no_catalogo():
    cat = catalogo_nfe()
    ausentes = IMPLEMENTADAS - set(cat)
    assert not ausentes, ausentes


def test_cobertura_lista_implementadas():
    estados = dict(cobertura())
    assert {c for c, e in estados.items() if e == "implementada"} == IMPLEMENTADAS
    assert set(estados.values()) <= {"implementada", "pendente", "fora_do_escopo"}

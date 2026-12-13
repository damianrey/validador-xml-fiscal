import pytest

from validador.danfe.codigo_barras import _LARGURAS, modulos_code128c, valores_code128c


def test_valores_exemplo_conhecido():
    assert valores_code128c("123456") == [105, 12, 34, 56, 44, 106]  # (105+12+68+168) % 103 = 44


def test_chave_de_44_digitos_tem_277_modulos():
    m = modulos_code128c("3" * 44)
    assert len(m) == 11 * (1 + 22 + 1) + 13 and set(m) == {"1", "0"}


def test_padroes_de_inicio_e_fim():
    m = modulos_code128c("00")
    assert m.startswith("11010011100")  # start C (105)
    assert m[11:22] == "11011001100"  # valor 0
    assert m.endswith("1100011101011")  # stop (106)


def test_tabela_tem_107_padroes_validos():
    assert len(_LARGURAS) == 107
    for i, p in enumerate(_LARGURAS):
        assert sum(int(c) for c in p) == (13 if i == 106 else 11), i
    assert len(set(_LARGURAS)) == 107


@pytest.mark.parametrize("ruim", ["123", "12a4", ""])
def test_entrada_invalida(ruim):
    with pytest.raises(ValueError):
        valores_code128c(ruim)

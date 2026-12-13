"""Code 128 subconjunto C (pares de dígitos) para a chave de acesso da NF-e. Sem Qt."""
from __future__ import annotations

# Larguras alternadas barra/espaço de cada valor 0-106 (106 = stop, 7 elementos).
_LARGURAS = """212222 222122 222221 121223 121322 131222 122213 122312 132212 221213
221312 231212 112232 122132 122231 113222 123122 123221 223211 221132
221231 213212 223112 312131 311222 321122 321221 312212 322112 322211
212123 212321 232121 111323 131123 131321 112313 132113 132311 211313
231113 231311 112133 112331 132131 113123 113321 133121 313121 211331
231131 213113 213311 213131 311123 311321 331121 312113 312311 332111
314111 221411 431111 111224 111422 121124 121421 141122 141221 112214
112412 122114 122411 142112 142211 241211 221114 413111 241112 134111
111242 121142 121241 114212 124112 124211 411212 421112 421211 212141
214121 412121 111143 111341 131141 114113 114311 411113 411311 113141
114131 311141 411131 211412 211214 211232 2331112""".split()

_START_C = 105
_STOP = 106


def valores_code128c(digitos: str) -> list[int]:
    if not digitos or len(digitos) % 2 or not (digitos.isascii() and digitos.isdigit()):
        raise ValueError("Code 128C exige um número par de dígitos")
    dados = [int(digitos[i:i + 2]) for i in range(0, len(digitos), 2)]
    soma = _START_C + sum(i * v for i, v in enumerate(dados, start=1))
    return [_START_C, *dados, soma % 103, _STOP]


def modulos_code128c(digitos: str) -> str:
    saida = []
    for valor in valores_code128c(digitos):
        for i, largura in enumerate(_LARGURAS[valor]):
            saida.append(("1" if i % 2 == 0 else "0") * int(largura))
    return "".join(saida)

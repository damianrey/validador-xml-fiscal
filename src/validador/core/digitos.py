"""Dígitos verificadores (chave de acesso, CNPJ, CPF)."""
from __future__ import annotations


def _valor(c: str) -> int:
    return ord(c) - 48


def dv_chave(chave43: str) -> int:
    """DV da chave de acesso: módulo 11, pesos 2..9 da direita para a esquerda."""
    soma = 0
    peso = 2
    for c in reversed(chave43):
        soma += _valor(c) * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    return 0 if resto in (0, 1) else 11 - resto

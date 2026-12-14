"""Dígitos verificadores (chave de acesso, CNPJ, CPF)."""
from __future__ import annotations

import re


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


def _dv_mod11(valores: list[int]) -> int:
    soma, peso = 0, 2
    for v in reversed(valores):
        soma += v * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


_RE_CHAVE = re.compile(r"[0-9]{6}[0-9A-Z]{12}[0-9]{26}")


def chave_formato_ok(chave: str | None) -> bool:
    """Formato da chave de acesso (TChNFe): CNPJ do emitente pode ser alfanumérico (NT 2026.004)."""
    return bool(chave) and _RE_CHAVE.fullmatch(chave) is not None


def cnpj_valido(cnpj: str) -> bool:
    """CNPJ numérico ou alfanumérico (12 posições [0-9A-Z] + 2 DV numéricos)."""
    if len(cnpj) != 14 or not re.fullmatch(r"[0-9A-Z]{12}[0-9]{2}", cnpj):
        return False
    if len(set(cnpj)) == 1:
        return False
    vals = [_valor(c) for c in cnpj]
    dv1 = _dv_mod11(vals[:12])
    dv2 = _dv_mod11(vals[:12] + [dv1])
    return vals[12] == dv1 and vals[13] == dv2


def cpf_valido(cpf: str) -> bool:
    if len(cpf) != 11 or not cpf.isdigit() or len(set(cpf)) == 1:
        return False
    nums = [int(c) for c in cpf]
    for n in (9, 10):
        soma = sum(v * p for v, p in zip(nums[:n], range(n + 1, 1, -1)))
        dv = (soma * 10) % 11 % 10
        if nums[n] != dv:
            return False
    return True

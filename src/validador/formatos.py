"""Formatadores de exibição comuns ao espelho e ao DANFE (sem Qt). Só a forma muda."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation


def decimal(v: str) -> str:
    try:
        d = Decimal(v)
    except InvalidOperation:
        return v
    exp = d.as_tuple().exponent
    if not d.is_finite() or not isinstance(exp, int) or abs(exp) > 30 or d.adjusted() > 30:
        return v  # texto fora do normal fica como está no XML
    casas = max(2, -d.as_tuple().exponent) if d.as_tuple().exponent < 0 else 2
    txt = f"{d:,.{casas}f}"
    return txt.replace(",", "X").replace(".", ",").replace("X", ".")


def cnpj(v: str) -> str:
    return f"{v[:2]}.{v[2:5]}.{v[5:8]}/{v[8:12]}-{v[12:]}" if len(v) == 14 else v


def cpf(v: str) -> str:
    return f"{v[:3]}.{v[3:6]}.{v[6:9]}-{v[9:]}" if len(v) == 11 and v.isdigit() else v


def cep(v: str) -> str:
    return f"{v[:5]}-{v[5:]}" if len(v) == 8 and v.isdigit() else v


def data(v: str) -> str:
    try:
        return datetime.fromisoformat(v).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return v


def data_curta(v: str) -> str:
    try:
        return datetime.fromisoformat(v).strftime("%d/%m/%Y")
    except ValueError:
        return v


def hora(v: str) -> str:
    try:
        return datetime.fromisoformat(v).strftime("%H:%M:%S")
    except ValueError:
        return v


def tabela(t: dict[str, str]):
    return lambda v: f"{v} - {t[v]}" if v in t else v

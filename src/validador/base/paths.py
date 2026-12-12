"""Localização das pastas do app (portátil, ao lado do executável)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

SUBPASTAS = ("pacotes", "base", "logs")


def _congelado() -> bool:
    return bool(getattr(sys, "frozen", False))


def _raiz_repo() -> Path:
    return Path(__file__).resolve().parents[3]


def pasta_app() -> Path:
    return Path(sys.executable).parent if _congelado() else _raiz_repo()


def pasta_embutida() -> Path:
    if _congelado():
        return Path(getattr(sys, "_MEIPASS", pasta_app())) / "base_embutida"
    return _raiz_repo() / "base_embutida"


def _gravavel(pasta: Path) -> bool:
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        teste = pasta / f".escrita_teste_{os.getpid()}"
        teste.write_text("x")
        teste.unlink()
        return True
    except OSError:
        return False


def pasta_dados(app: Path | None = None) -> tuple[Path, bool]:
    """Retorna (pasta de dados, portátil). Fallback em %LOCALAPPDATA%."""
    if app is None:
        app = pasta_app() if _congelado() else _raiz_repo() / "dados_dev"
    if _gravavel(app):
        pasta, portatil = app, True
    else:
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        pasta, portatil = Path(base) / "ValidadorXMLFiscal", False
    for sub in SUBPASTAS:
        (pasta / sub).mkdir(parents=True, exist_ok=True)
    return pasta, portatil

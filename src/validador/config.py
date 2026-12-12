"""Preferências em config.ini (ao lado do executável); tolerante a arquivo ruim."""
from __future__ import annotations

import configparser
from dataclasses import dataclass, field
from pathlib import Path

ARQUIVO = "config.ini"
SECAO = "geral"
_SEVERIDADES = ["ERRO", "AVISO", "INFO"]


def _lista(texto: str) -> list[str]:
    return [p.strip() for p in texto.split(",") if p.strip()]


@dataclass
class Config:
    ultima_pasta: str = ""
    pasta_rede: str = ""
    recursivo: bool = True
    filtro_severidades: list[str] = field(default_factory=lambda: list(_SEVERIDADES))
    filtro_camadas: list[str] = field(default_factory=list)
    problema: str = ""

    @classmethod
    def carregar(cls, pasta: Path) -> Config:
        cfg = cls()
        parser = configparser.ConfigParser(interpolation=None)
        try:
            parser.read_string((pasta / ARQUIVO).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return cfg
        except (OSError, UnicodeError, configparser.Error):
            cfg.problema = f"{ARQUIVO} ilegível ou inválido em {pasta}; usando as preferências padrão."
            return cfg
        if not parser.has_section(SECAO):
            return cfg
        sec = parser[SECAO]
        cfg.ultima_pasta = sec.get("ultima_pasta", "")
        cfg.pasta_rede = sec.get("pasta_rede", "")
        try:
            cfg.recursivo = sec.getboolean("recursivo", fallback=True)
        except ValueError:
            cfg.recursivo = True
            cfg.problema = f"{ARQUIVO} tem valor inválido em 'recursivo'; usando o padrão."
        sev = [s for s in _lista(sec.get("filtro_severidades", "")) if s in _SEVERIDADES]
        if "filtro_severidades" in sec and sev:
            cfg.filtro_severidades = sev
        cfg.filtro_camadas = _lista(sec.get("filtro_camadas", ""))
        return cfg

    def salvar(self, pasta: Path) -> bool:
        parser = configparser.ConfigParser(interpolation=None)
        parser[SECAO] = {
            "ultima_pasta": self.ultima_pasta,
            "pasta_rede": self.pasta_rede,
            "recursivo": "true" if self.recursivo else "false",
            "filtro_severidades": ",".join(self.filtro_severidades),
            "filtro_camadas": ",".join(self.filtro_camadas),
        }
        import io
        buf = io.StringIO()
        parser.write(buf)
        try:
            (pasta / ARQUIVO).write_text(buf.getvalue(), encoding="utf-8")
        except OSError:
            return False
        return True

"""Script do mantenedor: embute um zip oficial de PL na base do app e atualiza o catálogo.

Uso: python tools/embutir_pl.py <zip> --vigencia AAAA-MM-DD --nt "NT 20xx.xxx vX"
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from validador.base.catalogo import EntradaCatalogo, carregar_catalogo  # noqa: E402
from validador.base.importador import importar_zip  # noqa: E402
from validador.base.pacote import PacoteSchemas  # noqa: E402


def embutir(zip_path: Path, vigencia: date, nt: str, raiz: Path) -> PacoteSchemas:
    """Importa o zip em <raiz>/schemas/<PL> (origem 'embutida') e grava no catálogo."""
    schemas = raiz / "schemas"
    schemas.mkdir(parents=True, exist_ok=True)
    catalogo_path = raiz / "catalogo_pl.json"
    catalogo = [e for e in carregar_catalogo(catalogo_path) if e.pl_id != zip_path.stem]
    provisoria = EntradaCatalogo(zip_path.stem, "", "", nt, vigencia, None)
    pacote = importar_zip(zip_path, schemas, [provisoria], lambda _: None, origem="embutida")
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(pacote.diretorio.glob("*.xsd"))}
    final = EntradaCatalogo(pacote.pl_id, pacote.documento, pacote.layout, nt, vigencia, None,
                            pacote.xsd_raiz, hashes)
    catalogo.append(final)
    dados = {"versao": date.today().isoformat(), "pls": [
        {"pl_id": e.pl_id, "documento": e.documento, "layout": e.layout, "nt": e.nt,
         "vigencia_inicio": e.vigencia_inicio.isoformat(),
         "vigencia_fim": e.vigencia_fim.isoformat() if e.vigencia_fim else None,
         "xsd_raiz": e.xsd_raiz, "hashes": e.hashes} for e in catalogo]}
    catalogo_path.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    return pacote


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", type=Path)
    ap.add_argument("--vigencia", required=True, type=date.fromisoformat)
    ap.add_argument("--nt", required=True)
    args = ap.parse_args()
    p = embutir(args.zip, args.vigencia, args.nt, REPO / "base_embutida")
    print(f"Embutido: {p.pl_id} ({p.documento} {p.layout}) vigência {p.vigencia_inicio}")


if __name__ == "__main__":
    main()

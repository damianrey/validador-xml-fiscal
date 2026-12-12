"""Script do mantenedor: embute um zip oficial de PL na base do app e atualiza o catálogo.

Uso: python tools/embutir_pl.py <zip> --vigencia AAAA-MM-DD --nt "NT 20xx.xxx vX"
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from validador.base.catalogo import EntradaCatalogo, carregar_catalogo  # noqa: E402
from validador.base.importador import importar_zip  # noqa: E402
from validador.base.pacote import PacoteSchemas  # noqa: E402


# Wrappers oficiais que os PLs recentes de NF-e não redistribuem (só incluem leiauteNFe_v4.00.xsd).
WRAPPERS_COMPLEMENTO = ("procNFe_v4.00.xsd", "enviNFe_v4.00.xsd")


def _com_complemento(zip_path: Path, complemento: Path, pasta: Path) -> Path:
    """Gera um zip temporário = zip_path + wrappers oficiais copiados de `complemento`."""
    saida = pasta / zip_path.name
    with zipfile.ZipFile(zip_path) as base, zipfile.ZipFile(complemento) as comp,             zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as out:
        nomes_base = set()
        for info in base.infolist():
            if not info.is_dir():
                out.writestr(info.filename, base.read(info))
                nomes_base.add(Path(info.filename).name)
        for info in comp.infolist():
            nome = Path(info.filename).name
            if nome in WRAPPERS_COMPLEMENTO and nome not in nomes_base:
                out.writestr(nome, comp.read(info))
    return saida


def embutir(zip_path: Path, vigencia: date, nt: str, raiz: Path, *,
            complemento: Path | None = None, provisoria: bool = False) -> PacoteSchemas:
    """Importa o zip em <raiz>/schemas/<PL> (origem 'embutida') e grava no catálogo.

    complemento: zip de outro PL de onde copiar procNFe/enviNFe (PLs recentes não os trazem).
    provisoria: vigência é só a data de publicação; registra como "não confirmada".
    """
    schemas = raiz / "schemas"
    schemas.mkdir(parents=True, exist_ok=True)
    catalogo_path = raiz / "catalogo_pl.json"
    catalogo = [e for e in carregar_catalogo(catalogo_path) if e.pl_id != zip_path.stem]
    provisorio = EntradaCatalogo(zip_path.stem, "", "", nt, vigencia, None,
                                 confirmada=not provisoria)
    with tempfile.TemporaryDirectory() as tmp:
        origem = _com_complemento(zip_path, complemento, Path(tmp)) if complemento else zip_path
        pacote = importar_zip(origem, schemas, [provisorio], lambda _: None, origem="embutida")
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(pacote.diretorio.glob("*.xsd"))}
    final = EntradaCatalogo(pacote.pl_id, pacote.documento, pacote.layout, nt, vigencia, None,
                            pacote.xsd_raiz, hashes, confirmada=not provisoria)
    catalogo.append(final)
    dados = {"versao": date.today().isoformat(), "pls": [
        {"pl_id": e.pl_id, "documento": e.documento, "layout": e.layout, "nt": e.nt,
         "vigencia_inicio": e.vigencia_inicio.isoformat(),
         "vigencia_fim": e.vigencia_fim.isoformat() if e.vigencia_fim else None,
         "vigencia_confirmada": e.confirmada,
         "xsd_raiz": e.xsd_raiz, "hashes": e.hashes} for e in catalogo]}
    catalogo_path.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    return pacote


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", type=Path)
    ap.add_argument("--vigencia", required=True, type=date.fromisoformat)
    ap.add_argument("--nt", required=True)
    ap.add_argument("--complemento", type=Path,
                    help="zip de PL de onde copiar procNFe/enviNFe (PLs recentes de NF-e)")
    ap.add_argument("--provisoria", action="store_true",
                    help="vigência é a data de publicação; marcar como não confirmada")
    args = ap.parse_args()
    p = embutir(args.zip, args.vigencia, args.nt, REPO / "base_embutida",
                complemento=args.complemento, provisoria=args.provisoria)
    conf = "não confirmada" if args.provisoria else "confirmada"
    print(f"Embutido: {p.pl_id} ({p.documento} {p.layout}) vigência {p.vigencia_inicio} ({conf})")


if __name__ == "__main__":
    main()

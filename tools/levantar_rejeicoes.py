"""Gera o catalogo de rejeicoes da NF-e a partir do MOC Anexo I e das NTs (PDFs locais).

Uso: python tools/levantar_rejeicoes.py PASTA_PDFS base_embutida/rejeicoes/nfe.json [levantamento.md]
Cada FONTE abaixo e um PDF (nome parcial) com rotulo e data de publicacao. Le as tabelas de regras
(campo, modelo, regra, aplicabilidade, codigo, mensagem) e, no MOC, o apendice de codigos.
`classe` e HEURISTICA por palavras-chave (offline/online); precisa de revisao humana.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pymupdf

# (trecho do nome do arquivo, rotulo da fonte, versao, publicacao ISO ou None = revisar)
FONTES = [
    ("ANEXO I", "MOC 7.0 Anexo I", "7.00", "2020-11-04"),
    ("NT_2025.002", "NT 2025.002 (RTC IBS/CBS/IS)", "1.61", None),
    ("NT2025.001", "NT 2025.001 (NFC-e QR-Code v3)", "1.03", None),
    ("NT_2026.002", "NT 2026.002 (DANFE simplificado/offline)", "1.11", None),
    ("NT2026.007", "NT 2026.007 (NF-e sem IE)", "1.11", None),
    ("NT_2026.008", "NT 2026.008 (valor liquido RTC)", "1.02", None),
]
def _implementados() -> set[str]:
    """Códigos que as regras do aplicativo realmente emitem (lidos do próprio aplicativo, via venv)."""
    import subprocess
    raiz = Path(__file__).resolve().parent.parent
    py = raiz / ".venv" / "Scripts" / "python.exe"
    saida = subprocess.run([str(py), "-m", "validador.cli", "cobertura", "--listar", "implementada"],
                           capture_output=True, text=True, encoding="utf-8", cwd=raiz, check=True).stdout
    return {l.split()[0] for l in saida.splitlines() if l.strip() and l.split()[0].isdigit()}


IMPLEMENTADOS = _implementados()
ONLINE = re.compile(
    r"cadastr|duplicidade|n[ãa]o consta|credenciad|situa[çc][ãa]o|habilitad|consulta|"
    r"cancelad|denegad|inutiliz|prazo|webservice|web service|certificado|lcr|revogad|"
    r"sefaz|ccc|lcc|rntrc|protocolo|base de dados", re.I)
_lim = lambda s: re.sub(r"\s+", " ", s or "").strip()  # noqa: E731


def _linhas(pdf: Path):
    for pn, pag in enumerate(pymupdf.open(pdf), 1):
        try:
            tabs = pag.find_tables().tables
        except Exception:  # noqa: BLE001
            continue
        for tb in tabs:
            for r in tb.extract():
                c = [_lim(x) for x in r]
                msg = next((x for x in c if x.startswith("Rejei")), None)
                if msg is None:
                    continue
                i = c.index(msg)
                cod = next((x for x in reversed(c[:i]) if re.fullmatch(r"\d{3,4}", x)), None)
                if cod is None:
                    continue
                aplic = next((x for x in c if re.fullmatch(r"(Obrig|Facul|Opc)\.?.*", x)), "")
                yield dict(codigo=cod, campo=c[0],
                           mensagem=re.sub(r"^Rejeição:\s*", "", msg) or "(mensagem truncada no PDF; ver a fonte)",
                           modelo=c[1] if re.fullmatch(r"[\d/ ,]+", c[1] or "") else "",
                           regra=c[2] if len(c) > 2 else "", aplic=aplic, pagina=pn)


def _apendice(pdf: Path) -> dict[str, str]:
    texto = "\n".join(p.get_text() for p in pymupdf.open(pdf))
    ap: dict[str, str] = {}
    for m in re.finditer(r"(?m)^\s*(\d{3,4})\s+(Rejeição:.*)$", texto):
        ap.setdefault(m.group(1), _lim(re.sub(r"^Rejeição:\s*", "", m.group(2))))
    return ap


def main(pasta: str, saida: str, md: str | None = None) -> None:
    cat: dict[str, dict] = {}
    for trecho, rotulo, versao, publ in FONTES:
        pdfs = [p for p in Path(pasta).glob("*.pdf") if trecho in p.name]
        if not pdfs:
            print("AUSENTE:", trecho)
            continue
        fonte = dict(fonte=rotulo, versao=versao, publicacao=publ, arquivo=pdfs[0].name)
        vistos = set()
        for l in _linhas(pdfs[0]):
            ch = (l["codigo"], l["campo"])
            if ch in vistos:
                continue
            vistos.add(ch)
            e = cat.setdefault(l["codigo"], dict(codigo=l["codigo"], ocorrencias=[]))
            e["ocorrencias"].append({**l, **fonte})
        if trecho == "ANEXO I":
            for cod, msg in _apendice(pdfs[0]).items():
                e = cat.setdefault(cod, dict(codigo=cod, ocorrencias=[]))
                if not e["ocorrencias"]:
                    e["ocorrencias"].append(dict(codigo=cod, mensagem=msg, campo="", modelo="", regra="",
                                                 aplic="", pagina=None, **fonte))
    for e in cat.values():
        txt = " ".join(o["regra"] + " " + o["mensagem"] for o in e["ocorrencias"])
        sem_regra = all(not o["regra"] for o in e["ocorrencias"])
        e["classe"] = "servico" if sem_regra else ("online" if ONLINE.search(txt) else "offline")
    ordem = sorted(cat.values(), key=lambda e: int(e["codigo"]))
    Path(saida).parent.mkdir(parents=True, exist_ok=True)
    Path(saida).write_text(json.dumps(
        dict(gerado_por="tools/levantar_rejeicoes.py", fontes=[dict(rotulo=f[1], versao=f[2]) for f in FONTES],
             rejeicoes=ordem), ensure_ascii=False, indent=1), encoding="utf-8")
    cl = {k: sum(e["classe"] == k for e in ordem) for k in ("offline", "online", "servico")}
    print(len(ordem), "codigos", cl)
    if md:
        linhas = ["# Levantamento de rejeições da NF-e\n",
                  f"Gerado por `tools/levantar_rejeicoes.py`: {len(ordem)} códigos ({cl['offline']} offline, "
                  f"{cl['online']} dependem da SEFAZ/cadastro, {cl['servico']} de nível de serviço). "
                  "Classe é heurística, revisar.\n", "| Cód | Mensagem | Fonte | Classe | Impl. |", "|---|---|---|---|---|"]
        for e in ordem:
            o = e["ocorrencias"][-1]
            linhas.append(f"| {e['codigo']} | {o['mensagem'].replace('|', '/')[:100]} | {o['fonte']} | "
                          f"{e['classe']} | {'sim' if e['codigo'] in IMPLEMENTADOS else ''} |")
        Path(md).write_text("\n".join(linhas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:4])

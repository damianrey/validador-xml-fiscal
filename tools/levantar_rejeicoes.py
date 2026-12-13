"""Gera o levantamento de rejeicoes a partir do MOC Anexo I (PDF local, fora do repositorio).

Uso: python tools/levantar_rejeicoes.py MOC7_Anexo_I.pdf saida.md
Le (1) as tabelas de regras de validacao (campo, modelo, regra, aplicabilidade, codigo, mensagem) e
(2) o apendice de codigos. A classificacao 'offline?' e uma HEURISTICA por palavras-chave: marca o
que parece depender de cadastro/estado da SEFAZ; precisa de revisao humana antes de virar regra.
"""
from __future__ import annotations

import re
import sys

import pymupdf

IMPLEMENTADOS = {"207": "xml_cnpj", "225": "xsd", "236": "chave", "273": "municipio", "297": "assinatura",
                 "298": "assinatura", "502": "chave", "564": "totais", "610": "totais", "629": "itens"}
ONLINE = re.compile(
    r"cadastr|duplicidade|n[ãa]o consta|credenciad|situa[çc][ãa]o|habilitad|consulta|autorizad[ao] |"
    r"cancelad|denegad|inutiliz|prazo|webservice|web service|ambiente|certificado|lcr|revogad|"
    r"sefaz|contribuinte (?:n[ãa]o|em)|ie do (?:emit|dest).*(?:n[ãa]o|inv)|ncm .*n[ãa]o|cest|cnae|"
    r"regime especial|conv[êe]nio|protocolo|rntrc|gtin.*inexist|ra[íi]z", re.I)


def ler(pdf: str):
    ap: dict[str, str] = {}
    texto = "\n".join(p.get_text() for p in pymupdf.open(pdf))
    for m in re.finditer(r"(?m)^\s*(\d{3})\s+(Rejeição:.*)$", texto):
        ap.setdefault(m.group(1), re.sub(r"\s+", " ", m.group(2)))
    linhas = {}
    for pn, p in enumerate(pymupdf.open(pdf), 1):
        try:
            tabs = p.find_tables().tables
        except Exception:  # noqa: BLE001
            continue
        for tb in tabs:
            for r in tb.extract():
                if len(r) >= 7 and re.fullmatch(r"\d{3}", (r[4] or "").strip()):
                    lim = lambda s: re.sub(r"\s+", " ", (s or "")).strip()  # noqa: E731
                    linhas.setdefault(r[4].strip(), []).append(
                        dict(pag=pn, campo=lim(r[0]), modelo=lim(r[1]), regra=lim(r[2]), aplic=lim(r[3]),
                             msg=lim(r[6])))
    return ap, linhas


def main(pdf: str, saida: str) -> None:
    ap, linhas = ler(pdf)
    cods = sorted(set(ap) | set(linhas))
    com_regra = [c for c in cods if c in linhas]
    off = [c for c in com_regra if not any(ONLINE.search(l["regra"] + " " + l["msg"]) for l in linhas[c]) ]
    out = ["# Levantamento de rejeições — MOC 7.0 Anexo I (cópia Confaz, 09/12/2020)\n",
           "Gerado por `tools/levantar_rejeicoes.py`. **Fonte desatualizada**: não inclui rejeições criadas por "
           "NTs posteriores a dez/2020 (ex.: Reforma Tributária). A coluna *Offline?* é heurística (palavras-chave) "
           "e precisa de revisão humana.\n",
           f"- Códigos distintos no apêndice: {len(ap)}; com regra em tabela: {len(linhas)}; união: {len(cods)}",
           f"- Candidatas a verificação offline (heurística): {len(off)}",
           f"- Já implementadas: {len(IMPLEMENTADOS)} ({', '.join(sorted(IMPLEMENTADOS))})\n",
           "| Cód | Mensagem | Modelo | Campo | Aplic. | Offline? | Impl. |", "|---|---|---|---|---|---|---|"]
    for c in cods:
        ls = linhas.get(c, [])
        msg = (ls[0]["msg"] if ls else ap.get(c, "")).replace("Rejeição: ", "").replace("|", "/")[:110]
        modelo = ", ".join(sorted({l["modelo"] for l in ls if l["modelo"]})) or "-"
        campo = ", ".join(sorted({l["campo"] for l in ls if l["campo"]}))[:40] or "-"
        aplic = ", ".join(sorted({l["aplic"] for l in ls if l["aplic"]})) or "-"
        if not ls:
            of = "?"
        else:
            of = "sim" if c in off else "não"
        out.append(f"| {c} | {msg} | {modelo} | {campo} | {aplic} | {of} | {IMPLEMENTADOS.get(c, '')} |")
    open(saida, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(len(cods), "codigos;", len(off), "offline;", len(IMPLEMENTADOS), "implementados")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

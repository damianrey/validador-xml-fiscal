"""Converte as planilhas oficiais da Reforma Tributária (IT 2025.002) em CSVs de base_embutida/tabelas/.

Uso: python tools/importar_tabelas_rtc.py PASTA_COM_AS_PLANILHAS
Depois: python tools/gerar_tabelas_db.py
"""
from __future__ import annotations

import csv
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from xlsx_simples import ler  # noqa: E402

DESTINO = Path(__file__).resolve().parents[1] / "base_embutida" / "tabelas"


def _data(v: str) -> str:
    """Serial do Excel -> AAAAMMDD ('' se vazio)."""
    if not v:
        return ""
    return (date(1899, 12, 30) + timedelta(days=int(float(v)))).strftime("%Y%m%d")


def _gravar(nome: str, cab: list[str], linhas: list[list[str]]) -> None:
    with (DESTINO / f"{nome}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(cab)
        w.writerows(linhas)
    print(nome, len(linhas), "linhas")


def _col(cab: list[str], nome: str) -> int:
    return [c.strip().replace("\n", " ") for c in cab].index(nome)


def main(pasta: Path) -> None:
    classes = next(p for p in pasta.glob("Tabela IT 2025.002*cClassTrib*.xlsx"))
    cred = next(p for p in pasta.glob("IT 2025.002*cCredPres*.xlsx"))
    wb = ler(classes)
    cc = next(v for k, v in wb.items() if k.startswith("cClass"))
    cst = next(v for k, v in wb.items() if k.startswith("CST"))
    # CST: ind_* (colunas 2..9)
    cab = ["cst", "descricao", "ind_gIBSCBS", "ind_gIBSCBSMono", "ind_gRed", "ind_gDif", "ind_gTransfCred",
           "ind_gCredPresIBSZFM", "ind_gAjusteCompet", "ind_RedutorBC"]
    _gravar("cst_ibscbs", cab, [r[:10] + [""] * (10 - len(r[:10])) for r in cst[1:] if r and r[0].strip().isdigit()])
    # cClassTrib
    h = cc[0]
    campos = ["cClassTrib", "CST-IBS/CBS", "Nome cClassTrib", "Tipo de Alíquota", "pRedIBS", "pRedCBS",
              "ind_gTribRegular", "ind_gCredPresOper", "ind_gMonoPadrao", "ind_gMonoReten", "ind_gMonoRet",
              "ind_gpBioDiferenca", "ind_gEstornoCred", "tpRBSN", "tpDoacao", "dIniVig", "dFimVig",
              "indNFe", "indNFCe"]
    idx = []
    for c in campos:
        idx.append(next(i for i, x in enumerate(h) if x.strip().replace("\n", " ") == c or (c == "Tipo de Alíquota" and x.startswith("Tipo de Al")) or (c == "Nome cClassTrib" and x.startswith("Nome"))))
    linhas = []
    for r in cc[1:]:
        if not r or not r[0].strip():
            continue
        r = r + [""] * (len(h) - len(r))
        v = [r[i].strip() for i in idx]
        v[15], v[16] = _data(v[15]), _data(v[16])
        linhas.append(v)
    _gravar("cclasstrib", ["cclasstrib", "cst", "nome", "tipo_aliquota", "predibs", "predcbs", "ind_gtribregular",
                           "ind_gcredpresoper", "ind_gmonopadrao", "ind_gmonoreten", "ind_gmonoret",
                           "ind_gpbiodiferenca", "ind_gestornocred", "tprbsn", "tpdoacao", "inicio", "fim",
                           "indnfe", "indnfce"], linhas)
    # cCredPres
    cp = ler(cred)["cCredPres"]
    h = cp[0]
    # colunas (índice na planilha): ver cabeçalho da aba cCredPres
    ix = {"ccredpres": 0, "descricao": 1, "apropria_nf": 3, "inddeduzcredpres": 5, "ind_gcbscredpres": 6,
          "ind_gibscredpres": 7, "cclasstrib_ref": 13, "inddecpag": 18, "indnfe": 19, "indnfce": 20}
    for nome, i in ix.items():  # confere o cabeçalho antes de confiar no índice
        esperado = {"ccredpres": "cCredPres", "apropria_nf": "Apropria via NF", "ind_gcbscredpres": "ind_gCBS",
                    "ind_gibscredpres": "ind_gIBS", "inddecpag": "indDecPag", "indnfe": "indNFe", "indnfce": "indNFCe"}.get(nome)
        assert esperado is None or h[i].strip().startswith(esperado), (nome, h[i])
    _gravar("cred_pres", list(ix), [[(r + [""] * len(h))[i].strip() for i in ix.values()] for r in cp[1:] if r and r[0].strip()])


if __name__ == "__main__":
    main(Path(sys.argv[1]))

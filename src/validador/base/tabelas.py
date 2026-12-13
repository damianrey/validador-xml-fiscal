"""Tabelas de domínio (UF/cUF, municípios IBGE, NCM...) em SQLite.

Fonte rastreável: CSVs em `base_embutida/tabelas/` + `fontes.json`. `construir_db` gera o
`tabelas.db` (rodar `tools/gerar_tabelas_db.py`). `Tabelas(pasta)` usa `pasta/../tabelas.db`,
ou monta o banco em memória a partir dos CSVs quando o arquivo não existe; um `tabelas.db`
externo (opcional) substitui o embutido, para atualizar sem reconstruir o executável.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path


def _preencher(con: sqlite3.Connection, pasta_csv: Path) -> None:
    fontes = {}
    if (pasta_csv / "fontes.json").exists():
        fontes = json.loads((pasta_csv / "fontes.json").read_text(encoding="utf-8"))
    con.execute("CREATE TABLE meta (tabela TEXT PRIMARY KEY, fonte TEXT, vigencia TEXT, linhas INTEGER)")
    for arq in sorted(pasta_csv.glob("*.csv")):
        with arq.open(encoding="utf-8", newline="") as f:
            leitor = csv.reader(f, delimiter=";")
            cab = next(leitor)
            nome = arq.stem
            con.execute(f'CREATE TABLE "{nome}" (' + ", ".join(f'"{c}" TEXT' for c in cab) + ")")
            con.executemany(f'INSERT INTO "{nome}" VALUES ({",".join("?" * len(cab))})', leitor)
        con.execute(f'CREATE INDEX "ix_{nome}" ON "{nome}" ("{cab[0]}")')
        n = con.execute(f'SELECT COUNT(*) FROM "{nome}"').fetchone()[0]
        info = fontes.get(nome, {})
        con.execute("INSERT INTO meta VALUES (?,?,?,?)", (nome, info.get("fonte", ""), info.get("vigencia", ""), n))
    con.commit()


def construir_db(pasta_csv: Path, destino: Path) -> None:
    """Cria o arquivo SQLite: uma tabela por CSV (colunas TEXT, índice na 1ª coluna) e a tabela `meta`."""
    destino.unlink(missing_ok=True)
    con = sqlite3.connect(destino)
    try:
        _preencher(con, pasta_csv)
    finally:
        con.close()


class Tabelas:
    def __init__(self, pasta: Path, db_externo: Path | None = None):
        self._pasta = pasta
        embutido = pasta.parent / "tabelas.db"
        if db_externo is not None and db_externo.exists():
            self._con = sqlite3.connect(f"file:{db_externo.as_posix()}?mode=ro", uri=True, check_same_thread=False)
        elif embutido.exists():
            self._con = sqlite3.connect(f"file:{embutido.as_posix()}?mode=ro", uri=True, check_same_thread=False)
        else:
            self._con = sqlite3.connect(":memory:", check_same_thread=False)
            _preencher(self._con, pasta)

    def _um(self, sql: str, *args) -> str | None:
        r = self._con.execute(sql, args).fetchone()
        return r[0] if r else None

    def cuf_para_uf(self, cuf: str) -> str | None:
        return self._um("SELECT uf FROM uf WHERE cuf=?", cuf)

    def uf_para_cuf(self, uf: str) -> str | None:
        return self._um("SELECT cuf FROM uf WHERE uf=?", uf)

    def municipio_existe(self, cmun: str) -> bool:
        return self._um("SELECT 1 FROM municipios WHERE cmun=?", cmun) is not None

    def uf_do_municipio(self, cmun: str) -> str | None:
        return self._um("SELECT uf FROM municipios WHERE cmun=?", cmun)

    def linha(self, tabela: str, chave: str) -> dict[str, str] | None:
        """Linha da tabela cuja 1ª coluna é `chave`, como dicionário (ou None). Só para tabelas embutidas."""
        cur = self._con.execute(f'SELECT * FROM "{tabela}" WHERE rowid = (SELECT rowid FROM "{tabela}" '
                                f'WHERE "{self._primeira(tabela)}"=? LIMIT 1)', (chave,))
        r = cur.fetchone()
        return dict(zip((c[0] for c in cur.description), r)) if r else None

    def _primeira(self, tabela: str) -> str:
        return self._con.execute(f'PRAGMA table_info("{tabela}")').fetchall()[0][1]

    def total(self, tabela: str) -> int:
        return self._um("SELECT linhas FROM meta WHERE tabela=?", tabela) or 0

    def ncm_existe(self, ncm: str, em: str | None = None) -> bool:
        """NCM de 8 posições na tabela do MDIC; `em` (AAAAMMDD) confere a vigência."""
        r = self._con.execute("SELECT inicio, fim FROM ncm WHERE ncm=?", (ncm,)).fetchone()
        return r is not None and (em is None or r[0] <= em <= r[1])

    def utrib_exportacao(self, ncm: str) -> str | None:
        """uTrib exigida na exportação (tabela NCM x uTrib do Comércio Exterior), ou None."""
        return self._um("SELECT utrib FROM ncm_utrib_exportacao WHERE ncm=?", ncm)

    def fontes(self) -> list[tuple[str, str, str, int]]:
        """(tabela, fonte, vigência, linhas) de cada tabela carregada."""
        return list(self._con.execute("SELECT tabela, fonte, vigencia, linhas FROM meta ORDER BY tabela"))

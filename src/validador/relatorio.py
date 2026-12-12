"""Relatório HTML (sem Qt) com os achados e os trechos do XML das linhas apontadas.

O HTML usa só o subconjunto aceito pelo QTextDocument (tabelas e cores inline, sem script),
para servir também de base ao PDF.
"""
from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path

from .base.pacote import PacoteSchemas
from .core.achado import Achado, ResultadoArquivo, Severidade

_COR = {Severidade.ERRO: "#b00020", Severidade.AVISO: "#9a6700", Severidade.INFO: "#1f5fbf"}
_SIMBOLO = {Severidade.ERRO: "✖", Severidade.AVISO: "⚠", Severidade.INFO: "ℹ"}


def trecho_xml(conteudo: bytes, linha: int, contexto: int = 2,
               max_coluna: int = 300) -> list[tuple[int, str, bool]]:
    """Linhas ao redor de `linha` (1-based): (número, texto, destaque)."""
    if not conteudo or linha < 1:
        return []
    linhas = conteudo.split(b"\n")
    if linha > len(linhas):
        return []
    saida = []
    for n in range(max(1, linha - contexto), min(len(linhas), linha + contexto) + 1):
        texto = linhas[n - 1].rstrip(b"\r").decode("utf-8", errors="replace")
        if len(texto) > max_coluna:
            texto = texto[:max_coluna] + "…"
        saida.append((n, texto, n == linha))
    return saida


def _e(valor: object) -> str:
    return escape("" if valor is None else str(valor), quote=True)


def _trechos(res: ResultadoArquivo, conteudo: bytes | None) -> str:
    linhas = sorted({a.linha for a in res.achados if a.linha})
    if not linhas:
        return ""
    if conteudo is None:
        return "<p><i>Trechos do XML: trecho indisponível (arquivo não lido).</i></p>"
    blocos = []
    for n in linhas:
        t = trecho_xml(conteudo, n)
        if not t:
            blocos.append(f"<p><i>Linha {n}: trecho indisponível.</i></p>")
            continue
        corpo = "".join(
            f'<tr><td align="right" width="40">{num}</td>'
            f'<td{" bgcolor=\"#ffe9a8\"" if dest else ""}><tt>{_e(txt)}</tt></td></tr>'
            for num, txt, dest in t)
        blocos.append(f'<p><b>Trecho da linha {n}</b></p><table cellspacing="0" '
                      f'cellpadding="2" width="100%">{corpo}</table>')
    return "".join(blocos)


def _linha_achado(a: Achado) -> str:
    cor = _COR[a.severidade]
    onde = _e(a.xpath or "")
    if a.linha:
        onde += f" (linha {a.linha})"
    return (f'<tr><td><font color="{cor}"><b>{_SIMBOLO[a.severidade]} {_e(a.severidade)}</b></font></td>'
            f"<td>{_e(a.camada)}</td><td>{_e(a.codigo_rejeicao or '')}</td>"
            f"<td>{_e(a.mensagem)}</td><td>{_e(a.fonte)}</td><td>{onde}</td></tr>")


def _secao(res: ResultadoArquivo, conteudo: bytes | None,
           pacotes: dict[str, PacoteSchemas]) -> str:
    pacote = pacotes.get(res.pacote_id or "")
    nao_conf = ""
    if pacote is not None and not pacote.confirmada:
        nao_conf = ' <font color="#9a6700"><b>(vigência não confirmada)</b></font>'
    prov = ""
    if res.provavel_rejeicao is not None:
        p = res.provavel_rejeicao
        prov = (f"<p><b>Provável retorno SEFAZ: {_e(p.codigo_rejeicao)}</b> – "
                f"{_e(p.mensagem)}</p>")
    tabela = ""
    if res.achados:
        tabela = ('<table border="1" cellspacing="0" cellpadding="3" width="100%">'
                  "<tr bgcolor=\"#eeeeee\"><th>Sev.</th><th>Camada</th><th>Código</th>"
                  "<th>Mensagem</th><th>Fonte</th><th>Onde</th></tr>"
                  + "".join(_linha_achado(a) for a in res.achados) + "</table>")
    else:
        tabela = "<p>Nenhum achado.</p>"
    return (f"<h2>{_e(res.caminho.name)}</h2>"
            f"<p>{_e(res.tipo or 'tipo não identificado')} · chave {_e(res.chave or '—')} · "
            f"emitente {_e(res.emitente or '—')}<br>"
            f"Schemas: {_e(res.pacote_id or '—')}{nao_conf} · regras {_e(res.versao_regras)}</p>"
            f"{prov}{tabela}{_trechos(res, conteudo)}")


def gerar_html(resultados: list[ResultadoArquivo], conteudos: dict[Path, bytes],
               pacotes: list[PacoteSchemas], versao_app: str, gerado_em: datetime) -> str:
    por_id = {p.pl_id: p for p in pacotes}
    com_erro = sum(r.tem_erro for r in resultados)
    avisos = sum(r.contagem[Severidade.AVISO] for r in resultados)
    secoes = "".join(_secao(r, conteudos.get(r.caminho), por_id) for r in resultados)
    return (
        '<html><head><meta charset="utf-8"><title>Relatório de validação</title></head>'
        '<body style="font-family: Segoe UI, Arial, sans-serif; font-size: 10pt;">'
        "<h1>Relatório de validação de XML fiscal</h1>"
        f"<p>Validador XML Fiscal {_e(versao_app)} · gerado em {gerado_em:%d/%m/%Y %H:%M}</p>"
        f"<p><b>{len(resultados)} arquivos</b>, {com_erro} com erro, {avisos} avisos</p>"
        f"{secoes}</body></html>")

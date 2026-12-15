"""Interface de linha de comando: `validador validar <arquivo|pasta>` e `validador base`."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .core.achado import ResultadoArquivo, Severidade
from .validador import Ambiente, validar_arquivo, validar_pasta


def _simbolo(r: ResultadoArquivo) -> str:
    if r.tem_erro:
        return "✖"
    return "⚠" if r.contagem[Severidade.AVISO] else "✔"


def _texto(r: ResultadoArquivo) -> str:
    cab = f"{_simbolo(r)} {r.caminho.name}"
    if r.tipo:
        cab += f" — {r.tipo} {r.chave or ''}".rstrip()
    linhas = [cab]
    if r.tipo:
        linhas.append(f"  schemas: {r.pacote_id or '—'} · regras {r.versao_regras}")
    for a in r.achados:
        cod = f" {a.codigo_rejeicao}" if a.codigo_rejeicao else ""
        pos = f" linha {a.linha}" if a.linha else ""
        linhas.append(f"  [{a.severidade}][{a.camada}{cod}] {a.mensagem} ({a.fonte}){pos}")
    return "\n".join(linhas)


def _dh_emi(texto: str) -> datetime:
    """AAAA-MM-DD (meio-dia, fuso -03:00) ou data/hora ISO completa."""
    try:
        if len(texto) == 10:
            return datetime.fromisoformat(texto).replace(hour=12, tzinfo=timezone(timedelta(hours=-3)))
        dh = datetime.fromisoformat(texto)
    except ValueError:
        raise argparse.ArgumentTypeError(f"data inválida: {texto!r} (use AAAA-MM-DD ou AAAA-MM-DDThh:mm:ss-03:00)") from None
    return dh if dh.tzinfo else dh.replace(tzinfo=timezone(timedelta(hours=-3)))


def _validar(args: argparse.Namespace) -> int:
    alvo = Path(args.alvo)
    if not alvo.exists():
        print(f"Alvo não encontrado: {alvo}", file=sys.stderr)
        return 2
    amb = Ambiente.padrao()
    for arq, erro in amb.erros_importacao:
        print(f"Aviso: pacote {arq.name} não importado: {erro}", file=sys.stderr)
    resultados = ([validar_arquivo(alvo, amb, args.dh_emi)] if alvo.is_file()
                  else list(validar_pasta(alvo, amb, args.recursivo, args.dh_emi)))
    if args.formato == "json":
        print(json.dumps([r.para_dict() for r in resultados], ensure_ascii=False, indent=2))
    else:
        for r in resultados:
            print(_texto(r))
        com_erro = sum(r.tem_erro for r in resultados)
        print(f"\n{len(resultados)} arquivos, {com_erro} com erro")
    return 1 if any(r.tem_erro for r in resultados) else 0


def _base(_: argparse.Namespace) -> int:
    amb = Ambiente.padrao()
    for p in amb.registro.pacotes:
        fim = p.vigencia_fim.isoformat() if p.vigencia_fim else "em vigor"
        conf = "confirmada" if p.confirmada else "NÃO confirmada"
        print(f"{p.pl_id}  {p.documento} {p.layout}  {p.vigencia_inicio.isoformat()} → {fim}  "
              f"vigência {conf}  [{p.origem}]")
    return 0


def _cobertura(args) -> int:
    from collections import Counter

    from .base.rejeicoes import catalogo_nfe, cobertura
    itens = cobertura()
    cont = Counter(e for _, e in itens)
    for estado in ("implementada", "pendente", "fora_do_escopo"):
        print(f"{estado}: {cont.get(estado, 0)}")
    print(f"total: {len(itens)}")
    if args.listar:
        cat = catalogo_nfe()
        for cod, estado in itens:
            if estado == args.listar:
                print(f"{cod}  {cat[cod].mensagem[:100]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="validador", description="Validador de XML fiscal")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validar", help="valida um arquivo ou pasta de XMLs")
    v.add_argument("alvo")
    v.add_argument("--recursivo", action="store_true")
    v.add_argument("--formato", choices=("texto", "json"), default="texto")
    v.add_argument("--dh-emi", dest="dh_emi", type=_dh_emi, metavar="DATA",
                   help="simula a data de emissão (AAAA-MM-DD ou ISO completo) para avaliar vigência de "
                        "schemas e regras, sem editar o XML")
    v.set_defaults(func=_validar)
    b = sub.add_parser("base", help="lista os pacotes de schemas instalados")
    b.set_defaults(func=_base)
    c = sub.add_parser("cobertura", help="cobertura das rejeições da NF-e (catálogo × regras)")
    c.add_argument("--listar", choices=("implementada", "pendente", "fora_do_escopo"))
    c.set_defaults(func=_cobertura)
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return int(e.code or 0)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

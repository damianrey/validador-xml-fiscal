"""Orquestrador do pipeline de validação (spec 7.1)."""
from __future__ import annotations

import hashlib
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from lxml import etree

from .base.cadeia_icp import CadeiaICP
from .base.catalogo import EntradaCatalogo, carregar_catalogo
from .base.importador import ErroImportacao, importar_pendentes
from .base.paths import pasta_dados, pasta_embutida
from .base.pacote import PacoteSchemas
from .base.registro import RegistroBase
from .base.tabelas import Tabelas
from .core.achado import Achado, Camada, ResultadoArquivo, Severidade
from .core.assinatura import verificar_assinatura
from .core.certificado import achados_certificado, cnpj_do_certificado, titular_do_certificado
from .core.deteccao import detectar
from .core.documento import DocumentoFiscal
from .core.leitura import ler_xml
from .core.protocolo import verificar_protocolo
from .core.xsd import validar_xsd
from .regras.motor import (VERSAO_REGRAS, carregar_regras, executar_regras, provavel_rejeicao,
                           regras_ignoradas_por_vigencia)


@dataclass
class Ambiente:
    registro: RegistroBase
    tabelas: Tabelas
    erros_importacao: list[tuple[Path, ErroImportacao]] = field(default_factory=list)
    cadeia: CadeiaICP = field(default_factory=CadeiaICP.vazia)
    dados: Path | None = None
    catalogo: list[EntradaCatalogo] = field(default_factory=list)
    portatil: bool = False

    def __post_init__(self) -> None:
        carregar_regras()  # idempotente: garante que as regras estão registradas

    @classmethod
    def padrao(cls, importar: bool = True,
               perguntar_vigencia: Callable[[str], date | None] = lambda _: None) -> "Ambiente":
        dados, portatil = pasta_dados()
        emb = pasta_embutida()
        catalogo = carregar_catalogo(emb / "catalogo_pl.json")
        importados = (importar_pendentes(dados / "pacotes", dados / "base", catalogo,
                                         perguntar_vigencia) if importar else [])
        erros = [(p, r) for p, r in importados if isinstance(r, ErroImportacao)]
        return cls(RegistroBase([emb / "schemas", dados / "base"]),
                   Tabelas(emb / "tabelas", dados / "tabelas.db"), erros,
                   CadeiaICP.carregar(emb / "certificados" / "icp-brasil"),
                   dados=dados, catalogo=catalogo, portatil=portatil)

    def recarregar_base(self, perguntar_vigencia: Callable[[str], date | None]
                        ) -> list[tuple[Path, PacoteSchemas | ErroImportacao]]:
        if self.dados is None:
            return []
        resultados = importar_pendentes(self.dados / "pacotes", self.dados / "base",
                                        self.catalogo, perguntar_vigencia)
        self.registro = RegistroBase(self.registro.diretorios)
        return resultados


def _achado_ignoradas(doc: DocumentoFiscal) -> Achado | None:
    ign = regras_ignoradas_por_vigencia(doc)
    if not ign or doc.info.dh_emi is None:
        return None
    data = doc.info.dh_emi.date().isoformat()
    linhas = []
    for m in ign:
        ini, fim = m.vigencia
        cods = ", ".join(sorted(m.codigos | ({m.codigo_rejeicao} if m.codigo_rejeicao else set())))
        periodo = f"a partir de {ini.isoformat()}" if ini > doc.info.dh_emi.date() else f"até {fim.isoformat() if fim else '?'}"
        linhas.append(f"{m.id} ({periodo}{'; rejeições ' + cods if cods else ''})")
    return Achado(
        Severidade.INFO, Camada.REGRA,
        f"{len(ign)} regras não foram aplicadas porque a dhEmi ({data}) está fora da vigência delas "
        f"(use --dh-emi para simular outra data)",
        "Vigência das regras", detalhe="\n".join(linhas))


def _pipeline(conteudo: bytes, res: ResultadoArquivo, amb: Ambiente, dh_emi: datetime | None = None) -> None:
    arvore, ach = ler_xml(conteudo)
    res.achados.extend(ach)
    if arvore is None:
        return
    info, ach = detectar(arvore)
    res.achados.extend(ach)
    if info is None:
        return
    if dh_emi is not None:
        # simulação: toda a avaliação por data (schemas, regras, certificado, protocolo) usa esta dhEmi
        res.achados.append(Achado(
            Severidade.INFO, Camada.DETECCAO,
            f"dhEmi simulada: {dh_emi.isoformat()} (no XML: {info.dh_emi.isoformat() if info.dh_emi else 'ausente'}); "
            f"achados de coerência da chave/AAMM com a dhEmi são esperados", "Opção --dh-emi"))
        info.dh_emi = dh_emi
    doc = DocumentoFiscal(info)
    res.tipo, res.modelo, res.chave, res.dh_emi = (
        str(info.tipo).removesuffix("_PROC"), info.modelo, info.chave, info.dh_emi)
    res.emitente = doc.texto("n:emit/n:xNome")

    if info.versao_layout != "4.00":
        res.achados.append(Achado(
            Severidade.ERRO, Camada.DETECCAO,
            f"Layout {info.versao_layout or '(não informado)'} não suportado (somente 4.00)",
            "Detecção do documento"))
        return
    data = info.dh_emi.date() if info.dh_emi else date.today()
    pacote, ach = amb.registro.selecionar(info.documento, info.versao_layout, data,
                                          info.mensagem_xsd)
    res.achados.extend(ach)
    if pacote is not None:
        res.pacote_id = pacote.pl_id
        res.achados.extend(validar_xsd(arvore, info, pacote))
    res.achados.extend(executar_regras(doc, amb.tabelas))
    if (ign := _achado_ignoradas(doc)) is not None:
        res.achados.append(ign)
    ass, ach = verificar_assinatura(info)
    res.achados.extend(ach)
    if ass.presente and ass.certificado is not None:
        res.achados.extend(achados_certificado(ass.certificado, info, amb.cadeia))
        if ass.integra:
            cnpj = cnpj_do_certificado(ass.certificado) or "não identificado"
            res.achados.append(Achado(
                Severidade.INFO, Camada.ASSINATURA,
                f"Assinatura do emitente íntegra (titular: "
                f"{titular_do_certificado(ass.certificado)}, CNPJ {cnpj})",
                "MOC 7.0 – assinatura digital"))
    res.achados.extend(verificar_protocolo(info, ass))
    res.provavel_rejeicao = provavel_rejeicao(res.achados)


def validar_bytes(conteudo: bytes, caminho: Path, amb: Ambiente,
                  dh_emi: datetime | None = None) -> ResultadoArquivo:
    res = ResultadoArquivo(caminho=caminho, versao_regras=VERSAO_REGRAS,
                           sha256=hashlib.sha256(conteudo).hexdigest())
    try:
        _pipeline(conteudo, res, amb, dh_emi)
    except Exception as e:  # noqa: BLE001 — nada pode derrubar o lote
        res.achados.append(Achado(Severidade.ERRO, Camada.LEITURA,
                                  f"Erro interno: {type(e).__name__}: {e}", "Validador"))
    return res


def validar_arquivo(caminho: Path, amb: Ambiente, dh_emi: datetime | None = None) -> ResultadoArquivo:
    try:
        conteudo = caminho.read_bytes()
    except OSError as e:
        return ResultadoArquivo(caminho, [Achado(
            Severidade.ERRO, Camada.LEITURA, f"Não foi possível ler o arquivo: {e}",
            "Leitura do arquivo")], versao_regras=VERSAO_REGRAS)
    return validar_bytes(conteudo, caminho, amb, dh_emi)


def validar_pasta(pasta: Path, amb: Ambiente, recursivo: bool = False,
                  dh_emi: datetime | None = None) -> Iterator[ResultadoArquivo]:
    varre = pasta.rglob("*") if recursivo else pasta.glob("*")
    for arq in sorted((p for p in varre if p.is_file() and p.suffix.lower() == ".xml"),
                      key=lambda p: str(p).lower()):
        yield validar_arquivo(arq, amb, dh_emi)


def indicador_base(amb: Ambiente) -> str:
    texto = f"Base: {len(amb.registro.pacotes)} pacotes"
    if amb.dados is not None:
        novos = sum(1 for z in (amb.dados / "pacotes").glob("*.zip")
                    if not (amb.dados / "base" / z.stem).exists())
        if novos:
            texto += f" · {novos} zips novos em pacotes (use Recarregar)"
    return texto

"""Importação segura de zips oficiais de schemas (PL) para a pasta de base."""
from __future__ import annotations

import hashlib
import re
import shutil
import zipfile
import zlib
from collections.abc import Callable
from datetime import date
from pathlib import Path, PurePosixPath

from lxml import etree

from .catalogo import EntradaCatalogo
from .pacote import ARQUIVO, PacoteSchemas

LIMITE_DESCOMPACTADO = 50 * 1024 * 1024
_PROIBIDAS = {".exe", ".dll", ".bat", ".cmd", ".ps1", ".js", ".vbs", ".py"}
_RE_RAIZ = re.compile(r"^(nfe|cte)_v(\d+\.\d+)\.xsd$", re.IGNORECASE)
_RE_EXTERNO = re.compile(rb"schemaLocation\s*=\s*[\"'](https?|ftp)://", re.IGNORECASE)
_RAIZES_PADRAO = {
    "nfe": {"NFe": "nfe_v4.00.xsd", "nfeProc": "procNFe_v4.00.xsd", "enviNFe": "enviNFe_v4.00.xsd"},
    "cte": {"CTe": "cte_v4.00.xsd", "cteProc": "procCTe_v4.00.xsd"},
}


class ErroImportacao(Exception):
    """Falha na importação de um pacote; a mensagem é legível pelo usuário."""


def _validar_membros(zf: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    aceitos = []
    total = 0
    for info in zf.infolist():
        if info.is_dir():
            continue
        nome = info.filename.replace("\\", "/")
        partes = PurePosixPath(nome).parts
        if nome.startswith("/") or ".." in partes or (partes and ":" in partes[0]):
            raise ErroImportacao("Caminho inválido no pacote")
        ext = PurePosixPath(nome).suffix.lower()
        if ext in _PROIBIDAS:
            raise ErroImportacao(f"Pacote contém arquivo não permitido: {PurePosixPath(nome).name}")
        total += info.file_size
        if ext == ".xsd":
            aceitos.append(info)
    if total > LIMITE_DESCOMPACTADO:
        raise ErroImportacao("Pacote excede o tamanho máximo permitido")
    return aceitos


_XS = "{http://www.w3.org/2001/XMLSchema}"
_REFERENCIAS = (_XS + "import", _XS + "include", _XS + "redefine", _XS + "override")


def _conferir_referencias(nome: str, dados: bytes, nomes: set[str]) -> None:
    """Todo schemaLocation precisa ser um arquivo do próprio pacote (nome simples).

    O lxml resolve xs:import/xs:include sozinho, mesmo com no_network=True; referências decodificadas pelo parser
    (entidades de caractere, caminhos relativos, UNC, file://) só aparecem depois do parse.
    """
    parser = etree.XMLParser(no_network=True, resolve_entities=False)
    try:
        raiz = etree.fromstring(dados, parser)
    except etree.XMLSyntaxError as e:
        raise ErroImportacao(f"Schema inválido ({nome}): {e}") from None
    for el in raiz.iter(*_REFERENCIAS):
        local = (el.get("schemaLocation") or "").strip()
        if local and (local not in nomes or any(c in local for c in "/\\:")):
            raise ErroImportacao(f"Schema {nome} referencia arquivo fora do pacote: {local!r}")


def _compilar(caminho: Path) -> None:
    parser = etree.XMLParser(no_network=True, resolve_entities=False)
    try:
        etree.XMLSchema(etree.parse(str(caminho), parser))
    except (etree.XMLSyntaxError, etree.XMLSchemaParseError) as e:
        raise ErroImportacao(f"Schema inválido: {caminho.name}: {e}") from e


def importar_zip(zip_path: Path, destino_base: Path, catalogo: list[EntradaCatalogo],
                 perguntar_vigencia: Callable[[str], date | None],
                 origem: str = "importada") -> PacoteSchemas:
    try:
        return _importar_zip(zip_path, destino_base, catalogo, perguntar_vigencia, origem)
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, zlib.error, EOFError) as e:
        raise ErroImportacao(
            f"Arquivo zip corrompido ou protegido por senha: {zip_path.name} ({e})") from e
    except OSError as e:
        raise ErroImportacao(f"Não foi possível ler ou gravar o pacote {zip_path.name}: {e}") from e


def _importar_zip(zip_path: Path, destino_base: Path, catalogo: list[EntradaCatalogo],
                  perguntar_vigencia: Callable[[str], date | None],
                  origem: str) -> PacoteSchemas:
    pl_id = zip_path.stem
    final = destino_base / pl_id
    if final.exists():
        raise ErroImportacao(f"Pacote {pl_id} já importado")
    try:
        zf = zipfile.ZipFile(zip_path)
    except zipfile.BadZipFile as e:
        raise ErroImportacao(f"Arquivo zip inválido: {zip_path.name}") from e
    with zf:
        xsds = _validar_membros(zf)
        nomes: dict[str, zipfile.ZipInfo] = {}
        for i in xsds:
            nome = PurePosixPath(i.filename.replace("\\", "/")).name
            if nome in nomes and zf.read(nomes[nome]) != zf.read(i):
                raise ErroImportacao(f"Arquivo duplicado no pacote com conteúdo diferente: {nome}")
            nomes[nome] = i
        raiz = next((m for n in nomes if (m := _RE_RAIZ.match(n))), None)
        if raiz is None:
            raise ErroImportacao("Zip não parece ser um pacote de schemas NF-e/CT-e")
        documento, layout = raiz.group(1).lower(), raiz.group(2)
        if layout != "4.00":
            raise ErroImportacao(f"Layout {layout} não suportado (somente 4.00)")

        entrada = next((e for e in catalogo if e.pl_id == pl_id), None)
        if entrada is not None:
            ini, fim, confirmada = (entrada.vigencia_inicio, entrada.vigencia_fim,
                                    entrada.confirmada)
        else:
            ini = perguntar_vigencia(pl_id)
            if ini is None:
                raise ErroImportacao("Importação cancelada")
            fim, confirmada = None, False

        tmp = destino_base / f".tmp_{pl_id}"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        try:
            for nome, info in nomes.items():
                dados = zf.read(info)
                if _RE_EXTERNO.search(dados):
                    raise ErroImportacao(f"Schema referencia endereço externo: {nome}")
                _conferir_referencias(nome, dados, set(nomes))
                (tmp / nome).write_bytes(dados)
            mapa = entrada.xsd_raiz if entrada and entrada.xsd_raiz else _RAIZES_PADRAO[documento]
            xsd_raiz = {k: v for k, v in mapa.items() if (tmp / v).exists()}
            if not xsd_raiz:
                raise ErroImportacao("Zip não parece ser um pacote de schemas NF-e/CT-e")
            for arq in xsd_raiz.values():
                _compilar(tmp / arq)
            divergente = False
            if entrada:
                for arq, esperado in entrada.hashes.items():
                    if (tmp / arq).exists():
                        real = hashlib.sha256((tmp / arq).read_bytes()).hexdigest()
                        divergente = divergente or real != esperado
            pacote = PacoteSchemas(pl_id, documento, layout, tmp, ini, fim, confirmada,
                                   xsd_raiz, origem, divergente)
            pacote.salvar()
            tmp.rename(final)
        except BaseException:
            shutil.rmtree(tmp, ignore_errors=True)
            raise
    pacote.diretorio = final
    return pacote


def importar_pendentes(pasta_pacotes: Path, destino_base: Path, catalogo: list[EntradaCatalogo],
                       perguntar_vigencia: Callable[[str], date | None]
                       ) -> list[tuple[Path, PacoteSchemas | ErroImportacao]]:
    resultados: list[tuple[Path, PacoteSchemas | ErroImportacao]] = []
    for z in sorted(pasta_pacotes.glob("*.zip")):
        if (destino_base / z.stem / ARQUIVO).exists():
            continue
        try:
            resultados.append((z, importar_zip(z, destino_base, catalogo, perguntar_vigencia)))
        except ErroImportacao as e:
            resultados.append((z, e))
    return resultados

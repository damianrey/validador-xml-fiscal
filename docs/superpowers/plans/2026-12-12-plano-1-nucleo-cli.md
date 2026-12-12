# Validador XML Fiscal — Plano 1: Núcleo + CLI

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Núcleo de validação (leitura, detecção, base de schemas com vigência, XSD, motor de regras com as primeiras regras) utilizável por linha de comando.

**Architecture:** Pacote `validador` em layout `src/`. O núcleo (`core/`, `base/`, `regras/`) não importa nada de interface. O orquestrador `validador.validar_arquivo` executa o pipeline da seção 7.1 do spec e devolve `ResultadoArquivo`; a CLI só formata. A GUI (Plano 3) consumirá as mesmas funções.

**Tech Stack:** Python 3.12+, lxml, pytest. (PySide6 entra no Plano 3; signxml/cryptography no Plano 2.)

**Spec:** `docs/superpowers/specs/2026-12-12-validador-xml-fiscal-design.md`

**Sequência de planos:**
1. **Este plano** — núcleo + CLI.
2. Assinatura/protocolo (spec 7.4) + restante das regras da seção 15 (NF-e, NFC-e, IBS/CBS, CT-e, NCM, IE).
3. GUI PySide6 (spec 9) + relatório HTML/PDF + empacotamento portátil PyInstaller onedir (spec 11).

## Global Constraints

- Python 3.12+; dependências de runtime deste plano: apenas `lxml`.
- Windows 10/11 é o alvo; código e testes devem rodar também em qualquer SO (paths via `pathlib`).
- Todas as mensagens ao usuário (`Achado.mensagem`) em **português**, legíveis por quem está no suporte.
- O app **nunca acessa a rede em runtime**: todo parser/schema lxml usa `no_network=True` e resolver local.
- Regra com `codigo_rejeicao` precisa de `fonte` (NT/MOC + identificador) e de teste que dispara e teste que não dispara. Códigos marcados com `*` no spec seção 15 ficam `codigo_rejeicao=None` até confirmados no MOC.
- Valores monetários sempre com `decimal.Decimal`, nunca `float`.
- Nenhum XML real de cliente no repositório: fixtures são geradas por `tests/fabrica.py`.
- Dados gravados ficam ao lado do executável (ver Task 4, `pasta_dados()`); fallback `%LOCALAPPDATA%\ValidadorXMLFiscal\`.
- Commits sem linhas de co-autoria; antes de commitar, `git branch --show-current` e `git status`.

## Review Focus

1. **Encoding divergente** — XML declarado `ISO-8859-1` mas gravado em UTF-8 (ou com BOM UTF-8): deve virar achado LEITURA com mensagem clara, nunca exceção. → teste na Task 2.
2. **CNPJ alfanumérico** (em vigor desde jul/2026) no emitente e na chave: DV calculado com valor `ord(c) - 48`, sem falso 207/236. → teste na Task 9.
3. **Arquivo que não é NF-e/CT-e** (evento, MDF-e, XML qualquer, arquivo vazio) dentro de uma pasta: achado DETECCAO e o lote continua nos demais arquivos. → testes nas Tasks 3 e 12.
4. **`dhEmi` com fuso diferente de -03:00 ou sem fuso**: seleção de pacote usa a data local declarada no XML, sem exceção. → teste na Task 4.
5. **Zip de PL malicioso ou errado** (path traversal, arquivo `.exe`, zip sem XSD raiz, zip gigante): importação recusada com `ErroImportacao` e mensagem em português, nada gravado fora de `base/`. → testes na Task 5.

---

## Estrutura de arquivos

```
validador-xml-fiscal/
  pyproject.toml
  src/validador/
    __init__.py
    validador.py            # orquestrador: validar_arquivo, validar_pasta
    cli.py                  # entry point "validador"
    core/
      achado.py             # Severidade, Camada, Achado, ResultadoArquivo
      leitura.py            # ler_xml
      deteccao.py           # TipoDocumento, InfoDocumento, detectar
      documento.py          # DocumentoFiscal (acesso tipado ao XML)
      xsd.py                # validar_xsd, traduzir_erro_xsd
      digitos.py            # dv_chave, dv_cnpj, dv_cpf
    base/
      paths.py              # pasta_dados, pasta_embutida
      catalogo.py           # EntradaCatalogo, carregar_catalogo
      pacote.py             # PacoteSchemas (+ pacote.json)
      importador.py         # importar_zip, ErroImportacao
      registro.py           # RegistroBase
      tabelas.py            # Tabelas
    regras/
      motor.py              # @regra, executar_regras, ordenar
      nfe/chave.py          # 236, 502, 207
      nfe/totais.py         # 564, 610, 629
      nfe/operacao.py       # CFOP x tpNF, cMun x UF
  base_embutida/
    catalogo_pl.json
    tabelas/uf.csv
    tabelas/municipios.csv
    schemas/<PL>/...        # extraídos dos zips oficiais (Task 13)
  tools/atualizar_tabelas.py
  tests/
    fabrica.py              # montar_nfe
    dados/mini_xsd/          # XSD sintético para testes de XSD
    ...
```

---

### Task 1: Projeto e modelo de achados

**Files:**
- Create: `pyproject.toml`, `.gitignore`, `src/validador/__init__.py`, `src/validador/core/__init__.py`, `src/validador/core/achado.py`
- Test: `tests/core/test_achado.py`

**Interfaces:**
- Produces:
  - `class Severidade(StrEnum)`: `ERRO`, `AVISO`, `INFO`
  - `class Camada(StrEnum)`: `LEITURA`, `DETECCAO`, `BASE`, `XSD`, `REGRA`, `ASSINATURA`, `PROTOCOLO`
  - `@dataclass(frozen=True) class Achado`: `severidade: Severidade`, `camada: Camada`, `mensagem: str`, `fonte: str`, `codigo_rejeicao: str | None = None`, `detalhe: str | None = None`, `xpath: str | None = None`, `linha: int | None = None`, `regra_id: str | None = None`; método `para_dict() -> dict`
  - `@dataclass class ResultadoArquivo`: `caminho: Path`, `achados: list[Achado]`, `tipo: str | None = None`, `modelo: int | None = None`, `chave: str | None = None`, `dh_emi: datetime | None = None`, `emitente: str | None = None`, `pacote_id: str | None = None`, `versao_regras: str = ""`, `provavel_rejeicao: Achado | None = None`; propriedades `tem_erro: bool`, `contagem: dict[Severidade, int]`; método `para_dict() -> dict` (datas ISO, enums como string)

- [ ] **Step 1: Criar `pyproject.toml`** — nome `validador-xml-fiscal`, `requires-python = ">=3.12"`, deps `lxml>=5`, extra `dev = ["pytest>=8"]`, script `validador = "validador.cli:main"`, `[tool.pytest.ini_options] pythonpath = ["src"]`, `testpaths = ["tests"]`. `.gitignore` com `.venv/`, `__pycache__/`, `dist/`, `build/`, `dados_dev/`, `*.egg-info/`.
- [ ] **Step 2: Criar venv e instalar** — `python -m venv .venv` e `.venv\Scripts\pip install -e .[dev]`. Esperado: instala sem erro.
- [ ] **Step 3: Escrever testes que falham**

```python
def test_resultado_tem_erro_e_contagem():
    a = Achado(Severidade.ERRO, Camada.REGRA, "x", "MOC")
    b = Achado(Severidade.AVISO, Camada.XSD, "y", "xsd")
    r = ResultadoArquivo(caminho=Path("a.xml"), achados=[a, b])
    assert r.tem_erro is True
    assert r.contagem[Severidade.ERRO] == 1 and r.contagem[Severidade.INFO] == 0

def test_para_dict_serializavel_em_json():
    r = ResultadoArquivo(Path("a.xml"), [Achado(Severidade.INFO, Camada.LEITURA, "m", "f")],
                         dh_emi=datetime(2026, 11, 10, 10, tzinfo=timezone(timedelta(hours=-3))))
    d = json.loads(json.dumps(r.para_dict()))
    assert d["achados"][0]["severidade"] == "INFO"
    assert d["dh_emi"] == "2026-11-10T10:00:00-03:00"
```

- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/core/test_achado.py -v` — Esperado: FAIL (ImportError).
- [ ] **Step 5: Implementar `core/achado.py`** conforme Interfaces.
- [ ] **Step 6: Rodar o mesmo comando** — Esperado: PASS.
- [ ] **Step 7: Commit** — `git init` já feito; `git add pyproject.toml .gitignore src tests` e `git commit -m "feat: projeto e modelo de achados"`.

---

### Task 2: Leitura do arquivo

**Files:**
- Create: `src/validador/core/leitura.py`
- Test: `tests/core/test_leitura.py`

**Interfaces:**
- Consumes: `Achado`, `Severidade`, `Camada` (Task 1)
- Produces: `ler_xml(conteudo: bytes) -> tuple[etree._ElementTree | None, list[Achado]]` — árvore `None` quando não dá para continuar; parser com `no_network=True`, `resolve_entities=False`, `huge_tree=False`, `remove_blank_text=False`. Fonte dos achados: `"Leitura do arquivo"`.

Regras de comportamento:
- vazio / só espaços → ERRO "Arquivo vazio", árvore `None`.
- BOM UTF-8 → INFO "Arquivo com BOM UTF-8" (alguns ERPs recusam) e continua.
- Declaração de encoding diferente do real (ex.: declara `ISO-8859-1`, bytes não-ASCII decodificam como UTF-8 válido e geram mojibake em latin-1; ou declara UTF-8 e os bytes não são UTF-8 válido) → ERRO "Encoding declarado (X) não corresponde ao conteúdo"; se declarado UTF-8 e inválido, árvore `None`.
- Malformado → ERRO com `linha` do `XMLSyntaxError` e mensagem "XML mal formado: <msg>", árvore `None`.
- Encoding diferente de UTF-8 válido e coerente → AVISO "Documentos fiscais devem usar UTF-8 (encoding declarado: X)" (fonte `"MOC 7.0 – padrão de mensagens"`).
- DOCTYPE/entidades → ERRO "XML contém DOCTYPE/entidades, não permitido em documento fiscal", árvore `None`.

- [ ] **Step 1: Escrever testes** `test_vazio`, `test_bom_utf8_gera_info_e_continua`, `test_iso_declarado_mas_utf8_real_gera_erro` (bytes `'<?xml version="1.0" encoding="ISO-8859-1"?><a>ção</a>'.encode("utf-8")` → algum achado ERRO camada LEITURA contendo "Encoding declarado"), `test_utf8_declarado_mas_latin1_real` (árvore `None`), `test_malformado_informa_linha` (`b"<a>\n<b></a>"` → `linha == 2`), `test_doctype_recusado`, `test_xml_ok_sem_achados`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/core/test_leitura.py -v` — FAIL.
- [ ] **Step 3: Implementar `ler_xml`.** Detectar declaração com regex sobre os primeiros 200 bytes; checar coerência decodificando os bytes antes do parse.
- [ ] **Step 4: Rodar** — PASS.
- [ ] **Step 5: Commit** `feat: leitura e checagens de encoding`.

---

### Task 3: Detecção do documento, acesso tipado e fábrica de NF-e

**Files:**
- Create: `src/validador/core/deteccao.py`, `src/validador/core/documento.py`, `src/validador/core/digitos.py` (só `dv_chave` nesta task), `tests/fabrica.py`
- Test: `tests/core/test_deteccao.py`, `tests/core/test_documento.py`

**Interfaces:**
- Consumes: `ler_xml` (Task 2), achados (Task 1)
- Produces:
  - `NS_NFE = "http://www.portalfiscal.inf.br/nfe"`, `NS_CTE = "http://www.portalfiscal.inf.br/cte"`
  - `class TipoDocumento(StrEnum)`: `NFE`, `NFE_PROC`, `ENVI_NFE`, `CTE`, `CTE_PROC`
  - `@dataclass class InfoDocumento`: `tipo: TipoDocumento`, `documento: str` (`"nfe"`|`"cte"`), `modelo: int`, `versao_layout: str`, `dh_emi: datetime | None`, `chave: str | None` (Id sem prefixo), `raiz: etree._Element`, `elemento_doc: etree._Element` (o `<NFe>`/`<CTe>`), `elemento_inf: etree._Element` (`infNFe`/`infCte`), `mensagem_xsd: str` (`"NFe"`, `"nfeProc"`, `"enviNFe"`, `"CTe"`, `"cteProc"`)
  - `detectar(arvore: etree._ElementTree) -> tuple[InfoDocumento | None, list[Achado]]`
  - `class DocumentoFiscal`: `__init__(self, info: InfoDocumento)`; `info`; `texto(xpath: str) -> str | None`; `decimal(xpath: str) -> Decimal | None`; `todos(xpath: str) -> list[etree._Element]`; `xpath_de(el) -> str` (caminho legível, ex. `/NFe/infNFe/det[2]/prod/vProd`); `linha_de(el) -> int | None`. XPaths relativos a `elemento_inf`, prefixo `n:` mapeado para o namespace do documento.
  - `dv_chave(chave43: str) -> int` — módulo 11, pesos 2..9 da direita para a esquerda, valor de cada caractere `ord(c) - 48` (suporta alfanumérico); `resto = soma % 11`; `dv = 0 if resto in (0, 1) else 11 - resto`.
  - `tests/fabrica.py`: `montar_nfe(*, cuf="35", cnpj="11222333000181", modelo="55", serie="1", nnf="123", tp_emis="1", cnf="12345678", dh_emi="2026-11-10T10:00:00-03:00", tp_nf="1", uf_emit="SP", cmun_emit="3550308", itens=((Decimal("2"), Decimal("10.00"), Decimal("20.00"), "5102"),), v_prod=None, v_nf=None, chave=None, proc=False, envi=False, versao="4.00") -> bytes` — gera NF-e 4.00 mínima (`ide`, `emit` com `enderEmit`, `det/prod` com `cProd, xProd, NCM, CFOP, uCom, qCom, vUnCom, vProd`, `total/ICMSTot` com todos os campos de total zerados exceto `vProd`/`vNF`). `v_prod`/`v_nf` `None` → soma dos itens; `chave` `None` → calculada com DV correto a partir dos campos; `proc=True` embrulha em `nfeProc` com `protNFe` fictício (`cStat` 100); `envi=True` embrulha em `enviNFe`.

Detecção: raiz pelo `QName` (namespace + local). Sem namespace ou namespace diferente → ERRO DETECCAO "Namespace ausente ou inválido: esperado http://www.portalfiscal.inf.br/nfe". Raiz não reconhecida (ex. `procEventoNFe`, `mdfeProc`) → ERRO DETECCAO "Tipo de documento não suportado: <raiz>" e `None`. `enviNFe` com mais de 1 `NFe` → ERRO "Lote com N notas: valide cada nota separadamente". `dh_emi` via `datetime.fromisoformat`; sem fuso → aceito naive + AVISO "dhEmi sem fuso horário"; CT-e usa `ide/dhEmi` igualmente. `modelo` de `ide/mod`.

- [ ] **Step 1: Testes de `dv_chave`** — `dv_chave(chave43_de_montar_nfe)` igual ao último dígito de uma chave real conhecida montada à mão no teste; teste com resto 0 e 1 → 0; teste alfanumérico `dv_chave("35261112ABC34500018155001000000123112345678")` coerente com a fórmula (calcular o esperado no próprio teste pela fórmula escrita de forma independente).
- [ ] **Step 2: Testes de detecção** — `test_nfe`, `test_nfe_proc`, `test_envi_nfe_um_documento`, `test_envi_nfe_dois_documentos_erro`, `test_sem_namespace_erro`, `test_evento_nao_suportado` (`<procEventoNFe xmlns=NS_NFE/>`), `test_dhemi_sem_fuso_aviso`, `test_dhemi_fuso_menos_02`.
- [ ] **Step 3: Testes de `DocumentoFiscal`** — `texto("n:ide/n:nNF") == "123"`, `decimal("n:total/n:ICMSTot/n:vProd") == Decimal("20.00")`, `xpath_de` do 2º `det/prod/vProd` termina em `det[2]/prod/vProd`, campo ausente → `None`.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/core/test_deteccao.py tests/core/test_documento.py -v` — FAIL.
- [ ] **Step 5: Implementar** `digitos.dv_chave`, `deteccao.py`, `documento.py`, `tests/fabrica.py`.
- [ ] **Step 6: Rodar** — PASS.
- [ ] **Step 7: Commit** `feat: detecção de documento e acesso tipado`.

---

### Task 4: Pastas de dados, catálogo de PLs e seleção por vigência

**Files:**
- Create: `src/validador/base/__init__.py`, `base/paths.py`, `base/catalogo.py`, `base/pacote.py`, `base/registro.py`
- Test: `tests/base/test_paths.py`, `tests/base/test_registro.py`

**Interfaces:**
- Produces:
  - `pasta_app() -> Path` — `Path(sys.executable).parent` se `getattr(sys, "frozen", False)`, senão raiz do repositório (pai de `src/`).
  - `pasta_embutida() -> Path` — `Path(sys._MEIPASS) / "base_embutida"` se congelado, senão `<repo>/base_embutida`.
  - `pasta_dados(app: Path | None = None) -> tuple[Path, bool]` — retorna `(pasta, portatil)`; tenta criar/gravar arquivo de teste em `app`; se falhar, usa `Path(os.environ["LOCALAPPDATA"]) / "ValidadorXMLFiscal"` e `portatil=False`. Em desenvolvimento (não congelado), usa `<repo>/dados_dev`. Cria `pacotes/`, `base/`, `logs/` dentro.
  - `@dataclass(frozen=True) class EntradaCatalogo`: `pl_id: str`, `documento: str`, `layout: str`, `nt: str`, `vigencia_inicio: date`, `vigencia_fim: date | None`, `xsd_raiz: dict[str, str]` (mensagem → arquivo), `hashes: dict[str, str]` (arquivo → sha256, pode ser vazio)
  - `carregar_catalogo(caminho: Path) -> list[EntradaCatalogo]` — JSON `{"versao": "...", "pls": [ {...} ]}`; datas ISO.
  - `@dataclass class PacoteSchemas`: `pl_id`, `documento`, `layout`, `diretorio: Path`, `vigencia_inicio: date`, `vigencia_fim: date | None`, `confirmada: bool`, `xsd_raiz: dict[str, str]`, `origem: str` (`"embutida"`|`"importada"`); `salvar()` grava `diretorio/pacote.json`; `@classmethod carregar(diretorio) -> PacoteSchemas`.
  - `class RegistroBase`: `__init__(self, diretorios: list[Path])` — lê todo subdiretório com `pacote.json`; `pacotes: list[PacoteSchemas]`; `selecionar(documento: str, layout: str, data: date) -> tuple[PacoteSchemas | None, list[Achado]]`.

Seleção (spec 7.1 item 3): candidatos = mesmo `documento` e `layout`. Cobertos = `vigencia_inicio <= data` e (`vigencia_fim is None` ou `data <= vigencia_fim`). Entre cobertos: `confirmada=True` vence; empate → maior `vigencia_inicio`; empate → `origem="importada"`. Nenhum coberto mas há candidatos → o de vigência mais próxima da data + AVISO BASE "Data de emissão fora da vigência dos schemas instalados; usado <pl_id>". Pacote escolhido com `confirmada=False` → AVISO BASE "Schemas <pl_id> com vigência não confirmada". Nenhum candidato → ERRO BASE "Nenhum schema instalado para <documento> <layout>". `data` é `dh_emi.date()` (data local declarada no XML, sem converter fuso).

- [ ] **Step 1: Testes** — `test_pasta_dados_portatil(tmp_path)` grava em `tmp_path`; `test_pasta_dados_fallback(monkeypatch, tmp_path)` com `app` somente leitura (simular via monkeypatch de função interna `_gravavel` retornando False) e `LOCALAPPDATA=tmp_path/"local"` → `portatil is False`; registro com três pacotes fictícios (`PL_A` 2024-01-01..2025-12-31 confirmada; `PL_B` 2026-01-01..None confirmada; `PL_C` 2026-06-01..None não confirmada): `selecionar("nfe","4.00",date(2026,3,1))` → `PL_B` sem achados; `date(2026,7,1)` → `PL_B` (confirmada vence) sem achados; registro só com `PL_C`, `date(2026,7,1)` → `PL_C` + AVISO "vigência não confirmada"; `date(2023,1,1)` → `PL_A` + AVISO "fora da vigência"; documento `"cte"` → `None` + ERRO.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/base -v` — FAIL.
- [ ] **Step 3: Implementar** os quatro módulos.
- [ ] **Step 4: Rodar** — PASS.
- [ ] **Step 5: Commit** `feat: pastas de dados, catálogo e seleção por vigência`.

---

### Task 5: Importação de zip oficial (drop-in)

**Files:**
- Create: `src/validador/base/importador.py`
- Test: `tests/base/test_importador.py`

**Interfaces:**
- Consumes: `EntradaCatalogo`, `PacoteSchemas` (Task 4)
- Produces:
  - `class ErroImportacao(Exception)` — mensagem em português.
  - `importar_zip(zip_path: Path, destino_base: Path, catalogo: list[EntradaCatalogo], perguntar_vigencia: Callable[[str], date | None]) -> PacoteSchemas`
  - `importar_pendentes(pasta_pacotes: Path, destino_base: Path, catalogo, perguntar_vigencia) -> list[tuple[Path, PacoteSchemas | ErroImportacao]]` — importa zips ainda não importados (pula se `destino_base/<pl_id>/pacote.json` existe).
  - `LIMITE_DESCOMPACTADO = 50 * 1024 * 1024`

Comportamento:
1. Entradas: aceita só membros terminados em `.xsd` (case-insensitive); ignora outros não executáveis (`.pdf`, `.txt`, `.html`); qualquer `.exe .dll .bat .cmd .ps1 .js .vbs .py` → `ErroImportacao("Pacote contém arquivo não permitido: X")`. Nome absoluto, com `..` ou unidade (`C:`) → `ErroImportacao("Caminho inválido no pacote")`. Soma de `file_size` > limite → `ErroImportacao("Pacote excede o tamanho máximo")`.
2. `pl_id` = stem do nome do zip. Documento = `"nfe"` se existir `nfe_v*.xsd`, `"cte"` se `cte_v*.xsd`, senão `ErroImportacao("Zip não parece ser um pacote de schemas NF-e/CT-e")`. Layout extraído do nome `nfe_v4.00.xsd` → `"4.00"`; layout diferente de `"4.00"` → `ErroImportacao("Layout X não suportado")`.
3. Extrai achatando subpastas para `destino_base/<pl_id>/` (os XSDs oficiais referenciam includes pelo nome simples).
4. Compila cada XSD raiz com `etree.XMLSchema(etree.parse(p, parser_sem_rede))`; falha → remove a pasta e `ErroImportacao("Schema inválido: <arquivo>: <erro>")`.
5. Vigência: entrada do catálogo com mesmo `pl_id` → usa, `confirmada=True`; se o catálogo tem `hashes` e algum diverge → mantém, mas grava `divergente_oficial: true` no `pacote.json` (o registro emitirá AVISO; adicionar campo `divergente: bool = False` ao `PacoteSchemas`). Sem entrada → `perguntar_vigencia(pl_id)`; `None` → remove pasta e `ErroImportacao("Importação cancelada")`; senão `confirmada=False`. `xsd_raiz` sem catálogo: NF-e → `{"NFe": "nfe_v4.00.xsd", "nfeProc": "procNFe_v4.00.xsd", "enviNFe": "enviNFe_v4.00.xsd"}`; CT-e → `{"CTe": "cte_v4.00.xsd", "cteProc": "procCTe_v4.00.xsd"}` (só os que existirem).

- [ ] **Step 1: Testes** — usar `tests/dados/mini_xsd/` (criar: `nfe_v4.00.xsd` mínimo que inclui `tiposBasico_v4.00.xsd`, ambos sintéticos com `targetNamespace` NF-e) e montar zips em `tmp_path` no teste: `test_importa_com_catalogo_confirmada`, `test_importa_sem_catalogo_pergunta_e_marca_nao_confirmada`, `test_cancelar_pergunta_nao_deixa_pasta`, `test_path_traversal_recusado` (membro `../x.xsd`, nada criado fora de `destino_base`), `test_exe_recusado`, `test_zip_sem_xsd_raiz`, `test_zip_grande_recusado` (monkeypatch `LIMITE_DESCOMPACTADO = 10`), `test_xsd_quebrado_recusado`, `test_hash_divergente_marca`, `test_importar_pendentes_pula_ja_importado`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/base/test_importador.py -v` — FAIL.
- [ ] **Step 3: Implementar.** Adicionar `divergente` ao `PacoteSchemas` e, em `RegistroBase.selecionar`, AVISO BASE "Schemas <pl_id> diferem do pacote oficial conhecido" quando `divergente`.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/base -v` — PASS.
- [ ] **Step 5: Commit** `feat: importação segura de zip de schemas`.

---

### Task 6: Validação XSD

**Files:**
- Create: `src/validador/core/xsd.py`
- Test: `tests/core/test_xsd.py`, `tests/dados/mini_xsd/procNFe_v4.00.xsd` (sintético)

**Interfaces:**
- Consumes: `PacoteSchemas` (Task 4), `InfoDocumento` (Task 3)
- Produces:
  - `validar_xsd(arvore: etree._ElementTree, info: InfoDocumento, pacote: PacoteSchemas) -> list[Achado]` — escolhe `pacote.xsd_raiz[info.mensagem_xsd]`; ausente → AVISO XSD "Schema para <mensagem> não disponível no pacote <pl_id>". Cada erro do `error_log` vira ERRO XSD, `codigo_rejeicao="225"`, `fonte=f"{arquivo_xsd} ({pacote.pl_id})"`, `linha=err.line`, `xpath=err.path`, `mensagem=traduzir_erro_xsd(err.message)`, `detalhe=err.message`.
  - `traduzir_erro_xsd(msg: str) -> str` — traduz os padrões do libxml2: `Element 'X': This element is not expected. Expected is ( Y ).` → "Elemento 'X' não esperado nesta posição; esperado: Y"; `Missing child element(s). Expected is ( Y ).` → "Falta elemento obrigatório: Y"; `[facet 'pattern'] The value 'V' is not accepted by the pattern 'P'.` → "Valor 'V' não atende ao formato exigido (P)"; `[facet 'maxLength'] ... has a length of 'N'; this exceeds the allowed maximum length of 'M'.` → "Valor com N caracteres excede o máximo de M"; `[facet 'enumeration'] The value 'V' is not an element of the set {...}` → "Valor 'V' não é um dos permitidos: ..."; `is not a valid value of the atomic type` → "Valor inválido para o tipo do campo". Prefixo `Element '{ns}nome'` vira `nome`. Mensagem não reconhecida → devolve original.
  - Cache de schemas compilados: `functools.lru_cache` por caminho absoluto do XSD; parser com `no_network=True`.

- [ ] **Step 1: Testes** — com mini XSD que exige `infNFe/ide/nNF` (pattern `[1-9][0-9]{0,8}`) e `emit/xNome` (maxLength 60): `test_valido_sem_achados`; `test_pattern_traduzido` (nNF="0" → mensagem contém "não atende ao formato" e `codigo_rejeicao=="225"` e `linha` não nulo); `test_tamanho_traduzido`; `test_elemento_faltando`; `test_mensagem_sem_schema_no_pacote`; `traduzir_erro_xsd` parametrizado com as seis strings acima → texto esperado.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/core/test_xsd.py -v` — FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Rodar** — PASS.
- [ ] **Step 5: Commit** `feat: validação XSD com mensagens em português`.

---

### Task 7: Tabelas (UF e municípios)

**Files:**
- Create: `src/validador/base/tabelas.py`, `base_embutida/tabelas/uf.csv`, `base_embutida/tabelas/municipios.csv`, `tools/atualizar_tabelas.py`
- Test: `tests/base/test_tabelas.py`

**Interfaces:**
- Produces:
  - `class Tabelas`: `__init__(self, pasta: Path)`; `cuf_para_uf(cuf: str) -> str | None`; `uf_para_cuf(uf: str) -> str | None`; `municipio_existe(cmun: str) -> bool`; `uf_do_municipio(cmun: str) -> str | None`. Carregamento preguiçoso, CSV `;`, UTF-8.
  - `uf.csv`: `cuf;uf;nome` — as 27 UFs + `99;EX;Exterior` (códigos IBGE: 11 RO, 12 AC, 13 AM, 14 RR, 15 PA, 16 AP, 17 TO, 21 MA, 22 PI, 23 CE, 24 RN, 25 PB, 26 PE, 27 AL, 28 SE, 29 BA, 31 MG, 32 ES, 33 RJ, 35 SP, 41 PR, 42 SC, 43 RS, 50 MS, 51 MT, 52 GO, 53 DF).
  - `municipios.csv`: `cmun;nome;uf` — gerado por `tools/atualizar_tabelas.py`, que baixa `https://servicodados.ibge.gov.br/api/v1/localidades/municipios` (script do mantenedor, roda fora do app; acrescenta `9999999;EXTERIOR;EX`).

- [ ] **Step 1: Rodar** `.venv\Scripts\python tools/atualizar_tabelas.py` após escrevê-lo — Esperado: `municipios.csv` com ~5570 linhas + cabeçalho.
- [ ] **Step 2: Testes** — `cuf_para_uf("35") == "SP"`, `uf_para_cuf("RS") == "43"`, `municipio_existe("3550308")`, `uf_do_municipio("3550308") == "SP"`, `municipio_existe("3599999") is False`, contagem de municípios > 5500.
- [ ] **Step 3: Rodar** `.venv\Scripts\pytest tests/base/test_tabelas.py -v` — FAIL, implementar, rodar — PASS.
- [ ] **Step 4: Commit** `feat: tabelas de UF e municípios IBGE`.

---

### Task 8: Motor de regras

**Files:**
- Create: `src/validador/regras/__init__.py`, `src/validador/regras/motor.py`
- Test: `tests/regras/test_motor.py`

**Interfaces:**
- Consumes: `DocumentoFiscal` (Task 3), `Tabelas` (Task 7), achados (Task 1)
- Produces:
  - `VERSAO_REGRAS = "1.0.0"`
  - `@dataclass(frozen=True) class MetaRegra`: `id: str`, `codigo_rejeicao: str | None`, `documentos: frozenset[str]`, `modelos: frozenset[int]`, `vigencia: tuple[date, date | None]`, `fonte: str`, `severidade: Severidade`, `ordem: int`
  - `class ContextoRegra`: `doc: DocumentoFiscal`, `tabelas: Tabelas`, `meta: MetaRegra`; `achado(mensagem: str, el: etree._Element | None = None, detalhe: str | None = None) -> Achado` — preenche camada REGRA, severidade, código, fonte, regra_id, xpath/linha a partir de `el`.
  - `regra(*, id, codigo_rejeicao, documentos, modelos, vigencia, fonte, severidade=Severidade.ERRO, ordem=500)` — decorator; registra `(MetaRegra, func)` em `REGRAS: list`. Função: `(ctx: ContextoRegra) -> Iterable[Achado]`. Ao registrar, `id` duplicado → `ValueError`.
  - `executar_regras(doc: DocumentoFiscal, tabelas: Tabelas, regras=None) -> list[Achado]` — filtra por `doc.info.documento`, `doc.info.modelo` e vigência na data de `dh_emi` (sem `dh_emi` → roda todas); exceção `CampoAusente` levantada dentro da regra → regra pulada silenciosamente; qualquer outra exceção → AVISO REGRA "Falha interna ao executar regra <id>: <erro>" (não derruba o lote). Resultado ordenado por `meta.ordem`.
  - `class CampoAusente(Exception)`; helper `exigir(valor: T | None) -> T` que levanta `CampoAusente` quando `None`.
  - `provavel_rejeicao(achados: list[Achado]) -> Achado | None` — primeiro ERRO com `codigo_rejeicao` na ordem: camada XSD primeiro, depois REGRA pela ordem já aplicada.
  - `carregar_regras()` — importa os módulos de `regras/nfe/` (Tasks 9–11) para registrar.

- [ ] **Step 1: Testes** com regras falsas registradas numa lista local (`executar_regras(..., regras=[...])`): filtragem por modelo (regra só 65 não roda em 55); filtragem por vigência (regra até 2025-12-31 não roda em dhEmi 2026); `CampoAusente` pula sem achado; exceção genérica vira AVISO; ordem respeitada; `provavel_rejeicao` prefere XSD 225 sobre REGRA; id duplicado → `ValueError`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/regras/test_motor.py -v` — FAIL, implementar, PASS.
- [ ] **Step 3: Commit** `feat: motor de regras`.

---

### Task 9: Regras de chave e CNPJ (236, 502, 207)

**Files:**
- Create: `src/validador/regras/nfe/__init__.py`, `src/validador/regras/nfe/chave.py`
- Modify: `src/validador/core/digitos.py` (adicionar `dv_cnpj`, `cnpj_valido`, `dv_cpf`, `cpf_valido`)
- Test: `tests/regras/test_chave.py`, `tests/core/test_digitos.py`

**Interfaces:**
- Consumes: motor (Task 8), `dv_chave` (Task 3), `Tabelas.uf_para_cuf` (Task 7), `montar_nfe` (Task 3)
- Produces:
  - `cnpj_valido(cnpj: str) -> bool` — 14 caracteres `[0-9A-Z]{12}[0-9]{2}`, não todos iguais; DV mod 11 com pesos 2..9 ciclando da direita, valor `ord(c) - 48`; resto < 2 → 0.
  - `cpf_valido(cpf: str) -> bool` — algoritmo padrão, rejeita sequências repetidas.
  - Regras (todas `documentos={"nfe"}`, `modelos={55, 65}`, vigência `(date(2010,1,1), None)`):
    - `NFE-CHAVE-DV`, código `"236"`, ordem 100, fonte `"MOC 7.0 Anexo I – chave de acesso (cDV)"`: DV do Id ≠ `dv_chave(id[:43])` → "Dígito verificador da chave de acesso inválido (informado X, calculado Y)"; também se `ide/cDV` ≠ último dígito do Id.
    - `NFE-CHAVE-CAMPOS`, código `"502"`, ordem 110, fonte `"MOC 7.0 Anexo I – Id × campos da chave"`: compara as posições da chave (cUF 0:2, AAMM 2:6 vs `dhEmi`, CNPJ/CPF emitente 6:20 — CPF com zeros à esquerda, mod 20:22, série 22:25 zfill(3), nNF 25:34 zfill(9), tpEmis 34, cNF 35:43); um achado por campo divergente: "Chave de acesso não corresponde ao campo <campo>: chave=<a>, XML=<b>".
    - `NFE-EMIT-CNPJ`, código `"207"`, ordem 200, fonte `"MOC 7.0 Anexo I – CNPJ do emitente"`: `emit/CNPJ` presente e `not cnpj_valido` → "CNPJ do emitente inválido: X".

- [ ] **Step 1: Testes de dígitos** — CNPJ numérico válido `11222333000181`, inválido `11222333000182`, todos iguais inválido; **alfanumérico** `12ABC34501DE35` válido (exemplo oficial da Receita) e alterado no DV inválido; CPF válido/inválido.
- [ ] **Step 2: Testes de regras** — NF-e padrão da fábrica: nenhum achado das três regras; chave com DV trocado → 236; `nnf="124"` com chave de `nnf=123` → 502 citando `nNF`; dhEmi em 2026-12 com chave AAMM 2611 → 502 `AAMM`; CNPJ inválido → 207 (e a chave montada com esse CNPJ não gera 502); **NF-e com CNPJ alfanumérico `12ABC34501DE35`** → nenhum achado 207/236/502.
- [ ] **Step 3: Rodar** `.venv\Scripts\pytest tests/core/test_digitos.py tests/regras/test_chave.py -v` — FAIL, implementar, PASS.
- [ ] **Step 4: Commit** `feat: regras de chave de acesso e CNPJ`.

---

### Task 10: Regras de totais e itens (564, 610, 629)

**Files:**
- Create: `src/validador/regras/nfe/totais.py`
- Test: `tests/regras/test_totais.py`

**Interfaces:**
- Consumes: motor (Task 8), `montar_nfe` (Task 3)
- Produces (documentos `{"nfe"}`, modelos `{55, 65}`, vigência `(date(2010,1,1), None)`):
  - `NFE-TOT-VPROD`, código `"564"`, ordem 300: `ICMSTot/vProd` ≠ soma de `det/prod/vProd` dos itens com `indTot=1` (ausente = 1) → "Total dos produtos (vProd=X) difere da soma dos itens (Y)". Tolerância zero.
  - `NFE-TOT-VNF`, código `"610"`, ordem 310: `vNF` ≠ `vProd − vDesc − vICMSDeson + vST + vFCPST + vFrete + vSeg + vOutro + vII + vIPI + vIPIDevol` (campos ausentes = 0) → "Valor total da nota (vNF=X) difere do calculado (Y)"; `detalhe` lista a composição. Tolerância zero.
  - `NFE-ITEM-VPROD`, código `"629"`, ordem 320: por item, `|vProd − round(qCom × vUnCom, 2)| > TOLERANCIA_ITEM` → "Item N: vProd (X) difere de qCom × vUnCom (Y)", `el` = o `vProd` do item. `TOLERANCIA_ITEM = Decimal("0.01")`.
  - Fontes: `"MOC 7.0 Anexo I – totais (W)"` e `"MOC 7.0 Anexo I – produto (I)"`. Ao transcrever, conferir no MOC as tolerâncias; se diferirem, ajustar constante e teste.

- [ ] **Step 1: Testes** — NF-e padrão sem achados; `v_prod=Decimal("21.00")` → 564; `v_nf=Decimal("19.99")` → 610; item `(Decimal("3"), Decimal("3.333"), Decimal("10.00"), "5102")` → sem 629 (diferença 0,001); item `(2, 10.00, 20.02)` com `v_prod` acompanhando → 629 apontando `det[1]`; dois itens, o segundo com `indTot=0` excluído da soma (adicionar parâmetro `ind_tot` por item na fábrica se necessário: tupla de 5 posições opcional).
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/regras/test_totais.py -v` — FAIL, implementar, PASS.
- [ ] **Step 3: Commit** `feat: regras de totais e itens`.

---

### Task 11: Regras de operação e município

**Files:**
- Create: `src/validador/regras/nfe/operacao.py`
- Test: `tests/regras/test_operacao.py`

**Interfaces:**
- Consumes: motor (Task 8), `Tabelas` (Task 7)
- Produces (documentos `{"nfe"}`, modelos `{55, 65}`):
  - `NFE-CFOP-TPNF`, código `None` (518/519 com `*` no spec — não confirmado), severidade ERRO, ordem 400, fonte `"MOC 7.0 Anexo I – CFOP × tpNF (código a confirmar)"`: `tpNF=0` (entrada) com CFOP iniciando em 5/6/7 → "Item N: CFOP de saída (X) em nota de entrada"; `tpNF=1` com CFOP iniciando em 1/2/3 → "Item N: CFOP de entrada (X) em nota de saída".
  - `NFE-EMIT-CMUN-UF`, código `"273"`, ordem 410, fonte `"MOC 7.0 Anexo I – município do emitente"`: `enderEmit/cMun[:2]` ≠ `uf_para_cuf(enderEmit/UF)` → "Município do emitente (X) não pertence à UF Y".
  - `NFE-EMIT-CMUN-EXISTE`, código `None`, severidade AVISO, ordem 411, fonte `"Tabela IBGE de municípios"`: `cMun` fora da tabela → "Município do emitente X não encontrado na tabela do IBGE".

- [ ] **Step 1: Testes** — padrão sem achados; `tp_nf="0"` com CFOP 5102 → achado `NFE-CFOP-TPNF` sem código; `tp_nf="1"` com CFOP 1102 → idem; `uf_emit="RJ"` com `cmun_emit="3550308"` → 273; `cmun_emit="3599999"` → AVISO sem código.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/regras/test_operacao.py -v` — FAIL, implementar, PASS.
- [ ] **Step 3: Commit** `feat: regras de CFOP e município do emitente`.

---

### Task 12: Orquestrador do pipeline

**Files:**
- Create: `src/validador/validador.py`
- Test: `tests/test_validador.py`

**Interfaces:**
- Consumes: tudo acima.
- Produces:
  - `@dataclass class Ambiente`: `registro: RegistroBase`, `tabelas: Tabelas`; `@classmethod padrao(cls) -> Ambiente` — `pasta_dados()`, `importar_pendentes(..., perguntar_vigencia=lambda _: None)` (CLI não pergunta: pendentes sem catálogo ficam com erro reportado), registro com `pasta_embutida()/"schemas"` + `pasta_dados()/"base"`, tabelas de `pasta_embutida()/"tabelas"`, `carregar_regras()`.
  - `validar_bytes(conteudo: bytes, caminho: Path, amb: Ambiente) -> ResultadoArquivo`
  - `validar_arquivo(caminho: Path, amb: Ambiente) -> ResultadoArquivo` — erro de E/S → ResultadoArquivo com ERRO LEITURA "Não foi possível ler o arquivo: <erro>".
  - `validar_pasta(pasta: Path, amb: Ambiente, recursivo: bool = False) -> Iterator[ResultadoArquivo]` — só `*.xml` (case-insensitive), ordem alfabética.

Pipeline (spec 7.1): leitura → (árvore None: fim) → detectar → (None: fim) → preenche tipo/modelo/chave/dh_emi/emitente (`emit/xNome`) → `registro.selecionar(info.documento, info.versao_layout, dh_emi.date() ou date.today())` → se pacote: `validar_xsd` e `pacote_id` → `executar_regras` (roda mesmo com erros XSD) → `provavel_rejeicao` → `versao_regras = VERSAO_REGRAS`. Nenhuma exceção escapa: exceção inesperada vira ERRO LEITURA "Erro interno: <tipo>: <msg>" no resultado do arquivo.

- [ ] **Step 1: Testes** (ambiente montado com registro apontando para mini XSD em `tmp_path` e tabelas reais de `base_embutida/tabelas`): NF-e padrão → sem ERRO; NF-e com vProd errado → `provavel_rejeicao.codigo_rejeicao == "564"`; pasta com `ok.xml`, `vazio.xml` (0 bytes), `evento.xml` (`procEventoNFe`), `texto.xml` (`"isto não é xml"`) → 4 resultados, cada um com o achado esperado e sem exceção; recursivo inclui subpasta, não recursivo não inclui.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_validador.py -v` — FAIL, implementar, PASS.
- [ ] **Step 3: Commit** `feat: orquestrador do pipeline de validação`.

---

### Task 13: CLI e base embutida com schemas oficiais

**Files:**
- Create: `src/validador/cli.py`, `base_embutida/catalogo_pl.json`, `base_embutida/schemas/<PL>/...` (gerado), `tools/embutir_pl.py`
- Test: `tests/test_cli.py`, `tests/test_integracao_pl_oficial.py`

**Interfaces:**
- Consumes: `Ambiente`, `validar_arquivo`, `validar_pasta` (Task 12); `importar_zip` (Task 5)
- Produces:
  - `main(argv: list[str] | None = None) -> int` — subcomando `validar <alvo> [--recursivo] [--formato texto|json]`. Texto: por arquivo, linha `✖|⚠|✔ <nome> — <tipo> <chave>` + achados `  [SEV][CAMADA código] mensagem (fonte) linha N`; no fim, "N arquivos, X com erro". JSON: lista de `ResultadoArquivo.para_dict()`, `ensure_ascii=False`. Saída: 0 sem ERRO, 1 com algum ERRO, 2 erro de uso. Forçar `sys.stdout.reconfigure(encoding="utf-8")`.
  - Subcomando `base` — lista pacotes do registro: `pl_id`, documento, layout, vigência, confirmada, origem.
  - `tools/embutir_pl.py <zip> [--vigencia AAAA-MM-DD] [--nt "NT 20xx.xxx vX"]` — usa `importar_zip` com destino `base_embutida/schemas/`, marca `origem="embutida"`, e acrescenta/atualiza a entrada em `catalogo_pl.json` com `xsd_raiz` e `hashes` sha256 dos XSDs.

- [ ] **Step 1: Testes da CLI** (`monkeypatch` de `Ambiente.padrao` para o ambiente de teste da Task 12): `main(["validar", str(ok)])` → 0; com NF-e errada → 1 e saída contém "564"; `--formato json` → `json.loads` da saída funciona e tem `"achados"`; alvo inexistente → 2.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_cli.py -v` — FAIL, implementar, PASS.
- [ ] **Step 3: PARAR e pedir ao usuário** os zips oficiais vigentes: o pacote NF-e/NFC-e 4.00 vigente (Portal Nacional da NF-e → Documentos → Esquemas XML, incluindo o PL da Reforma Tributária em vigor) e o pacote CT-e 4.00 (Portal CT-e → Esquemas), com a data de vigência em produção e a NT de cada um. Salvar em `dados_dev/pls_oficiais/` (ignorado pelo git).
- [ ] **Step 4: Rodar** `.venv\Scripts\python tools/embutir_pl.py dados_dev/pls_oficiais/<zip> --vigencia <data> --nt "<NT>"` para cada zip — Esperado: pasta em `base_embutida/schemas/<PL>/` com `pacote.json` e entrada no catálogo.
- [ ] **Step 5: Teste de integração** `tests/test_integracao_pl_oficial.py` — `pytest.mark.skipif` se `base_embutida/schemas` não tiver PL NF-e: `validar_bytes(montar_nfe(), ...)` contra o schema oficial roda sem exceção e todos os achados XSD têm mensagem em português não vazia e `linha`; NF-e com `nnf="0"` (chave recalculada) → existe ERRO XSD 225 cujo `xpath` termina em `nNF` e cuja mensagem contém "não atende ao formato".
- [ ] **Step 6: Rodar** `.venv\Scripts\pytest tests/test_integracao_pl_oficial.py -v` — PASS. Depois `.venv\Scripts\validador validar tests` (smoke manual com XMLs gerados) e `.venv\Scripts\validador base`.
- [ ] **Step 7: Rodar a suíte completa uma vez no fechamento** `.venv\Scripts\pytest -q` — todos PASS.
- [ ] **Step 8: Commit** `feat: CLI e base embutida com schemas oficiais`.

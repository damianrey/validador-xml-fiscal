# Validador XML Fiscal — Plano 3: Interface gráfica, relatório e executável portátil

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Janela PySide6 sobre o núcleo existente (abrir arquivo/pasta, lote em segundo plano, achados com detalhe e trecho do XML, filtros, gerenciar base, exportar HTML/PDF) e empacotamento portátil `ValidadorXMLFiscal.exe` (PyInstaller onedir) em ZIP.

**Architecture:** O núcleo (`validador.validador`, `base/`, `core/`) não conhece Qt. Camadas novas sem Qt (`relatorio`, `config`, `lote`) são testadas com pytest puro; a camada `gui/` só orquestra: modelos Qt finos, uma `QThread` que roda o lote em processos (`ProcessPoolExecutor`, um arquivo por worker) e a janela. Diálogos recebem callbacks injetáveis para serem testáveis sem modal.

**Tech Stack:** Python 3.12+, PySide6 (≥6.7), lxml, `pytest-qt` (QT_QPA_PLATFORM=offscreen), PyInstaller (dev).

**Spec:** `docs/superpowers/specs/2026-12-12-validador-xml-fiscal-design.md` (seções 2, 4, 8, 9, 10, 11, 13). Planos anteriores: `docs/superpowers/plans/2026-12-12-plano-1-nucleo-cli.md`, `docs/superpowers/plans/2026-12-12-plano-2-assinatura-protocolo.md` (ambos implementados na `main`).

## Global Constraints

- Windows 10/11; Python 3.12+; PySide6 para a interface; lxml para XML/XSD. **O app não acessa a internet.**
- **A interface nunca congela:** toda validação roda fora da thread da GUI; barra de progresso e cancelamento no lote. Meta: < 1 s por arquivo típico.
- Mensagens ao usuário em **português**, legíveis por quem dá suporte (anti-objetivo da spec).
- Todo relatório mostra qual **pacote de schemas** e qual **versão das regras** foram usados, e a marca **"vigência não confirmada"** quando o pacote for provisório (spec 4/8).
- **Relatório exportado:** achados + trechos do XML das linhas apontadas (não o XML inteiro); sem anonimização na v1; HTML e PDF (PDF = impressão do HTML via Qt, sem QtWebEngine).
- **Vazar dados de clientes é anti-objetivo:** nada sai da máquina; nenhum XML real entra no repositório; testes usam só XMLs sintéticos (`tests/fabrica.py`).
- **Distribuição portátil:** pasta ZIP com `ValidadorXMLFiscal.exe` + `_internal\` (PyInstaller **onedir**); dados ao lado do exe — `pacotes\`, `base\`, `config.ini`, `logs\`; se não for gravável, fallback `%LOCALAPPDATA%\ValidadorXMLFiscal\` indicado no "Sobre". Sem instalador, sem admin, sem registro do Windows.
- Atualizar o app preserva `pacotes\`, `base\` e `config.ini`. Versão do app e da base visíveis em "Sobre".
- Código das regras só muda com nova versão do app (não baixa código).
- Trabalho direto na `main` (decisão do usuário: sem branches); commits sem linhas de co-autoria; antes de commitar, `git branch --show-current` e `git status`; `git push` só com ok do usuário.
- Durante cada tarefa rodar só os testes dos arquivos modificados; suíte completa (`.venv\Scripts\pytest -q`) no fechamento das Tasks 6 e 9. Testes de GUI: `QT_QPA_PLATFORM=offscreen` (definido em `tests/gui/conftest.py`), nenhum diálogo modal real.

## Review Focus

1. **Pasta grande ou com arquivos ruins** (milhares de XMLs, XML vazio/binário/gigante, worker que morre): a janela continua responsiva, o lote não trava nem perde os demais arquivos, cancelar para logo. → testes nas Tasks 3 e 5.
2. **Conteúdo hostil no relatório** (`<script>`, `&`, `<` em `xProd`/nome de arquivo/mensagens): HTML escapado, nada executável. → teste na Task 1.
3. **Trecho do XML indisponível ou monstruoso** (arquivo apagado/alterado depois de validado; XML minificado com linha de MBs; linha fora do intervalo): mensagem clara ou trecho truncado, sem exceção. → testes nas Tasks 1 e 6.
4. **`config.ini` corrompido ou pasta de dados não gravável:** o app abre com padrões e avisa, não quebra. → teste na Task 2.
5. **Importar zip ruim/duplicado/arquivo que não é zip por arrastar-e-soltar, e usuário cancelando a pergunta de vigência:** mensagem clara, base intocada, nada importado pela metade. → teste na Task 8.
6. **Abrir outra pasta enquanto um lote roda** e **fechar a janela durante o lote:** o lote anterior é cancelado, sem resultados misturados nem processo órfão. → teste na Task 6.

---

## Estrutura de arquivos

```
src/validador/
  versao.py                 # VERSAO_APP
  relatorio.py              # trecho_xml, gerar_html (sem Qt)
  config.py                 # Config (config.ini)
  lote.py                   # listar_xmls, executar_lote (processos)
  validador.py              # (modifica) Ambiente: dados/catalogo, padrao(...), recarregar_base
  base/pacote.py registro.py# (modifica) campo ativo, definir_ativo
  gui/__init__.py
  gui/app.py                # main(): freeze_support, QApplication, --selftest
  gui/modelos.py            # ModeloArquivos, ModeloAchados, FiltroAchados
  gui/trabalhador.py        # LoteThread
  gui/janela.py             # JanelaPrincipal
  gui/exportar.py           # exportar_html, exportar_pdf
  gui/dialogos.py           # GerenciarBase, DialogoSobre, perguntar_vigencia
packaging/validador.spec    # PyInstaller onedir
tools/build_exe.ps1         # build + ZIP portátil
tests/ test_relatorio.py test_config.py test_lote.py base/test_ativo.py
tests/gui/ conftest.py test_modelos.py test_trabalhador.py test_janela.py test_exportar.py test_dialogos.py
```

---

### Task 1: Relatório HTML e trecho do XML (`relatorio.py`)

**Files:**
- Create: `src/validador/versao.py`, `src/validador/relatorio.py`
- Test: `tests/test_relatorio.py`

**Interfaces:**
- Consumes: `ResultadoArquivo`, `Achado`, `Severidade`, `Camada` (`core/achado.py`); `PacoteSchemas` (`base/pacote.py`)
- Produces:
  - `VERSAO_APP: str = "0.3.0"` em `versao.py`
  - `trecho_xml(conteudo: bytes, linha: int, contexto: int = 2, max_coluna: int = 300) -> list[tuple[int, str, bool]]` — tuplas `(nº da linha, texto, destaque)`; decodifica UTF-8 com `errors="replace"`; linha fora de `1..total` → `[]`; texto acima de `max_coluna` é cortado e termina em `…`.
  - `gerar_html(resultados: list[ResultadoArquivo], conteudos: dict[Path, bytes], pacotes: list[PacoteSchemas], versao_app: str, gerado_em: datetime) -> str` — HTML autônomo (CSS inline simples: tabelas, cores, sem flex/grid/JS, para o `QTextDocument` do Task 7). Para cada arquivo: nome, tipo, chave, emitente, pacote usado e versão das regras; se o pacote usado (`pl_id` em `pacotes`) tem `confirmada=False` → aviso "vigência não confirmada"; "Provável retorno SEFAZ" quando houver; tabela de achados (severidade, camada, código, mensagem, fonte, caminho, linha); abaixo, o trecho das linhas apontadas (linha do achado destacada). Resumo no topo: nº de arquivos, com erro, avisos. Todo texto vindo de XML/achados passa por `html.escape`.

- [ ] **Step 1: Testes que falham** em `tests/test_relatorio.py` (resultados montados à mão com `Achado`/`ResultadoArquivo`):

```python
def test_trecho_destaca_a_linha_e_mostra_contexto():
    xml = b"\n".join(f"<l{i}/>".encode() for i in range(1, 11))
    t = trecho_xml(xml, 5)
    assert [n for n, _, _ in t] == [3, 4, 5, 6, 7] and [d for _, _, d in t] == [False, False, True, False, False]

def test_trecho_linha_fora_do_intervalo_ou_vazio():                       # Review Focus 3
    assert trecho_xml(b"<a/>", 9) == [] and trecho_xml(b"", 1) == [] and trecho_xml(b"<a/>", 0) == []

def test_trecho_de_xml_minificado_e_truncado():                            # Review Focus 3
    t = trecho_xml(b"<a>" + b"x" * 5_000_000 + b"</a>", 1)
    assert len(t) == 1 and len(t[0][1]) <= 301 and t[0][1].endswith("…")

def test_html_mostra_pacote_regras_e_vigencia_nao_confirmada(): ...         # pacote confirmada=False → "vigência não confirmada"
def test_html_resumo_e_provavel_rejeicao(): ...                             # "2 arquivos", "1 com erro", "Provável retorno SEFAZ: 564"
def test_html_escapa_conteudo_hostil():                                     # Review Focus 2
    # mensagem do achado, nome do arquivo e linha do trecho com <script>alert(1)</script> & "
    html = gerar_html(...)
    assert "<script" not in html.lower() and "&lt;script&gt;" in html
def test_html_inclui_trecho_so_das_linhas_apontadas_nao_o_xml_inteiro(): ... # linha 7 de 40: tem l6..l8 e não tem l30
def test_html_sem_conteudo_do_arquivo_mostra_trecho_indisponivel(): ...      # conteudos={} → "trecho indisponível", sem exceção
```

- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_relatorio.py -q` — Expected: FAIL (ImportError).
- [ ] **Step 3: Implementar** `versao.py` e `relatorio.py` conforme Interfaces (um `<table>` por arquivo; cores por severidade via atributo `bgcolor`/`color` inline).
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: relatório HTML com trechos do XML`.

---

### Task 2: Configuração (`config.py`)

**Files:**
- Create: `src/validador/config.py`
- Test: `tests/test_config.py`

**Interfaces:**
- Consumes: `pasta_dados()` (`base/paths.py`) — só o chamador; este módulo recebe a pasta.
- Produces: `@dataclass class Config`: `ultima_pasta: str = ""`, `pasta_rede: str = ""`, `recursivo: bool = True`, `filtro_severidades: list[str]` (padrão `["ERRO","AVISO","INFO"]`), `filtro_camadas: list[str] = []` (vazio = todas); `Config.carregar(pasta: Path) -> Config` lê `<pasta>/config.ini` (`configparser`, seção `[geral]`; arquivo ausente, ilegível ou chave inválida → valores padrão da chave, nunca exceção); `Config.salvar(self, pasta: Path) -> bool` (False se não gravável, sem exceção).

- [ ] **Step 1: Testes que falham:** ida e volta (`salvar` → `carregar` igual); arquivo ausente → padrão; **`config.ini` corrompido** (bytes binários; seção faltando; `recursivo = talvez`) → padrão sem exceção (Review Focus 4); `salvar` numa pasta inexistente/somente leitura simulada (`monkeypatch` de `Path.write_text` levantando `OSError`) → `False`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_config.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `Config.carregar`/`salvar`.
- [ ] **Step 4: Rodar** — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: configuração em config.ini tolerante a erro`.

---

### Task 3: Lote em processos (`lote.py`)

**Files:**
- Create: `src/validador/lote.py`
- Modify: `src/validador/validador.py`
- Test: `tests/test_lote.py`

**Interfaces:**
- Consumes: `Ambiente`, `validar_arquivo(caminho: Path, amb: Ambiente) -> ResultadoArquivo` (plano 1/2)
- Produces:
  - `Ambiente.padrao(importar: bool = True, perguntar_vigencia: Callable[[str], date | None] = lambda _: None) -> Ambiente` — `importar=False` pula `importar_pendentes` (workers não reimportam); o comportamento atual é o padrão.
  - `listar_xmls(alvos: list[Path], recursivo: bool) -> list[Path]` — arquivos `.xml` (qualquer caixa) e pastas (com/sem subpastas), sem duplicatas, ordenados por `str(p).lower()`; alvo inexistente é ignorado.
  - `executar_lote(arquivos: list[Path], *, cancelar: threading.Event, ao_concluir: Callable[[int, int, ResultadoArquivo], None], trabalhadores: int | None = None, fabrica_ambiente: Callable[[], Ambiente] | None = None) -> list[ResultadoArquivo]` — `ao_concluir(feitos, total, resultado)` a cada arquivo; devolve os resultados na **ordem de `arquivos`** (só os concluídos se cancelado). `trabalhadores=0` ou 1 arquivo → executa no próprio processo; senão `ProcessPoolExecutor(min(trabalhadores or cpu_count, 4))` com `initializer` que cria o `Ambiente` uma vez por worker (`fabrica_ambiente` padrão = `lambda: Ambiente.padrao(importar=False)`, função de módulo picklável). `cancelar` setado: para de submeter, cancela futuros pendentes e retorna. Worker morto (`BrokenProcessPool`) → cada arquivo restante vira `ResultadoArquivo` com ERRO `Camada.LEITURA` "Processo de validação encerrou inesperadamente"; nunca trava.

- [ ] **Step 1: Testes que falham** em `tests/test_lote.py`:

```python
def test_listar_xmls_pasta_recursiva_e_dedup(tmp_path): ...                 # a.xml, B.XML, sub/c.xml, x.txt; alvo repetido; inexistente ignorado
def test_lote_em_processo_unico_mantem_ordem_e_chama_callback(tmp_path):    # trabalhadores=0, 3 arquivos
    # ao_concluir recebe (1,3,_),(2,3,_),(3,3,_); resultados na ordem de entrada
def test_lote_com_arquivos_ruins_nao_perde_os_outros(tmp_path): ...          # vazio, binário, XML ok → 3 resultados (Review Focus 1)
def test_cancelar_antes_de_comecar_devolve_vazio(tmp_path): ...              # Event já setado → []
def test_cancelar_no_meio_para_cedo(tmp_path): ...                           # callback seta o Event no 2º arquivo de 20 → len(res) < 20
def test_lote_em_processos_reais_valida_igual_ao_processo_unico(tmp_path):   # trabalhadores=2, 4 NFe sintéticas, Ambiente.padrao real
    # mesmos tipos/chaves/contagem de achados que trabalhadores=0
def test_worker_que_morre_nao_trava(tmp_path):                               # fabrica_ambiente de módulo que chama os._exit(1) → resultados com "encerrou inesperadamente" (timeout do teste 60 s)
```

- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_lote.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `Ambiente.padrao(...)` e `lote.py` conforme Interfaces (`concurrent.futures.as_completed`; indexar por posição para restaurar a ordem).
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/test_lote.py tests/test_validador.py tests/test_cli.py -q` — Expected: PASS (o `padrao()` atual segue funcionando).
- [ ] **Step 5: Commit** — `feat: lote de validação em processos com cancelamento`.

---

### Task 4: Gerenciar pacotes no núcleo (ativar/desativar, recarregar base)

**Files:**
- Modify: `src/validador/base/pacote.py`, `src/validador/base/registro.py`, `src/validador/validador.py`
- Test: `tests/base/test_ativo.py`

**Interfaces:**
- Consumes: `PacoteSchemas`, `RegistroBase`, `importar_pendentes(pasta_pacotes, destino_base, catalogo, perguntar_vigencia)` (plano 1)
- Produces:
  - `PacoteSchemas.ativo: bool = True` (último campo, persistido em `pacote.json` por `salvar`/`carregar`; JSON antigo sem a chave → `True`).
  - `RegistroBase.diretorios: list[Path]`; `RegistroBase.selecionar` ignora pacotes inativos (nenhum ativo para o documento → o ERRO `Nenhum schema instalado para ...` de sempre); `RegistroBase.definir_ativo(pl_id: str, ativo: bool) -> None` (grava no `pacote.json`; `pl_id` desconhecido → `KeyError`).
  - `Ambiente.dados: Path | None = None` e `Ambiente.catalogo: list[EntradaCatalogo]` (preenchidos por `padrao`); `Ambiente.recarregar_base(perguntar_vigencia: Callable[[str], date | None]) -> list[tuple[Path, PacoteSchemas | ErroImportacao]]` — roda `importar_pendentes(dados/"pacotes", dados/"base", catalogo, perguntar_vigencia)`, recria `self.registro = RegistroBase(self.registro.diretorios)` e devolve os resultados (`dados is None` → `[]`).
  - `indicador_base(amb: Ambiente) -> str` em `validador.py`: `"Base: N pacotes"`, com `" · N zips novos em pacotes (use Recarregar)"` quando houver `*.zip` em `dados/pacotes` cujo `dados/base/<stem>` não existe.

- [ ] **Step 1: Testes que falham** em `tests/base/test_ativo.py`: ida e volta do campo `ativo`; JSON antigo sem `ativo` → `True`; pacote inativo é ignorado e o outro (ativo) é escolhido; só inativos → ERRO "Nenhum schema instalado"; `definir_ativo` persiste e `pl_id` desconhecido levanta `KeyError`; `recarregar_base` com um zip novo em `pacotes` (mini XSD de `tests/dados/mini_xsd`) importa e passa a enxergar o pacote; `indicador_base` antes/depois de recarregar.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/base/test_ativo.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** conforme Interfaces.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/base -q` — Expected: PASS (nenhuma regressão no registro/importador).
- [ ] **Step 5: Commit** — `feat: ativar/desativar pacotes e recarregar base`.

---

### Task 5: Modelos Qt e thread do lote

**Files:**
- Modify: `pyproject.toml` (`dependencies += "PySide6>=6.7"`, `dev += "pytest-qt>=4.4", "pyinstaller>=6"`; rodar `.venv\Scripts\pip install -e .[dev]`)
- Create: `src/validador/gui/__init__.py`, `src/validador/gui/modelos.py`, `src/validador/gui/trabalhador.py`, `tests/gui/__init__.py`, `tests/gui/conftest.py` (`os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")` antes de qualquer import do Qt)
- Test: `tests/gui/test_modelos.py`, `tests/gui/test_trabalhador.py`

**Interfaces:**
- Consumes: `ResultadoArquivo`, `Achado`, `Severidade`, `Camada`; `executar_lote` (Task 3)
- Produces (`gui/modelos.py`):
  - `ModeloArquivos(QAbstractListModel)`: `adicionar(res: ResultadoArquivo) -> None`, `limpar() -> None`, `resultado(linha: int) -> ResultadoArquivo`, `todos() -> list[ResultadoArquivo]`; `DisplayRole` = `"<símbolo> <nome>  <n>"` (símbolo `✖/⚠/✔` como na CLI; n = erros + avisos, omitido se 0); `ToolTipRole` = caminho completo.
  - `ModeloAchados(QAbstractTableModel)`: colunas `("Sev.", "Camada", "Código", "Mensagem")`; `definir(res: ResultadoArquivo | None) -> None`; `achado(linha_origem: int) -> Achado`; ERRO/AVISO/INFO com ícone de texto (`✖ ⚠ ℹ`).
  - `FiltroAchados(QSortFilterProxyModel)`: `definir_filtros(severidades: set[str], camadas: set[str]) -> None` (`camadas` vazio = todas).
- Produces (`gui/trabalhador.py`): `LoteThread(QThread)` — `__init__(self, arquivos: list[Path], parent=None, fabrica_ambiente=None, trabalhadores: int | None = None)`; sinais `progresso = Signal(int, int)`, `resultado = Signal(object)`, `concluido = Signal(bool)` (True se cancelado); `cancelar() -> None` (seta o `threading.Event`); `run()` chama `executar_lote`.

- [ ] **Step 1: Testes que falham:** `ModeloArquivos` (texto `"✖ ruim.xml  2"` e `"✔ ok.xml"`; tooltip com caminho; `limpar`); `ModeloAchados` (nº de linhas/colunas, ícone/código, `definir(None)` esvazia); `FiltroAchados` (só `ERRO`; só camada `XSD`; combinação; vazio de camadas = todas); `LoteThread` com `qtbot.waitSignal(concluido)`: 3 arquivos → 3 sinais `resultado` e `progresso` final `(3, 3)`; **cancelar** no 1º `resultado` de 30 arquivos → `concluido(True)` e menos de 30 resultados (Review Focus 1).
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_modelos.py tests/gui/test_trabalhador.py -q` — Expected: FAIL (ImportError).
- [ ] **Step 3: Instalar dependências e implementar** os módulos. Os sinais do thread são emitidos de dentro do callback `ao_concluir` (executa na própria `QThread`; a conexão entre threads do Qt os entrega na GUI).
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: modelos Qt e thread de lote`.

---

### Task 6: Janela principal

**Files:**
- Create: `src/validador/gui/janela.py`
- Test: `tests/gui/test_janela.py`

**Interfaces:**
- Consumes: Tasks 1–5; `Config` (Task 2); `Ambiente`, `indicador_base` (Task 4); `trecho_xml` (Task 1); `listar_xmls` (Task 3)
- Produces: `JanelaPrincipal(QMainWindow)` — `__init__(self, amb: Ambiente, config: Config, pasta_config: Path | None = None, fabrica_ambiente=None, trabalhadores: int | None = None)`; atributos públicos usados nos testes: `lista_arquivos: QListView`, `tabela_achados: QTableView`, `detalhe: QTextBrowser` (caminho, linha, fonte, detalhe do achado e trecho do XML com a linha destacada), `cabecalho: QLabel` (tipo · chave · emitente · pacote · regras · provável retorno SEFAZ), `barra_progresso: QProgressBar`, `btn_cancelar: QPushButton`, `rotulo_base: QLabel`, `filtros_sev: dict[str, QCheckBox]`, `filtro_camada: QComboBox`; métodos: `abrir_caminhos(caminhos: list[Path]) -> None` (arquivos e/ou pastas; usa `config.recursivo`; **cancela o lote em curso** antes de começar outro), `aguardar_lote(timeout_ms: int = 30000) -> None` (para testes), `copiar_achado() -> None` (texto do achado selecionado para o clipboard); `closeEvent` cancela o lote e espera a thread. Layout conforme spec 9 (barra de ferramentas: **Abrir arquivo**, **Abrir pasta**, **Exportar relatório** [habilitado após validar], indicador da base e **Recarregar**; lista de arquivos à esquerda; cabeçalho + achados + detalhe à direita). `setAcceptDrops(True)` com `dragEnterEvent`/`dropEvent` chamando `abrir_caminhos` (zips são tratados na Task 8). Selecionar um arquivo preenche cabeçalho e tabela; selecionar um achado preenche `detalhe`; o trecho vem do arquivo no disco (`ler_bytes` na hora) — se o arquivo sumiu/mudou, o detalhe mostra "Trecho indisponível (arquivo alterado ou removido)".

- [ ] **Step 1: Testes que falham** em `tests/gui/test_janela.py` (`qtbot`; `trabalhadores=0` e `Ambiente` do fixture `amb` de `tests/conftest.py`):

```python
def test_abrir_arquivo_valida_e_mostra_resultado(qtbot, ...):        # NFe com vProd errado → lista com "✖", ao selecionar: cabeçalho tem "564" e pacote/regras
def test_selecionar_achado_mostra_detalhe_e_trecho_com_linha_destacada(qtbot, ...): ...
def test_filtros_por_severidade_e_camada(qtbot, ...): ...            # desmarcar ERRO esconde a linha 564; combo "XSD" filtra
def test_abrir_pasta_recursiva_e_progresso(qtbot, ...): ...          # 3 arquivos em subpastas; barra chega a 100; Exportar habilitado
def test_trecho_indisponivel_quando_arquivo_foi_removido(qtbot, ...):# apaga o arquivo após validar → "Trecho indisponível", sem exceção (Review Focus 3)
def test_copiar_achado_vai_para_a_area_de_transferencia(qtbot, ...): ...
def test_abrir_outra_pasta_durante_lote_cancela_o_anterior(qtbot, ...):# 30 arquivos, abre outro alvo logo em seguida → só resultados do 2º lote (Review Focus 6)
def test_fechar_a_janela_durante_o_lote_nao_deixa_thread_viva(qtbot, ...): ...  # após close(): thread.isRunning() False
def test_drop_de_arquivos_chama_abrir_caminhos(qtbot, ...): ...      # QMimeData com urls
def test_janela_nao_bloqueia_durante_validacao(qtbot, ...): ...      # arquivos lentos (fabrica que dorme 0.05 s): processEvents devolve controle antes de concluir
```

- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_janela.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar `JanelaPrincipal`** conforme Interfaces. Salvar `ultima_pasta`/filtros em `config` ao mudar e ao fechar (`pasta_config` ausente → não salva).
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 5: Suíte completa** — `.venv\Scripts\pytest -q` — Expected: PASS (plano 1 e 2 intactos).
- [ ] **Step 6: Commit** — `feat: janela principal com lote, achados, detalhe e filtros`.

---

### Task 7: Exportar relatório (HTML e PDF)

**Files:**
- Create: `src/validador/gui/exportar.py`
- Modify: `src/validador/gui/janela.py`
- Test: `tests/gui/test_exportar.py`

**Interfaces:**
- Consumes: `gerar_html` (Task 1); `JanelaPrincipal` (Task 6); `RegistroBase.pacotes` (via `amb.registro`)
- Produces (`gui/exportar.py`):
  - `exportar_html(html: str, destino: Path) -> None` — grava UTF-8.
  - `exportar_pdf(html: str, destino: Path) -> None` — `QTextDocument.setHtml` + `QPdfWriter` (A4) + `print_`; `QApplication`/`QGuiApplication` precisa existir; falha de escrita → `OSError`.
  - `JanelaPrincipal.exportar_relatorio(destino: Path | None = None) -> Path | None`: sem `destino` abre `QFileDialog.getSaveFileName` (filtros `HTML (*.html)` e `PDF (*.pdf)`); a extensão decide o formato; lê o conteúdo dos arquivos validados do disco para os trechos (arquivo ilegível → sem trecho, sem erro); mostra erro em `QMessageBox` só se o gravar falhar (callback `avisar` injetável para os testes).

- [ ] **Step 1: Testes que falham** em `tests/gui/test_exportar.py`: `exportar_html` grava e relê igual; **`exportar_pdf` gera arquivo que começa com `%PDF-` e tem tamanho > 1 KB** a partir de um HTML de `gerar_html` (cobre o subconjunto de HTML/CSS aceito pelo Qt); janela com 1 arquivo validado → `exportar_relatorio(tmp/"r.html")` contém nome do arquivo, "564" e o trecho da linha; mesmo para `.pdf`; conteúdo hostil no XML (`<script>` em `xProd`) não aparece cru no HTML exportado (Review Focus 2); destino não gravável (`monkeypatch` → `OSError`) → `avisar` chamado e a janela continua.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_exportar.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `exportar.py` e o método na janela; ligar o botão **Exportar relatório**.
- [ ] **Step 4: Rodar** o mesmo comando e `tests/gui/test_janela.py` — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: exportar relatório em HTML e PDF`.

---

### Task 8: Gerenciar base, vigência e "Sobre"

**Files:**
- Create: `src/validador/gui/dialogos.py`
- Modify: `src/validador/gui/janela.py`
- Test: `tests/gui/test_dialogos.py`

**Interfaces:**
- Consumes: `Ambiente.recarregar_base`, `RegistroBase.definir_ativo`, `indicador_base` (Task 4); `pasta_dados` (`base/paths.py`); `VERSAO_APP`, `VERSAO_REGRAS`
- Produces (`gui/dialogos.py`):
  - `perguntar_vigencia(pai: QWidget | None, nome_pacote: str) -> date | None` — `QDialog` com `QDateEdit` (sugestão = hoje) e o texto "A partir de quando este pacote vale? (ficará marcado como vigência não confirmada)"; cancelar → `None`.
  - `GerenciarBase(QDialog)` — `__init__(self, amb: Ambiente, parent=None)`; `tabela: QTableWidget` com colunas `PL`, `Documento`, `Layout`, `Vigência`, `Situação` (confirmada/**não confirmada**, divergente do oficial), `Origem`, `Ativo` (checkbox → `definir_ativo`); botão **Abrir pasta de pacotes** (`QDesktopServices.openUrl`, injetável como `abrir_pasta` para testes).
  - `DialogoSobre(QDialog)` — mostra `VERSAO_APP`, `VERSAO_REGRAS`, nº de pacotes, **pasta de dados em uso e se é portátil ou o fallback `%LOCALAPPDATA%`**.
  - Na janela: `JanelaPrincipal.recarregar_base() -> None` (usa `amb.recarregar_base(lambda nome: perguntar_vigencia(self, nome))`, atualiza `rotulo_base`, mostra erros de importação numa lista legível), ações **Gerenciar base**, **Sobre**, e `abrir_caminhos` passa a tratar `.zip` soltos: copia para `dados/pacotes` (nome existente → não sobrescreve, avisa) e chama `recarregar_base`; arquivos que não são `.xml` nem `.zip` são ignorados com aviso na barra de status.

- [ ] **Step 1: Testes que falham** em `tests/gui/test_dialogos.py` (diálogos instanciados direto; `perguntar_vigencia` substituído por callback nos testes da janela):

```python
def test_gerenciar_base_lista_pacotes_e_marca_nao_confirmada(qtbot, ...): ...      # 2 pacotes, um confirmada=False → "não confirmada"
def test_desativar_pacote_pela_tabela_persiste(qtbot, ...): ...                    # desmarcar Ativo → amb.registro.pacotes[i].ativo False e pacote.json atualizado
def test_sobre_mostra_versoes_e_pasta_de_dados_portatil_ou_fallback(qtbot, ...): ...
def test_soltar_zip_oficial_copia_para_pacotes_e_importa(qtbot, ...): ...          # mini zip válido → aparece em amb.registro.pacotes, rotulo_base atualizado
def test_soltar_zip_ruim_nao_importa_nada_e_mostra_erro_claro(qtbot, ...): ...      # zip corrompido, zip com .exe, arquivo .txt, não-zip com extensão .zip (Review Focus 5); base intacta
def test_vigencia_cancelada_pelo_usuario_nao_importa_pela_metade(qtbot, ...): ...   # perguntar_vigencia → None: nada em base\, sem pacote.json órfão
def test_soltar_zip_com_nome_ja_existente_nao_sobrescreve(qtbot, ...): ...
def test_recarregar_base_importa_zip_colocado_na_pasta(qtbot, ...): ...
```

- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_dialogos.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `dialogos.py` e as ações/handlers na janela.
- [ ] **Step 4: Rodar** o mesmo comando e `tests/gui/test_janela.py` — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: gerenciar base, vigência e Sobre na interface`.

---

### Task 9: Ponto de entrada e executável portátil

**Files:**
- Create: `src/validador/gui/app.py`, `packaging/validador.spec`, `tools/build_exe.ps1`
- Modify: `pyproject.toml` (`[project.gui-scripts] validador-gui = "validador.gui.app:main"`), `README.md`, `.gitignore` (`build/`, `dist/`)
- Test: `tests/gui/test_app.py`

**Interfaces:**
- Consumes: tudo acima; `pasta_dados`, `pasta_embutida`
- Produces:
  - `main(argv: list[str] | None = None) -> int` em `gui/app.py`: chama `multiprocessing.freeze_support()` **primeiro**; `--selftest` (sem janela) valida uma NF-e sintética embutida no próprio módulo com `Ambiente.padrao()` em modo processo único e devolve `0` se o pipeline roda sem "Erro interno" e `Ambiente` enxerga ≥ 1 pacote (imprime uma linha `selftest ok: N pacotes`), senão `1`; sem flags: cria `QApplication`, carrega `Config` da pasta de dados, `Ambiente.padrao(perguntar_vigencia=lambda nome: perguntar_vigencia(None, nome))`, mostra a `JanelaPrincipal` e, se `pasta_dados()` indicar fallback, avisa na barra de status; argumentos de caminho abrem esses arquivos/pastas.
  - `packaging/validador.spec`: PyInstaller **onedir**, nome `ValidadorXMLFiscal`, `console=False`, entrada `src/validador/gui/app.py`, `datas=[("base_embutida", "base_embutida")]`, `hiddenimports` das regras (`validador.regras.nfe.*`, carregadas por `pkgutil`), exclui módulos Qt não usados (WebEngine, QML, 3D, Multimedia).
  - `tools/build_exe.ps1`: roda `pyinstaller --noconfirm packaging/validador.spec`, cria `dist\ValidadorXMLFiscal\pacotes\`, `base\`, `logs\` vazias, gera `dist\ValidadorXMLFiscal-<VERSAO_APP>.zip` e imprime tamanho e SHA-256.

- [ ] **Step 1: Testes que falham** em `tests/gui/test_app.py`: `main(["--selftest"])` devolve `0` e imprime `selftest ok:` (capsys); `main` sem flags com `QApplication`/janela substituídos por dublês (`monkeypatch`) abre a janela com os caminhos dados e chama `freeze_support` antes de tudo (registrar ordem); `--selftest` com base vazia (`Ambiente` sem pacotes, via `monkeypatch`) devolve `1`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_app.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `app.py`, `validador.spec` e `build_exe.ps1`.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/gui/test_app.py -q` — Expected: PASS.
- [ ] **Step 5: Build real** — `powershell -File tools\build_exe.ps1`. Expected: gera `dist\ValidadorXMLFiscal\ValidadorXMLFiscal.exe` e o ZIP; **`dist\ValidadorXMLFiscal\ValidadorXMLFiscal.exe --selftest` devolve código 0 e imprime `selftest ok:`** (o exe congelado enxerga a base embutida e as regras). Registrar tamanho do ZIP. Falha de import oculto = ajustar `hiddenimports`, com teste que reproduza quando possível.
- [ ] **Step 6: Teste manual guiado** (relatar ao usuário o que foi/não foi verificado, sem simular): abrir o exe extraído numa pasta qualquer, arrastar um XML sintético gerado por `tests/fabrica.py`, conferir lista/achados/detalhe, exportar HTML e PDF, abrir "Sobre". Screenshot via ferramenta de captura do navegador não se aplica a janela Qt: usar `mcp__computer-use` só se o usuário autorizar; senão, descrever o que ficou sem verificação visual.
- [ ] **Step 7: README** — seções "Interface gráfica" (uso, arrastar e soltar, lote, filtros, exportar, gerenciar base) e "Distribuição portátil" (extrair o ZIP, onde ficam `pacotes\`/`base\`/`config.ini`/`logs\`, fallback `%LOCALAPPDATA%`, como atualizar o app preservando dados); atualizar o "Status".
- [ ] **Step 8: Suíte completa** — `.venv\Scripts\pytest -q` — Expected: PASS.
- [ ] **Step 9: Commit** — `feat: entrada da GUI e empacotamento portátil (PyInstaller onedir)`; push só com ok do usuário.

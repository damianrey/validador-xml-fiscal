# Polimento da GUI (Plano 4) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nenhuma falha da GUI passa em silêncio, a janela vazia orienta o usuário, os rótulos dizem a ação e a interface é navegável por teclado e legível em qualquer fonte do Windows.

**Architecture:** Só camada `gui/` e `config.py`; o núcleo não muda. Problemas de inicialização (config ruim, zips que falharam) viram dados (`Config.problema`, `Ambiente.erros_importacao`) que a janela mostra de uma vez ao abrir. Ícones passam a ser `QIcon` desenhados por código (sem arquivos de imagem).

**Tech Stack:** Python 3.12, PySide6 >= 6.7, pytest-qt (`QT_QPA_PLATFORM=offscreen`), PyInstaller onedir.

**Spec:** `docs/superpowers/specs/2026-12-12-validador-xml-fiscal-design.md` (seção de GUI). Origem: minors adiados na revisão final do plano 3 e checklist de polimento aprovado pelo usuário.

## Global Constraints

- Tudo offline; nenhum dado sai da máquina.
- Textos de interface em português do Brasil, sem emoji; tom sóbrio (ferramenta de suporte, não app de consumo).
- Nenhuma exceção de gravação/leitura pode chegar à tela como crash ou passar muda: sempre aviso legível com o caminho.
- Testes de GUI rodam offscreen; o que só dá para ver na tela real é declarado como "não verificado" no fechamento.
- Sem `Co-Authored-By` nem linha "Generated with" nos commits; trabalho direto na `main`; push só com ok do usuário.

## Review Focus

1. **Config corrompido / pasta de dados sem permissão:** abre com padrões e **avisa** (hoje cala). → Task 1.
2. **Zip que falhou na inicialização** (ficou em `pacotes\` e não importou): o usuário vê qual e por quê. → Task 1.
3. **Soltar na janela algo que não é XML nem zip** (.pdf, .txt): resultados atuais permanecem e há aviso claro. → Task 3.
4. **Soltar vários zips de uma vez, alguns ruins:** uma única mensagem-resumo, não uma caixa por zip; zip cujo PL já está importado diz isso. → Task 3.
5. **XML hostil no cabeçalho** (`xNome` com `<b>`/`<img>`): aparece como texto literal. → Task 2.
6. **Fonte/DPI diferentes no Windows:** o estado de cada arquivo não depende de glifo de fonte. → Task 4.

---

## Estrutura de arquivos

- Modify `src/validador/config.py`: campo `problema`.
- Modify `src/validador/gui/janela.py`: avisos iniciais, estado vazio, rótulos, entrada de arquivos, acessibilidade.
- Create `src/validador/gui/icones.py`: `icone_estado(...)`, `icone_severidade(...)`.
- Modify `src/validador/gui/modelos.py`: `DecorationRole` com ícones.
- Modify `src/validador/gui/app.py`: ligar avisos iniciais.
- Test: `tests/test_config.py`, `tests/gui/test_janela.py`, `tests/gui/test_dialogos.py`, `tests/gui/test_modelos.py`, `tests/gui/test_app.py`, novo `tests/gui/test_polimento.py`.

---

### Task 1: Falhas de inicialização viram aviso visível

**Files:**
- Modify: `src/validador/config.py`, `src/validador/gui/janela.py`, `src/validador/gui/app.py`
- Test: `tests/test_config.py`, `tests/gui/test_polimento.py`, `tests/gui/test_app.py`

**Interfaces:**
- Consumes: `Config.carregar(pasta)`, `Config.salvar(pasta) -> bool`, `Ambiente.erros_importacao: list[tuple[Path, ErroImportacao]]`, `JanelaPrincipal.avisar: Callable[[str], None]`.
- Produces: `Config.problema: str` (vazio = sem problema); `JanelaPrincipal.mostrar_avisos_iniciais() -> list[str]` (devolve as mensagens exibidas, na ordem: config, depois um item por zip com erro).

- [ ] **Step 1: Testes que falham**
  - `test_config.py::test_config_corrompido_preenche_problema`: arquivo `config.ini` com bytes inválidos → `Config.carregar(pasta).problema` contém `"config.ini"`; arquivo ausente → `problema == ""`; arquivo válido → `""`.
  - `test_polimento.py::test_avisos_iniciais_listam_config_e_zips_ruins`: janela com `Config(problema="config.ini ilegível")` e `amb.erros_importacao=[(Path("ruim.zip"), ErroImportacao("zip corrompido"))]` → `mostrar_avisos_iniciais()` devolve 2 mensagens, a primeira cita `config.ini`, a segunda cita `ruim.zip` e `zip corrompido`; `j.avisos` (coletor do teste, como em `test_dialogos._janela`) recebe **uma única chamada** com as duas linhas.
  - `test_polimento.py::test_sem_problemas_nao_avisa`: sem problema e sem erros → lista vazia e nenhuma chamada a `avisar`.
  - `test_polimento.py::test_falha_ao_salvar_config_avisa_ao_fechar`: pasta de config inexistente + `j.close()` → uma chamada a `avisar` citando o caminho.
  - `test_app.py::test_main_mostra_avisos_iniciais`: com os dublês já usados em `test_main_sem_flags...`, registrar que `mostrar_avisos_iniciais` é chamado depois de `show` e antes de `abrir_caminhos`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_config.py tests/gui/test_polimento.py tests/gui/test_app.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `Config.problema` (preenchido quando `read_string` levanta `OSError/UnicodeError/configparser.Error` ou quando alguma chave tem valor inválido, texto: `"config.ini ilegível ou inválido; usando padrões."`), `mostrar_avisos_iniciais` (monta uma só mensagem multilinha e chama `self.avisar` uma vez) e, em `closeEvent`, `if not self.config.salvar(self.pasta_config): self.avisar(f"Não foi possível salvar as preferências em {self.pasta_config}")`. `app.main` chama `janela.mostrar_avisos_iniciais()` após `show()`.
- [ ] **Step 4: Rodar** os mesmos testes — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: avisar config ruim, zips que falharam e falha ao salvar`.

### Task 2: Estado vazio útil, rótulos de ação e cabeçalho seguro

**Files:**
- Modify: `src/validador/gui/janela.py`
- Test: `tests/gui/test_polimento.py`, `tests/gui/test_janela.py`

**Interfaces:**
- Consumes: `indicador_base(amb) -> str`, `JanelaPrincipal.acao_exportar`, `cabecalho`, `barra_progresso`.
- Produces: `JanelaPrincipal.texto_estado_vazio() -> str`; rótulos dinâmicos de `acao_exportar` e `btn_cancelar`.

- [ ] **Step 1: Testes que falham**
  - `test_estado_vazio_orienta`: janela recém-aberta → `cabecalho.text()` contém `"Abrir arquivo"`, `"Abrir pasta"` ou `"arraste"` e a linha da base (`"Base: N pacotes"`); com pacote não confirmado a linha cita `"vigência não confirmada"`.
  - `test_estado_vazio_sem_pacotes_diz_como_importar`: `Ambiente` sem pacotes → texto cita `"Gerenciar base"` e `"zip oficial"`.
  - `test_rotulo_exportar_indica_quantidade`: antes de validar `acao_exportar.text() == "Exportar relatório"`; após validar 2 arquivos `== "Exportar relatório (2 arquivos)"`; com 1, `"(1 arquivo)"`.
  - `test_cancelar_mostra_progresso`: durante o lote (lote lento como `_lento` de `test_janela`) `btn_cancelar.text()` começa com `"Cancelar"` e `barra_progresso.format()` contém `"%v de %m"`.
  - `test_cabecalho_nao_interpreta_html`: XML com `xNome` = `<b>X</b><img src=x>` → `cabecalho.textFormat() == Qt.PlainText` e `"<b>X</b>" in cabecalho.text()`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_polimento.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `texto_estado_vazio()` (usado no `__init__` e quando o lote é limpo sem resultados), atualização do rótulo de `acao_exportar` em `_ao_concluido`, `barra_progresso.setFormat("%v de %m arquivos")` e `cabecalho.setTextFormat(Qt.PlainText)`.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/gui/test_polimento.py tests/gui/test_janela.py -q` — Expected: PASS (ajustar em `test_janela.py` só as asserções que dependiam do texto antigo do cabeçalho).
- [ ] **Step 5: Commit** — `feat: estado vazio orienta, rótulos mostram quantidade, cabeçalho em texto puro`.

### Task 3: Entrada de arquivos sem surpresa

**Files:**
- Modify: `src/validador/gui/janela.py`
- Test: `tests/gui/test_dialogos.py`, `tests/gui/test_polimento.py`

**Interfaces:**
- Consumes: `abrir_caminhos(caminhos)`, `_importar_zips(zips)`, `Ambiente.recarregar_base(perguntar_vigencia) -> list[tuple[Path, PacoteSchemas | ErroImportacao]]`.
- Produces: `abrir_caminhos` que só limpa resultados quando há ao menos um `.xml`/pasta; `_importar_zips` com **uma única** chamada a `avisar` quando houver problemas.

- [ ] **Step 1: Testes que falham**
  - `test_soltar_nao_xml_preserva_resultados`: valida um XML, depois `abrir_caminhos([pdf])` → lista continua com 1 item, `statusBar` cita `"ignorado"` e o nome do `.pdf`.
  - `test_pasta_sem_xml_ainda_limpa_e_avisa`: comportamento atual de pasta vazia (mantido; já coberto, só garantir que continua).
  - `test_varios_zips_uma_unica_mensagem`: dois zips ruins soltos juntos → `len(j.avisos) == 1` e a mensagem cita os dois nomes.
  - `test_zip_ja_importado_diz_que_ja_existe_na_base`: soltar o mesmo zip bom duas vezes (segunda com outro nome de arquivo, mesmo conteúdo/PL) → segundo aviso cita o `pl_id` e `"já está na base"`; a cópia fica removida de `pacotes\`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_polimento.py tests/gui/test_dialogos.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** em `abrir_caminhos`: separar `zips`, `xmls_ou_pastas`, `ignorados`; só chamar `_parar_lote()`/limpar quando `xmls_ou_pastas` não for vazio; acumular mensagens de `_importar_zips` numa lista e emitir uma chamada final a `avisar("\n".join(...))`. Detectar "já está na base" comparando o `pl_id` do zip (nome do arquivo sem `.zip`, mesma regra do importador) com `amb.registro.pacotes` antes de copiar.
- [ ] **Step 4: Rodar** os mesmos testes — Expected: PASS.
- [ ] **Step 5: Commit** — `fix: soltar arquivos não-XML não apaga resultados; avisos de zip em uma só mensagem`.

### Task 4: Ícones desenhados e acessibilidade

**Files:**
- Create: `src/validador/gui/icones.py`
- Modify: `src/validador/gui/modelos.py`, `src/validador/gui/janela.py`
- Test: `tests/gui/test_modelos.py`, `tests/gui/test_polimento.py`

**Interfaces:**
- Consumes: `Severidade`, `ResultadoArquivo.tem_erro`, `.contagem`.
- Produces: `icone_estado(res: ResultadoArquivo) -> QIcon` (erro, aviso, ok) e `icone_severidade(s: Severidade) -> QIcon`, ambos `QIcon` com `QPixmap` 16×16 desenhado por `QPainter` (círculo + traço), cores `#b00020`, `#9a6700`, `#1f5fbf`, `#2e7d32`; cache em dicionário de módulo.

- [ ] **Step 1: Testes que falham**
  - `test_modelos.py::test_arquivos_tem_icone_por_estado`: `ModeloArquivos.data(idx, Qt.DecorationRole)` devolve `QIcon` não nulo para erro, aviso e ok, e os três `pixmap(16).toImage()` são diferentes entre si; `DisplayRole` passa a ser só `"ruim.xml  2"` / `"ok.xml"` (sem glifo).
  - `test_modelos.py::test_achados_tem_icone_na_coluna_severidade`: coluna 0 devolve ícone em `DecorationRole` e texto vazio em `DisplayRole`; `ToolTipRole` devolve o nome da severidade (`"ERRO"` etc.), para quem não distingue cor.
  - `test_polimento.py::test_controles_tem_nome_acessivel`: para todo `QPushButton`, `QCheckBox`, `QComboBox`, `QListView`, `QTableView`, `QTextBrowser`, `QProgressBar` da janela, `accessibleName()` não vazio.
  - `test_polimento.py::test_ordem_de_tab`: `Tab` a partir da lista de arquivos passa por filtros → tabela de achados → detalhe, nessa ordem (usar `QWidget.nextInFocusChain()`).
  - `test_polimento.py::test_barra_de_progresso_some_ao_concluir`: após o lote `barra_progresso.isVisible()` é `False`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_modelos.py tests/gui/test_polimento.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `icones.py`, `DecorationRole`/`ToolTipRole` nos dois modelos, `setAccessibleName` nos controles, `setTabOrder` explícito e `setIconSize(QSize(16,16))` nas views. Remover os glifos de `DisplayRole` e atualizar as asserções antigas em `tests/gui/test_modelos.py` e `tests/gui/test_janela.py` (`"✖ ruim.xml  2"` → `"ruim.xml  2"`).
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/gui -q` — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: ícones desenhados, nomes acessíveis e ordem de Tab`.

### Task 5: Fechamento — README, suíte, executável

**Files:**
- Modify: `README.md`, `src/validador/versao.py` (`VERSAO_APP = "0.3.1"`)
- Test: suíte completa

- [ ] **Step 1: README:** na seção "Interface gráfica", descrever os avisos de inicialização, o estado vazio e o que aparece quando um arquivo solto é ignorado; atualizar o "Status".
- [ ] **Step 2: Suíte completa** — `.venv\Scripts\pytest -q -W ignore` — Expected: PASS (nenhuma regressão; o total anterior era 288 passed, 1 skipped).
- [ ] **Step 3: Build real** — `powershell -File tools\build_exe.ps1`. Expected: gera `dist\ValidadorXMLFiscal-0.3.1.zip`; `dist\ValidadorXMLFiscal\ValidadorXMLFiscal.exe --selftest` devolve 0 com `selftest ok:`; abrir o exe por 6 s (`Start-Process`) e fechá-lo sem processo órfão.
- [ ] **Step 4: Declarar** no relatório final o que não foi visto na tela real (aparência dos ícones, avisos, estado vazio, foco por Tab) e pedir os olhos do usuário.
- [ ] **Step 5: Commit** — `feat: polimento da GUI (avisos, estado vazio, ícones, acessibilidade)`; push só com ok do usuário.

---

## Fora do escopo (continua adiado)

- Worker morto marcando o restante do lote como erro e a mensagem enganosa do initializer: exige reiniciar o pool por arquivo; não há como reproduzir a morte de worker por arquivo nos testes sem fabricar um XML malicioso. Fica registrado.
- Trecho do XML e exportação PDF na thread da interface; `filtro_camadas` com mais de uma camada.
- Validação de assinatura contra XMLs reais de ERP: depende dos arquivos que o usuário traz na segunda.

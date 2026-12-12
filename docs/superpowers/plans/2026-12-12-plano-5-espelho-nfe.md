# Espelho da NF-e/NFC-e com ligação ao XML (Plano 5) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Aba "Espelho e XML" que mostra a NF-e/NFC-e em espelho e o XML formatado lado a lado, ligados nos dois sentidos pelo mouse e pelos achados, sem arquivo temporário.

**Architecture:** Camada sem Qt (`espelho.py`) extrai campos com a chave `xpath_legivel` de cada elemento e gera dois HTMLs em memória em que cada valor/tag é um link `href="k:<i>"`, com `i` indexando uma lista de chaves. A camada Qt (`gui/aba_espelho.py`) mostra os HTMLs em dois `QTextBrowser`, resolve o mouse com `anchorAt()` e destaca com `setExtraSelections` (não altera o documento).

**Tech Stack:** Python 3.12, lxml, PySide6 (`QTextBrowser`, `QTabWidget`), pytest-qt offscreen, PyInstaller onedir.

**Spec:** `docs/superpowers/specs/2026-12-12-espelho-nfe-design.md`

## Global Constraints

- Sem QtWebEngine; sem dependência nova.
- Nenhum arquivo temporário; tudo em memória.
- Todo texto vindo do XML passa por `html.escape` antes de ir ao HTML.
- Chave de ligação = resultado de `core.documento.xpath_legivel(el)` (ex.: `/NFe/infNFe/det[2]/prod/vProd`; com `nfeProc`: `/nfeProc/NFe/...`); `xpath_legivel` não muda.
- Espelho nunca mostra valor que não esteja literalmente numa tag; ausente não aparece.
- Leitura do XML com o mesmo parser seguro de `core.leitura.ler_xml` (sem rede, sem entidades).
- Cores: hover `#ffe9a8`; achado `#f8d0d6`; comentários `#888`. Sem emoji.
- Trabalho direto na `main`; sem linhas de coautoria nos commits; push só com ok do usuário.

## Review Focus

1. **XML hostil** (`<script>`, `&lt;img&gt;` em `xProd`/`infCpl`/comentário): aparece como texto literal nos dois painéis. → Task 2 e Task 3.
2. **Nota grande** (990 itens): montar os dois HTMLs em < 1 s e a aba não trava a janela. → Task 1 e Task 3.
3. **Achado sem elemento correspondente** (tag obrigatória ausente): destaca o ancestral mais próximo e diz isso. → Task 4.
4. **Arquivo alterado ou apagado depois de validado:** aviso visível; destaque de achado desligado no primeiro caso; mensagem no segundo. → Task 5.
5. **Documento que não é NF-e/NFC-e** (CT-e) e **XML ilegível:** mensagem na aba, sem exceção. → Task 2 e Task 5.

---

## Estrutura de arquivos

- Modify `src/validador/core/documento.py`: `chaves_elementos`.
- Modify `src/validador/core/achado.py`, `src/validador/validador.py`: `ResultadoArquivo.sha256`.
- Create `src/validador/espelho.py`: modelo do espelho, `montar_espelho`, `html_espelho`, `xml_formatado`.
- Create `src/validador/gui/aba_espelho.py`: `AbaEspelho`.
- Modify `src/validador/gui/janela.py`: `QTabWidget`, ligação com seleção de arquivo/achado.
- Tests: `tests/test_chaves.py`, `tests/test_espelho.py`, `tests/test_xml_formatado.py`, `tests/gui/test_aba_espelho.py`, `tests/gui/test_janela_espelho.py`.

---

### Task 1: Chaves em uma passada e hash do arquivo validado

**Files:**
- Modify: `src/validador/core/documento.py`, `src/validador/core/achado.py`, `src/validador/validador.py`
- Test: `tests/test_chaves.py`

**Interfaces:**
- Consumes: `xpath_legivel(el) -> str`.
- Produces: `chaves_elementos(raiz: etree._Element) -> dict[etree._Element, str]` (só elementos, ignora comentários/PI; resultado idêntico a `xpath_legivel` para cada elemento); `ResultadoArquivo.sha256: str | None` (hex do SHA-256 dos bytes recebidos por `validar_bytes`, preenchido sempre, inclusive em XML ilegível) e incluído em `to_dict()` como `"sha256"`.

- [ ] **Step 1: Testes que falham** em `tests/test_chaves.py`:
  - `test_chaves_iguais_a_xpath_legivel_em_nota_grande`: `montar_nfe(itens=tuple((Decimal("1"), Decimal("1.00"), Decimal("1.00"), "5102") for _ in range(990)), v_prod=Decimal("990.00"), v_nf=Decimal("990.00"))`, parse com lxml; para todo `el in raiz.iter()` que seja elemento, `chaves_elementos(raiz)[el] == xpath_legivel(el)`.
  - `test_chaves_rapido`: na mesma nota, `chaves_elementos` roda em < 0,3 s (`time.perf_counter`).
  - `test_chaves_ignora_comentario_e_pi`: XML `<a><!--c--><?p x?><b/><b/></a>` → chaves `{"/a", "/a/b[1]", "/a/b[2]"}`.
  - `test_nfeproc_comeca_em_nfeproc`: `montar_nfe(proc=True)` → chave de `vNF` termina em `/total/ICMSTot/vNF` e começa com `/nfeProc/NFe/infNFe`.
  - `test_resultado_tem_sha256`: `validar_bytes(b"<x", Path("a.xml"), amb).sha256 == hashlib.sha256(b"<x").hexdigest()` e `"sha256"` em `to_dict()`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_chaves.py -q` — Expected: FAIL (`chaves_elementos` inexistente).
- [ ] **Step 3: Implementar** `chaves_elementos` (percurso em profundidade contando irmãos com a mesma `tag` por pai antes de descer; índice `[n]` só quando o pai tem mais de um filho com aquela tag) e `sha256` em `validar_bytes` antes do `try`.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/test_chaves.py tests/test_validador.py tests/test_cli.py -q` — Expected: PASS (ajustar só asserções de JSON da CLI que comparam o dicionário inteiro, se houver).
- [ ] **Step 5: Commit** — `feat: chaves de elementos em uma passada e sha256 do arquivo validado`.

### Task 2: Modelo do espelho (`montar_espelho`)

**Files:**
- Create: `src/validador/espelho.py`
- Test: `tests/test_espelho.py`

**Interfaces:**
- Consumes: `chaves_elementos`, parser seguro (`core.leitura.ler_xml(conteudo) -> (arvore | None, achados)`).
- Produces (dataclasses congeladas em `espelho.py`):
  - `Campo(rotulo: str, exibido: str, bruto: str, chave: str, dica: str = "")`
  - `Bloco(titulo: str, campos: list[Campo], tabela: list[list[Campo]] | None = None, colunas: tuple[str, ...] = ())` — `tabela` só no bloco **Itens** (uma linha por `det`).
  - `Espelho(modelo: int, blocos: list[Bloco])`
  - `montar_espelho(conteudo: bytes) -> Espelho | None` — `None` se ilegível ou se não houver `infNFe` (CT-e etc.).
  - Títulos e ordem dos blocos: `"Identificação"`, `"Emitente"`, `"Destinatário"`, `"Itens"`, `"Totais"`, `"Transporte"`, `"Pagamento"`, `"Informações adicionais"`, `"Protocolo"`; bloco sem nenhum campo presente é omitido.
  - Colunas de Itens: `("Nº", "Código", "Descrição", "NCM", "CFOP", "Un", "Qtd", "Vl. unit.", "Vl. total", "CST/CSOSN", "BC ICMS", "Vl. ICMS")` e, quando algum item tiver `IBSCBS`, mais `("CST IBS/CBS", "BC IBS/CBS", "Vl. IBS", "Vl. CBS")`.
  - Formatação de `exibido`: decimal `"1234.5"` → `"1.234,50"` (casas do XML preservadas, mínimo 2); CNPJ `11222333000181` → `"11.222.333/0001-81"`; CPF com máscara `000.000.000-00`; CEP `01001-000`; data-hora ISO → `"10/11/2026 10:00"`; `tpNF` → `"1 - Saída"`/`"0 - Entrada"`; `tpAmb` → `"1 - Produção"`/`"2 - Homologação"`; `modFrete` e `tPag` → código + descrição da tabela do MOC (`tPag` 01 Dinheiro, 03 Cartão de crédito, 04 Cartão de débito, 15 Boleto, 17 PIX, 90 Sem pagamento, 99 Outros; demais → só o código). `dica` traz o valor bruto quando difere do exibido e, no ICMS, o nome da variante (`"ICMS00"`).

- [ ] **Step 1: Testes que falham** em `tests/test_espelho.py` (usar `montar_nfe` e ajustes com lxml quando a fábrica não cobre):
  - `test_blocos_na_ordem_e_valores_literais`: títulos presentes em ordem; campo `"Valor total da nota"` com `bruto == "20.00"`, `exibido == "20,00"`, `chave.endswith("/total/ICMSTot/vNF")`.
  - `test_cnpj_e_data_formatados_com_dica`: emitente CNPJ `exibido == "11.222.333/0001-81"`; emissão `exibido == "10/11/2026 10:00"` e `"-03:00" in dica`.
  - `test_itens_tabela_com_chaves_por_linha`: 2 itens → `len(tabela) == 2`; célula `"Vl. total"` da 2ª linha com `chave.endswith("/det[2]/prod/vProd")`.
  - `test_icms_qualquer_variante`: item com `ICMSSN102` contendo só `orig` e `CSOSN=102` → célula CST/CSOSN `exibido == "102"` e `dica` contém `"ICMSSN102"`.
  - `test_ibscbs_por_item_e_totais`: inserir em `det/imposto` um `IBSCBS` com `CST=000`, `gIBSCBS/vBC=10.00`, `gIBSCBS/gIBSUF/vIBSUF=0.10`, `gIBSCBS/gCBS/vCBS=0.90` e em `total` um `IBSCBSTot/vBCIBSCBS=10.00` → colunas extras presentes; Totais tem campo com chave terminando em `/IBSCBSTot/vBCIBSCBS`.
  - `test_campo_ausente_nao_aparece`: remover `transp` → bloco `"Transporte"` ausente; nenhum `Campo.exibido == "0,00"` cujo `bruto` seja vazio.
  - `test_nfce_sem_destinatario`: `montar_nfe(modelo="65")` com `dest` removido → sem bloco `"Destinatário"`, `esp.modelo == 65`.
  - `test_protocolo_em_nfeproc`: `montar_nfe(proc=True)` → bloco `"Protocolo"` com chave de acesso e `nProt`.
  - `test_cte_e_ilegivel_devolvem_none`: `montar_cte()` → `None`; `b"<a"` → `None`; `b""` → `None`.
  - `test_valores_hostis_preservados_no_modelo`: `xProd` = `<script>alert(1)</script>` (escapado no XML) → `bruto` e `exibido` contêm o texto literal `<script>` (o escape é responsabilidade do HTML, Task 3).
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_espelho.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `espelho.py` (modelo + `montar_espelho`), localizando `infNFe` com namespace `NS_NFE` em `NFe` ou `nfeProc/NFe`; usar `chaves_elementos` uma vez por documento.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/test_espelho.py -q` — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: modelo do espelho da NF-e/NFC-e com chave de cada campo`.

### Task 3: HTML do espelho e XML formatado

**Files:**
- Modify: `src/validador/espelho.py`
- Test: `tests/test_xml_formatado.py`, `tests/test_espelho.py`

**Interfaces:**
- Consumes: `Espelho`, `chaves_elementos`.
- Produces:
  - `html_espelho(esp: Espelho) -> tuple[str, list[str]]` — HTML (tabelas, sem CSS além do que `QTextBrowser` suporta) em que cada valor é `<a href="k:<i>" style="color:inherit;text-decoration:none">valor</a>` e `chaves[i]` é a chave do campo. Rótulos não são links.
  - `xml_formatado(conteudo: bytes) -> tuple[str, list[str]]` — HTML em `<pre>` monoespaçado, indentação de 2 espaços, uma tag por linha; elemento folha inteiro (`<vNF>21.00</vNF>`) num só link `k:<i>`; elemento com filhos: tag de abertura e tag de fechamento, cada uma num link com o **mesmo** `i`; atributos exibidos na tag de abertura; comentários e PIs exibidos em `#888`, sem link; texto de folha byte a byte igual ao original (só o espaço **entre** tags muda). Devolve `("", [])` se ilegível.
  - Uma chave pode aparecer em mais de um link (ex.: chave de acesso em dois blocos).

- [ ] **Step 1: Testes que falham**:
  - `test_xml_formatado.py::test_uma_tag_por_linha_e_links`: XML minificado de `montar_nfe()` → o texto visível (HTML sem tags, `html.unescape`) tem `"<vNF>20.00</vNF>"` sozinho numa linha; o link do `vNF` aponta para índice cuja chave termina em `/ICMSTot/vNF`.
  - `test_grupo_abre_e_fecha_com_mesmo_indice`: os dois links que envolvem `<total>` e `</total>` têm o mesmo `href`.
  - `test_texto_de_folha_inalterado`: `infCpl` com `"  dois  espaços\n e quebra"` → aparece idêntico no texto visível.
  - `test_comentario_mantido_sem_link`: comentário no XML aparece no texto visível e não está dentro de `<a`.
  - `test_xml_hostil_escapado`: `xProd` com `<script>` escapado e comentário `<!-- <img src=x> -->` → o HTML não contém `<script` nem `<img` crus (só `&lt;script` / `&lt;img`).
  - `test_ilegivel`: `xml_formatado(b"<a") == ("", [])`.
  - `test_espelho.py::test_html_espelho_links_e_escape`: `html_espelho(montar_espelho(...))` contém `href="k:` para o vNF com chave correta e não contém `<script` cru quando `xProd` é hostil.
  - `test_espelho.py::test_nota_grande_rapida`: nota de 990 itens → `montar_espelho` + `html_espelho` + `xml_formatado` juntos em < 1 s.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_xml_formatado.py tests/test_espelho.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `html_espelho` e `xml_formatado` (percurso recursivo do lxml gerando strings; `html.escape` em nomes, atributos, textos e comentários).
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: HTML do espelho e XML formatado com links por chave`.

### Task 4: Widget `AbaEspelho` (hover nos dois sentidos e destaque de achado)

**Files:**
- Create: `src/validador/gui/aba_espelho.py`
- Test: `tests/gui/test_aba_espelho.py`

**Interfaces:**
- Consumes: `montar_espelho`, `html_espelho`, `xml_formatado`.
- Produces: `class AbaEspelho(QWidget)` com:
  - `espelho: QTextBrowser`, `xml: QTextBrowser` (ambos `setOpenLinks(False)`, `setMouseTracking(True)` no viewport), `aviso: QLabel` (texto puro, escondido quando vazio).
  - `mostrar(conteudo: bytes | None, mensagem: str = "") -> None` — `None`/ilegível → painéis vazios e `aviso` com `mensagem` ou `"Não foi possível ler o XML."`; não NF-e/NFC-e → `"Espelho disponível só para NF-e e NFC-e."` no espelho e o XML formatado mesmo assim.
  - `chave_em(lado: str, pos: QPoint) -> str | None` — `lado` ∈ `{"espelho", "xml"}`; usa `anchorAt(pos)` → `k:<i>` → chave.
  - `passar_mouse(chave: str | None) -> None` — destaca em amarelo (`#ffe9a8`) **nos dois painéis** todos os trechos cuja chave é `chave` **ou começa com `chave + "/"`** (grupo); rola o painel oposto até o primeiro trecho; `None` limpa só o destaque de hover.
  - `tooltip_para(lado: str, chave: str) -> str` — no espelho: a chave e, se houver, a `dica`; no XML: a chave ou, se a chave não tiver trecho no espelho, `"<chave> — não exibido no espelho"`.
  - `destacar_achado(xpath: str | None) -> str` — destaca em `#f8d0d6` (sem apagar o hover); se `xpath` não existe, sobe removendo o último segmento até achar um existente e devolve/mostra em `aviso` `"Campo <último segmento> ausente; destacado o grupo <ancestral>"`; sem ancestral: devolve `"Campo ausente no XML"`; `None` limpa.
  - `destaques(lado: str, tipo: str) -> set[str]` — chaves destacadas (`tipo` ∈ `{"hover", "achado"}`), para teste.
  - Mapa interno chave → lista de `(início, fim)` montado percorrendo os fragmentos do `QTextDocument` (`fragment.charFormat().anchorHref()`); destaques via `setExtraSelections`; eventos de mouse via `eventFilter` no viewport (`MouseMove` → `passar_mouse` + `QToolTip.showText`; `Leave` → `passar_mouse(None)`).

- [ ] **Step 1: Testes que falham** em `tests/gui/test_aba_espelho.py` (`qtbot`, `aba.resize(1200, 800)`, `aba.show()`):
  - `test_mostrar_nfe_preenche_os_dois_paineis`: após `mostrar(montar_nfe())`, os dois documentos têm texto e `aviso` escondido.
  - `test_hover_no_espelho_destaca_tag_no_xml`: posição do valor do vNF no espelho obtida via `cursorRect` do intervalo mapeado; `chave_em("espelho", pos)` termina em `/ICMSTot/vNF`; `passar_mouse(chave)` → `destaques("xml", "hover") == {chave}`.
  - `test_hover_no_xml_destaca_valor_no_espelho`: idem a partir do XML.
  - `test_hover_em_grupo_destaca_descendentes`: `passar_mouse(<chave de total>)` → `destaques("espelho", "hover")` contém a chave do vNF e a do vProd do total.
  - `test_tooltip_nao_exibido`: chave de `/infNFe/ide/cNF` (a Identificação do espelho não exibe `cNF`) → `tooltip_para("xml", chave)` termina com `"não exibido no espelho"`.
  - `test_destacar_achado_existente_e_ausente`: `destacar_achado(chave do vNF)` → em `destaques(..., "achado")`; `destacar_achado(".../ICMSTot/vFCPInexistente")` → mensagem `"Campo vFCPInexistente ausente; destacado o grupo .../ICMSTot"` e a chave do grupo destacada; `destacar_achado(None)` limpa.
  - `test_cte_mostra_mensagem_e_xml`: `mostrar(montar_cte())` → espelho com `"Espelho disponível só para NF-e e NFC-e."` e XML não vazio.
  - `test_ilegivel`: `mostrar(b"<a")` → `aviso.text() == "Não foi possível ler o XML."`.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_aba_espelho.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar** `aba_espelho.py` conforme a interface.
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: aba do espelho com hover nos dois sentidos e destaque de achado`.

### Task 5: Integração na janela principal

**Files:**
- Modify: `src/validador/gui/janela.py`
- Test: `tests/gui/test_janela_espelho.py`, ajustes pontuais em `tests/gui/test_janela.py`/`test_polimento.py`

**Interfaces:**
- Consumes: `AbaEspelho`, `ResultadoArquivo.sha256`.
- Produces: `JanelaPrincipal.abas: QTabWidget` com aba 0 `"Achados"` (conteúdo atual do painel direito) e aba 1 `"Espelho e XML"` (`JanelaPrincipal.aba_espelho: AbaEspelho`); ordem de Tab e `accessibleName` da aba nova conforme o plano 4.

- [ ] **Step 1: Testes que falham** em `tests/gui/test_janela_espelho.py` (janela com `trabalhadores=0`, como nos testes existentes):
  - `test_aba_so_monta_quando_visivel`: validar um arquivo com a aba "Achados" ativa → `aba_espelho` ainda vazia; `abas.setCurrentIndex(1)` → espelho preenchido.
  - `test_cache_por_arquivo`: alternar entre dois arquivos e voltar ao primeiro não relê o disco (monkeypatch em `Path.read_bytes` contando chamadas: 2 leituras para 2 arquivos).
  - `test_achado_selecionado_destaca_no_espelho`: XML com `v_prod=Decimal("21.00")`, selecionar o achado 564, trocar para a aba 1 → `destaques("espelho","achado")` contém chave sob `/total`; selecionar outro arquivo → vazio.
  - `test_arquivo_alterado_avisa_e_desliga_destaque`: depois de validar, reescrever o arquivo com outro conteúdo; abrir a aba → `aviso` contém `"mudou desde a validação"` e nenhum destaque de achado.
  - `test_arquivo_apagado`: apagar depois de validar → `aviso` contém `"não está mais disponível"`.
  - `test_nenhum_arquivo_temporario`: `tempfile.gettempdir()` listado antes e depois de abrir a aba com 3 arquivos → mesmo conjunto de nomes.
- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/gui/test_janela_espelho.py -q` — Expected: FAIL.
- [ ] **Step 3: Implementar**: mover cabeçalho, filtros, tabela e detalhe para a aba "Achados"; criar a aba "Espelho e XML"; ao selecionar arquivo, limpar destaque e invalidar a aba; ao ativar a aba, ler bytes (cache `dict[Path, bytes]` limpo em `abrir_caminhos`), comparar `sha256` e chamar `mostrar`/`destacar_achado`.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/gui -q` — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: aba Espelho e XML na janela principal`.

### Task 6: Fechamento

**Files:**
- Modify: `README.md`, `src/validador/versao.py` (`VERSAO_APP = "0.4.0"`)

- [ ] **Step 1: README** — na seção "Interface gráfica", parágrafo sobre a aba "Espelho e XML" (hover nos dois sentidos, destaque do achado, só NF-e/NFC-e, nada gravado em disco); atualizar o "Status".
- [ ] **Step 2: Suíte completa** — `.venv\Scripts\pytest -q -W ignore` — Expected: PASS (base anterior: 309 passed, 1 skipped).
- [ ] **Step 3: Build real** — `powershell -File tools\build_exe.ps1` → `dist\ValidadorXMLFiscal-0.4.0.zip`; `ValidadorXMLFiscal.exe --selftest` → código 0; abrir o exe 6 s e fechar sem processo órfão.
- [ ] **Step 4: Declarar** o que não foi visto na tela real (aparência do espelho, fluidez do hover, rolagem sincronizada) e pedir os olhos do usuário.
- [ ] **Step 5: Commit** — `feat: espelho da nota com ligação ao XML`; push só com ok do usuário.

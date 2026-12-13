# DANFE e XML (plano 6) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Para NF-e modelo 55, a aba "DANFE e XML" mostra o DANFE retrato (MOC 7.0, Anexo II) desenhado em memória ao lado do XML, com hover valor↔tag nos dois sentidos.

**Architecture:** Pacote `src/validador/danfe/` sem Qt (`codigo_barras`, `modelo`, `leiaute`) produz, a partir do XML, páginas de retângulos em mm com a chave (`xpath_legivel`) de cada valor. `gui/widget_danfe.py` pinta só as páginas visíveis com `QPainter` e faz hit-test. `AbaEspelho` hospeda o widget (modelo 55); o espelho HTML continua sendo montado e fica oculto (NFC-e o mostra; CT-e mostra a mensagem).

**Tech Stack:** Python 3.12, PySide6, lxml, pytest/pytest-qt (offscreen). Sem dependência nova.

**Spec:** `docs/superpowers/specs/2026-12-12-danfe-design.md` e `docs/superpowers/specs/2026-12-12-danfe-medidas-moc.md` (tabela de medidas: fonte única dos números do leiaute).

## Global Constraints
- Trabalhar só em `main`; commits sem linhas de co-autoria nem "Generated with"; **não dar push**.
- Nada gravado em disco para mostrar o DANFE; tudo em memória (cache por sha256 do conteúdo, como o espelho).
- Todo texto exibido vem literalmente de uma tag (só a formatação muda); campo ausente = quadro vazio.
- Medidas em **mm** (cm do anexo × 10), A4 = 210 × 297 mm, área útil até y = 289 mm; versão **laser** dos quadros de emitente/DANFE/barras.
- Papel sempre branco com texto preto (também no tema escuro); destaques: hover `#ffe9a8`, achado `#f8d0d6` (iguais ao espelho).
- Fonte Arial (reserva: sans do sistema); tamanhos do MOC: rótulo de bloco 5 pt negrito, rótulo de campo 6 pt (5 pt em produtos), "DANFE" 12 pt negrito, Nº/Série 10 pt negrito, razão social do emitente 12 pt, demais dados do emitente 8 pt, valores/produtos/complementares 6 pt.
- Marcas: homologação (`tpAmb=2`) → "SEM VALOR FISCAL" em marca d'água; sem `protNFe` → "NF-e SEM AUTORIZAÇÃO DE USO" (texto nosso) no quadro do protocolo e em marca d'água.
- Fora desta versão: paisagem, NFC-e, logo, barras de contingência, colunas Desconto/BC ST/ICMS ST, bloco IBS/CBS (plano 7), exportar PDF.
- Testes: rodar só o arquivo da tarefa; suíte completa apenas no fechamento (Task 6).

## Review Focus
1. XML sem `det`, sem `emit`/`dest`/`total` ou com elementos vazios → todos os quadros existem, vazios, sem exceção (Task 2, Task 3).
2. Descrição de item e `infCpl` enormes (50 000 caracteres) → altura de linha limitada e paginação termina; `infCpl` é cortado no quadro com "…" (Task 3).
3. Nota com 990 itens → só as páginas visíveis são pintadas e a abertura não trava (Task 4).
4. Texto hostil (`<b>`, `&`, caracteres de controle) aparece como texto puro, nunca como HTML (Task 4).
5. Raiz `nfeProc` vs `NFe`, nota sem protocolo, homologação e item `ICMSSN102` (CSOSN) (Task 2).
6. Zoom extremo e widget com largura 0 → sem divisão por zero; zoom limitado a 25%–400% (Task 4).

---

### Task 1: Code 128C da chave

**Files:**
- Create: `src/validador/danfe/__init__.py` (vazio), `src/validador/danfe/codigo_barras.py`
- Test: `tests/danfe/__init__.py` (vazio), `tests/danfe/test_codigo_barras.py`

**Interfaces:**
- Produces: `valores_code128c(digitos: str) -> list[int]` (start 105, pares, dígito verificador módulo 103, stop 106; `ValueError` se não for número par de dígitos); `modulos_code128c(digitos: str) -> str` (cadeia de `"1"`/`"0"`, um caractere por módulo, incluindo a barra final do stop).

- [ ] **Step 1: Write failing tests** em `tests/danfe/test_codigo_barras.py`:
```python
import pytest
from validador.danfe.codigo_barras import modulos_code128c, valores_code128c

def test_valores_exemplo_conhecido():
    assert valores_code128c("123456") == [105, 12, 34, 56, 44, 106]   # (105+12+68+168) % 103 = 44

def test_chave_de_44_digitos_tem_277_modulos():
    m = modulos_code128c("3" * 44)
    assert len(m) == 11 * (1 + 22 + 1) + 13 and set(m) == {"1", "0"}

def test_padroes_de_inicio_e_fim():
    m = modulos_code128c("00")
    assert m.startswith("11010011100")                 # start C (105)
    assert m[11:22] == "11011001100"                   # valor 0
    assert m.endswith("1100011101011")                 # stop (106)

@pytest.mark.parametrize("ruim", ["123", "12a4", ""])
def test_entrada_invalida(ruim):
    with pytest.raises(ValueError):
        valores_code128c(ruim)
```
- [ ] **Step 2:** `pytest tests/danfe/test_codigo_barras.py -q` → Expected: FAIL (módulo inexistente).
- [ ] **Step 3: Implement** os dois em `codigo_barras.py` com a tabela padrão de 107 padrões Code 128 (strings de 11 módulos; stop de 13); `ValueError` para vazio, ímpar ou não numérico.
- [ ] **Step 4:** mesmo comando → Expected: 6 passed.
- [ ] **Step 5: Commit** `git add src/validador/danfe tests/danfe && git commit -m "danfe: codigo de barras Code 128C"`.

---

### Task 2: Formatadores comuns e modelo de dados do DANFE

**Files:**
- Create: `src/validador/formatos.py`, `src/validador/danfe/modelo.py`
- Modify: `src/validador/espelho.py` (importa os formatadores de `formatos.py` e os reexporta com os mesmos nomes)
- Test: `tests/danfe/test_modelo.py`

**Interfaces:**
- Consumes: `espelho.Campo`, `core.documento.chaves_elementos`, `core.leitura.ler_xml`, `core.deteccao.NS_NFE`.
- Produces: `formatos.py` com `decimal, cnpj, cpf, cep, data, tabela` (mesmo comportamento de `_decimal/_cnpj/_cpf/_cep/_data/_tabela`, sem sublinhado) e `hora(v) -> str` (`HH:MM:SS` de um `dhEmi`/`dhSaiEnt`; devolve o texto cru se não for data). Em `modelo.py`:
```python
@dataclass(frozen=True)
class Duplicata: numero: Campo; vencimento: Campo; valor: Campo
@dataclass(frozen=True)
class DanfeModelo:
    campos: dict[str, Campo]        # id do quadro -> Campo (ids da Task 3, ver lista abaixo)
    itens: list[list[Campo]]        # 14 colunas por item, na ordem do anexo
    duplicatas: list[Duplicata]
    chave_acesso: str               # 44 dígitos ('' se ausente); de chNFe ou do Id sem "NFe"
    chave_elemento: str             # chave do elemento infNFe
    homologacao: bool               # tpAmb == "2"
    tem_protocolo: bool
    tem_issqn: bool                 # existe total/ISSQNtot
    tipo_operacao: str              # "0"/"1"/""
    com_ibscbs: bool                # existe IBSCBS nos itens ou IBSCBSTot (para o plano 7)
def montar_danfe(conteudo: bytes) -> DanfeModelo | None   # None: ilegível ou não-NF-e 55 (mod != 55 ou sem infNFe)
```
Ids de `campos` (um por quadro do anexo): `emitente` (texto multilinha: xNome / endereço / fone; chave do elemento `emit`), `natureza, protocolo` (`"{nProt} {dhRecbto}"`; chave do `infProt`; se sem protocolo, exibido vazio), `ie, ie_st, cnpj, dest_nome, dest_cnpj` (CNPJ ou CPF), `dest_emissao, dest_endereco` (xLgr, nro, xCpl), `dest_bairro, dest_cep, dest_saida, dest_municipio, dest_fone, dest_uf, dest_ie, dest_hora, w_bc_icms, w_icms, w_bc_st, w_st, w_prod, w_frete, w_seguro, w_desc, w_outras, w_ipi, w_nf, t_nome, t_frete` (`"0-Remetente"` etc. com `tabela`), `t_antt` (`veicTransp/RNTC`), `t_placa, t_uf` (`veicTransp/UF`), `t_cnpj, t_endereco, t_municipio, t_uf2, t_ie, v_qtd, v_especie, v_marca, v_num, v_pbruto, v_pliq, issqn_im, issqn_serv, issqn_bc, issqn_v, inf_cpl` (`infAdic/infCpl`, mais `infAdFisco` em nova linha quando houver), `fisco` (vazio). Colunas do item (**14**, nesta ordem): cód, descrição, NCM, CST/CSOSN, CFOP, un, qtd, vl unit, vl total, BC ICMS, vl ICMS, vl IPI (`imposto/IPI/*/vIPI`), alíq ICMS (`pICMS`), alíq IPI (`pIPI`); `itens: list[list[Campo]]` com 14 por item.

- [ ] **Step 1: Write failing tests** em `tests/danfe/test_modelo.py` usando `tests.fabrica.montar_nfe` e o helper `_completa` copiado de `tests/test_espelho.py` (copie o helper para `tests/danfe/_amostra.py` e importe de lá nos dois lugares seguintes):
  - `test_chaves_existem_no_xml`: para `montar_danfe(_completa())`, toda `chave` não vazia (campos, itens, duplicatas) pertence a `set(chaves_elementos(raiz).values())`.
  - `test_valores_formatados`: `w_nf.exibido` tem vírgula decimal e `w_nf.bruto` é o texto da tag; `emitente.exibido` contém o `xNome`; `dest_cnpj` mostra CPF formatado `123.456.789-09`.
  - `test_ausentes_viram_quadros_vazios`: XML sem `dest`, sem `transp` e sem `det` → `montar_danfe` não levanta, `itens == []`, e `campos["dest_nome"].exibido == ""` (todos os ids existem).
  - `test_flags`: tpAmb 2 → `homologacao`; sem `protNFe` → `not tem_protocolo`; nfeProc com `protNFe` → `tem_protocolo` e chaves começando em `/nfeProc/NFe/`; sem `ISSQNtot` → `not tem_issqn`.
  - `test_csosn_e_nao_55`: item `ICMSSN102` → coluna CST mostra o CSOSN; `mod=65` e CT-e → `None`.
  - `test_chave_acesso_do_id`: sem protocolo, `chave_acesso` vem do atributo `Id` sem "NFe" (44 dígitos).
  - Em `tests/test_espelho.py` nada muda (reexport garante).
- [ ] **Step 2:** `pytest tests/danfe/test_modelo.py -q` → Expected: FAIL (import).
- [ ] **Step 3: Implement** `formatos.py` (movendo as funções de `espelho.py`), ajustar `espelho.py` para `from .formatos import decimal as _decimal, ...` (mesmos nomes antigos), e `modelo.py` reaproveitando `_Extrator` de `espelho.py` (importe-o) — para `emitente`/`dest_endereco` compostos, crie `Campo` com `chave=ex.chaves[elemento pai]` e `bruto=""`.
- [ ] **Step 4:** `pytest tests/danfe/test_modelo.py tests/test_espelho.py -q` → Expected: todos passam (confirma que o reexport não quebrou o espelho).
- [ ] **Step 5: Commit** `git add src tests && git commit -m "danfe: formatadores comuns e modelo de dados"`.

---

### Task 3: Leiaute versionado e paginação

**Files:**
- Create: `src/validador/danfe/leiaute.py`
- Test: `tests/danfe/test_leiaute.py`

**Interfaces:**
- Consumes: `DanfeModelo`, `Campo` (Task 2).
- Produces:
```python
@dataclass(frozen=True)
class Estilo: fonte_pt: float = 6; negrito: bool = False; alinhamento: str = "e"  # "e"|"d"|"c"
              multilinha: bool = False; cor: str = ""   # cor vazia = preto
@dataclass(frozen=True)
class Retangulo: x: float; y: float; w: float; h: float          # mm na página
                 tipo: str      # "campo"|"titulo"|"barras"|"marca"|"tabela_cab"|"linha"|"texto"
                 rotulo: str = ""; texto: str = ""; chave: str = ""; dica: str = ""
                 estilo: Estilo = Estilo(); colunas: tuple[float, ...] = ()   # largura das colunas de uma linha de item
@dataclass(frozen=True)
class Pagina: numero: int; total: int; itens: list[Retangulo]
@dataclass(frozen=True)
class Leiaute: nome: str; largura: float; altura: float; limite_y: float
               quadros: dict[str, QuadroFixo]   # id do quadro -> (x, y, w, h, rotulo, estilo)
               colunas_produtos: tuple[tuple[str, float], ...]   # (rótulo, mm) somando 205,7
               altura_linha_mm: float; padding_mm: float
LEIAUTES: dict[str, Leiaute]      # só "moc7"
def escolher_leiaute(modelo: DanfeModelo) -> str     # "moc7" (plano 7 trocará pela presença de IBSCBS)
Medir = Callable[[str, float, float, bool], int]     # (texto, largura_mm, fonte_pt, negrito) -> nº de linhas
def medir_aproximado(texto: str, largura_mm: float, fonte_pt: float, negrito: bool) -> int
def paginar(modelo: DanfeModelo, leiaute: Leiaute, medir: Medir = medir_aproximado) -> list[Pagina]
```
Regras de `paginar` (algoritmo que os testes não determinam):
1. Página 1 = todos os quadros fixos da tabela do anexo (canhoto incluído) + quadro de produtos de 67,7 mm de altura a partir de y=178,7 mm (cabeçalho de colunas dentro dele, 5 pt) + ISSQN (só se `tem_issqn`) e Dados adicionais nas posições do anexo. `Campo` ausente → retângulo existe com `texto=""` e `chave=""`.
2. Altura de cada item = `medir(descrição, largura_col_descrição, 6, False)` × `altura_linha_mm` + `padding_mm` (use o máximo entre as colunas multilinha; demais colunas na primeira linha).
3. Itens que não cabem na página 1 vão para folhas de continuação: cabeçalho repetido (quadros de `emitente` até `cnpj`, y 25,4–81,6 mm, mais "FOLHA n/N"), quadro de produtos de y=83 mm até 289 mm menos, **apenas na última folha**, os 50,9 mm do rodapé (ISSQN + Dados adicionais, na mesma ordem do anexo, encostados no fim do quadro). Se as linhas restantes não couberem na última folha com o rodapé, uma folha final contém só o rodapé (quadro de produtos vazio).
4. Folha única: `total == 1`, texto "FOLHA 1/1". `inf_cpl` é cortado para a altura do quadro (linhas = `medir`), terminando com "…" quando cortado; `chave` do retângulo = a de `inf_cpl`.
5. Quadro DANFE traz tipo (`0 - ENTRADA`/`1 - SAÍDA` com X no marcado), Nº, Série (cada um com sua chave: `ide/nNF`, `ide/serie`), FOLHA; barras: retângulo tipo `"barras"` com `texto=chave_acesso` e `chave=chave_elemento`; quadro da chave com 11 grupos de 4 e `chave=chave_elemento`; campo 1 do anexo ("Consulta de autenticidade...") como `texto` na caixa de barras.
6. Marcas: `homologacao` → retângulo `"marca"` "SEM VALOR FISCAL" por página; sem protocolo → texto "NF-e SEM AUTORIZAÇÃO DE USO" dentro de `protocolo` (negrito) e marca por página.
7. Duplicatas (`fatura`): linha de texto `"{nº} {venc} {valor}"` por duplicata, lado a lado; cada pedaço com a chave de sua tag; excedente cortado.

- [ ] **Step 1: Write failing tests** em `tests/danfe/test_leiaute.py` (sem Qt; `medir` padrão):
  - `test_leiaute_so_moc7`: `list(LEIAUTES) == ["moc7"]` e `escolher_leiaute(m) == "moc7"`; `LEIAUTES["moc7"].largura == 210`; soma de `colunas_produtos` ≈ 205,7 (±0,05); cada retângulo fixo cabe em 210×297 (para o conjunto de `quadros`).
  - `test_medidas_do_anexo`: `quadros["natureza"]` = (2.5, 64.6, 78.7, 8.5); `quadros["w_nf"]` = x 167.5, y 136.3, w 40.6, h 8.5; `quadros["inf_cpl"]` w 129.5 h 30.7 (valores do anexo ×10).
  - `test_pagina_unica`: nota com 3 itens → 1 página, `total == 1`, existe retângulo `tipo=="campo"` com `texto` igual ao `exibido` de `w_nf` e `chave` igual à do campo.
  - `test_ids_do_modelo_todos_viram_retangulo`: cada id de `modelo.campos` existe em `quadros` e aparece na página 1.
  - `test_paginacao`: 1 item cabe; N itens que enchem exatamente o quadro (calculado pela altura) → 1 página; N+1 → 2 páginas com cabeçalho repetido e `"FOLHA 2/2"`; 990 itens → `total` coerente em todas as páginas, soma de linhas de item = 990, e nenhuma página tem item fora de `y < limite_y`; caso "linhas restantes + rodapé não cabem" gera folha só de rodapé (monte o caso com `medir` fixo injetado devolvendo 1 linha).
  - `test_texto_gigante`: descrição de 50 000 caracteres e `infCpl` de 50 000 → termina rápido (< 2 s) e a altura de uma linha de item não passa da altura útil de uma folha; `infCpl` cortado termina em "…".
  - `test_marcas`: `tpAmb=2` → retângulo `tipo=="marca"` com "SEM VALOR FISCAL" em todas as páginas; sem protocolo → texto "NF-e SEM AUTORIZAÇÃO DE USO" no retângulo do `protocolo`; nota autorizada em produção → nenhuma marca.
  - `test_chave_formatada_e_barras`: retângulo `chave` mostra 11 grupos de 4 separados por espaço; retângulo `"barras"` tem `texto` de 44 dígitos.
  - `test_campo_ausente_vazio`: sem `dest` → `dest_nome` presente com `texto == ""` e `chave == ""`.
- [ ] **Step 2:** `pytest tests/danfe/test_leiaute.py -q` → Expected: FAIL (import).
- [ ] **Step 3: Implement** `leiaute.py`. A tabela `quadros` de `"moc7"` é transcrita de `2026-12-12-danfe-medidas-moc.md` (cm × 10 → mm; posição esquerda/topo → x/y) com os ids de `campos` da Task 2 mais ids só de moldura (`canhoto_*`, `danfe`, `barras`, `chave`, `titulo_*`); colunas do produto em mm = fração do anexo × 205,7 / soma das frações. `medir_aproximado`: largura média de caractere = 0,5 × fonte_pt × 0,3528 mm (negrito ×1,1), quebra por palavra, mínimo 1 linha, teto 10 000 linhas.
- [ ] **Step 4:** mesmo comando → Expected: todos passam.
- [ ] **Step 5: Commit** `git add src tests && git commit -m "danfe: leiaute moc7 e paginacao"`.

---

### Task 4: Widget que pinta o DANFE

**Files:**
- Create: `src/validador/gui/widget_danfe.py`
- Test: `tests/gui/test_widget_danfe.py`

**Interfaces:**
- Consumes: `Pagina/Retangulo/Estilo/Leiaute`, `paginar`, `modelo_danfe`, `modulos_code128c`.
- Produces:
```python
class WidgetDanfe(QAbstractScrollArea):
    hover_mudou = Signal(object)            # chave (str) ou None
    def carregar(self, modelo: DanfeModelo | None) -> None     # None = limpa; repagina com QFontMetrics (medir real)
    def chaves_presentes(self) -> set[str]                      # todas as chaves não vazias das páginas
    def set_destaques(self, hover: set[str], achado: set[str]) -> None
    def rolar_ate(self, chave: str) -> None                     # rola até o primeiro retângulo da chave (página + y)
    def chave_em(self, pos: QPoint) -> str | None               # menor retângulo com chave sob o ponto
    def tooltip_para(self, chave: str) -> str                   # "<chave>\nvalor no XML: <bruto>" (bruto se diferente do exibido)
    def definir_zoom(self, fator: float | None) -> None         # None = ajustar à largura; clamp 0.25–4.0
    paginas_pintadas: int                                       # contador (último paintEvent), para teste
    def pagina_para_imagem(self, indice: int, px_por_mm: float = 4) -> QImage   # para teste/captura
```
Comportamento: páginas A4 empilhadas com 4 mm de espaço e fundo cinza do tema; página branca, texto preto; só desenha páginas que intersectam o viewport; textos sempre como texto puro (`drawText`, nunca `QTextDocument.setHtml`); `multilinha` com `Qt.TextWordWrap`; retângulos de borda 0,2 mm; quadro `barras` desenhado com `modulos_code128c` (barras de módulo = largura/modulos, altura 10 mm); `marca` em diagonal, cor cinza 40% de opacidade; destaque = preenche o retângulo com a cor atrás do texto; Ctrl+roda altera o zoom em passos de 10%; `mouseMoveEvent` emite `hover_mudou` só quando a chave muda; `Leave` emite `None`; largura do viewport 0 → fator 1.0 (sem divisão por zero).

- [ ] **Step 1: Write failing tests** (pytest-qt, offscreen; usar `_completa()` de `tests/danfe/_amostra.py`):
  - `test_pagina_renderiza_nao_vazia`: `pagina_para_imagem(0)` não é toda branca e tem 210×4 × 297×4 px.
  - `test_hit_test_devolve_chave`: ponto no centro do retângulo `w_nf` (coordenadas calculadas a partir do zoom atual e do offset da página) → `chave_em` == `campos["w_nf"].chave`; ponto no espaço entre páginas → `None`.
  - `test_hover_emite_sinal_uma_vez`: dois `QTest.mouseMove` no mesmo retângulo → 1 emissão; sair → emissão com `None`.
  - `test_destaque_pinta_cor`: `set_destaques({chave_w_nf}, set())` e `pagina_para_imagem(0)` contém pixel `#ffe9a8` dentro do retângulo; achado → `#f8d0d6`.
  - `test_rolar_ate_outra_pagina`: modelo de 300 itens, chave do item 290 → `verticalScrollBar().value()` > 0 e o retângulo fica visível.
  - `test_990_itens_pinta_so_visiveis`: carregar 990 itens, `widget.resize(700, 600)`, `grab()` → `paginas_pintadas <= 2` e `carregar` leva < 5 s.
  - `test_texto_hostil_e_puro`: item com descrição `"<b>x</b> & \x07 ‮"` → `tooltip_para`/texto do retângulo preservado literal; render não levanta.
  - `test_zoom_limites`: `definir_zoom(100)` fica 4.0; `definir_zoom(0.001)` fica 0.25; `resize(0, 0)` + `grab()` sem exceção.
  - `test_tema_escuro_papel_branco`: com palette escura, pixel de fundo da página (fora de campos) continua branco e o texto preto.
- [ ] **Step 2:** `pytest tests/gui/test_widget_danfe.py -q` → Expected: FAIL (import).
- [ ] **Step 3: Implement** `WidgetDanfe`: `carregar` chama `paginar(modelo, LEIAUTES[escolher_leiaute(modelo)], medir)` com `medir` baseado em `QFontMetricsF` (Arial, `fonte_pt` → px a 96 dpi, `boundingRect` com `TextWordWrap` sobre a largura em px) ; índice espacial por página (lista de `(Retangulo)` com chave) para hit-test; transformação mm→px = `96/25.4 × zoom`. `pagina_para_imagem` usa o mesmo método de pintura sobre um `QImage`.
- [ ] **Step 4:** mesmo comando → Expected: todos passam.
- [ ] **Step 5: Commit** `git add src tests && git commit -m "danfe: widget que pinta as paginas"`.

---

### Task 5: Integração na aba e na janela

**Files:**
- Modify: `src/validador/gui/aba_espelho.py`, `src/validador/gui/janela.py`
- Test: `tests/gui/test_aba_danfe.py`; ajustar `tests/gui/test_aba_espelho.py`/`test_janela_espelho.py` apenas se quebrarem por rótulo de aba

**Interfaces:**
- Consumes: `WidgetDanfe`, `montar_danfe`.
- Produces: em `AbaEspelho`: atributo `danfe: WidgetDanfe`; `LADOS = ("espelho", "xml", "danfe")`; painel esquerdo = `QStackedWidget` [`espelho` (QTextBrowser, índice 0), `danfe` (índice 1)]; `modo -> str` (`"danfe"` quando `montar_danfe` devolve modelo; `"espelho"` caso contrário); título da aba na janela: `"DANFE e XML"` quando modo danfe, senão `"Espelho e XML"` (`AbaEspelho.modo_mudou = Signal(str)` conectado em `janela` para `abas.setTabText(1, …)`). O espelho HTML continua sendo montado/mapeado (oculto no modo danfe: fallback e testes atuais permanecem válidos).

- [ ] **Step 1: Write failing tests** em `tests/gui/test_aba_danfe.py`:
  - `test_nfe55_usa_danfe`: `aba.mostrar(_completa())` → `aba.modo == "danfe"` e `aba.danfe.isVisibleTo(aba)`; NFC-e (`mod=65`) → `modo == "espelho"`; CT-e → aviso "…só para NF-e e NFC-e." e modo espelho.
  - `test_hover_danfe_acende_xml`: `aba.danfe.hover_mudou.emit(chave_w_nf)` → `aba.intervalos("xml", chave_w_nf)` não vazio e `aba.destaques("xml", "hover")` contém a chave.
  - `test_hover_xml_acende_danfe`: `aba.passar_mouse(chave_w_nf, origem="xml")` → `aba.destaques("danfe", "hover")` contém a chave e `aba.danfe` recebeu o destaque (pixel amarelo no retângulo).
  - `test_achado_destaca_danfe`: `aba.destacar_achado("/NFe/infNFe/total/ICMSTot/vNF")` → `destaques("danfe","achado")` contém a chave; achado em tag ausente sobe ao pai (`/NFe/infNFe/total/ICMSTot` presente) e a mensagem é a de hoje.
  - `test_cache_por_sha`: `mostrar` duas vezes o mesmo conteúdo não repagina (contador `_cache` com 1 entrada); nada é criado em `tmp_path`/diretório de trabalho (compare `os.listdir` antes/depois).
  - `test_janela_muda_titulo_da_aba`: `JanelaPrincipal` com arquivo NF-e 55 → `abas.tabText(1) == "DANFE e XML"`.
- [ ] **Step 2:** `pytest tests/gui/test_aba_danfe.py -q` → Expected: FAIL.
- [ ] **Step 3: Implement.** `_alvos("danfe", alvo)` usa `danfe.chaves_presentes()` com `_casa`; `_pintar` chama `danfe.set_destaques(hover_alvos, achado_alvos)` (com o mesmo teto `_MAX_HOVER_GRUPO`); `_rolar_ate("danfe", alvo)` chama `danfe.rolar_ate`; `hover_mudou` → `passar_mouse(chave, origem="danfe")`; tooltip do DANFE vem de `danfe.tooltip_para` (mostra tooltip no `WidgetDanfe` via `QToolTip.showText` no hover); `tooltip_para("xml", chave)` mantém a regra atual, usando "não exibido no DANFE" quando o modo for danfe e a chave não existir lá. `_estado` ganha `danfe_modelo` no tuple cacheado (ou `None`); `mostrar` carrega o widget e escolhe a página do stack. Em `janela.py` conectar `aba_espelho.modo_mudou` a `abas.setTabText(1, "DANFE e XML" if m == "danfe" else "Espelho e XML")`.
- [ ] **Step 4:** `pytest tests/gui/test_aba_danfe.py tests/gui/test_aba_espelho.py tests/gui/test_janela_espelho.py -q` → Expected: todos passam (conferir que os testes antigos do espelho seguem verdes).
- [ ] **Step 5: Commit** `git add src tests && git commit -m "danfe: integra o DANFE a aba e a janela"`.

---

### Task 6: Fechamento — docs, versão, suíte, captura e exe

**Files:**
- Modify: `README.md`, `src/validador/versao.py` (`VERSAO_APP = "0.5.0"`; edite com Edit, não com replace em Python — já esvaziou o arquivo uma vez)
- Test: suíte completa

- [ ] **Step 1:** README: trocar o parágrafo do espelho por um sobre o DANFE (NF-e 55 retrato, MOC 7.0, hover nos dois sentidos, sem arquivo temporário; NFC-e continua com espelho; layout da NT 2026.010 previsto) e atualizar o status.
- [ ] **Step 2:** `.venv\Scripts\pytest -q` → Expected: tudo verde (anotar contagem; antes: 354 passed, 1 skipped).
- [ ] **Step 3: Captura offscreen:** script no scratchpad que carrega `dados_dev/xml_receita/nfe_receita.xml` e uma nota de 60 itens de `dados_dev/xml_publicos/`, salva `pagina_para_imagem(0)` PNG (claro e escuro) no scratchpad; olhar as imagens e corrigir sobreposição/corte evidente (ajuste só de `leiaute.py`).
- [ ] **Step 4:** Reconstruir o exe (`tools/build_exe.ps1`) e rodar `dist\ValidadorXMLFiscal\ValidadorXMLFiscal.exe --selftest` → Expected: `selftest ok: 3 pacotes`, exit 0.
- [ ] **Step 5: Commit** `git add README.md src/validador/versao.py && git commit -m "danfe: documentacao e versao 0.5.0"`.

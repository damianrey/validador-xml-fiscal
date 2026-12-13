# Plano 7 — Rejeições da NF-e (cobertura máxima, incluindo Reforma Tributária) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Cobrir o maior número possível das rejeições de NF-e (modelo 55, depois 65) verificáveis offline, com código, mensagem, campo e fonte confirmados, incluindo as rejeições de IBS/CBS/IS da Reforma Tributária.

**Architecture:** Um catálogo de rejeições versionado (`base_embutida/rejeicoes/nfe.json`, gerado do MOC e das NTs por `tools/levantar_rejeicoes.py`) é a fonte única de código, mensagem, campo, modelos, aplicabilidade e vigência. Cada regra no motor existente (`regras/motor.py`, decorador `@regra`) referencia um código do catálogo; um teste-guarda impede código inexistente ou mensagem divergente. Regras ficam em módulos por grupo do leiaute (`regras/nfe/`), uma função por rejeição ou por família de rejeições do mesmo campo.

**Tech Stack:** Python 3.12, lxml, pytest, PyMuPDF (apenas na ferramenta de levantamento, não no app).

**Spec:** `docs/superpowers/specs/2026-12-12-rejeicoes-moc7-levantamento.md` (levantamento) e `docs/superpowers/specs/2026-12-12-validador-xml-fiscal-design.md` (design geral: regra sem código confirmado nunca recebe código de rejeição).

## Global Constraints

- **Público-alvo temporal:** o programa passa a validar XMLs com `dhEmi` a partir de **01/01/2027**. Toda regra nasce com `vigencia` iniciando em 2027-01-01 (ou antes, se continuar valendo); regra que só valia até 2026 ou que a Reforma extingue/substitui não entra (ou entra com `fim` em 2026-12-31 para notas antigas). Quais regras de PIS/COFINS/ICMS mudam em 2027 é definido pelas NTs baixadas na Task 0, nunca por suposição.
- **Fonte vigente obrigatória:** o MOC de 2020 (Confaz) não representa o leiaute de 2027; ele serve só de ponto de partida. O catálogo só é considerado pronto com o MOC e as NTs vigentes em 2027 (Task 0).
- Código de rejeição só entra com fonte confirmada (MOC Anexo I ou NT, com número do item); sem confirmação, o achado é AVISO sem código (regra do design geral).
- 100% offline: nada que exija consulta à SEFAZ, a cadastro de contribuinte ou a estado de outras notas (duplicidade, denegação, inutilização, habilitação, situação cadastral, prazo de cancelamento) — essas ficam documentadas como "fora do escopo" no catálogo.
- Regra com defeito não derruba o lote (já garantido por `executar_regras`); campo ausente não duplica o XSD (`CampoAusente`).
- Cada regra tem vigência (`vigencia=(ini, fim)`) conforme a NT que a criou ou alterou; notas fora da vigência não recebem o achado.
- Tabelas de domínio (NCM, CFOP, CST/CSOSN, cClassTrib, cMun, país) vêm de arquivos embutidos com fonte e data; tabela ausente gera AVISO "não verificado", nunca ERRO.
- Testes: só o arquivo do grupo alterado por tarefa; suíte inteira apenas no fechamento. Commits sem linhas de coautoria.
- Fontes baixadas ficam em `dados_moc/` (fora do repositório); download só com autorização do usuário, informando nome, origem e tamanho.

## Review Focus

- Nota com vários itens/duplicatas/pagamentos: a rejeição deve citar o item (`[nItem: n]`) e não repetir o achado por item igual ao mesmo problema do cabeçalho.
- Nota de homologação (`tpAmb=2`) e nota em contingência (`tpEmis` ≠ 1): regras de data/prazo e de chave não devem rejeitar indevidamente.
- Campo opcional vazio (`<xFant></xFant>`) versus ausente: comportamento igual ao da SEFAZ, sem falso positivo.
- Notas com `vigencia` na virada de uma NT (dhEmi no último e no primeiro dia): a regra certa aplica.
- Notas de 2027: IBS/CBS/IS são o caso comum, não a exceção; testar nota de 2027 sem os grupos exigidos (deve rejeitar, se a NT exigir), nota de 2026 sem os grupos (não rejeita) e nota de transição com grupos em parte dos itens.
- Valores com arredondamento (centavos, 4 e 6 casas): tolerância exata do MOC por regra (ex.: ±0,01 por item, ±1,00 em totais), nunca igualdade de float.

---

### Task 0: Fontes atualizadas e catálogo de rejeições

**Files:**
- Modify: `tools/levantar_rejeicoes.py` (saída JSON além do `.md`; aceitar vários PDFs: MOC + NTs)
- Create: `base_embutida/rejeicoes/nfe.json`, `src/validador/base/rejeicoes.py`
- Test: `tests/base/test_rejeicoes.py`

**Interfaces:**
- Produces: `Rejeicao(codigo: str, mensagem: str, modelos: frozenset[int], campo: str, aplic: str, regra_texto: str, fonte: str, vigencia: tuple[date, date | None], classe: Literal["offline","online","servico"])`; `catalogo_nfe() -> dict[str, list[Rejeicao]]` (um código pode ter mais de uma linha/campo); `cobertura() -> list[tuple[str, str]]` (código, estado: `implementada|pendente|fora_do_escopo`).

- [ ] **Step 1: Obter fontes.** Pedir ao usuário: (a) MOC Anexo I vigente do portal da NF-e (o portal recusa download automático; ele baixa e coloca em `dados_moc/`), (b) autorização para baixar as NTs da Reforma que criam rejeições de NF-e (IBS/CBS/IS; ex.: NT 2025.002 e revisões) informando nome, origem e tamanho. A cópia Confaz (09/12/2020) só serve de rascunho (marcar `fonte_desatualizada`); **nenhuma regra da Task 2 em diante começa sem a fonte vigente em 2027**, porque o catálogo precisa refletir o leiaute que as notas de 2027 usarão (incluindo o schema `PL_010i`/seguintes e o calendário de vigências das NTs).
- [ ] **Step 2: Test** — `test_catalogo_tem_codigos_unicos_com_mensagem_e_fonte`, `test_classe_valida`, `test_vigencia_ordenada`, `test_cobertura_lista_implementadas` (10 códigos atuais: 207, 225, 236, 273, 297, 298, 502, 564, 610, 629 ⇒ estado `implementada`).
- [ ] **Step 3: Implementar** `catalogo_nfe()` lendo o JSON embutido e `cobertura()` cruzando com `motor.REGRAS` (`codigo_rejeicao`).
- [ ] **Step 4: Gerar o JSON** com a ferramenta e revisar a coluna `classe` (a heurística por palavras-chave é ponto de partida; marcar manualmente as exceções e gravar a lista de revisões em `docs/superpowers/specs/…-levantamento.md`).
- [ ] **Step 5: Run** `pytest tests/base/test_rejeicoes.py -q` — Expected: PASS. Commit.

### Task 1: Teste-guarda e comando de cobertura

**Files:**
- Modify: `src/validador/regras/motor.py` (`regra(...)` valida `codigo_rejeicao` contra o catálogo ao registrar), `src/validador/cli.py` (`--cobertura-rejeicoes`)
- Test: `tests/regras/test_catalogo_guarda.py`

**Interfaces:**
- Consumes: `catalogo_nfe`, `cobertura` (Task 0).
- Produces: `ContextoRegra.rejeicao(codigo) -> Rejeicao` (mensagem-base do catálogo) e `ctx.achado_rejeicao(codigo, el, **vars)` que monta mensagem a partir do catálogo substituindo `[nItem: 999]`, `[nOcor:nnn]` etc.

- [ ] **Step 1: Tests** — `test_codigo_inexistente_no_catalogo_falha_no_registro`, `test_toda_regra_registrada_com_codigo_existe_no_catalogo`, `test_mensagem_substitui_nitem`, `test_cli_cobertura_imprime_totais_por_estado`.
- [ ] **Step 2: RED → Step 3: GREEN** (implementar validação no decorador e os dois métodos de contexto). Regras existentes continuam passando.
- [ ] **Step 4: Run** `pytest tests/regras/test_catalogo_guarda.py tests/regras -q`. Commit.

### Tasks 2–12: Regras por grupo do leiaute (NF-e 55; modelo 65 quando a mesma regra vale)

Cada tarefa abaixo segue o mesmo ciclo, repetido por rejeição `offline` do grupo no catálogo: (1) **teste** com `montar_nfe(...)` alterado para violar só aquela regra, afirmando `codigo_rejeicao`, `xpath` e mensagem do catálogo, mais um teste do caso válido (nenhum achado); (2) RED; (3) regra em `src/validador/regras/nfe/<grupo>.py` com `@regra(id="NFE-<GRUPO>-<CAMPO>", codigo_rejeicao=<cód>, vigencia=<da NT>)`; (4) GREEN. Ao final de cada tarefa: `pytest tests/regras/test_<grupo>.py -q` e commit; atualizar a coluna "Impl." do levantamento (`tools/levantar_rejeicoes.py`).

Ordem por retorno em suporte (mais frequentes primeiro) e dependência de dados:

- [ ] **Task 2 — Identificação (B, `ide`):** cUF × UF/chave, AAMM, modelo, série (faixas por tpEmis), nNF, dhEmi (futura, anterior ao prazo, fuso), dhSaiEnt, tpEmis × contingência, finNFe × campos (complementar/ajuste exigem refNFe), idDest × UF, indPres/indIntermed, procEmi, verProc. Arquivo `ide.py`.
- [ ] **Task 3 — Emitente (C):** CNPJ/CPF (dígitos), IE (algoritmo por UF), IEST, CRT × tributação, endereço (cMun×UF, CEP, país), IM × CNAE. Arquivo `emitente.py`. Depende de `core/digitos.py` e tabela de IE por UF (embutir algoritmos).
- [ ] **Task 4 — Destinatário e locais (E, F, G):** CNPJ/CPF/idEstrangeiro, indIEDest × IE, destinatário exterior × UF "EX" e país, consumidor final × modelo, local de retirada/entrega (campos e UF).
- [ ] **Task 5 — Itens (I):** CFOP × tpNF × idDest × UF (completa `NFE-CFOP-TPNF`, hoje AVISO sem código), NCM (existência na tabela, 2/8 dígitos, NCM 00), CEST, EAN/GTIN (dígito verificador, prefixo), unidades, quantidade × valor unitário × vProd (629 já feito), vFrete/vSeg/vDesc/vOutro por item, indTot, nItem sequencial, xPed/nItemPed, rastreabilidade, medicamento/veículo/combustível/arma (grupos específicos).
- [ ] **Task 6 — ICMS (N):** CST/CSOSN × campos obrigatórios (vBC, pICMS, vICMS, pRedBC, vICMSDeson/motDesICMS, ST, FCP, DIFAL partilha, monofásico), origem (orig), cálculo base × alíquota × valor com tolerância, CRT × CST/CSOSN válidos.
- [ ] **Task 7 — IPI, II, PIS, COFINS, ISSQN (O, P, Q, S, U):** CST × campos, cálculo, enquadramento IPI, ISSQN × cMunFG/cListServ/indISS (decidir com o catálogo o que é offline).
- [ ] **Task 8 — Totais (W):** completar soma de cada total do ICMSTot (vBC, vICMS, vST, vFCP…, vFrete, vSeg, vDesc, vII, vIPI, vPIS, vCOFINS, vOutro, vTotTrib), retenções, ISSQNtot; hoje só 564 e 610.
- [ ] **Task 9 — Transporte, cobrança e pagamento (X, Y, YA):** modFrete × transportadora/veículo/volumes, placa e UF, ICMS retido, duplicatas (soma × vLiq, vencimentos, nDup), fatura, grupo de pagamento (tPag × vPag, troco, soma × vNF, card/cNPJ, indPag, NT de pagamento).
- [ ] **Task 10 — Informações adicionais, referenciados, exportação, compra, cana (Z, BA, ZA, ZB, ZC):** chaves referenciadas (modelo, UF, duplicidade interna, ano/mês), refNF/refNFP/refECF/refCTe, exportação (UFSaidaPais, local), observações (limites e duplicidade de campo), autXML (duplicidade, CNPJ/CPF).
- [ ] **Task 11 — Reforma Tributária (IBS/CBS/IS) — prioridade máxima, executar logo após a Task 2 (ver ordem abaixo):** pacote `regras/nfe/reforma.py` com vigência por NT e **detecção por presença dos grupos** (`gIBSCBS`, `IS`, `gIBSCBSMono`, totais `IBSCBSTot`): CST IBS/CBS × cClassTrib (tabela oficial embutida), alíquotas e valores (vBC×pIBSUF/pIBSMun/pCBS), diferimento, redução, crédito presumido, transferência de crédito, compra governamental, devolução, IS (CST, base, alíquota), totais (soma por item), cálculo sem arredondar fora da tolerância da NT, coerência `finNFe`/tipos de nota da Reforma (débito/crédito/ajuste), obrigatoriedade por regime e data. Os códigos vêm exclusivamente da NT baixada na Task 0; códigos sem item de NT ficam AVISO. Testes usam o `PL_010i` (XSD com os grupos) para construir notas válidas.
- [ ] **Task 12 — NFC-e (65):** estender as regras que valem para o modelo 65 e acrescentar as exclusivas (QR-Code, consumidor, pagamento obrigatório, limites). Escopo posterior; só inicia após a Task 11.

### Task 13: Fechamento — cobertura, relatório e documentação

**Files:**
- Modify: `README.md`, `docs/superpowers/specs/2026-12-12-rejeicoes-moc7-levantamento.md` (regenerado), `src/validador/versao.py`
- Test: `tests/test_cobertura_final.py`

- [ ] **Step 1: Test** — `test_cobertura_minima` (percentual de `offline` implementadas ≥ meta definida ao fim da Task 0, escrita no teste como constante revista a cada tarefa), `test_todo_codigo_offline_pendente_tem_motivo_registrado`, `test_fora_do_escopo_documentado`.
- [ ] **Step 2: Regerar** o levantamento e o README (cobertura real, o que fica fora e por quê: dependem da SEFAZ/cadastro). Subir `VERSAO_APP` (Edit tool, não Python replace).
- [ ] **Step 3: Suíte inteira** `pytest -q` — Expected: tudo verde. Reconstruir exe (`tools/build_exe.ps1`) e `--selftest`. Commit; push só com autorização do usuário.

---

## Notas de execução e riscos

- **Meta realista:** o catálogo tem 590 códigos; cerca de 100 dependem da SEFAZ (fora do escopo) e as candidatas offline são um teto (a heurística superestima: várias precisam de tabelas que o app não tem). A meta numérica é fixada na Task 0, depois de revisar a coluna `classe`.
- **Fonte desatualizada:** sem o MOC e as NTs vigentes em 2027, o catálogo não conhece as rejeições novas; as Tasks 2 em diante não começam antes da Task 0 completa. Verificar também se o leiaute 2027 traz schema novo além do `PL_010i` (base embutida) e se o DANFE da NT 2026.010 (plano futuro) entra no mesmo ciclo.
- **Tabelas externas:** NCM, CEST, CFOP, cClassTrib e algoritmos de IE por UF precisam entrar em `base_embutida/tabelas/` com fonte e data; sem a tabela, a regra emite AVISO "não verificado".
- **Ordem de execução (notas de 2027):** 0 → 1 → 2 → 11 → 8 → 7 (PIS/COFINS/IPI conforme a transição) → 6 → 3 → 5 → 4 → 9 → 10 → 12 → 13. A Reforma sobe porque domina as notas de 2027; Totais (8) vem logo depois por depender dos totais de IBS/CBS.

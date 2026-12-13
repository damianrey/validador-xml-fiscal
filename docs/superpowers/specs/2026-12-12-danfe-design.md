# DANFE e XML — design (plano 6)

Data: 2026-12-12. Estado: aguardando revisão do construtor e aprovação final.

## Intenção e porquê
O suporte da softwarehouse confere XMLs de muitos clientes. O "espelho" HTML (plano 5) não agradou: a pessoa quer ver a nota **como ela é impressa pelo ERP (PDF/DANFE)** e, ao passar o mouse, ligar valor ↔ tag do XML. Objetivo: abrir um XML e ver o DANFE retrato ao lado do XML, com hover nos dois sentidos, sem gravar nada em disco.

## Objetivos
- Aba **"DANFE e XML"** para NF-e modelo 55 (retrato): páginas A4 desenhadas em memória, ao lado do XML formatado (já existente: `xml_formatado`).
- Hover num valor do DANFE → tooltip com caminho da tag e valor bruto, e a tag acende no XML (amarelo). Hover/clique numa tag do XML → o quadro correspondente acende no DANFE. Achado selecionado → rosa nos dois lados (igual ao espelho atual).
- Várias folhas quando os itens não cabem (cabeçalho repetido, "FOLHA n/total"); só as páginas visíveis são pintadas (nota de 990 itens não trava).
- Campo ausente → quadro vazio, como no papel.
- Marcas: homologação (`tpAmb=2`) → "SEM VALOR FISCAL"; sem `protNFe` → "NF-e sem autorização de uso" (textos próprios; ver "Chamadas do construtor").
- Zoom: ajustado à largura por padrão; Ctrl+roda altera.

## Não objetivos
Paisagem, NFC-e (DANFE NFC-e), DANFE simplificado, CT-e/DACTE, exportar PDF/imprimir, logotipo do emitente (XML não traz), código de barras de contingência (2º código), recorte/linha de destaque do canhoto, bloco IBS/CBS da NT 2026.010 (fica para depois; os valores continuam visíveis no XML).
Anti-objetivo: o DANFE **não** é documento fiscal nem substitui o impresso do ERP; é auxiliar de conferência. Não inventar valor: tudo exibido vem de uma tag.

## Abordagens consideradas
- **A. Desenho próprio em Qt (escolhida):** widget que pinta as páginas com `QPainter`; cada quadro registra (retângulo, chave da tag). Hover exato, sem arquivo temporário, sem dependência nova.
- B. PDF gerado por biblioteca (ex.: sped-da/brazilfiscalreport): exige arquivo/bytes de PDF e o hover teria de adivinhar a tag por posição. Rejeitada.
- C. HTML em `QTextBrowser`: sem posicionamento absoluto, não reproduz o leiaute. Rejeitada.

## Arquitetura
- `src/validador/danfe/modelo.py` (sem Qt): extrai de `montar_espelho`-like o modelo de dados do DANFE: `Quadro(id, rotulo, texto, chave, bruto, ...)`, lista de itens, totais, etc. Reaproveita `_Extrator`, `chaves_elementos` e formatadores de `espelho.py` (mover para módulo comum se necessário).
- `src/validador/danfe/leiaute.py` (sem Qt): tabela de medidas em **mm** (A4 210×297, margens) dos quadros do leiaute oficial; função `paginar(modelo) -> list[Pagina]` que decide quantos itens cabem por folha e produz, por página, lista de `Retangulo(x,y,w,h,rotulo,texto,chave,estilo)`. Testável sem Qt (contas de paginação e posições).
- `src/validador/danfe/codigo_barras.py` (sem Qt): Code 128C da chave de 44 dígitos → lista de larguras de barras (módulo, dígito verificador módulo 103). Testado contra valores conhecidos.
- `src/validador/gui/widget_danfe.py`: `WidgetDanfe(QAbstractScrollArea)` pinta só páginas visíveis a partir de `leiaute`; hit-test por retângulo → chave; tooltip; destaques; zoom (ajustar à largura, Ctrl+roda). Cores pela palette (tema escuro): página sempre branca com texto preto (papel), destaque amarelo/rosa como hoje.
- `gui/aba_espelho.py` passa a hospedar `WidgetDanfe` (NF-e 55) ou o espelho HTML atual (NFC-e 65) à esquerda; XML à direita igual a hoje. Título da aba muda conforme o modelo. CT-e mantém a mensagem.
- Cache por sha256 do conteúdo (como hoje): modelo + paginação guardados; nada em disco.

## Quadros (ordem de cima para baixo)
Canhoto; emitente (razão social, endereço, fone) | DANFE (tipo ENTRADA/SAÍDA, Nº, Série, Folha n/N) | código de barras e chave de acesso (11 grupos de 4) + consulta; natureza da operação | protocolo de autorização (nProt, data/hora); IE, IE ST, CNPJ; destinatário/remetente (nome, CNPJ/CPF, IE, endereço, datas de emissão/saída/hora); fatura/duplicatas (`cobr`); cálculo do imposto (BC ICMS, ICMS, BC ST, ST, FCP, total produtos, frete, seguro, desconto, outras, IPI, total da nota, etc.); transportador/volumes; dados dos produtos/serviços (código, descrição, NCM/SH, CST/CSOSN, CFOP, Un, Qtd, Vl unit, Vl total, BC ICMS, Vl ICMS, Vl IPI, alíq ICMS, alíq IPI); cálculo do ISSQN (só se `ISSQNtot`); dados adicionais (infCpl, infAdFisco). Rótulos em maiúsculas, fontes segundo o MOC (títulos de bloco 5 pt negrito; rótulos de campo 6 pt; produtos/complementares 6 pt; "DANFE" 12 pt; razão social 12 pt; demais emitente 8 pt).

## Fatos confirmados do MOC (fonte secundária)
A4 mínimo; margens 0,2–0,8 cm; chave 44 dígitos em 11 grupos de 4; barras Code 128C, altura ≥ 0,8 cm, margem clara ≥ 10 módulos; "FOLHA 01/01" no topo de todas as folhas inclusive a primeira; folhas adicionais repetem emitente, DANFE, barras, natureza, chave e inscrições; homologação: "SEM VALOR FISCAL" em destaque. **Não confirmado:** larguras em mm de cada quadro e das colunas, e textos exatos do canhoto.

## Decisões do usuário (2026-12-12)
- Fidelidade ao **manual oficial (MOC, Anexo II)**, não ao DANFE de um ERP específico.
- Para NF-e 55 o DANFE **substitui** o espelho HTML (sem alternância). NFC-e (65) mantém o espelho atual. Colunas IBS/CBS deixam de aparecer no painel esquerdo para a 55; seguem visíveis no XML (decisão consciente do usuário).
- **Canhoto entra** na primeira versão, com o texto padrão do MOC ("RECEBEMOS DE <emitente> OS PRODUTOS E/OU SERVIÇOS CONSTANTES DA NOTA FISCAL ELETRÔNICA INDICADA AO LADO", data de recebimento, identificação e assinatura do recebedor, NF-e Nº/Série).

## Calibração do leiaute
Medidas obtidas: ver `2026-12-12-danfe-medidas-moc.md` (MOC 7.0, Anexo II). Histórico: o portal da NF-e não pôde ser lido por automação (loop de redirecionamento). Medidas em mm vêm do Anexo II do MOC (PDF oficial, obtido com autorização do usuário e mantido fora do repositório) e, na falta de trecho legível, do código aberto sped-da apenas como referência de medidas (sem copiar código). Tudo parametrizado numa única tabela em `leiaute.py`.

## Leiaute versionado (decisão do usuário)
`leiaute.py` expõe `LEIAUTES: dict[str, Leiaute]` e `escolher_leiaute(modelo) -> str`. Esta versão entrega só `"moc7"` (MOC 7.0). A escolha é pelo conteúdo do XML: se a nota tem grupo `IBSCBS`/`IBSCBSTot`, o leiaute da NT 2026.010 (plano 7, não implementado agora; enquanto não existir, cai em `moc7`); senão `moc7`. Pintura, paginação e hover consomem só o `Leiaute` escolhido (sem medida fixa no código). Plano 7: baixar a NT 2026.010 (com autorização) e acrescentar a entrada. Pendente a verificar: vigência (fonte diz 01/12/2026; usuário cita 2027).

## Testes
Qt-free: paginação (1 item, cabe exato, estoura, 990 itens), Code 128C (vetores conhecidos, DV), mapeamento quadro→chave (cada retângulo com valor tem chave que existe em `chaves_elementos`), marcas de homologação/sem protocolo, campos ausentes. GUI (offscreen): hit-test devolve a chave certa; hover do XML acende o retângulo; pintura de página renderizada para `QImage` não vazia; 990 itens pinta só páginas visíveis (contador de páginas pintadas). Comparação visual manual com DANFE real do ERP (não automatizável).

## Chamadas do construtor (a confirmar)
- Texto "NF-e sem autorização de uso" escolhido por mim (não confirmado no MOC).
- Fonte: Times/Arial disponível no Windows; fallback para fonte sans do sistema.
- Rolagem sincronizada entre DANFE e XML: não; cada lado rola sozinho; hover/clique faz rolar o outro lado até a tag.

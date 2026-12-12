# Espelho da nota com ligação ao XML — design

Data: 2026-12-12 · Complementa `2026-12-12-validador-xml-fiscal-design.md` (GUI, seção 9).

## Intenção

Quem dá suporte precisa ver a nota "como o cliente vê" e apontar de onde vem cada valor impresso, para explicar uma rejeição ou uma divergência de importação. Hoje a janela mostra só os achados e um trecho de poucas linhas do XML. A feature acrescenta um **espelho** da NF-e/NFC-e e o **XML inteiro**, lado a lado, ligados nos dois sentidos pelo mouse.

## Objetivos

- Ao selecionar um arquivo, a aba **"Espelho e XML"** (ao lado da aba **"Achados"**, no painel direito da janela principal) mostra o espelho à esquerda e o XML formatado à direita.
- **Hover no valor do espelho:** tooltip com o caminho da tag (ex.: `/NFe/infNFe/total/ICMSTot/vNF`) e destaque amarelo da tag correspondente no XML (rolando o XML até ela, se estiver fora da área visível).
- **Hover na tag do XML:** destaca o valor correspondente no espelho; se a tag não aparece no espelho, tooltip "não exibido no espelho".
- **Clique num achado** (aba Achados) com `xpath`: ao trocar para a aba "Espelho e XML", o campo do achado aparece destacado em vermelho claro nos dois lados. Achado que aponta para um grupo (ex.: `/NFe/infNFe/total`) destaca todos os campos sob esse caminho.
- **Nenhum arquivo temporário:** espelho e XML são montados em memória e exibidos em componentes de texto do Qt.

## Não objetivos

- DANFE fiel ao leiaute oficial (Anexo II do MOC), código de barras, QR Code desenhado, impressão/exportação do espelho.
- Espelho de CT-e (a aba mostra "Espelho disponível só para NF-e e NFC-e").
- Editar o XML pela tela.

## Anti-objetivos

- Espelho que **mostra valor diferente do XML** (formatação que arredonda, soma recalculada exibida como se fosse do XML). Todo valor exibido vem literalmente de uma tag; só a formatação de leitura muda (vírgula decimal, CNPJ com máscara, data local), e o tooltip mostra também o valor bruto.
- Travar a janela ao abrir uma nota grande.
- Deixar qualquer arquivo no disco.

## Restrições

- PySide6 já em uso; **sem QtWebEngine** (mantém o executável em ~57 MB e sem processos Chromium).
- Tudo offline; conteúdo do XML é dado hostil: todo texto exibido passa por `html.escape`.
- Mesma chave de ligação usada pelos achados: `core.documento.xpath_legivel(el)` (ex.: `/NFe/infNFe/det[2]/prod/vProd`; com `nfeProc` o caminho começa em `/nfeProc/NFe/...`). Espelho, XML e achados usam exatamente essa função.

## Abordagens consideradas

| | Como | Troca |
|---|---|---|
| **A (escolhida)** | HTML gerado em memória exibido em `QTextBrowser`; cada valor/tag recebe uma âncora (`<a name="...">` ou formato de caractere com a chave) e o app resolve o hover por posição do cursor | Sem dependência nova; CSS limitado (tabelas, sem grid/flex); destaque feito recolorindo trechos via `QTextCursor` |
| B | `QWebEngineView` com JS | HTML/CSS completos, hover trivial; +100 MB no exe, processos extras, risco com antivírus |
| C | `QGraphicsScene` desenhada à mão | Posicionamento exato, bom para DANFE fiel no futuro; muito código (quebra de texto, tabela de itens, rolagem) |

Escolhida A pelo usuário. A camada que extrai campos com seus caminhos fica independente da exibição, para servir a C se um dia vier o DANFE fiel.

## Como é (decidido)

**Camada sem Qt — `espelho.py`:**
- `montar_espelho(conteudo: bytes) -> Espelho | None` lê o XML (mesmas proteções da leitura atual: sem DTD/entidades) e devolve blocos com campos. Cada campo: rótulo, valor exibido (formatado), valor bruto, chave (`xpath_legivel` do elemento). `None` quando não é NF-e/NFC-e.
- Blocos (ordem fixa): **Identificação** (modelo, série, número, emissão, natureza da operação, tipo entrada/saída, ambiente), **Emitente** (nome, CNPJ/CPF, IE, endereço, município/UF), **Destinatário** (idem; ausente em NFC-e sem destinatário), **Itens** (nº, código, descrição, NCM, CFOP, unidade, quantidade, valor unitário, valor total, CST/CSOSN, base e valor de ICMS), **Totais** (todos os filhos de `ICMSTot` presentes, e `IBSCBSTot` quando houver), **Transporte** (modalidade, transportadora, volumes), **Pagamento** (cada `detPag`: meio, valor; troco), **Informações adicionais** (`infCpl`, `infAdFisco`), **Protocolo** (chave, `nProt`, `dhRecbto`, `cStat`/`xMotivo`) quando houver `protNFe`.
- Campo ausente no XML não aparece (o espelho não inventa "0,00").
- Formatação: decimais com vírgula e milhar, CNPJ/CPF com máscara, datas em `dd/mm/aaaa hh:mm` mantendo o fuso original no tooltip.

**XML formatado — `xml_formatado(conteudo: bytes) -> tuple[str, dict[str, intervalo]]`:** reindenta (2 espaços, uma tag por linha), escapa, e devolve o HTML junto com o mapa chave → posição de cada elemento folha e de cada grupo, para destacar e rolar.

**GUI:**
- Painel direito vira `QTabWidget`: aba **"Achados"** (cabeçalho, filtros, tabela e detalhe, como hoje) e aba **"Espelho e XML"** (divisor horizontal: espelho | XML, ambos `QTextBrowser` somente leitura).
- O espelho só é montado quando a aba fica visível para o arquivo selecionado (preguiçoso) e é guardado em cache por arquivo enquanto a lista não muda.
- Destaques: amarelo para hover, vermelho claro para o achado selecionado; o hover não apaga o destaque do achado.
- Arquivo ilegível (não passou da leitura): a aba mostra a mensagem do achado de leitura. Arquivo que falhou no schema: espelho com o que existe.
- Arquivo removido/alterado depois de validado: relê do disco ao montar; se não existir, mensagem "arquivo não está mais disponível".

## Esclarecimentos (revisão de quem vai construir)

- **Formato do caminho dos achados (verificado):** os achados de XSD (`core/xsd.py`) e de regras (`regras/motor.py` via `DocumentoFiscal.xpath_de`) já usam `xpath_legivel`. Nenhuma normalização extra é necessária; um teste garante que a chave do espelho para o mesmo elemento é idêntica.
- **Achado cujo caminho não existe** (tag obrigatória ausente, elemento não exibido): *decisão minha* — destacar o **ancestral mais próximo que existe** no XML (e no espelho, o bloco correspondente, se houver), e mostrar na barra da aba "Campo X ausente; destacado o grupo Y". Sem ancestral: nenhum destaque e a mesma mensagem.
- **Uma chave → vários trechos:** *decisão minha* — o mapa é chave → **lista** de intervalos; o mesmo campo pode aparecer mais de uma vez no espelho (ex.: chave de acesso na Identificação e no Protocolo).
- **Hover em grupo no XML** (`<total>`, `<det>`): destaca todos os campos descendentes no espelho, como o achado de grupo. Abertura e fechamento da tag contam como a mesma tag.
- **IBS/CBS:** *decisão minha* — entra nesta entrega: `IBSCBSTot` nos totais e, por item, o grupo `IBSCBS` quando existir (CST, base e valores). A reforma é o assunto do momento nas rejeições de 2026.
- **ICMS do item:** buscar `orig`, `CST`/`CSOSN`, `vBC`, `pICMS`, `vICMS` no único filho de `det/imposto/ICMS` (qualquer variante `ICMS00`, `ICMSSN101` etc.); mostrar o nome da variante no tooltip.
- **Tags exatas por bloco:** endereço = `xLgr`, `nro`, `xCpl`, `xBairro`, `xMun`/`UF`, `CEP`; transporte = `modFrete`, `transporta/xNome` e CNPJ/CPF, `vol/qVol`, `esp`, `pesoL`, `pesoB`; itens conforme a lista dos objetivos. Campo ausente não aparece.
- **XML formatado fiel:** *decisão minha* — comentários e instruções de processamento são **mantidos** na exibição (em cinza, sem ligação); o texto de folhas (inclusive `infCpl`) **não** é alterado — a reindentação só mexe em espaços entre tags. O XML exibido é para leitura; o arquivo original nunca é alterado.
- **Desempenho do caminho:** *decisão minha* — `xpath_legivel` continua intacta (é compartilhada); o espelho e o XML formatado usam uma função nova de **uma passada** que gera as chaves de todos os elementos, com teste de equivalência contra `xpath_legivel` em todos os elementos de uma nota de 990 itens.
- **Arquivo mudou depois da validação:** *decisão minha* — `ResultadoArquivo` passa a guardar o SHA-256 dos bytes validados; ao montar a aba, se o hash do arquivo relido diferir, a aba mostra um aviso visível "o arquivo mudou desde a validação; revalide" e o destaque de achados fica desligado (as chaves podem não bater).
- **Onde fica o código:** `src/validador/espelho.py` (sem Qt, ao lado de `relatorio.py`) e `src/validador/gui/aba_espelho.py` (widget da aba).
- **Destaque do achado:** some quando a seleção de achado é limpa ou outro arquivo é selecionado.

## Deixado para quem construir

- Mecanismo exato de mapear posição do mouse → chave no `QTextBrowser` (âncoras, `QTextCharFormat.setProperty`, ou tabela de intervalos), desde que funcione nos dois painéis.
- Limiar de "nota grande" e se a tabela de itens pagina; o critério é a janela não travar (montagem de uma nota de 990 itens em < 1 s na máquina de desenvolvimento).
- Estilo visual do espelho dentro das limitações do `QTextBrowser`, seguindo o tom sóbrio do app (sem emoji, cores já usadas: `#b00020`, `#9a6700`, `#1f5fbf`, `#2e7d32`).

## Verificação

- Testes sem Qt para `montar_espelho` e `xml_formatado` (chaves iguais às de `xpath_legivel`, valores exibidos batem com o bruto, XML hostil escapado, NFC-e sem destinatário, `nfeProc` com protocolo, CT-e → `None`).
- Testes pytest-qt offscreen para os dois sentidos do hover e o destaque do achado (simulando movimento do mouse sobre a posição de um campo).
- A aparência real e a fluidez do hover são conferidas pelo usuário na tela.

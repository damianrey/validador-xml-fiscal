# Validador XML Fiscal — Design

Data: 2026-12-12
Status: revisado após builder check — aguardando aprovação

## 1. Intenção e porquê

Ferramenta desktop (Windows) para **diagnosticar XMLs de documentos fiscais eletrônicos** — NF-e, NFC-e e CT-e — usada por quem dá suporte a clientes de uma softwarehouse: o autor (programador), a equipe de suporte e outros programadores.

Os dois chamados que ela precisa resolver:

1. **Rejeição na transmissão** — o cliente transmitiu e a SEFAZ rejeitou (ou vai rejeitar). O validador precisa dizer *qual* regra foi violada, *onde* no XML, com o **código de rejeição** que a SEFAZ devolveria e a **fonte oficial** (XSD, NT, MOC).
2. **Importação de XML de terceiros** — o cliente recebeu um XML de fornecedor (compra) ou um CT-e e o ERP não importa. O validador precisa apontar problemas de estrutura, versão de layout, encoding, assinatura, protocolo ausente/incoerente ou adulteração.

Base de verdade: **schemas XSD oficiais** (pacotes de liberação dos portais NF-e/CT-e) e **regras de validação das Notas Técnicas e do MOC**.

## 2. Objetivos

- Abrir um arquivo XML ou uma pasta (lote) e obter um relatório de achados por arquivo.
- Cada achado informa: severidade, camada, mensagem em português, código de rejeição SEFAZ (quando existir), caminho no XML (XPath) e linha, e fonte (arquivo XSD / NT+versão / regra do MOC).
- Escolher automaticamente o pacote de schemas e o conjunto de regras **vigentes na data de emissão** (`dhEmi`) do documento.
- Funcionar 100% offline. Schemas novos entram pelo zip oficial do portal, baixado pelo usuário e colocado na pasta de pacotes do app.
- Exportar o relatório (HTML e PDF) para anexar a chamados ou enviar ao cliente.
- Ser instalável em outras máquinas da softwarehouse sem configuração manual (já traz uma base embutida).

## 3. Não-objetivos (v1)

- Consultar a SEFAZ online (situação, cancelamento, distribuição DF-e). Fica para a fase 2; o autor tem um certificado A1 da softwarehouse com permissão de uso.
- Assinar ou transmitir documentos.
- Corrigir o XML automaticamente.
- Auditoria fiscal de mérito (se a alíquota está "certa" para o produto, enquadramento tributário). Só coerência verificável por regra oficial.
- CT-e OS (67), MDF-e, NFS-e, eventos (cancelamento, CC-e, manifestação). Projetar para que sejam adicionáveis.
- Versões de layout anteriores a 4.00.

## 4. Anti-objetivos (seria fracasso mesmo funcionando)

- **Falso positivo de rejeição**: apontar com código SEFAZ uma rejeição que a SEFAZ não daria. Regras sem fonte oficial clara não podem receber código de rejeição — viram "aviso" sem código.
- **Base silenciosamente desatualizada**: validar com schema/regra fora de vigência sem avisar. O app sempre mostra qual pacote e qual conjunto de regras usou, e avisa quando a data de emissão está fora da cobertura da base instalada.
- **Mensagens que só programador entende**: o suporte precisa conseguir ler o achado e explicar ao cliente.
- **Vazar dados de clientes**: XMLs contêm dados pessoais e comerciais. Nada sai da máquina; nenhum XML real entra no repositório sem anonimização.

## 5. Restrições

- Windows 10/11, executável distribuível.
- Python 3.12+, PySide6 (Qt) para a interface, lxml para XML/XSD.
- Sem servidor/hospedagem (a empresa não usa GitHub). O app não acessa a internet; nunca raspa o Portal da NF-e.
- Código das regras só muda com nova versão do app (não se baixa código executável).

## 6. Abordagens consideradas

| Abordagem | Prós | Contras | Decisão |
|---|---|---|---|
| **A) Python + PySide6 + lxml** | libxml2 valida bem os XSDs NF-e/CT-e com linha e caminho; regras como funções Python testáveis com pytest; ambiente do autor já é Python | exe grande (~60–90 MB); visual Qt não 100% nativo | **Escolhida pelo usuário** |
| B) C# .NET 8 + WPF | `XmlSchemaSet`/`SignedXml` nativos; exe único e nativo | regras mais verbosas de testar; não é o ambiente atual do autor | descartada |
| C) Electron/Tauri | UI web | peso e complexidade sem ganho para ferramenta interna | descartada |

## 7. Arquitetura

Três camadas, com o núcleo sem dependência de interface:

```
validador-xml-fiscal/
  src/validador/
    core/        # núcleo: leitura, detecção, XSD, regras, assinatura, modelo de achados
    base/        # gerência da base (pacotes de schemas + tabelas), vigência, atualização
    regras/      # regras das NTs/MOC, organizadas por documento (nfe/, cte/, comum/)
    relatorio/   # exportação HTML/PDF/JSON
    gui/         # PySide6
    cli.py       # linha de comando (mesmo núcleo)
  base_embutida/ # schemas, catálogo de PLs, tabelas e certificados que acompanham o executável
  tools/         # scripts do mantenedor: atualizar catálogo/tabelas, anonimizar XMLs de teste
  tests/
```

A **CLI** (`validador validar <arquivo|pasta> --formato json|html`) existe para os programadores, para testes automatizados e para uso em scripts; a GUI é a interface principal do suporte.

### 7.1 Pipeline de validação (por arquivo)

Cada etapa gera achados; uma etapa só bloqueia as seguintes quando elas não têm como rodar.

1. **Leitura** — BOM, encoding declarado × real, XML bem-formado (com linha/coluna do erro), caracteres inválidos. Falha aqui encerra o pipeline.
2. **Detecção** — namespace e raiz (`NFe`, `nfeProc`, `CTe`, `cteProc`, `enviNFe` com um documento), modelo (55/65/57), versão do layout, `dhEmi`, chave. Documento não reconhecido encerra o pipeline.
3. **Seleção da base** — escolhe o pacote de schemas e o conjunto de regras vigentes em `dhEmi`. Vigência = data de obrigatoriedade **nacional em produção** publicada na NT/PL (homologação e escalonamentos por UF são ignorados na v1). O usuário pode forçar manualmente outro pacote na interface (útil em períodos de transição). Casos sem cobertura:
   - layout anterior a 4.00 ou versão desconhecida → ERRO "layout não suportado", pipeline encerra;
   - layout 4.00 mas `dhEmi` fora das vigências instaladas → AVISO e usa o pacote do mesmo layout com vigência mais próxima da data, informado no relatório.
4. **XSD** — valida contra o schema oficial do pacote. Erros traduzidos para português, mantendo a mensagem original do libxml2 como detalhe. Em XML autorizado (`nfeProc`), valida o documento e o protocolo.
5. **Regras de negócio** — executa as regras aplicáveis (modelo, vigência). Roda mesmo com erros de XSD, desde que os campos que cada regra precisa existam; regra que não consegue ler seus campos é pulada silenciosamente (o XSD já apontou).
6. **Assinatura e protocolo** — ver 7.4.

### 7.2 Modelo de achado

```
Achado:
  severidade: ERRO | AVISO | INFO
  camada: LEITURA | DETECCAO | BASE | XSD | REGRA | ASSINATURA | PROTOCOLO
  codigo_rejeicao: str | None      # ex. "539"; só quando a fonte oficial define
  mensagem: str                    # português, legível pelo suporte
  detalhe: str | None              # técnico (mensagem libxml2, valores comparados)
  xpath: str | None
  linha: int | None
  fonte: str                       # ex. "nfe_v4.00.xsd", "MOC 7.0 – regra G001", "NT 2025.002 v1.30 – UB12-10"
  regra_id: str | None
```

O resultado de um arquivo traz também: tipo de documento, chave, `dhEmi`, emitente, pacote de schemas usado, versão do conjunto de regras, tempo de validação.

### 7.3 Motor de regras

Cada regra é uma função Python registrada com metadados:

```python
@regra(
    id="NFE-CHAVE-DV",
    codigo_rejeicao="502",
    modelos={55, 65},
    vigencia=("2010-01-01", None),
    fonte="MOC 7.0 – Anexo I, regra ...",
    severidade=ERRO,
)
def dv_da_chave(doc: DocumentoNFe) -> Iterable[Achado]: ...
```

- Regras recebem um objeto de acesso tipado ao XML (helpers sobre lxml com namespace resolvido), não strings.
- Regras dependem de tabelas da base (UF/cUF, municípios IBGE, CFOP, NCM etc.) via interface, para serem testáveis com tabelas falsas.
- **Toda regra com `codigo_rejeicao` precisa citar a fonte** (NT/MOC, versão, identificador da regra) e ter teste com XML que dispara e XML que não dispara.
- A SEFAZ para na primeira rejeição; o validador reporta **todas**, ordenadas como a SEFAZ as avalia quando a ordem é conhecida, e destaca a primeira como "provável retorno da SEFAZ".
- Regras que dependem de dados que só a SEFAZ tem (cadastro de contribuinte, duplicidade, situação do emitente) ficam fora.

Cobertura inicial de regras (v1), priorizando as rejeições mais frequentes em suporte:
- Chave de acesso: DV, coerência com cUF, AAMM, CNPJ/CPF do emitente, modelo, série, número, tpEmis, cNF.
- Documentos: DV de CNPJ/CPF; formato de IE por UF.
- Totais: soma dos itens × `ICMSTot` (vProd, vDesc, vFrete, vSeg, vOutro, vII, vIPI, vICMS, vST, vFCP…), `vNF` calculado; totais IBS/CBS/IS da Reforma.
- Datas: `dhEmi` × `dhSaiEnt`, fuso, data futura.
- CFOP × `tpNF`/`idDest`; cMun × UF.
- Grupos IBS/CBS/IS (NT 2025.002 e atualizações vigentes).
- NFC-e (65): QR Code (URL por UF, hash/parâmetros), `infNFeSupl`, regras de destinatário/consumidor final específicas do modelo.
- CT-e (só layout 4.00): chave, totais (vTPrest/vRec × componentes), tomador, modal, documentos referenciados.

**Fonte e transcrição das regras**: as regras são transcritas pelo construtor a partir dos PDFs públicos do MOC (Anexo I – regras de validação) e das NTs vigentes, citando versão e identificador. Os códigos de rejeição dos exemplos neste documento são ilustrativos — o código real de cada regra vem da tabela do MOC/NT. A lista acima é a **ordem de prioridade**, não compromisso integral da v1: a v1 entrega um conjunto inicial verificado (ver seção 15), e o restante entra incrementalmente em versões seguintes.

**Inscrição Estadual**: algoritmos de validação por UF implementados em código, com fonte citada (documentação Sintegra/SEFAZ de cada UF).

### 7.4 Assinatura e protocolo

- **Assinatura do emitente** (XMLDSig enveloped, C14N 1.0, RSA-SHA1/SHA256 conforme layout): verificar `Reference URI` = `#NFe<chave>`/`#CTe<chave>`, recalcular digest, verificar assinatura com o certificado embutido no XML. Divergência de digest = **XML alterado após a assinatura** (causa comum de "ERP não importa").
- **Certificado**: extrair titular e CNPJ e comparar com o CNPJ do emitente (raiz); informar validade do certificado na data de emissão. Cadeia ICP-Brasil: validar contra as ACs raiz da ICP-Brasil incluídas no pacote de base; falha de cadeia = AVISO (não ERRO) na v1.
- **Protocolo** (`protNFe`/`protCTe`): presença em XML de terceiros (ausência = AVISO "XML sem protocolo de autorização"), `chNFe` = chave do documento, `digVal` = DigestValue da assinatura do documento, `cStat` de autorização (100/150 etc.), `dhRecbto` ≥ `dhEmi`. Se o protocolo tiver assinatura da SEFAZ, verificá-la.
- Documento ainda não assinado (caso de pré-transmissão): INFO "documento não assinado", sem erro.

## 8. Base de schemas, tabelas e atualização

Sem servidor, sem hospedagem: a empresa não usa GitHub e o app não depende de infraestrutura. Validação e atualização são 100% locais.

**O que vem com o app (muda só com nova versão do app):**
- Schemas dos PLs vigentes na data do build (base embutida, garante funcionamento logo após instalar).
- **Catálogo de PLs** (`catalogo_pl.json`): para cada PL conhecido — documento, layout, identificação do PL (nome do zip e/ou versão declarada nos XSDs), NT de origem, **vigência (início/fim)**, XSD raiz por tipo de mensagem, e hash SHA-256 dos XSDs quando conhecido.
- Tabelas: UF/cUF, municípios IBGE, CFOP, NCM vigente, países (BACEN). Fontes: IBGE, anexos do MOC, tabela NCM da Receita.
- Certificados das AC Raiz ICP-Brasil vigentes (v5, v10, v11 e as que vierem).
- Regras (código).

**Atualização de schemas (drop-in do zip oficial):**
- Pasta de pacotes: `<pasta do executável>\pacotes\` (botão "Abrir pasta de pacotes"). Também aceita arrastar o zip para a janela, que o copia para essa pasta.
- O usuário baixa o `PL_...zip` do Portal Nacional da NF-e ou do Portal do CT-e pelo navegador e coloca na pasta, sem alterar.
- Ao abrir o app ou em "Recarregar base", cada zip novo é importado:
  1. **Inspeção segura**: só aceita `.xsd` (ignora documentação, recusa executáveis), bloqueia path traversal e zip bomb (limite de tamanho descompactado).
  2. **Identificação**: documento, layout e versão do PL a partir do nome do zip e do conteúdo dos XSDs (atributos de versão / comentários de versão).
  3. **Compilação**: compila os XSDs raiz com lxml com acesso à rede desabilitado (resolver local, `no_network=True`); falha = pacote rejeitado com mensagem clara.
  4. **Vigência**: se o PL está no catálogo (por identificação e, quando houver, hash), aplica a vigência do catálogo. Se não está, o app pergunta "a partir de quando este pacote vale?" (sugestão: data de hoje) e o pacote fica marcado **"vigência não confirmada"** — essa marca aparece em todo relatório que o usar. Quando uma versão futura do app trouxer o PL no catálogo, a vigência confirmada substitui a informada.
- Pacotes importados ficam extraídos em `<pasta do executável>\base\<PL>\`; o zip original permanece na pasta de pacotes. Pacote pode ser desativado/removido pela interface ("Gerenciar base").
- Precedência quando dois pacotes cobrem a mesma data: o de vigência confirmada vence; entre iguais, o mais recente.
- Levar para outras máquinas = copiar o zip para a pasta de pacotes de cada uma. Opcional: configurar uma pasta de rede adicional que o app também lê (somente leitura).
- Integridade: confia-se na origem oficial (portal gov.br baixado pelo usuário); quando o hash do PL estiver no catálogo, divergência = AVISO "conteúdo difere do PL oficial conhecido".
- Os XSDs oficiais são públicos; a base embutida os redistribui sem alteração.

## 9. Interface (proposta)

Janela única:

```
┌──────────────────────────────────────────────────────────────────────┐
│ [Abrir arquivo] [Abrir pasta]  [Exportar relatório]   Base: 2026.12.1 ⟳ │
├───────────────────────┬──────────────────────────────────────────────┤
│ Arquivos (arraste aqui)│ NF-e 55 · 3526...0012 · Emit: ACME LTDA     │
│ ✖ 3526...0012.xml  3  │ Layout 4.00 · PL_009_V4_2026_xx · Regras 1.4 │
│ ⚠ fornecedorX.xml   1 │ Provável retorno SEFAZ: 564 – ...            │
│ ✔ cte_4521.xml       │──────────────────────────────────────────────│
│                       │ ✖ [REGRA 564] Total vProd difere da soma ... │
│                       │ ✖ [XSD] Elemento 'xPed' tamanho máx 15 ...   │
│                       │ ⚠ [ASSINATURA] Certificado vencido em ...   │
│                       │──────────────────────────────────────────────│
│                       │ Detalhe: caminho, linha, fonte, valores      │
│                       │ Trecho do XML com a linha destacada          │
└───────────────────────┴──────────────────────────────────────────────┘
```

- Arrastar e soltar arquivos/pastas.
- Filtro por severidade e camada; copiar achado; abrir trecho do XML.
- Indicador da base instalada e aviso quando houver atualização.
- **Lote**: pasta com opção "incluir subpastas"; validação em thread de fundo com barra de progresso e cancelamento, paralelismo por processo (um arquivo por worker). Meta: < 1 s por arquivo típico; a interface nunca congela.
- **Relatório exportado**: achados + trechos do XML das linhas apontadas (não o XML inteiro). Sem anonimização na v1.

## 10. Testes

- pytest para núcleo, regras e base; GUI com teste mínimo (smoke) via pytest-qt.
- Cada regra: ao menos um XML que dispara e um que não dispara.
- Corpus de XMLs de teste **sintéticos ou anonimizados** (script de anonimização em `tools/`); XML real de cliente nunca vai para o repositório. Assinaturas de teste com certificado autoassinado gerado nos testes.
- Teste de regressão: XMLs válidos de referência (autorizados) não podem gerar ERRO.

## 11. Distribuição

- **Portátil, sem instalação**: distribuído como uma pasta compactada em ZIP; basta extrair em qualquer lugar (pasta local, pendrive, compartilhamento) e rodar `ValidadorXMLFiscal.exe`. Sem instalador, sem admin, sem registro do Windows.
- Empacotamento com PyInstaller em modo **onedir** (exe + pasta `_internal`): inicia rápido e gera menos falso positivo de antivírus que o modo onefile, que extrai tudo para uma pasta temporária a cada execução. Se for exigido um único `.exe`, avaliar Nuitka onefile.
- Tudo que o app grava fica **ao lado do executável**:
  ```
  ValidadorXMLFiscal\
    ValidadorXMLFiscal.exe
    _internal\        # runtime + base embutida (somente leitura)
    pacotes\          # zips de PL colocados pelo usuário
    base\             # PLs importados (extraídos)
    config.ini        # preferências (pasta de rede adicional, filtros, última pasta)
    logs\
  ```
- Se a pasta do executável não for gravável (ex.: compartilhamento somente leitura, `Program Files`), o app avisa e usa `%LOCALAPPDATA%\ValidadorXMLFiscal\` como alternativa, indicando no "Sobre" qual pasta de dados está em uso.
- Atualizar o app = substituir o exe e `_internal\`; `pacotes\`, `base\` e `config.ini` são preservados.
- Versão do app e da base visíveis em "Sobre".

## 12. Fase 2 (fora da v1, mas o design não pode impedir)

- Consulta online de situação na SEFAZ com certificado A1 (do Windows Certificate Store ou .pfx), por UF/ambiente.
- CT-e OS, MDF-e, eventos.
- Atualização automática do app e/ou distribuição central de pacotes (servidor interno), se a empresa passar a ter infraestrutura para isso.

## 13. Decisões tomadas pelo designer (para revisão do usuário)

- Nome do projeto/pasta: `validador-xml-fiscal`.
- CLI além da GUI, sobre o mesmo núcleo.
- Atualização de schemas por drop-in do zip oficial na pasta de pacotes; vigência vinda do catálogo embutido ou informada pelo usuário com marca "vigência não confirmada".
- Vigência = data nacional de produção da NT/PL; usuário pode forçar pacote manualmente.
- Falha de cadeia ICP-Brasil = AVISO na v1.
- Validador reporta todas as rejeições e destaca a provável primeira da SEFAZ.
- Relatório em HTML, PDF (impressão do HTML via Qt) e JSON (CLI).

## 14. Deixado para o construtor

- Estrutura interna exata dos módulos e nomes de classes.
- Biblioteca de verificação XMLDSig (`signxml` × implementação própria sobre `lxml` + `cryptography`), desde que suporte C14N 1.0 e SHA1/SHA256.
- Formato interno das tabelas (CSV × SQLite).
- Detalhes visuais da interface dentro da proposta da seção 9.

## 15. Conjunto inicial de regras da v1

Proposta do designer (usuário delegou a escolha). Códigos a **confirmar no MOC/NT durante a transcrição**; os marcados com * são os de menor certeza. Regra cujo código não se confirmar entra como AVISO sem código.

| Tema | Rejeições |
|---|---|
| Schema | 225 (falha de schema — camada XSD inteira) |
| Chave | 236 (DV inválido), 502 (Id ≠ campos da chave) |
| Assinatura | 297 (digest/assinatura difere), 298 (padrão da assinatura) |
| Emitente/destinatário | 207 (CNPJ emitente), 209 (IE emitente), 208/237 (CNPJ/CPF destinatário) |
| Município/UF | 272, 273 (cMun do emitente: DV e UF) |
| Totais | 564 (vProd), 531/532 (BC/vICMS), 610 (vNF) |
| Itens | 629 (vProd ≠ qCom × vUnCom), 528 (vICMS ≠ BC × alíquota) |
| CFOP/operação | 518/519* (CFOP entrada/saída × tpNF), 696 (não contribuinte × consumidor final), 694 (DIFAL ausente) |
| NCM | 778 (NCM inexistente) |
| Datas | 703 (dhEmi posterior ao recebimento), 228* (emissão muito atrasada) |
| NFC-e | 464 (hash do QR Code), 395* (URL de consulta da UF) |
| IBS/CBS/IS | regras de presença e totais da NT 2025.002 vigente, códigos conforme a própria NT |
| CT-e 4.00 | equivalentes de chave, assinatura, totais e tomador conforme MOC CT-e 4.00 |

Mais as verificações sem código de rejeição (camadas LEITURA, DETECCAO, PROTOCOLO, cadeia ICP-Brasil) descritas nas seções 7.1 e 7.4.

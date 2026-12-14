# Validador XML Fiscal

Ferramenta de diagnóstico de XMLs fiscais eletrônicos (NF-e, NFC-e e CT-e) para quem dá suporte a clientes de uma softwarehouse. Aponta **o que está errado, onde e por quê**, com o código de rejeição da SEFAZ quando a regra o define e a fonte oficial (XSD, NT ou MOC).

Casos de uso:

- **Rejeição na transmissão:** o XML foi rejeitado (ou vai ser) e é preciso descobrir a causa.
- **Importação de XML de terceiros:** o ERP do cliente não importa o XML de um fornecedor ou um CT-e.

Tudo roda **offline**: o app nunca acessa a internet. Os schemas novos entram pelo zip oficial do portal, baixado e colocado numa pasta.

> **Status:** núcleo, linha de comando, verificação offline de assinatura/certificado/protocolo, interface gráfica com DANFE da NF-e (e espelho da NFC-e) ligado ao XML, relatório HTML/PDF e executável portátil prontos. Regras de negócio da NF-e/NFC-e (inclusive IBS/CBS e NCM) cobrem 492 dos 971 códigos de rejeição (ver abaixo). Ainda **não** existem: regras do CT-e, validação de IE por UF e a visualização de CT-e; o leiaute do DANFE da NT 2026.010 (Reforma Tributária) está previsto. Não há verificação de revogação (CRL/OCSP: exigiria rede). Veja o [design](docs/superpowers/specs/2026-12-12-validador-xml-fiscal-design.md) e os planos em `docs/superpowers/plans/`.

## O que valida hoje

Para cada arquivo, o pipeline executa:

1. **Leitura:** arquivo vazio, BOM, encoding declarado × real, XML mal formado (com linha), DOCTYPE/entidades.
2. **Detecção:** `NFe`, `nfeProc`, `enviNFe` (1 nota), `CTe`, `cteProc`; modelo, layout, `dhEmi`, chave. Só layout 4.00.
3. **Seleção do pacote de schemas** vigente na data de emissão (`dhEmi`).
4. **XSD oficial**, com mensagens em português (código 225).
5. **Regras de negócio** (as que têm código só entram com fonte e teste):

| Regra | Código | Verifica |
|---|---|---|
| `NFE-CHAVE-DV` | 236 | DV da chave de acesso e coerência com `cDV` |
| `NFE-CHAVE-CAMPOS` | 502 | chave × cUF, AAMM, CNPJ/CPF, modelo, série, nNF, tpEmis, cNF |
| `NFE-EMIT-CNPJ` | 207 | CNPJ do emitente (numérico e **alfanumérico**) |
| `NFE-TOT-VPROD` | 564 | `vProd` do total × soma dos itens |
| `NFE-TOT-VNF` | 610 | `vNF` × cálculo dos totais |
| `NFE-ITEM-VPROD` | 629 | `vProd` do item × `qCom × vUnCom` (tolerância 0,01) |
| `NFE-EMIT-CMUN-UF` | 273 | município do emitente pertence à UF |
| `NFE-CFOP-TPNF` | — (aviso) | CFOP de entrada/saída × `tpNF` |
| `NFE-EMIT-CMUN-EXISTE` | — (aviso) | município existe na tabela do IBGE |

### Assinatura, certificado e protocolo (offline)

| Verificação | Resultado |
|---|---|
| Digest do `infNFe`/`infCte` e `SignatureValue` não conferem (XML alterado depois de assinado) | ERRO **297** (código a confirmar no MOC) |
| Estrutura/algoritmo fora do padrão, `Reference` errada, assinatura duplicada ou fora do lugar | ERRO **298** (código a confirmar no MOC) |
| Certificado fora da validade **na data de emissão**, titular diferente do emitente, cadeia ICP-Brasil não validada | AVISO, sem código |
| `protNFe`/`protCTe` de outra nota, `digVal` ≠ digest da assinatura, sem protocolo no `*Proc` | ERRO, sem código |
| `cStat` não autorizado, `nProt` inválido, `dhRecbto` anterior à emissão, XML assinado sem protocolo | AVISO, sem código |
| Documento sem assinatura | INFO (caso de pré-transmissão) |

O certificado A1 do usuário **não é usado**: a verificação usa a chave pública que vem no próprio XML e as ACs da ICP-Brasil embutidas em `base_embutida/certificados/icp-brasil/`.

Notas com ICMS desonerado ou serviços (ISSQN) geram **aviso** em vez de 564/610, porque a regra não é conclusiva nesses casos. Regras sem código confirmado no MOC nunca recebem código de rejeição.

### Rejeições da NF-e/NFC-e (regras de negócio)

O catálogo `base_embutida/rejeicoes/nfe.json` reúne **971 códigos** extraídos do MOC 7.0 (Anexo I) e das NTs 2025.001, 2025.002 (RTC), 2026.002, 2026.007 e 2026.008. O aplicativo implementa **492** deles, offline, com a fonte de cada regra no relatório. Veja o estado atual com:

```
python -m validador.cli cobertura                      # totais
python -m validador.cli cobertura --listar pendente    # códigos ainda sem regra
```

- **Fora do escopo (277):** dependem de consulta à SEFAZ ou ao cadastro (situação do emitente, duplicidade, prazos, eventos, serviços de lote).
- **Pendentes offline (202):** faltam tabelas que o programa ainda não embute (CFOP com indicadores, CEST, cBenef por UF, ANP/combustíveis monofásicos, Imposto Seletivo, países, algoritmos de IE por UF), o texto da regra está truncado no PDF oficial, ou a regra é opcional por UF sem parâmetro conhecido. Regra que depende de tabela ausente não emite achado.
- **Reforma Tributária (IBS/CBS/IS):** cobertos cálculos de itens e totais, CST × cClassTrib, crédito presumido (inclusive ZFM), monofásico, tributo regular, compra governamental, DF-e referenciado e valor líquido (NT 2026.008). Faltam as regras do Imposto Seletivo e as que dependem das tabelas de combustíveis (ainda não publicadas).
- **Regras “opcionais a critério da UF”** são aplicadas como erro; a mensagem traz a fonte para conferência.
- A coluna `classe` do catálogo (offline/online/serviço) é uma heurística por palavra-chave e precisa de revisão humana. Levantamento completo: `docs/superpowers/specs/2026-12-12-rejeicoes-moc7-levantamento.md`.

## Instalação (desenvolvimento)

Requer Python 3.12+.

```powershell
python -m venv .venv
.venv\Scripts\pip install -e .[dev]
```

## Uso

```powershell
# um arquivo
.venv\Scripts\validador validar nota.xml

# uma pasta (com subpastas) e saída em JSON
.venv\Scripts\validador validar C:\xmls --recursivo --formato json

# pacotes de schemas instalados
.venv\Scripts\validador base
```

Código de saída: `0` sem erros, `1` com algum erro, `2` erro de uso. Cada achado informa severidade (`ERRO`/`AVISO`/`INFO`), camada, código de rejeição (se houver), mensagem, caminho no XML, linha e fonte. O relatório mostra também o pacote de schemas e a versão das regras usados.

## Interface gráfica

`validador-gui` (ou o executável portátil) abre a janela principal:

- **Abrir** arquivo(s) ou pasta (inclui subpastas, configurável) ou **arrastar e soltar** XMLs/pastas na janela. A validação roda em segundo plano, com barra de progresso e botão **Cancelar**; abrir outra pasta cancela o lote anterior.
- Lista de arquivos à esquerda (✖ erro, ⚠ aviso, ✔ ok); à direita o resumo (tipo, chave, emitente, pacote de schemas, "provável retorno SEFAZ"), a tabela de achados com **filtros** por severidade e camada, e o detalhe com o **trecho do XML** e a linha destacada.
- Ao abrir, a janela avisa de uma vez o que deu errado na inicialização (preferências ilegíveis, zips que não importaram) e, vazia, explica o que fazer e mostra a situação da base. Arquivos soltos que não são XML nem zip são ignorados com aviso, sem apagar os resultados na tela. Os controles têm nome acessível e ordem de Tab; os estados usam ícones desenhados (não dependem da fonte).
- **DANFE e XML** (aba ao lado de Achados): para NF-e modelo 55 desenha o DANFE retrato (leiaute do MOC 7.0, Anexo II: canhoto, emitente, código de barras, destinatário, cálculo do imposto, transportador, produtos em várias folhas, ISSQN e dados adicionais) ao lado do XML formatado. Passar o mouse num valor do DANFE mostra a tag de origem e a destaca no XML; passar o mouse numa tag destaca o quadro no DANFE; um achado selecionado aparece destacado nos dois lados (ou o grupo pai, se o campo estiver ausente). Clicar num campo ou grupo (no DANFE ou no XML) fixa o destaque em azul (dá para fixar vários); clicar de novo solta aquele; Esc ou o botão "Limpar fixações" soltam todos. Ctrl+roda dá zoom. Notas em homologação ganham a marca "SEM VALOR FISCAL" e notas sem protocolo, "SEM AUTORIZAÇÃO DE USO". É um auxiliar de conferência, não o documento fiscal. NFC-e continua com o espelho em tabelas; CT-e ainda não tem visualização. Tudo é montado em memória, nada é gravado em disco.
- **Exportar relatório** em HTML ou PDF (todos os arquivos do lote).
- **Gerenciar base**: lista os pacotes de schemas, permite desativar um pacote e abrir a pasta `pacotes\`. Arrastar o zip oficial de uma PL para a janela copia para `pacotes\` e importa (pergunta a vigência se o catálogo não a conhece). **Recarregar base** importa zips colocados manualmente.

## Distribuição portátil

Gere com `powershell -File tools\build_exe.ps1` (PyInstaller onedir; produz `dist\ValidadorXMLFiscal-<versão>.zip`). Para usar: extraia o ZIP em qualquer pasta e execute `ValidadorXMLFiscal.exe`. Ao lado do executável ficam `pacotes\` (zips oficiais), `base\` (pacotes importados), `logs\` e `config.ini`. Se a pasta não for gravável, os dados vão para `%LOCALAPPDATA%\ValidadorXMLFiscal` (a janela avisa). Para atualizar o aplicativo preservando os dados, extraia a nova versão por cima, mantendo `pacotes\`, `base\` e `config.ini`. `ValidadorXMLFiscal.exe --selftest` valida uma nota sintética e confere a base embutida (código 0 = ok).

## Base de schemas

- A base embutida (`base_embutida/`) traz os PLs oficiais de NF-e (010h e 010i) e CT-e 4.00 (NT 2026.004 RTC), o catálogo de PLs, as tabelas de UF e municípios (IBGE) e funciona logo após clonar.
- Para atualizar: baixe o `PL_...zip` no Portal Nacional da NF-e / Portal do CT-e e coloque na pasta `pacotes/` (em desenvolvimento, `dados_dev/pacotes/`). Na próxima execução o app importa o zip: aceita só `.xsd`, recusa caminhos suspeitos, executáveis, zips corrompidos e referências a endereços externos, e compila os schemas antes de usá-los.
- **Vigência:** vem do catálogo embutido. Pacotes que não estão no catálogo, ou que estão com vigência provisória, aparecem como **"vigência não confirmada"** em todo relatório que os usa.
- Os PLs recentes de NF-e não trazem `procNFe_v4.00.xsd` e `enviNFe_v4.00.xsd`; esses dois arquivos oficiais foram copiados do PL 9p.

### Ferramentas do mantenedor

```powershell
# regenera a tabela de municípios (IBGE; a única etapa que usa a internet)
python tools/atualizar_tabelas.py

# embute um PL oficial na base e atualiza o catálogo
python tools/embutir_pl.py <PL.zip> --vigencia AAAA-MM-DD --nt "NT 20xx.xxx vX" [--complemento <PL9p.zip>] [--provisoria]
```

## Testes

```powershell
.venv\Scripts\pytest -q
```

Os testes usam XMLs sintéticos gerados por `tests/fabrica.py` (nenhum dado real de cliente) e, na integração, os XSDs oficiais embutidos. Nenhum XML autorizado ou assinado de verdade foi usado até agora.

## Privacidade

XMLs fiscais contêm dados pessoais e comerciais. O app não envia nada para fora da máquina, e nenhum XML real de cliente deve ser commitado neste repositório (a pasta `dados_dev/` fica no `.gitignore`).

## Estrutura

```
src/validador/
  core/     leitura, detecção, XSD, dígitos verificadores, modelo de achados
  base/     pacotes de schemas, catálogo, importação de zip, tabelas
  regras/   motor de regras e regras da NF-e
  validador.py  orquestrador do pipeline
  cli.py        linha de comando
base_embutida/  schemas oficiais, catálogo de PLs, tabelas
tools/          scripts do mantenedor
tests/          testes
docs/           design e planos
```

## Licença

[MIT](LICENSE)

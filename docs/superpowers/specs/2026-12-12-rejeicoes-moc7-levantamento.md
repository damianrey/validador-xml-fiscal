# Levantamento de rejeições — MOC 7.0 Anexo I (cópia Confaz, 09/12/2020)

Gerado por `tools/levantar_rejeicoes.py`. **Fonte desatualizada**: não inclui rejeições criadas por NTs posteriores a dez/2020 (ex.: Reforma Tributária). A coluna *Offline?* é heurística (palavras-chave) e precisa de revisão humana.

- Códigos distintos no apêndice: 585; com regra em tabela: 451; união: 590
- Candidatas a verificação offline (heurística): 346
- Já implementadas: 10 (207, 225, 236, 273, 297, 298, 502, 564, 610, 629)

| Cód | Mensagem | Modelo | Campo | Aplic. | Offline? | Impl. |
|---|---|---|---|---|---|---|
| 142 | Ambiente de Contingência EPEC bloqueado para o Emitente  | - | - | - | ? |  |
| 201 | Número máximo de numeração a inutilizar ultrapassou o limite  | - | - | - | ? |  |
| 203 | Emissor não habilitado para emissão da NF-e | 55 | 1C17-34 | Obrig. | não |  |
| 204 | Duplicidade de NF-e [nRec:999999999999999] Observação: Na resposta assíncrona, concatenar na mensagem de erro  | 55/65 | 2B08-20 | Obrig. | não |  |
| 205 | NF-e está denegada na base de dados da SEFAZ [nRec:999999999999999] Observação: Na resposta assíncrona, a SEFA | 55/65 | 2B08-40 | Obrig. | não |  |
| 206 | NF-e já está inutilizada na Base de Dados da SEFAZ | 55/65 | 3B08-100 | Obrig. | não |  |
| 207 | CNPJ do emitente inválido | 55/65 | C02-10 | Obrig. | sim | xml_cnpj |
| 208 | CNPJ do destinatário inválido | 55/65 | E02-10 | Obrig. | sim |  |
| 209 | IE do emitente inválida | 55/65 | C17-20 | Obrig. | não |  |
| 210 | IE do destinatário inválida | 55 | E17-50 | Obrig. | não |  |
| 211 | IE do substituto inválida | 55 | C18-30 | Obrig. | sim |  |
| 212 | Data de emissão NF-e posterior a data de recebimento  | - | - | - | ? |  |
| 213 | CNPJ-Base do Emitente difere do CNPJ-Base do Certificado Digital  | - | - | - | ? |  |
| 214 | Tamanho da mensagem excedeu o limite estabelecido  | - | - | - | ? |  |
| 215 | Falha no schema XML  | - | - | - | ? |  |
| 217 | NF-e não consta na base de dados da SEFAZ  | - | - | - | ? |  |
| 218 | NF-e já está cancelada na base de dados da SEFAZ [nRec:999999999999999] Observação: Na resposta assíncrona, a  | 55/65 | 2B08-30 | Obrig. | não |  |
| 219 | Circulação da NF-e verificada  | - | - | - | ? |  |
| 220 | Destinatário com identificação igual à identificação do emitente | 65 | E02-20 | Obrig. | sim |  |
| 221 | Confirmado o recebimento da NF-e pelo destinatário  | - | - | - | ? |  |
| 222 | Protocolo de Autorização de Uso difere do cadastrado  | - | - | - | ? |  |
| 223 | CNPJ/CPF do transmissor do lote difere do CNPJ/CPF do transmissor da consulta  | - | - | - | ? |  |
| 224 | A faixa inicial é maior que a faixa final  | - | - | - | ? |  |
| 225 | Falha no Schema XML do lote de NFe  | - | - | - | ? | xsd |
| 226 | Código da UF do Emitente diverge da UF autorizadora | 55/65 | B02-10 | Obrig. | não |  |
| 227 | CPF do Emitente difere do CPF do Certificado Digital  | - | - | - | ? |  |
| 228 | Data de Emissão muito atrasada | 55 | B09-20 | Obrig. | não |  |
| 229 | IE do emitente não informada | 55/65 | C17-10 | Obrig. | não |  |
| 230 | IE do emitente não cadastrada | 55, 55/65 | 1C17-10, 1C17-50 | Obrig. | não |  |
| 231 | IE do emitente não vinculada ao CNPJ | 55/65 | 1C17-20 | Obrig. | não |  |
| 232 | IE do destinatário não informada | 55 | 5E17-50 | Obrig. | não |  |
| 233 | IE do destinatário não cadastrada | 55 | 5E17-10 | Obrig. | não |  |
| 234 | IE do destinatário não vinculada ao CNPJ | 55 | 5E17-20 | Obrig. | não |  |
| 235 | Inscrição SUFRAMA inválida | 55 | E18-20 | Obrig. | sim |  |
| 236 | Chave de Acesso com dígito verificador inválido  | - | - | - | ? | chave |
| 237 | CPF do destinatário inválido | 55/65 | E03-10 | Obrig. | sim |  |
| 239 | Versão do arquivo XML não suportada (NT 2108.004)  | - | - | - | ? |  |
| 240 | Irregularidade Fiscal do Emitente  | - | - | - | ? |  |
| 241 | Um número da faixa já foi utilizado  | - | - | - | ? |  |
| 243 | XML Mal Formado  | - | - | - | ? |  |
| 244 | Processo de Emissão pelo Contribuinte incompatível com a Série da NF | 55/65 | B26-10 | Obrig. | sim |  |
| 245 | CNPJ Emitente não cadastrado | 55/65 | 1C17-60 | Facul. | não |  |
| 246 | CNPJ Destinatário não cadastrado | 55 | 5E17-70 | Facul. | não |  |
| 247 | Sigla da UF do Emitente diverge da UF autorizadora | 55/65 | C12-10 | Obrig. | não |  |
| 248 | UF do Recibo diverge da UF autorizadora  | - | - | - | ? |  |
| 249 | UF da Chave de Acesso diverge da UF autorizadora  | - | - | - | ? |  |
| 250 | UF diverge da UF autorizadora  | - | - | - | ? |  |
| 251 | UF/Município destinatário não pertence a SUFRAMA | 55 | E18-30 | Obrig. | sim |  |
| 252 | Ambiente informado diverge do Ambiente de recebimento | 55/65 | B24-10 | Obrig. | não |  |
| 253 | Digito Verificador da chave de acesso composta inválida | 55/65 | B23-10 | Obrig. | sim |  |
| 254 | NF-e complementar não possui NF referenciada | 55 | B25-30 | Obrig. | sim |  |
| 255 | NF-e complementar possui mais de uma NF referenciada | 55 | B25-40 | Obrig. | sim |  |
| 256 | Uma NF-e da faixa já está inutilizada na Base de dados da SEFAZ  | - | - | - | ? |  |
| 257 | Solicitante não habilitado para emissão da NF-e  | - | - | - | ? |  |
| 258 | CNPJ da consulta inválido  | - | - | - | ? |  |
| 259 | CNPJ da consulta não cadastrado como contribuinte na UF  | - | - | - | ? |  |
| 260 | IE da consulta inválida  | - | - | - | ? |  |
| 261 | IE da consulta não cadastrada como contribuinte na UF  | - | - | - | ? |  |
| 262 | UF não fornece consulta por CPF  | - | - | - | ? |  |
| 263 | CPF da consulta inválido  | - | - | - | ? |  |
| 264 | CPF da consulta não cadastrado como contribuinte na UF  | - | - | - | ? |  |
| 265 | Sigla da UF da consulta difere da UF do Web Service  | - | - | - | ? |  |
| 266 | Série utilizada não permitida no Web Service  | - | - | - | ? |  |
| 267 | Chave de Acesso referenciada inexistente [nRef: xxx] | 55 | 3BA02-10 | Facul. | sim |  |
| 268 | NF Complementar referencia uma outra NF-e Complementar | 55 | 3BA02-20 | Facul. | sim |  |
| 269 | CNPJ/CPF Emitente da NF Complementar difere do CNPJ/CPF da NF Referenciada | 55 | B25-50 | Obrig. | sim |  |
| 270 | Código Município do Fato Gerador de ICMS inexistente | 55/65 | B12-10 | Obrig. | sim |  |
| 271 | Código Município do Fato Gerador: difere da UF do emitente | 55/65 | B12-20 | Obrig. | sim |  |
| 272 | Código Município do Emitente inexistente | 55/65 | C10-10 | Obrig. | sim |  |
| 273 | Código Município do Emitente: difere da UF do emitente | 55/65 | C10-20 | Obrig. | sim | municipio |
| 274 | Código Município do Destinatário inexistente | 55/65 | E10-10 | Obrig. | sim |  |
| 275 | Código Município do Destinatário: difere da UF do Destinatário | 55/65 | E10-20 | Obrig. | sim |  |
| 276 | Código Município do Local de Retirada inexistente | 55/65 | F07-20 | Obrig. | sim |  |
| 277 | Código Município do Local de Retirada: difere da UF do Local de Retirada | 55/65 | F07-30 | Obrig. | sim |  |
| 278 | Código Município do Local de Entrega inexistente | 55/65 | G07-20 | Obrig. | sim |  |
| 279 | Código Município do Local de Entrega: difere da UF do Local de Entrega | 55/65 | G07-30 | Obrig. | sim |  |
| 280 | Certificado Transmissor inválido  | - | - | - | ? |  |
| 281 | Certificado Transmissor Data Validade  | - | - | - | ? |  |
| 282 | Certificado Transmissor sem CNPJ/CPF  | - | - | - | ? |  |
| 283 | Certificado Transmissor - erro Cadeia de Certificação  | - | - | - | ? |  |
| 284 | Certificado Transmissor revogado  | - | - | - | ? |  |
| 285 | Certificado Transmissor difere ICP-Brasil  | - | - | - | ? |  |
| 286 | Certificado Transmissor erro no acesso a LCR  | - | - | - | ? |  |
| 287 | Código Município do Fato Gerador de ISSQN inexistente [nItem:nnn] | 55/65 | U05-10 | Obrig. | sim |  |
| 288 | Código Município do Fato Gerador do Transporte inexistente | 55 | X17-10 | Obrig. | sim |  |
| 289 | Código da UF informada diverge da UF solicitada  | - | - | - | ? |  |
| 290 | Certificado Assinatura inválido  | - | - | - | ? |  |
| 291 | Certificado Assinatura Data Validade  | - | - | - | ? |  |
| 292 | Certificado de Assinatura sem CNPJ/CPF  | - | - | - | ? |  |
| 293 | Certificado Assinatura - erro Cadeia de Certificação  | - | - | - | ? |  |
| 294 | Certificado Assinatura revogado  | - | - | - | ? |  |
| 295 | Certificado Assinatura difere ICP-Brasil  | - | - | - | ? |  |
| 296 | Certificado Assinatura erro no acesso a LCR  | - | - | - | ? |  |
| 297 | Assinatura difere do calculado  | - | - | - | ? | assinatura |
| 298 | Assinatura difere do padrão do Sistema  | - | - | - | ? | assinatura |
| 301 | Uso Denegado: Irregularidade fiscal do emitente | 55/65 | 1C17-40 | Obrig. | não |  |
| 302 | Uso Denegado: Irregularidade fiscal do destinatário | 55 | 5E17-40 | Obrig. | não |  |
| 303 | Uso Denegado: Destinatário não habilitado a operar na UF | 55 | 5E17-60 | Obrig. | não |  |
| 304 | Pedido de Cancelamento para NF-e com evento da Suframa  | - | - | - | ? |  |
| 305 | Destinatário bloqueado na UF | 55 | 5E17-43, 5E17-63 | Obrig. | sim |  |
| 306 | IE do destinatário não está ativa na UF | 55 | 5E17-46 | Obrig. | não |  |
| 315 | Data de Emissão anterior ao início da autorização de Nota Fiscal na UF | 55, 65 | B09-30, B09-50 | Obrig. | não |  |
| 316 | Chave de Acesso referenciada com a mesma Chave de Acesso da Nota Fiscal atual [nOcor:nnn] | 55 | BA02-50 | Obrig. | sim |  |
| 317 | NF modelo 1 referenciada com data de emissão inválida [nOcor:nnn] | 55 | BA05-10 | Facul. | sim |  |
| 318 | Contranota de Produtor sem Nota Fiscal referenciada | 55 | BA10-20 | Facul. | sim |  |
| 319 | Contranota de Produtor não pode referenciar somente Nota Fiscal de entrada | 55 | BA10-30 | Facul. | sim |  |
| 320 | Contranota de Produtor referencia somente NF de outro emitente | 55 | BA10-40 | Facul. | sim |  |
| 321 | NF-e de devolução de mercadoria não possui documento fiscal referenciado | 55 | B25-70 | Obrig. | sim |  |
| 322 | NF de produtor referenciada com data de emissão inválida [nOcor:nnn] | 55 | BA12-10 | Facul. | sim |  |
| 323 | CNPJ autorizado para download inválido | 55/65 | GA02-10 | Obrig. | não |  |
| 324 | CNPJ do destinatário já autorizado para download | 55/65 | GA02-20 | Obirg. | não |  |
| 325 | CPF autorizado para download inválido | 55/65 | GA03-10 | Obrig. | não |  |
| 326 | CPF do destinatário já autorizado para download | 55/65 | GA03-20 | Obrig. | não |  |
| 327 | CFOP inválido para Nota Fiscal com finalidade de devolução de mercadoria[nItem:nnn] | 55 | I08-140 | Obrig. | sim |  |
| 328 | CFOP de devolução de mercadoria para NF-e que não tem finalidade de devolução de mercadoria [nItem:nnn] | 55 | I08-144 | Obrig. | sim |  |
| 329 | Número da DI /DSI inválido | 55 | I19-10 | Obrig. | sim |  |
| 330 | Informar o Valor da AFRMM na importação por via marítima | 55 | I23b-10 | Obrig. | sim |  |
| 331 | Informar o CNPJ do adquirente ou do encomendante nesta forma de importação | 55 | I23d-10 | Obrig. | sim |  |
| 332 | CNPJ do adquirente ou do encomendante da importação inválido | 55 | I23d-20 | Obrig. | sim |  |
| 333 | Informar a UF do adquirente ou do encomendante nesta forma de importação | 55 | I23e-10 | Obrig. | sim |  |
| 334 | Número do processo de drawback não informado na importação | 55 | I29a-10 | Obrig. | sim |  |
| 335 | Número do processo de drawback na importação inválido | 55 | I29a-20 | Obrig. | sim |  |
| 336 | Informado o grupo de exportação no item em operação que não é com exterior [nItem: nnn] | 55/65 | I50-10 | Obrig. | sim |  |
| 337 | NFC-e para emitente pessoa física | 65 | C02a-04 | Obrig. | sim |  |
| 338 | Número do processo de drawback não informado na exportação | 55 | I51-10 | Obrig. | sim |  |
| 339 | Número do processo de drawback na exportação inválido | 55 | I51-20 | Obrig. | sim |  |
| 340 | Não informado o grupo de exportação indireta no item | 55 | I52-10 | Facul. | sim |  |
| 341 | Número do registro de exportação inválido | 55 | I53-10 | Obrig. | sim |  |
| 342 | Chave de Acesso informada na Exportação Indireta com DV inválido | 55 | I54-10 | Facul. | sim |  |
| 343 | Modelo da NF-e informada na Exportação Indireta diferente de 55 | 55 | I54-20 | Facul. | sim |  |
| 344 | Duplicidade de NF-e informada na Exportação Indireta (Chave de Acesso informada mais de uma vez) | 55 | I54-30 | Facul. | não |  |
| 345 | Chave de Acesso informada na Exportação Indireta não consta como NF-e referenciada | 55 | I54-40 | Facul. | não |  |
| 346 | Somatório das quantidades informadas na Exportação Indireta não corresponde a quantidade total do item | 55 | I55-10 | Facul. | sim |  |
| 347 | Informada IE do substituto tributário em operação que não é interestadual | 55 | C18-14 | Obrig. | sim |  |
| 348 | NFC-e com grupo RECOPI | 65 | LB01-10 | Obrig. | sim |  |
| 349 | Número RECOPI não informado | 55 | LB01-20 | Facul. | não |  |
| 350 | Número RECOPI inválido | 55 | LB01-30 | Facul. | sim |  |
| 351 | Valor do ICMS da Operação no CST=51 difere do produto BC e Alíquota [nItem: 999] | 55 | N16a-10 | Facul. | sim |  |
| 352 | Valor do ICMS Diferido no CST=51 difere do produto Valor ICMS Operação e percentual diferimento [nItem: 999] | 55 | N16c-10 | Facul. | sim |  |
| 353 | Valor do ICMS no CST=51 não corresponde a diferença do ICMS operação e ICMS diferido [nItem: 999] | 55 | N17-10 | Facul. | sim |  |
| 354 | Informado grupo de devolução de tributos para NF-e que não tem finalidade de devolução de mercadoria | 55 | UA01-10 | Obrig. | sim |  |
| 355 | Informar o local de saída do Pais no caso da exportação | 55 | ZA01-10 | Obrig. | sim |  |
| 356 | Informar o local de saída do Pais somente no caso da exportação | 55 | ZA01-20 | Obrig. | sim |  |
| 357 | Chave de Acesso do grupo de Exportação Indireta inexistente [nRef: xxx] | 55 | 4I54-10 | Facul. | sim |  |
| 358 | Chave de Acesso do grupo de Exportação Indireta cancelada ou denegada [nRef: xxx] | 55 | 4I54-20 | Facul. | não |  |
| 359 | NF-e de venda a Órgão Público sem informar a Nota de Empenho | 55 | ZB02-10 | Facul. | sim |  |
| 360 | NF-e com Nota de Empenho inválida para a UF. | 55 | ZB02-20 | Facul. | sim |  |
| 361 | NF-e com Nota de Empenho inexistente na UF. | 55 | ZB02-30 | Facul. | sim |  |
| 362 | Venda de combustível sem informação do Transportador | 55 | X04-10 | Facul. | sim |  |
| 363 | IE do substituto tributário idêntica à IE do emitente ou do destinatário | 55 | C18-40 | Obrig. | sim |  |
| 364 | Total do valor da dedução do ISS difere do somatório dos itens | 55/65 | W22b-10 | Obrig. | sim |  |
| 365 | Total de outras retenções difere do somatório dos itens | 55/65 | W22c-10 | Obrig. | sim |  |
| 366 | Total do desconto incondicionado ISS difere do somatório dos itens | 55/65 | W22d-10 | Obrig. | sim |  |
| 367 | Total do desconto condicionado ISS difere do somatório dos itens | 55/65 | W22e-10 | Obrig. | sim |  |
| 368 | Total de ISS retido difere do somatório dos itens | 55/65 | W22f-10 | Obrig. | sim |  |
| 369 | Não informado o grupo avulsa na emissão pelo Fisco | 55/65 | D01-20 | Obrig. | sim |  |
| 370 | Processo de emissão pelo Fisco com Tipo de Emissão inválido | 55/65 | B26-30 | Obrig. | sim |  |
| 372 | Destinatário com identificação de estrangeiro com caracteres inválidos | 55/65 | E03a-60 | Obrig. | sim |  |
| 373 | Descrição do primeiro item diferente de NOTA FISCAL EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL [nIt | 65 | I04-10 | Obrig. | não |  |
| 374 | CFOP incompatível com o grupo de tributação [nItem:nnn] | 65 | I08-160, I08-170 | Obrig. | sim |  |
| 375 | NF-e com lançamento relativo a Cupom Fiscal referencia uma NFC-e [nItem: nnn] | 55 | I08-180 | Facul. | sim |  |
| 376 | Data do Desembaraço Aduaneiro inválida [nItem: nnn] | 55 | I23-10 | Obrig. | sim |  |
| 377 | Código de País do destinatário inexistente | 55/65 | E14-04 | Obrig. | sim |  |
| 378 | Grupo de Combustível sem a informação de Encerrante [nItem: nnn] | 65 | LA11-10 | Facul. | sim |  |
| 379 | Grupo de Encerrante na NF-e (modelo 55) para CFOP diferente de venda de combustível para consumidor final [nIt | 55 | LA11-20 | Obrig. | sim |  |
| 380 | Valor do Encerrante final não é superior ao Encerrante inicial [nItem: nnn] | 55/65 | LA16-10 | Obrig. | sim |  |
| 381 | Grupo de tributação ICMS90, informando dados do ICMS-ST [nItem:nnn] | 65 | N12-34 | Obrig. | sim |  |
| 382 | CFOP não permitido para o CST informado [nItem:nnn] | 65 | N12-40, N12-44 | Obrig. | sim |  |
| 383 | Item com CSOSN indevido [nItem: nnn] | 65 | N12a-20 | Obrig. | sim |  |
| 384 | CSOSN não permitido para a UF [nItem: nnn] | 65 | N12a-30 | Obrig. | sim |  |
| 385 | Grupo de tributação ICMSSN900, informando dados do ICMS-ST [nItem: nnn] | 65 | N12a-34 | Obrig. | sim |  |
| 386 | CFOP não permitido para o CSOSN informado [nItem: nnn] | 65 | N12a-40, N12a-44 | Obrig. | sim |  |
| 387 | Código de Enquadramento Legal do IPI inválido [nItem: nnn] | 55 | O06-10 | Obrig. | sim |  |
| 388 | Código de Situação Tributária do IPI incompatível com o Código de Enquadramento Legal do IPI [nItem: nnn] | 55 | O09-10 | Obrig. | não |  |
| 389 | Código Município ISSQN inexistente [nItem:nnn] | 55/65 | U14-10 | Obrig. | sim |  |
| 390 | Nota Fiscal com grupo de devolução de Tributos [nItem: nnn] | 65 | UA01-20 | Obrig. | sim |  |
| 391 | Não informados os dados do cartão de crédito / débito nas Formas de Pagamento da Nota Fiscal | 65 | YA04-10 | Facul. | sim |  |
| 392 | Não informados os dados da operação de pagamento por cartão de crédito / débito | 55/65 | YA05-10 | Facul. | não |  |
| 393 | NF-e com o grupo de Informações Suplementares | 55 | ZX01-10 | Obrig. | sim |  |
| 394 | Nota Fiscal sem a informação do QR-Code | 65 | ZX02-10 | Obrig. | sim |  |
| 395 | Endereço do site da UF da Consulta via QR-Code diverge do previsto | 65 | ZX02-20 | Obrig. | não |  |
| 396 | Parâmetro do QR-Code inexistente (chAcesso) | 65 | ZX02-100, ZX02-112, ZX02-224, ZX02-232,  | Obrig. | não |  |
| 397 | Parâmetro do QR-Code divergente da Nota Fiscal (chAcesso) | 65 | ZX02-228, ZX02-244, ZX02-268, ZX02-276,  | Obrig. | não |  |
| 398 | Parâmetro Versão informada no QR-Code diverge do previsto (“2”) | 65 | ZX02-236 | Obrig. | sim |  |
| 399 | Parâmetro de Identificação do destinatário no QR-Code para Nota Fiscal sem identificação do destinatário | 65 | ZX02-52 | Obrig. | sim |  |
| 400 | Parâmetro do QR-Code não está no formato hexadecimal (dhEmi) | 65 | ZX02-116, ZX02-292, ZX02-316, ZX02-64, Z | Obrig. | sim |  |
| 401 | CPF do emitente inválido | 55 | C02a-20 | Obrig. | sim |  |
| 402 | XML da área de dados com codificação diferente de UTF-8  | - | - | - | ? |  |
| 403 | O grupo de informações da NF-e avulsa é de uso exclusivo do Fisco | 55/65 | D01-10 | Obrig. | sim |  |
| 404 | Uso de prefixo de namespace não permitido  | - | - | - | ? |  |
| 407 | CPF do Emitente somente no serviço de Nota Fiscal Avulsa no site do Fisco | 55 | C02a-14 | Obrig. | sim |  |
| 408 | Evento não disponível para Autor pessoa física  | - | - | - | ? |  |
| 410 | UF informada no campo cUF não é atendida pelo WebService (NT 2018.004)  | - | - | - | ? |  |
| 417 | Total do ICMS superior ao valor limite estabelecido | 55/65 | W04-20 | Facul. | não |  |
| 418 | Total do ICMS ST superior ao valor limite estabelecido | 55/65 | W06-20 | Facul. | não |  |
| 434 | NF-e sem indicativo do intermediador (Incluída na NT 2020.006) | 55/65 | B25c-10 | Obrig. | sim |  |
| 435 | NF-e não pode ter o indicativo do intermediador (Incluída na NT 2020.006) | 55/65 | B25c-20 | Obrig. | sim |  |
| 436 | Informado 99-Outros como meio de pagamento | 65 | YA02-50 | Obrig. | sim |  |
| 437 | CNPJ da instituição de pagamento inválido) | 55/65 | YA05-20 | Obrig. | sim |  |
| 438 | Obrigatória as informações do intermediador da transação para operação por site de terceiros | 55 | YB01-10 | Obrig. | sim |  |
| 439 | Informações do intermediador da transação para operação por site de terceiros preenchido indevidamente | 55 | YB01-20 | Obrig. | sim |  |
| 440 | CNPJ do intermediador da transação inválido | 55 | YB02-10 | Obrig. | sim |  |
| 450 | Modelo da NF-e diferente de 55 | 55 | B06-30 | Facul. | não |  |
| 451 | Processo de Emissão pelo Fisco incompatível com a Série da NF | 55/65 | B26-20 | Obrig. | sim |  |
| 453 | Ano de inutilização não pode ser superior ao Ano atual  | - | - | - | ? |  |
| 454 | Ano de inutilização não pode ser inferior a 2006  | - | - | - | ? |  |
| 455 | Órgão Autor do evento diferente da UF da Chave de Acesso  | - | - | - | ? |  |
| 461 | Informado campos de percentual de GLP e/ou GLGNn e/ou GLGNi para produto diferente de GLP [nItem: 999] | 55/65 | LA03c-10 | Obrig. | sim |  |
| 462 | Código Identificador do CSC no QR-Code não cadastrado na SEFAZ | 65 | ZX02-104, ZX02-304 | Obrig. | não |  |
| 463 | Código Identificador do CSC no QR-Code foi revogado pela empresa | 65 | ZX02-108, ZX02-308 | Obrig. | não |  |
| 464 | Código de Hash no QR-Code difere do calculado | 65 | ZX02-120, ZX02-320 | Obrig. | sim |  |
| 465 | Número de Controle da FCI inexistente | 55/65 | I70-10 | Facul. | não |  |
| 466 | Evento com Tipo de Autor incompatível  | - | - | - | ? |  |
| 467 | Dados da NF-e divergentes do EPEC [tag: xxxx] | 55 | 2AB08-30 | Obrig. | sim |  |
| 468 | NF-e com Tipo Emissão = 4, sem EPEC correspondente. | 55 | 2AB08-40 | Obrig. | sim |  |
| 471 | Informado NCM=00 indevidamente (NT 2014/004) [nItem: 999] | 55/65 | I05-24 | Obrig. | não |  |
| 472 | CPF consultado difere do CPF do Certificado Digital  | - | - | - | ? |  |
| 476 | Código da UF diverge da UF da primeira NF-e do Lote | 55/65 | B02-20 | Obrig. | não |  |
| 477 | Código do órgão diverge do órgão do primeiro evento do Lote  | - | - | - | ? |  |
| 478 | Local da entrega não informado para faturamento direto de veículos novos | 55 | C18-20 | Obrig. | não |  |
| 479 | Data de Emissão anterior a data de credenciamento ou anterior a Data de Abertura do estabelecimento | 55/65 | 7B09-10 | Facul. | sim |  |
| 480 | Código Município do Emitente diverge do cadastrado na UF | 55/65 | 7C10-10 | Facul. | não |  |
| 481 | Código Regime Tributário do emitente diverge do cadastro na SEFAZ | 55/65 | 7C21-10 | Facul. | não |  |
| 482 | Código do Município do Destinatário diverge do cadastrado na UF | 55/65 | 7E10-10 | Facul. | não |  |
| 483 | Valor do desconto maior que valor do produto [nItem: nnn] | 55/65 | I17-10 | Obrig. | sim |  |
| 484 | Chave de Acesso com tipo de emissão diferente de 4 (posição 35 da Chave de Acesso)  | - | - | - | ? |  |
| 485 | Duplicidade de numeração do EPEC (Modelo, CNPJ ou CPF, Série e Número)  | - | - | - | ? |  |
| 486 | Não informado o Grupo de Autorização para UF que exige a identificação do Escritório de Contabilidade na Nota  | 55 | 7GA01-10 | Facul. | sim |  |
| 487 | Escritório de Contabilidade não cadastrado na SEFAZ | 55 | 7GA01-20 | Facul. | não |  |
| 488 | Vendas do Emitente incompatíveis com o Porte da Empresa | 55 | 8C02-10 | Facul. | sim |  |
| 489 | CNPJ informado inválido (DV ou zeros) [nItem: 999] | 55/65 | I05e-20 | Obrig. | sim |  |
| 490 | CPF informado inválido (DV ou zeros)  | - | - | - | ? |  |
| 494 | Chave de Acesso inexistente [chNFe:99999999999999999999999999999999999999999999]  | - | - | - | ? |  |
| 495 | CPF do Emitente com Série incompatível | 55 | C02a-10 | Obrig. | sim |  |
| 501 | Prazo de cancelamento superior ao previsto na Legislação  | - | - | - | ? |  |
| 502 | Erro na Chave de Acesso - Campo Id não corresponde à concatenação dos campos correspondentes | 55/65 | A03-10 | Obrig. | não | chave |
| 503 | CNPJ do emitente com Série incompatível | 55/65 | C02-30 | Obrig. | sim |  |
| 504 | Data de Entrada/Saída posterior ao permitido | 55 | B10-20 | Facul. | sim |  |
| 505 | Data de Entrada/Saída anterior ao permitido | 55 | B10-30 | Facul. | não |  |
| 506 | Data de Saída menor que a Data de Emissão | 55 | B10-40 | Facul. | sim |  |
| 508 | CST incompatível na operação com Não Contribuinte [nItem: 999] | 55 | N12-70 | Obrig. | sim |  |
| 509 | Informado código de município diferente de “9999999” para operação com o exterior | 55 | E10-30 | Obrig. | sim |  |
| 510 | Operação com Exterior e Código País destinatário é 1058 (Brasil) ou não informado | 55 | E14-10 | Facul. | sim |  |
| 511 | Não é de Operação com Exterior e Código País destinatário difere de 1058 (Brasil) | 55/65 | E14-20 | Facul. | sim |  |
| 512 | CNPJ do Local de Retirada inválido | 55/65 | F02-10 | Facul. | sim |  |
| 513 | Código Município do Local de Retirada deve ser 9999999 para UF retirada = “EX”. | 55/65 | F07-10 | Obrig. | sim |  |
| 514 | CNPJ do Local de Entrega inválido | 55/65 | G02-10 | Facul. | sim |  |
| 515 | Código Município do Local de Entrega deve ser 9999999 para UF entrega = “EX”. | 55/65 | G07-10 | Obrig. | sim |  |
| 516 | Falha no schema XML – inexiste a tag raiz esperada para a mensagem  | - | - | - | ? |  |
| 517 | Falha no schema XML – inexiste atributo versao na tag raiz da mensagem  | - | - | - | ? |  |
| 518 | CFOP de entrada para NF-e de saída | 55 | I08-10 | Facul. | sim |  |
| 519 | CFOP de saída para NF-e de entrada | 55 | I08-20 | Facul. | sim |  |
| 520 | CFOP de Operação com Exterior e UF destinatário difere de “EX” | 55 | I08-60 | Facul. | sim |  |
| 521 | Operação Interna e UF do emitente difere da UF do destinatário/remetente contribuinte do ICMS | 55 | I08-70 | Facul. | sim |  |
| 522 | Chave de Acesso referenciada com UF inválida[nOcor:nnn] | 55 | BA02-14, BA19-14 | Facul. | sim |  |
| 523 | CFOP não é de Operação Estadual e UF emitente igual à UF destinatário [nItem: 999] | 55 | I08-90 | Facul. | sim |  |
| 524 | Chave de Acesso referenciada com Ano-Mês inválido[nOcor:nnn] | 55 | BA02-20, BA02-24, BA19-20, BA19-24 | Facul. | sim |  |
| 525 | CFOP de Importação e não informado dados da DI [nItem: 999] | 55 | I08-110 | Facul. | sim |  |
| 526 | Consulta a uma Chave de Acesso muito antiga  | - | - | - | ? |  |
| 527 | Operação de Exportação com informação de ICMS incompatível | 55 | N12-10 | Facul. | sim |  |
| 528 | Valor do ICMS difere do produto BC e Alíquota [nItem: 999] | 55/65 | N17-20 | Facul. | sim |  |
| 529 | CST incompatível na operação com Contribuinte Isento de Inscrição Estadual [nItem: 999] | 55 | N12-80 | Obrig. | sim |  |
| 530 | Operação com tributação de ISSQN sem informar a Inscrição Municipal | 55/65 | U01-10 | Facul. | sim |  |
| 531 | Total da BC ICMS difere do somatório dos itens | 55/65 | W03-10 | Facul. | sim |  |
| 532 | Total do ICMS difere do somatório dos itens | 55/65 | W04-10 | Facul. | sim |  |
| 533 | Total da BC ICMS-ST difere do somatório dos itens | 55/65 | W05-10 | Facul. | sim |  |
| 534 | Total do ICMS-ST difere do somatório dos itens | 55/65 | W06-10 | Facul. | sim |  |
| 535 | Total do Frete difere do somatório dos itens | 55/65 | W08-10 | Facul. | sim |  |
| 536 | Total do Seguro difere do somatório dos itens | 55/65 | W09-10 | Facul. | sim |  |
| 537 | Total do Desconto difere do somatório dos itens | 55/65 | W10-10 | Facul. | sim |  |
| 538 | Total do IPI difere do somatório dos itens | 55 | W12-10 | Facul. | sim |  |
| 539 | Duplicidade de NF-e com diferença na Chave de Acesso [chNFe: 99999999999999999999999999999999999999999999][nRe | 55/65 | 2B08-10 | Facul. | não |  |
| 540 | CPF do Local de Retirada inválido | 55/65 | F02a-10 | Facul. | sim |  |
| 541 | CPF do Local de Entrega inválido | 55/65 | G02a-10 | Facul. | sim |  |
| 542 | CNPJ do Transportador inválido | 55/65 | X04-20 | Obrig. | sim |  |
| 543 | CPF do Transportador inválido | 55/65 | X05-10 | Obrig. | sim |  |
| 544 | IE do Transportador inválida | 55/65 | X07-20 | Obrig. | sim |  |
| 547 | Chave de Acesso referenciada com Dígito Verificador inválido[nOcor:nnn] | 55 | BA02-10, BA19-10 | Facul. | sim |  |
| 548 | NF modelo 1 referenciada com data de emissão inválida [nOcor:nnn] | 55 | BA06-10 | Facul. | sim |  |
| 549 | CNPJ da NF referenciada de produtor inválido [nOcor: 999] | 55 | BA13-10 | Facul. | sim |  |
| 550 | CPF da NF referenciada de produtor inválido. | 55 | BA14-10 | Facul. | sim |  |
| 551 | IE da NF referenciada de produtor inválido. | 55 | BA15-10 | Facul. | sim |  |
| 552 | Chave de Acesso referenciada com CNPJ/CPF inválido[nOcor:nnn] | 55 | BA02-30, BA19-30 | Facul. | sim |  |
| 553 | Tipo autorizador do recibo diverge do Órgão Autorizador.  | - | - | - | ? |  |
| 554 | IE do Emitente informada como ISENTO indevidamente | 55/65 | C17-30 | Obrig. | sim |  |
| 556 | Justificativa de entrada em contingência não deve ser informada para tipo de emissão normal | 55/65 | B28-10 | Obrig. | sim |  |
| 557 | A Justificativa de entrada em contingência deve ser informada | 55/65 | B28-20 | Obrig. | sim |  |
| 558 | Data de entrada em contingência posterior a data de recebimento | 55/65 | B28-30 | Facul. | não |  |
| 559 | UF do Transportador não informada | 55/65 | X07-10 | Obrig. | sim |  |
| 560 | CNPJ base/CPF do emitente difere do CNPJ base/CPF da primeira NF-e do lote recebido | 55, 55/65 | C02-20, C02a-30 | Facul. | sim |  |
| 561 | Mês de Emissão informado na Chave de Acesso difere do Mês de Emissão da NF-e  | - | - | - | ? |  |
| 562 | Código Numérico informado na Chave de Acesso difere do Código Numérico da NF-e  | - | - | - | ? |  |
| 563 | Já existe pedido de Inutilização com a mesma faixa de inutilização  | - | - | - | ? |  |
| 564 | Total do Produto / Serviço difere do somatório dos itens | 55/65 | W07-10 | Facul. | sim | totais |
| 565 | Falha no schema XML – inexiste a tag raiz esperada para o lote de NF-e  | - | - | - | ? |  |
| 568 | Falha no schema XML – inexiste atributo versao na tag raiz do lote de NF-e  | - | - | - | ? |  |
| 569 | Data de entrada em contingência muito atrasada | 55/65 | B28-40 | Facul. | sim |  |
| 570 | Tipo de Emissão 3, 6 ou 7 só é válido nas contingências SCAN/SVC | 55/65 | B22-30 | Obrig. | não |  |
| 571 | Processo de emissão pelo Fisco com Certificado de Transmissão incompatível | 55/65 | B26-40 | Obrig. | não |  |
| 572 | Erro Atributo ID do evento não corresponde a concatenação dos campos (“ID” + tpEvento + chNFe + nSeqEvento)  | - | - | - | ? |  |
| 573 | Duplicidade de Evento  | - | - | - | ? |  |
| 574 | O autor do evento diverge do emissor da NF-e  | - | - | - | ? |  |
| 575 | O autor do evento diverge do destinatário da NF-e  | - | - | - | ? |  |
| 576 | O autor do evento não é um órgão autorizado a gerar o evento  | - | - | - | ? |  |
| 577 | A data do evento não pode ser menor que a data de emissão da NF-e  | - | - | - | ? |  |
| 578 | A data do evento não pode ser maior que a data do processamento  | - | - | - | ? |  |
| 579 | A data do evento não pode ser menor que a data de autorização para NF-e não emitida em contingência  | - | - | - | ? |  |
| 580 | O evento exige uma NF-e autorizada  | - | - | - | ? |  |
| 587 | Usar somente o namespace padrão da NF-e  | - | - | - | ? |  |
| 588 | Não é permitida a presença de caracteres de edição no início/fim da mensagem ou entre as tags da mensagem  | - | - | - | ? |  |
| 589 | Número do NSU informado superior ao maior NSU do Ambiente Nacional  | - | - | - | ? |  |
| 590 | Informado CST para emissor do Simples Nacional (CRT=1) | 55/65 | N12-20 | Facul. | sim |  |
| 591 | Informado CSOSN para emissor que não é do Simples Nacional (CRT diferente de 1) | 55/65 | N12a-10 | Facul. | sim |  |
| 592 | A NF-e deve ter pelo menos um item de produto sujeito ao ICMS. | 55/65 | U01-20 | Facul. | não |  |
| 593 | CNPJ-Base consultado difere do CNPJ-Base do Certificado Digital  | - | - | - | ? |  |
| 594 | O número de sequencia do evento informado é maior que o permitido  | - | - | - | ? |  |
| 595 | Obrigatória a informação da justificativa do evento.  | - | - | - | ? |  |
| 596 | Evento apresentado fora do prazo: [prazo vigente]  | - | - | - | ? |  |
| 597 | CFOP de Importação e não informado dados de IPI | 55 | I08-120 | Facul. | sim |  |
| 598 | NF-e emitida em ambiente de homologação com Razão Social do destinatário diferente de NF-E EMITIDA EM AMBIENTE | 55/65 | E04-20 | Obrig. | não |  |
| 599 | CFOP de Importação e não informado dados de II [nItem: 999] | 55 | I08-130 | Facul. | sim |  |
| 600 | CSOSN incompatível na operação com Não Contribuinte [nItem: 999] | 55 | N12a-70 | Obrig. | sim |  |
| 601 | Total do II difere do somatório dos itens | 55 | W11-10 | Facul. | sim |  |
| 602 | Total do PIS difere do somatório dos itens sujeitos ao ICMS | 55/65 | W13-10 | Facul. | sim |  |
| 603 | Total da COFINS difere do somatório dos itens sujeitos ao ICMS | 55/65 | W14-10 | Facul. | sim |  |
| 604 | Total do vOutro difere do somatório dos itens | 55/65 | W15-10 | Facul. | sim |  |
| 605 | Total do vServ difere do somatório do vProd dos itens sujeitos ao ISSQN | 55/65 | W18-10 | Facul. | sim |  |
| 606 | Total do vBC do ISS difere do somatório dos itens | 55/65 | W19-10 | Facul. | sim |  |
| 607 | Total do ISS difere do somatório dos itens | 55/65 | W20-10 | Facul. | sim |  |
| 608 | Total do PIS difere do somatório dos itens sujeitos ao ISSQN | 55/65 | W21-10 | Facul. | sim |  |
| 609 | Total da COFINS difere do somatório dos itens sujeitos ao ISSQN | 55/65 | W22-10 | Facul. | sim |  |
| 610 | Total da NF difere do somatório dos Valores compõe o valor Total da NF. | 55/65 | W16-10 | Facul. | sim | totais |
| 611 | GTIN (cEAN) inválido [nItem:999] | 55/65 | I03-10 | Obrig. | sim |  |
| 612 | GTIN da unidade tributável (cEANTrib) inválido [nItem:999] | 55/65 | I12-10 | Obrig. | sim |  |
| 613 | Chave de Acesso difere da existente em BD  | - | - | - | ? |  |
| 614 | Chave de Acesso inválida (Código UF inválido)  | - | - | - | ? |  |
| 615 | Chave de Acesso inválida (Ano < 06 ou Ano maior que Ano Corrente)  | - | - | - | ? |  |
| 616 | Chave de Acesso inválida (Mês < 1 ou Mês > 12)  | - | - | - | ? |  |
| 617 | Chave de Acesso inválida (CNPJ/CPF zerado ou dígito inválido)  | - | - | - | ? |  |
| 618 | Chave de Acesso inválida (modelo diferente de 55 e 65)  | - | - | - | ? |  |
| 619 | Chave de Acesso inválida (número NF = 0)  | - | - | - | ? |  |
| 621 | CPF Emitente não cadastrado | 55 | 1C17-70 | Facul. | não |  |
| 622 | IE emitente não vinculada ao CPF | 55/65 | 1C17-30 | Obrig. | não |  |
| 623 | CPF Destinatário não cadastrado | 55 | 5E17-80 | Facul. | não |  |
| 624 | IE Destinatário não vinculada ao CPF | 55 | 5E17-30 | Obrig. | sim |  |
| 625 | Inscrição SUFRAMA deve ser informada na venda com isenção para ZFM [nItem: 999] | 55/65 | N28-10 | Facul. | sim |  |
| 626 | CFOP de operação isenta para ZFM diferente do previsto [nItem: 999] | 55 | N28-20 | Facul. | sim |  |
| 627 | O valor do ICMS desonerado deve ser informado [nItem: 999] | 55/65 | N28-30 | Facul. | sim |  |
| 628 | Total da NF superior ao valor limite estabelecido pela SEFAZ [Limite] | 55 | W16-20 | Facul. | não |  |
| 629 | Valor do Produto difere do produto Valor Unitário de Comercialização e Quantidade Comercial [nItem: 999] | 55/65 | I11-10 | Facul. | sim | itens |
| 630 | Valor do Produto difere do produto Valor Unitário de Tributação e Quantidade Tributável [nItem: 999] | 55/65 | I11-20 | Facul. | sim |  |
| 631 | CNPJ-Base do Destinatário difere do CNPJ-Base do Certificado Digital  | - | - | - | ? |  |
| 632 | Solicitação fora de prazo, a NF-e não está mais disponível para download  | - | - | - | ? |  |
| 633 | NF-e indisponível para download devido a ausência de Manifestação do Destinatário  | - | - | - | ? |  |
| 634 | Destinatário da NF-e não tem o mesmo CNPJ raiz do solicitante do download  | - | - | - | ? |  |
| 635 | NF-e com mesmo número e série já transmitida e aguardando processamento | 55/65 | 2B08-50 | Facul. | sim |  |
| 636 | O tipo do evento de cancelamento não corresponde ao tipo do evento a ser cancelado  | - | - | - | ? |  |
| 638 | A quantidade de Pedidos de Prorrogação 1º prazo excede o valor limite de 20 Pedidos de Prorrogação autorizados | - | - | - | ? |  |
| 639 | A quantidade de Pedidos de Prorrogação 2° prazo excede o valor limite de 20 Pedidos de Prorrogação autorizados | - | - | - | ? |  |
| 640 | CNPJ/CPF do interessado não possui permissão para consultar esta NF-e  | - | - | - | ? |  |
| 641 | A data do evento não pode ser menor que a data de autorização para o evento  | - | - | - | ? |  |
| 650 | Evento de "Ciência da Emissão" para NF-e Cancelada ou Denegada  | - | - | - | ? |  |
| 651 | Evento de "Desconhecimento da Operação" para NF-e Cancelada ou Denegada  | - | - | - | ? |  |
| 652 | NF-e para emitente pessoa física | 55 | C02a-08 | Obrig. | sim |  |
| 653 | NF-e Cancelada, arquivo indisponível para download  | - | - | - | ? |  |
| 654 | NF-e Denegada, arquivo indisponível para download  | - | - | - | ? |  |
| 655 | Evento de Ciência da Emissão informado após a manifestação final do destinatário  | - | - | - | ? |  |
| 656 | Consumo indevido pelo aplicativo da empresa [det: DESC_ERRO]  | - | - | - | ? |  |
| 657 | Código do Órgão diverge do órgão autorizador  | - | - | - | ? |  |
| 658 | UF do destinatário da Chave de Acesso diverge da UF autorizadora  | - | - | - | ? |  |
| 659 | Ano-Mês da Data de Emissão diverge do Ano_Mês da Chave de Acesso  | - | - | - | ? |  |
| 660 | CFOP de Combustível e não informado grupo de combustível da NF- e [nItem: nnn] | 55/65 | LA01-20 | Facul. | sim |  |
| 661 | NF-e já existente para o número do EPEC informado  | - | - | - | ? |  |
| 662 | Numeração do EPEC está inutilizada na Base de Dados da SEFAZ  | - | - | - | ? |  |
| 663 | Alíquota do ICMS com valor superior a 4 por cento na operação de saída interestadual com produtos importados [ | 55 | N16-04 | Facul. | não |  |
| 678 | NF referenciada com UF diferente da NF-e complementar | 55 | B25-60 | Facul. | sim |  |
| 679 | Chave de Acesso referenciada com Modelo inválido[nOcor:nnn] | 55 | BA02-34, BA19-34 | Facul. | sim |  |
| 680 | Chave de Acesso referenciada em duplicidade na NF-e [nOcor:nnn] | 55 | BA02-44, BA19-44 | Facul. | não |  |
| 681 | Duplicidade de NF Modelo 1 referenciada (CNPJ, Modelo, Série e Número) [nOcor: nnn] | 55 | BA03-10 | Facul. | não |  |
| 682 | Duplicidade de NF de Produtor referenciada (IE, Modelo, Série e Número) [nOcor: 999] | 55 | BA10-10 | Facul. | não |  |
| 683 | Chave de Acesso referenciada com Número inválido[nOcor:nnn] | 55 | BA02-40, BA19-40 | Facul. | sim |  |
| 684 | Duplicidade de Cupom Fiscal referenciado (Modelo, Número de Ordem e COO) [nOcor: 999] | 55 | BA20-10 | Facul. | não |  |
| 685 | Total do Valor Aproximado dos Tributos difere do somatório dos itens | 55/65 | W16a-10 | Facul. | sim |  |
| 686 | NF Complementar referencia uma NF-e cancelada | 55 | 3BA02-30 | Facul. | não |  |
| 687 | NF Complementar referencia uma NF-e denegada | 55 | 3BA02-40 | Facul. | não |  |
| 688 | NF referenciada de Produtor com IE inexistente [nRef: xxx] | 55 | 3BA15-10 | Facul. | não |  |
| 689 | NF referenciada de Produtor com IE não vinculada ao CNPJ/CPF informado [nRef: xxx] | 55 | 3BA15-20 | Facul. | não |  |
| 690 | Pedido de Cancelamento para NF-e com CT-e ou MDF-e  | - | - | - | ? |  |
| 691 | Chave de Acesso da NF-e diverge da Chave de Acesso do EPEC [Chave EPEC: xxxxxxxxx] | 55 | 2AB08-20 | Obrig. | sim |  |
| 692 | Existe EPEC registrado para esta Série e Número [Chave EPEC: xxxxxxxxxxx] | 55 | 2AB08-10 | Obrig. | sim |  |
| 693 | Alíquota de ICMS superior à definida para a operação interestadual [nItem: 999] | 55 | N16-20 | Obrig. | sim |  |
| 694 | Não informado o grupo de ICMS para a UF de destino [nItem: 999] | 55 | NA01-20 | Obrig. | sim |  |
| 695 | Informado indevidamente o grupo de ICMS para a UF de destino [nItem:999] | 55 | NA01-30 | Obrig. | não |  |
| 696 | Operação com não contribuinte deve indicar operação com consumidor final | 55 | E16a-40 | Obrig. | não |  |
| 697 | Alíquota interestadual do ICMS com origem diferente do previsto [nItem:999] | 55 | NA09-10, NA09-20 | Obrig. | sim |  |
| 698 | Alíquota interestadual do ICMS incompatível com as UF envolvidas na operação [nItem:999] | 55 | NA09-30 | Obrig. | sim |  |
| 699 | Percentual do ICMS Interestadual para a UF de destino difere do previsto para o ano da Data de Emissão [nItem: | 55 | NA11-10 | Obrig. | sim |  |
| 701 | Não informado Nota Fiscal referenciada (Lançamento relativo a Cupom Fiscal) [nItem: nnn] | 55 | I08-184, I08-190 | Obrig. | sim |  |
| 702 | NFC-e não é aceita pela UF do Emitente | 65 | B06-10 | Obrig. | sim |  |
| 703 | Data-Hora de Emissão posterior ao horário de recebimento | 55/65 | B09-10 | Obrig. | não |  |
| 704 | NFC-e com Data-Hora de emissão atrasada | 65 | B09-40 | Obrig. | não |  |
| 705 | NFC-e com data de entrada/saída | 65 | B10-10 | Obrig. | sim |  |
| 706 | NFC-e para operação de entrada | 65 | B11-10 | Obrig. | sim |  |
| 707 | NFC-e para operação interestadual ou com o exterior | 65 | B11a-10 | Obrig. | sim |  |
| 708 | NFC-e não pode referenciar documento fiscal | 65 | BA01-10 | Obrig. | sim |  |
| 709 | NFC-e com formato de DANFE inválido | 65 | B21-10 | Obrig. | sim |  |
| 710 | NF-e com formato de DANFE inválido | 55 | B21-20 | Obrig. | sim |  |
| 711 | NF-e com contingência off-line | 55 | B22-10 | Obrig. | sim |  |
| 712 | NFC-e com contingência off-line para a UF | 65 | B22-20 | Facul. | sim |  |
| 713 | Tipo de Emissão diferente de 6 ou 7 para contingência da SVC acessada | 55/65 | B22-60 | Obrig. | sim |  |
| 714 | NFC-e com contingência inválida (tpEmis=2, 4 (a critério da UF) ou 5) | 65 | B22-34 | Facul. | não |  |
| 715 | NFC-e com finalidade inválida | 65 | B25-20 | Obrig. | sim |  |
| 716 | NFC-e em operação não destinada a consumidor final | 65 | B25a-10 | Obrig. | sim |  |
| 717 | NFC-e em operação não presencial | 65 | B25b-20 | Obrig. | sim |  |
| 718 | NFC-e não deve informar IE de Substituto Tributário | 65 | C18-10 | Obrig. | sim |  |
| 719 | NF-e sem a identificação do destinatário | 55 | E01-10 | Obrig. | sim |  |
| 720 | Na operação com Exterior deve ser informada tag idEstrangeiro | 55 | E03a-10 | Obrig. | sim |  |
| 721 | Informado idEstrangeiro e Operação não é com consumidor final. | 55 | E03a-20 | Obrig. | sim |  |
| 722 | CFOP de Transporte Inexistente | 55 | X16-10 | Obrig. | sim |  |
| 724 | NF-e sem o nome do destinatário | 55 | E04-10 | Obrig. | sim |  |
| 725 | NFC-e com CFOP inválido[nItem:nnn] | 65 | I08-150 | Obrig. | sim |  |
| 726 | NF-e sem a informação de endereço do destinatário | 55 | E05-10 | Obrig. | sim |  |
| 727 | Operação com Exterior e UF diferente de EX | 55 | E12-10 | Obrig. | sim |  |
| 728 | NF-e sem informação da IE do destinatário | 55 | E17-20 | Obrig. | sim |  |
| 729 | NFC-e com informação da IE do destinatário | 65 | E17-10 | Obrig. | sim |  |
| 730 | NFC-e com Inscrição Suframa | 65 | E18-10 | Obrig. | sim |  |
| 731 | CFOP de operação com Exterior e idDest <> 3 | 55 | I08-30 | Obrig. | sim |  |
| 732 | CFOP de operação interestadual e idDest <> 2 | 55 | I08-40 | Obrig. | sim |  |
| 733 | CFOP de operação interna e idDest <> 1 | 55 | I08-50 | Obrig. | sim |  |
| 734 | NFC-e com Unidade de Comercialização inválida [nItem: 999] | 65 | I09-10 | Obrig. | não |  |
| 735 | NFC-e com Unidade de Tributação inválida [nItem: 999] | 65 | I13-10 | Obrig. | não |  |
| 736 | NFC-e com grupo de Veículos novos | 65 | J01-10 | Obrig. | sim |  |
| 737 | Pagamento com cartão de crédito em sistema de automação não integrado | 55/65 | YA04a-20 | Facul. | sim |  |
| 738 | NFC-e com grupo de Armamentos | 65 | L01-10 | Obrig. | sim |  |
| 739 | Código de País do ISSQN Inexistente | 55/65 | U15-10 | Obrig. | sim |  |
| 740 | Item com Repasse de ICMS retido por Substituto Tributário [nItem: nnn] | 65 | N12-60 | Obrig. | sim |  |
| 741 | NFC-e com Partilha de ICMS entre UF | 65 | N12-50 | Obrig. | sim |  |
| 742 | NFC-e com grupo do IPI | 65 | O01-10 | Obrig. | sim |  |
| 743 | NFC-e com grupo do II | 65 | P01-10 | Obrig. | sim |  |
| 745 | NF-e sem grupo do PIS | 55 | Q01-20 | Obrig. | sim |  |
| 746 | NFC-e com grupo do PIS-ST | 65 | R01-10 | Obrig. | sim |  |
| 748 | NF-e sem grupo da COFINS | 55 | S01-20 | Obrig. | sim |  |
| 749 | NFC-e com grupo da COFINS-ST | 65 | T01-10 | Obrig. | sim |  |
| 750 | NFC-e com valor total superior ao permitido para destinatário não identificado (Código) [Limite] | 65 | W16-40 | Obrig. | sim |  |
| 751 | NFC-e com valor total superior ao permitido para destinatário não identificado (Nome) [Limite] | 65 | W16-50 | Facul. | sim |  |
| 752 | NFC-e com valor total superior ao permitido para destinatário não identificado (Endereço) [Limite] | 65 | W16-60 | Obrig. | sim |  |
| 753 | NFC-e com Frete | 65 | X02-10 | Obrig. | sim |  |
| 754 | NFC-e com dados do Transportador | 65 | X03-10 | Obrig. | sim |  |
| 755 | NFC-e com dados de Retenção do ICMS no Transporte | 65 | X11-10 | Obrig. | sim |  |
| 756 | NFC-e com dados do veículo de Transporte | 65 | X18-10 | Obrig. | sim |  |
| 757 | NFC-e com dados de Reboque do veículo de Transporte | 65 | X22-10 | Obrig. | sim |  |
| 758 | NFC-e com dados do Vagão de Transporte | 65 | X25a-10 | Obrig. | sim |  |
| 759 | NFC-e com dados da Balsa de Transporte | 65 | X25b-10 | Obrig. | sim |  |
| 760 | NFC-e com dados de cobrança (Fatura, Duplicata) | 65 | Y01-10 | Obrig. | sim |  |
| 761 | Código de Produto ANP inexistente [nItem: 999] | 55/65 | LA02-10 | Obrig. | sim |  |
| 762 | NFC-e com dados de compras (Empenho, Pedido, Contrato) | 65 | ZB01-10 | Obrig. | sim |  |
| 763 | NFC-e com dados de aquisição de Cana | 65 | ZC01-10 | Obrig. | sim |  |
| 765 | Lote só poderá conter NF-e ou NFC-e | 55/65 | B06-20 | Obrig. | sim |  |
| 766 | Item com CST indevido [nItem:nnn] | 65 | N12-30 | Obrig. | sim |  |
| 770 | CFOP Inexistente [nItem:nnn] | 55/65 | I08-04 | Obrig. | sim |  |
| 771 | Informado idEstrangeiro em operação interestadual | 55 | I08-94 | Facul. | sim |  |
| 772 | Operação Interestadual e UF de destino igual à UF de origem | 55 | E12-30, E12-50 | Obrig. | sim |  |
| 773 | Operação Interna e UF de destino difere da UF de origem | 55 | E12-40, E12-60 | Obrig. | sim |  |
| 774 | R NFC-e com indicador de item não participante do total [nItem: 999] | 65 | I17b-10 | Obrig. | sim |  |
| 775 | Modelo da NFC-e diferente de 65 | 65 | B06-40 | Facul. | não |  |
| 777 | Obrigatória a informação do NCM completo (redação dada pela NT 2013/005 v 1.20) [nItem: 999] | 55/65 | I05-10 | Obrig. | não |  |
| 778 | Informado NCM inexistente[nItem:nnn] | 55/65 | I05-20 | Obrig. | não |  |
| 779 | NFC-e com NCM incompatível [nItem: 999] | 65 | I05-30 | Obrig. | sim |  |
| 780 | Total da NFC-e superior ao valor limite estabelecido pela SEFAZ [Limite] | 65 | W16-30 | Obrig. | não |  |
| 781 | Emissor não habilitado para emissão da NFC-e | 65 | 1C17-38 | Obrig. | não |  |
| 783 | NFC-e não é autorizada pela SVC | 65 | B22-70 | Obrig. | não |  |
| 784 | NFC-e não permite o evento de Carta de Correção  | - | - | - | ? |  |
| 785 | NFC-e com entrega a domicílio não permitida pela UF | 65 | B25b-30 | Obrig. | sim |  |
| 786 | NFC-e de entrega a domicílio sem dados do Transportador | 65 | X03-20 | Obrig. | sim |  |
| 787 | NFC-e de entrega a domicílio sem a identificação do destinatário | 65 | E01-20 | Obrig. | sim |  |
| 788 | NFC-e de entrega a domicílio sem o endereço do destinatário | 65 | E05-20 | Obrig. | sim |  |
| 789 | NFC-e para destinatário contribuinte de ICMS | 65 | E16a-10 | Obrig. | não |  |
| 790 | Operação com Exterior para destinatário Contribuinte de ICMS | 55 | E16a-20 | Obrig. | sim |  |
| 791 | NF-e com indicação de destinatário isento de IE, com a informação da IE do destinatário | 55 | E17-30 | Obrig. | sim |  |
| 792 | Informada a IE do destinatário para operação com destinatário no Exterior | 55 | E17-40 | Obrig. | não |  |
| 793 | Valor do ICMS relativo ao Fundo de Combate à Pobreza na UF de destino difere do calculado [nItem: 999] | 55 | NA13-10 | Obrig. | sim |  |
| 794 | NF-e com indicativo de NFC-e com entrega a domicílio | 55 | B25b-10 | Obrig. | sim |  |
| 795 | Total do ICMS desonerado difere do somatório dos itens | 55/65 | W04a-10 | Facul. | sim |  |
| 798 | Valor total do ICMS relativo Fundo de Combate à Pobreza (FCP) da UF de destino difere do somatório do valor do | 55 | W04c-10 | Obrig. | sim |  |
| 799 | Valor total do ICMS Interestadual da UF de destino difere do somatório dos itens | 55 | W04e-10 | Obrig. | sim |  |
| 800 | Valor total do ICMS Interestadual da UF do remetente difere do somatório dos itens | 55 | W04g-10 | Obrig. | sim |  |
| 805 | A SEFAZ do destinatário não permite Contribuinte Isento de Inscrição Estadual | 55 | E16a-30, E16a-35 | Facul., Obrig. | não |  |
| 806 | Operação com ICMS-ST sem informação do CEST [nItem: 999] | 55 | N23-10 | Obrig. | não |  |
| 807 | NFC-e com grupo de ICMS para a UF do destinatário | 65 | NA01-10 | Obrig. | sim |  |
| 811 | Pedido de Prorrogação deferido impede o cancelamento da NF-e  | - | - | - | ? |  |
| 812 | Regime Tributário SN, com excesso de sublimite não é permitido para Emitentes desta UF | 55/65 | C21-10 | Facul. | sim |  |
| 813 | QR-Code com sequência de escape para o e-comercial. Usar CDATA | 65 | ZX02-22 | Obrig. | sim |  |
| 814 | Nota Fiscal com grupo de comércio exterior | 65 | ZA01-30 | Obrig. | sim |  |
| 815 | Valor do ICMS Interestadual para UF de Destino difere do calculado [nItem: 999] (Valor Informado: XXX, Valor C | 55 | NA15-10 | Obrig. | sim |  |
| 816 | Valor do ICMS Interestadual para UF do Remetente difere do calculado [nItem: 999] (Valor Informado: XXX, Valor | 55 | NA17-10 | Obrig. | sim |  |
| 817 | Unidade Tributável incompatível com o NCM informado na operação com Comércio Exterior [nItem: 999] | 55 | I14-10 | Obrig. | não |  |
| 827 | Obrigatório informar o tipo de autorização  | - | - | - | ? |  |
| 828 | Não permitido informar o campo tipo de autorização  | - | - | - | ? |  |
| 829 | Condição de uso não informado para o tipo de autorização de uso  | - | - | - | ? |  |
| 830 | Não permitido preencher o campo Condição de Uso  | - | - | - | ? |  |
| 850 | Data de vencimento da parcela não informada ou menor que a Data de vencimento da parcela anterior [nOcor: 999] | 55 | Y09-30 | Obrig. | sim |  |
| 851 | Soma do valor das parcelas difere do Valor Líquido da Fatura | 55 | Y10-10 | Obrig. | sim |  |
| 852 | Número da parcela inválido ou não informado [nOcor: 999] | 55 | Y08-10 | Obrig. | sim |  |
| 854 | Unidade Tributável (tag:uTrib) incompatível com produto informado [nItem: 999] | 55/65 | I13-20 | Obrig. | sim |  |
| 855 | Somatório percentuais de GLP derivado do petróleo, GLGNn e GLGNi diferente de 100 [nItem: 999]. | 55/65 | LA03c-20 | Obrig. | sim |  |
| 856 | Campo valor de partida não preenchido para produto GLP [nItem: 999]. | 55 | LA03d-10 | Obrig. | sim |  |
| 857 | Informado Duplicata Mercantil como Forma de Pagamento | 65 | YA02-10 | Obrig. | sim |  |
| 858 | Grupo de Tributação informado indevidamente [nItem: 999] | 55 | N08-10 | Obrig. | sim |  |
| 859 | Total do FCP retido anteriormente por Substituição Tributária difere do somatório dos itens | 55 | W06b-10 | Obrig. | sim |  |
| 860 | Valor do FCP informado difere de base de cálculo*alíquota [nItem: 999] | 55, 55/65 | N17c-10, N23d-10, N27d-10 | Obrig. | sim |  |
| 861 | Total do FCP difere do somatório dos itens | 55/65 | W04b-10 | Obrig. | sim |  |
| 862 | Total do FCP ST difere do somatório dos itens | 55 | W06a-10 | Obrig. | sim |  |
| 863 | Total do IPI devolvido difere do somatório dos itens | 55 | W12a-10 | Facul. | sim |  |
| 864 | NF-e com indicativo de Operação presencial, fora do estabelecimento e não informada NF referenciada | 55 | B25b-40 | Obrig. | sim |  |
| 865 | Total dos pagamentos menor que o total da nota | 65 | YA03-10 | Facul. | sim |  |
| 866 | Ausência de troco quando o valor dos pagamentos informados for maior que o total da nota | 55/65 | YA03-20 | Facul. | sim |  |
| 868 | Grupos Veiculo Transporte e Reboque não devem ser informados | 55 | X02-20 | Obrig. | sim |  |
| 869 | Valor do troco incorreto | 55/65 | YA09-10 | Obrig. | sim |  |
| 870 | Data de validade incompatível com data de fabricação [nItem: 999] | 55/65 | I84-10 | Obrig. | sim |  |
| 871 | O campo Meio de Pagamento deve ser preenchido com a opção Sem Pagamento | 55 | YA02-04 | Obrig. | sim |  |
| 873 | Operação com medicamentos e não informado os campos de | 55 | K01-20 | Obrig. | sim |  |
| 874 | Percentual de FCP inválido [nItem: 999] | 55/65 | N17b-20 | Obrig. | sim |  |
| 875 | Percentual de FCPST inválido [nItem: 999] | 55, 55/65 | N23b-20, N27b-20 | Obrig. | sim |  |
| 876 | Operação interestadual para Consumidor Final e valor do FCP informado em campo diferente de vFCPUFDest (id:NA1 | 55 | N17c-20 | Obrig. | sim |  |
| 877 | Data de fabricação maior que a data de processamento [nItem: 999] | 55/65 | I83-10 | Obrig. | sim |  |
| 878 | Endereço do site da UF da Consulta por chave de acesso diverge do previsto | 65 | ZX03-20 | Facul. | não |  |
| 879 | Informado item “Produzido em Escala NÃO Relevante” e não informado CNPJ do Fabricante [nItem: 999] | 55/65 | I05e-10 | Obrig. | sim |  |
| 880 | Percentual de FCP igual a zero [nItem: 999] | 55/65 | N17b-10 | Obrig. | sim |  |
| 881 | Percentual de FCPST igual a zero [nItem: 999] | 55, 55/65 | N23b-10, N27b-10 | Obrig. | sim |  |
| 882 | GTIN (cEAN) com prefixo inválido [nItem:999] | 55/65 | I03-20 | Obrig. | sim |  |
| 883 | GTIN (cEAN) sem informação [nItem: 999] | 55/65 | I03-30 | Obrig. | sim |  |
| 884 | GTIN da unidade tributável (cEANTrib) com prefixo inválido [nItem:999] | 55/65 | I12-20 | Obrig. | sim |  |
| 885 | GTIN informado, mas não informado o GTIN da unidade tributável [nItem:999] | 55/65 | I12-30 | Obrig. | sim |  |
| 886 | GTIN da unidade tributável informado, mas não informado o GTIN [nItem:999] | 55/65 | I12-40 | Obrig. | sim |  |
| 888 | GTIN da unidade tributável (cEANTrib) sem informação [nItem:999] | 55/65 | I12-60 | Obrig. | sim |  |
| 889 | Obrigatória a informação do GTIN para o produto [nItem: 999] | 55/65 | 7I03-10 | Obrig. | sim |  |
| 890 | GTIN inexistente no Cadastro Centralizado de GTIN (CCG) [nItem:999] | 55/65 | 9I03-10 | Obrig. | não |  |
| 891 | GTIN incompatível com a NCM [nItem:999; NCM esperada: 99999999] | 55/65 | 9I03-20 | Obrig. | não |  |
| 892 | GTIN incompatível com CEST [nItem:999; CEST esperado: 9999999] | 55/65 | 9I03-30 | Obrig. | não |  |
| 893 | GTIN da unidade tributável diverge do GTIN Contido cadastrado no CCG [nItem:999; GTIN Contido esperado: 999999 | 55/65 | 9I03-40 | Obrig. | não |  |
| 894 | GTIN da unidade tributável inexistente no Cadastro Centralizado de GTIN (CCG) [nItem:999] | 55/65 | 9I12-10 | Obrig. | não |  |
| 895 | GTIN da unidade tributável incompatível com a NCM [nItem:999; NCM esperada: 99999999] | 55/65 | 9I12-20 | Obrig. | não |  |
| 896 | GTIN da unidade tributável incompatível com CEST [nItem:999; CEST esperado: 9999999] | 55/65 | 9I12-30 | Obrig. | não |  |
| 897 | Código numérico em formato inválido. | 55/65 | B03-10 | Obrig. | sim |  |
| 899 | Informado incorretamente o campo meio de pagamento | 65 | YA02-40 | Obrig. | sim |  |
| 900 | Data de vencimento da parcela não informada ou menor que Data de Emissão [nOcor: 999] | 55 | Y09-20 | Obrig. | sim |  |
| 901 | Valor do Desconto da Fatura maior que Valor Original da Fatura | 55 | Y05-10 | Obrig. | sim |  |
| 902 | Valor Liquido da Fatura difere do Valor Original menos o Valor do Desconto | 55 | Y06-10 | Obrig. | sim |  |
| 903 | Rejeição Versão informada no QR-Code (“100”) não é mais válida para a data de emissão | 65 | ZX02-15 | Obrig. | sim |  |
| 904 | Informado indevidamente campo valor de pagamento | 55/65 | YA03-30 | Facul. | sim |  |
| 905 | Campos do grupo Fatura não informados | 55 | Y01-20 | Obrig. | não |  |
| 906 | Não informados os campos para informações do ICMS Efetivo. [nItem: nnn] | 55/65 | N12-82, N12a-60, N33-10 | Facul. | sim |  |
| 910 | Chave de Acesso NF-e Substituta inválida (<nome do campo>) [NT 2018.004]  | - | - | - | ? |  |
| 911 | Chave de Acesso NF-e Substituta incorreta (<nome do campo>) [NT 2018.004]  | - | - | - | ? |  |
| 912 | NF-e Substituta inexistente [NT 2018.004]  | - | - | - | ? |  |
| 913 | NF-e Substituta Denegada ou Cancelada [NT 2018.004]  | - | - | - | ? |  |
| 914 | Data de emissão da NF-e Substituta maior que 2 horas da data de emissão da NF-e a ser cancelada [NT 2018.004]  | - | - | - | ? |  |
| 915 | Valor total da NF-e Substituta difere do valor da NF-e a ser cancelada [NT 2018.004]  | - | - | - | ? |  |
| 916 | Valor total do ICMS da NF-e Substituta difere do valor da NF-e a ser cancelada [NT 2018.004]  | - | - | - | ? |  |
| 917 | Identificação do destinatário da NF-e Substituta difere da identificação do destinatário da NF-e a ser cancela | - | - | - | ? |  |
| 918 | Quantidade de itens da NF-e Substituta difere da quantidade de itens da NF-e a ser cancelada. [NT 2018.004]  | - | - | - | ? |  |
| 919 | Item da NF-e Substituta difere do mesmo item da NF-e a ser cancelada. [NT 2018.004]  | - | - | - | ? |  |
| 920 | Tipo de Emissão inválido no Cancelamento por Substituição [NT 2018.004]  | - | - | - | ? |  |
| 922 | Contranota de Produtor só pode referenciar NF-e ou NF de Produtor Modelo 4 | 55 | BA10-50 | Facul. | sim |  |
| 923 | Referenciado documento de operação interna em operação interestadual ou com o exterior | 55 | BA20-20 | Facul. | sim |  |
| 924 | Informado Cupom Fiscal referenciado | 55/65 | BA20-30 | Facul. | sim |  |
| 925 | NF-e com identificação de estrangeiro e inscrição estadual informada para destinatário | 55/65 | E03a-30 | Obrig. | sim |  |
| 926 | Operação com Exterior e país de destino igual a Brasil. | 55/65 | E14-30 | Obrig. | sim |  |
| 927 | Número do item fora da ordem sequencial. [NT 2019.001]  | - | - | - | ? |  |
| 928 | Informado código de benefício fiscal para CST sem benefício fiscal [nItem: nnn] | 55/65 | I05f-10, N12-86 | Facul. | sim |  |
| 929 | Informado CST de diferimento sem as informações de diferimento [nItem: nnn] | 55 | N07-10, N12-97 | Facul. | sim |  |
| 930 | CST com benefício fiscal e não informado o código de benefício fiscal [nItem: nnn] | 55/65 | N12-84, N12-85 | Facul. | sim |  |
| 931 | CST não corresponde ao tipo de código de benefício fiscal [nItem: nnn] | 55/65 | I05f-20, N12-88, N12-94 | Facul. | sim |  |
| 932 | Informada modalidade de determinação da BC da ST como MVA e não informado o campo pMVAST [nItem: nnn] | 55 | N18-10 | Facul. | sim |  |
| 933 | Informada modalidade de determinação da BC da ST diferente de MVA e informado o campo pMVAST [nItem: nnn] | 55 | N18-20 | Facul. | sim |  |
| 934 | Não informado valor do ICMS desonerado ou o Motivo de desoneração [nItem: nnn] | 55/65 | I05f-30, N12-90 | Facul. | sim |  |
| 935 | Valor total da Base de Cálculo superior ao valor limite estabelecido [Valor Limite: R$ XXX.XXX,XX] (valor defi | 55/65 | 1C03-10, W03-20 | Facul. | não |  |
| 936 | Razão Social do emitente diverge do informado no cadastro da SEFAZ  | - | - | - | ? |  |
| 938 | Não informada BCST, pST e ICMSST retido na operação anterior [nItem: 999] | 55/65 | N12-81, N12a-50 | Facul. | sim |  |
| 946 | Informado código de benefício fiscal incorreto ou inexistente na UF [nItem: nnn] | 55/65 | N12-98 | Facul. | sim |  |
| 970 | Código de País inexistente [local de retirada/entrega] | 55 | F11-10, G11-10 | Obrig. | sim |  |
| 971 | IE inválida [local de retirada/entrega] | 55 | F15-10, G15-10 | Obrig. | sim |  |
| 972 | Obrigatória as informações do responsável técnico | 55/65 | ZD01-10 | Facul. | não |  |
| 973 | CNPJ do responsável técnico inválido | 55/65 | ZD02-10 | Facul. | não |  |
| 974 | CNPJ do responsável técnico diverge do cadastrado | 55/65 | 7ZD02-10 | Facul. | não |  |
| 975 | Obrigatória a informação do identificador do CSRT e do Hash do CSRT | 55/65 | ZD07-10 | Facul. | sim |  |
| 976 | Identificador do CSRT não cadastrado na SEFAZ | 55/65 | 7ZD08-10 | Facul. | não |  |
| 977 | Identificador do CSRT revogado | 55/65 | 7ZD08-20 | Facul. | não |  |
| 978 | Hash do CSRT diverge do calculado | 55/65 | 7ZD09-10 | Facul. | sim |  |
| 999 | Erro não catalogado (informar a mensagem de erro capturado no tratamento da exceção)  | - | - | - | ? |  |

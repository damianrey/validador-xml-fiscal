# Levantamento de rejeições da NF-e

Gerado por `tools/levantar_rejeicoes.py`: 971 códigos (642 offline, 206 dependem da SEFAZ/cadastro, 123 de nível de serviço). Classe é heurística, revisar.

| Cód | Mensagem | Fonte | Classe | Impl. |
|---|---|---|---|---|
| 108 | Serviço Paralisado Momentaneamente (curto prazo) | MOC 7.0 Anexo I | online |  |
| 109 | Serviço Paralisado sem Previsão | MOC 7.0 Anexo I | offline |  |
| 142 | Ambiente de Contingência EPEC bloqueado para o Emitente | MOC 7.0 Anexo I | servico |  |
| 156 | NFC-e não pode ser emitida por contribuinte exclusivo do IBS/CBS. | NT 2026.007 (NF-e sem IE) | online |  |
| 157 | Obrigatório informar CNPJ do emitente para contribuinte exclusivo do IBS/CBS. | NT 2026.007 (NF-e sem IE) | offline | sim |
| 158 | Proibido informar IEST para contribuinte exclusivo do IBS/CBS | NT 2026.007 (NF-e sem IE) | offline | sim |
| 159 | Operação não permitida para contribuinte exclusivo do IBS/CBS. [nItem:999] | NT 2026.007 (NF-e sem IE) | online |  |
| 161 | Proibido informar ICMS para contribuinte exclusivo do IBS/CBS [nItem:999] | NT 2026.007 (NF-e sem IE) | offline | sim |
| 162 | Grupo IBS/CBS obrigatório para contribuinte exclusivo do IBS/CBS [nItem:999] | NT 2026.007 (NF-e sem IE) | offline | sim |
| 163 | Emitente possui inscrição estadual ativa no cadastro da UF | NT 2026.007 (NF-e sem IE) | online |  |
| 164 | Emitente com situação irregular na UF | NT 2026.007 (NF-e sem IE) | online |  |
| 165 | IE do Local de Retirada com situação irregular na UF | NT 2026.007 (NF-e sem IE) | online |  |
| 166 | UF de autorização não permitida para contribuinte exclusivo do IBS/CBS | NT 2026.007 (NF-e sem IE) | online |  |
| 167 | IE do local de retirada não está ativa na UF | NT 2026.007 (NF-e sem IE) | online |  |
| 168 | IE do local de retirada não informada | NT 2026.007 (NF-e sem IE) | online |  |
| 169 | CNPJ do Local de Retirada com situação irregular na UF | NT 2026.007 (NF-e sem IE) | online |  |
| 170 | CNPJ do Autor de Evento com situação irregular na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 171 | IE do local de entrega não cadastrada | NT 2026.007 (NF-e sem IE) | online |  |
| 173 | IE do Local de Entrega com situação irregular na UF | NT 2026.007 (NF-e sem IE) | online |  |
| 175 | IE do local de Entrega não está ativa na UF | NT 2026.007 (NF-e sem IE) | online |  |
| 176 | IE do local de Entrega não informada | NT 2026.007 (NF-e sem IE) | online |  |
| 177 | CNPJ do Local de Entrega com situação irregular na UF | NT 2026.007 (NF-e sem IE) | online |  |
| 178 | CNPJ [XX.XXX.XXX/XXXX-DV] do emitente não cadastrado na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 179 | CNPJ [XX.XXX.XXX/XXXX-DV] do emitente com situação irregular na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 180 | Código Regime Tributário do emitente diverge do cadastro na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 181 | CNPJ [XX.XXX.XXX/XXXX-DV] do destinatário não cadastrado na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 182 | CNPJ [XX.XXX.XXX/XXXX-DV] do Destinatário com situação irregular na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 183 | CNPJ [XX.XXX.XXX/XXXX-DV] do Local de Retirada não cadastrado na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 184 | CNPJ [XX.XXX.XXX/XXXX-DV] do Local de Retirada com situação irregular na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 185 | CNPJ [XX.XXX.XXX/XXXX-DV] do Local de Entrega não cadastrado na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 186 | CNPJ [XX.XXX.XXX/XXXX-DV] do Local de Entrega com situação irregular na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 187 | CNPJ [XX.XXX.XXX/XXXX-DV] do Autor de Evento não cadastrado na Receita Federal | NT 2026.007 (NF-e sem IE) | online |  |
| 188 | Evento de NF-e de contribuinte exclusivo do IBS/CBS deve ser autorizado na SVRS | NT 2026.007 (NF-e sem IE) | offline |  |
| 201 | Número máximo de numeração a inutilizar ultrapassou o limite | MOC 7.0 Anexo I | servico |  |
| 203 | Emissor não habilitado para emissão da NF-e | MOC 7.0 Anexo I | online |  |
| 204 | Duplicidade de NF-e [nRec:999999999999999] | MOC 7.0 Anexo I | online |  |
| 205 | NF-e está denegada na base de dados da SEFAZ [nRec:999999999999999] | MOC 7.0 Anexo I | online |  |
| 206 | NF-e já está inutilizada na Base de Dados da SEFAZ | MOC 7.0 Anexo I | online |  |
| 207 | CNPJ do emitente inválido | MOC 7.0 Anexo I | offline | sim |
| 208 | CNPJ do destinatário inválido | MOC 7.0 Anexo I | offline | sim |
| 209 | IE do emitente inválida | NT 2026.007 (NF-e sem IE) | offline |  |
| 210 | IE do destinatário inválida | MOC 7.0 Anexo I | offline |  |
| 211 | IE do substituto inválida | MOC 7.0 Anexo I | offline |  |
| 212 | Data de emissão NF-e posterior a data de recebimento | MOC 7.0 Anexo I | servico |  |
| 213 | CNPJ-Base do Emitente difere do CNPJ-Base do Certificado Digital | MOC 7.0 Anexo I | online |  |
| 214 | Tamanho da mensagem excedeu o limite estabelecido | MOC 7.0 Anexo I | offline |  |
| 215 | Falha no esquema XML | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 217 | NF-e não consta na base de dados da SEFAZ | MOC 7.0 Anexo I | servico |  |
| 218 | NF-e já está cancelada na base de dados da SEFAZ [nRec:999999999999999] | MOC 7.0 Anexo I | online |  |
| 219 | Circulação da NF-e verificada | MOC 7.0 Anexo I | servico |  |
| 220 | Destinatário com identificação igual à identificação do emitente | MOC 7.0 Anexo I | offline | sim |
| 221 | Confirmado o recebimento da NF-e pelo destinatário | MOC 7.0 Anexo I | servico |  |
| 222 | Protocolo de Autorização de Uso difere do cadastrado | MOC 7.0 Anexo I | servico |  |
| 223 | CNPJ/CPF do transmissor do lote difere do CNPJ/CPF do transmissor da consulta | MOC 7.0 Anexo I | servico |  |
| 224 | A faixa inicial é maior que a faixa final | MOC 7.0 Anexo I | servico |  |
| 225 | Falha no Schema XML do lote de NFe | MOC 7.0 Anexo I | offline | sim |
| 226 | Código da UF do Emitente diverge da UF autorizadora | NT 2026.007 (NF-e sem IE) | online |  |
| 227 | CPF do Emitente difere do CPF do Certificado Digital | MOC 7.0 Anexo I | online |  |
| 228 | Data de Emissão muito atrasada | NT 2026.002 (DANFE simplificado/offline) | online |  |
| 229 | Rejei ão:IEdoemitentenãoinformada | NT 2026.007 (NF-e sem IE) | offline | sim |
| 230 | IE do emitente não cadastrada | MOC 7.0 Anexo I | online |  |
| 231 | IE do emitente não vinculada ao CNPJ | MOC 7.0 Anexo I | offline |  |
| 232 | IE do destinatário não informada | MOC 7.0 Anexo I | online |  |
| 233 | IE do destinatário não cadastrada | MOC 7.0 Anexo I | online |  |
| 234 | IE do destinatário não vinculada ao CNPJ | MOC 7.0 Anexo I | offline |  |
| 235 | Inscrição SUFRAMA inválida | MOC 7.0 Anexo I | offline |  |
| 236 | Chave de Acesso com dígito verificador inválido | MOC 7.0 Anexo I | servico | sim |
| 237 | CPF do destinatário inválido | MOC 7.0 Anexo I | offline | sim |
| 239 | Versão do arquivo XML não suportada (NT 2108.004) | MOC 7.0 Anexo I | offline |  |
| 240 | Irregularidade Fiscal do Emitente | MOC 7.0 Anexo I | servico |  |
| 241 | Um número da faixa já foi utilizado | MOC 7.0 Anexo I | servico |  |
| 243 | XML Mal Formado | MOC 7.0 Anexo I | offline |  |
| 244 | Processo de Emissão pelo Contribuinte incompatível com a Série da NF | MOC 7.0 Anexo I | offline | sim |
| 245 | CNPJ Emitente não cadastrado | MOC 7.0 Anexo I | online |  |
| 246 | CNPJ Destinatário não cadastrado | NT 2026.007 (NF-e sem IE) | online |  |
| 247 | Sigla da UF do Emitente diverge da UF autorizadora | NT 2026.007 (NF-e sem IE) | online |  |
| 248 | UF do Recibo diverge da UF autorizadora | MOC 7.0 Anexo I | servico |  |
| 249 | UF da Chave de Acesso diverge da UF autorizadora | NT 2026.007 (NF-e sem IE) | online |  |
| 250 | UF diverge da UF autorizadora | MOC 7.0 Anexo I | servico |  |
| 251 | UF/Município destinatário não pertence a SUFRAMA | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 252 | Ambiente informado diverge do Ambiente de recebimento | MOC 7.0 Anexo I | online |  |
| 253 | Digito Verificador da chave de acesso composta inválida | MOC 7.0 Anexo I | offline |  |
| 254 | NF-e não possui NF referenciada | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 255 | NF-e possui mais de uma NF referenciada | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 256 | Uma NF-e da faixa já está inutilizada na Base de dados da SEFAZ | MOC 7.0 Anexo I | servico |  |
| 257 | Solicitante não habilitado para emissão da NF-e | MOC 7.0 Anexo I | servico |  |
| 258 | CNPJ da consulta inválido | MOC 7.0 Anexo I | servico |  |
| 259 | CNPJ da consulta não cadastrado como contribuinte na UF | MOC 7.0 Anexo I | servico |  |
| 260 | IE da consulta inválida | MOC 7.0 Anexo I | servico |  |
| 261 | IE da consulta não cadastrada como contribuinte na UF | MOC 7.0 Anexo I | servico |  |
| 262 | UF não fornece consulta por CPF | MOC 7.0 Anexo I | servico |  |
| 263 | CPF da consulta inválido | MOC 7.0 Anexo I | servico |  |
| 264 | CPF da consulta não cadastrado como contribuinte na UF | MOC 7.0 Anexo I | servico |  |
| 265 | Sigla da UF da consulta difere da UF do Web Service | MOC 7.0 Anexo I | servico |  |
| 266 | Série utilizada não permitida no Web Service | MOC 7.0 Anexo I | servico |  |
| 267 | Chave de Acesso referenciada inexistente [nRef: xxx] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 268 | NF Complementar referencia uma outra NF-e Complementar [nRef: xxx] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 269 | CNPJ/CPF Emitente da NF-e difere do | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 270 | Código Município do Fato Gerador de ICMS inexistente | MOC 7.0 Anexo I | offline | sim |
| 271 | Código Município do Fato Gerador: difere da UF do emitente | MOC 7.0 Anexo I | offline | sim |
| 272 | Código Município do Emitente inexistente | MOC 7.0 Anexo I | offline |  |
| 273 | Código Município do Emitente: difere da UF do emitente | MOC 7.0 Anexo I | offline | sim |
| 274 | Código Município do Destinatário inexistente | MOC 7.0 Anexo I | offline | sim |
| 275 | Código Município do Destinatário: difere da UF do Destinatário | MOC 7.0 Anexo I | offline | sim |
| 276 | Código Município do Local de Retirada inexistente | MOC 7.0 Anexo I | offline | sim |
| 277 | Código Município do Local de Retirada: difere da UF do Local de Retirada | MOC 7.0 Anexo I | offline | sim |
| 278 | Código Município do Local de Entrega inexistente | MOC 7.0 Anexo I | offline | sim |
| 279 | Código Município do Local de Entrega: difere da UF do Local de Entrega | MOC 7.0 Anexo I | offline | sim |
| 280 | Certificado Transmissor inválido | MOC 7.0 Anexo I | online |  |
| 281 | Certificado Transmissor Data Validade | MOC 7.0 Anexo I | online |  |
| 282 | Certificado Transmissor sem CNPJ/CPF | MOC 7.0 Anexo I | online |  |
| 283 | Certificado Transmissor - erro Cadeia de Certificação | MOC 7.0 Anexo I | online |  |
| 284 | Certificado Transmissor revogado | MOC 7.0 Anexo I | online |  |
| 285 | Certificado Transmissor difere ICP-Brasil | MOC 7.0 Anexo I | online |  |
| 286 | Certificado Transmissor erro no acesso a LCR | MOC 7.0 Anexo I | online |  |
| 287 | Código Município do Fato Gerador de ISSQN inexistente [nItem:nnn] | MOC 7.0 Anexo I | offline | sim |
| 288 | Código Município do Fato Gerador do Transporte inexistente | MOC 7.0 Anexo I | offline |  |
| 289 | Código da UF informada diverge da UF solicitada | MOC 7.0 Anexo I | servico |  |
| 290 | Certificado Assinatura inválido | MOC 7.0 Anexo I | online |  |
| 291 | Certificado Assinatura Data Validade | MOC 7.0 Anexo I | online |  |
| 292 | Certificado de Assinatura sem CNPJ/CPF | MOC 7.0 Anexo I | online |  |
| 293 | Certificado Assinatura - erro Cadeia de Certificação | MOC 7.0 Anexo I | online |  |
| 294 | Certificado Assinatura revogado | MOC 7.0 Anexo I | online |  |
| 295 | Certificado Assinatura difere ICP-Brasil | MOC 7.0 Anexo I | online |  |
| 296 | Certificado Assinatura erro no acesso a LCR | MOC 7.0 Anexo I | online |  |
| 297 | Assinatura difere do calculado | MOC 7.0 Anexo I | offline | sim |
| 298 | Assinatura difere do padrão do Sistema | MOC 7.0 Anexo I | offline | sim |
| 300 | Tipo da IE do Destinatário difere de Não Contribuinte no cadastro da UF | NT 2025.001 (NFC-e QR-Code v3) | online |  |
| 304 | Pedido de Cancelamento para NF-e com evento da Suframa | MOC 7.0 Anexo I | servico |  |
| 305 | Destinatário bloqueado na UF [NT 2019.001] | MOC 7.0 Anexo I | online |  |
| 306 | IE do destinatário não está ativa na UF [NT 2019.001] | MOC 7.0 Anexo I | online |  |
| 315 | Data de Emissão anterior ao início da autorização de Nota Fiscal na UF | MOC 7.0 Anexo I | offline |  |
| 316 | Chave de Acesso referenciada com a mesma Chave de Acesso da Nota Fiscal atual [nOcor:nnn] | MOC 7.0 Anexo I | offline | sim |
| 317 | Rejei ão:NFmodelo1referenciadacomdatade | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 318 | Contranota de Produtor sem Nota Fiscal referenciada | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 319 | Contranota de Produtor não pode referenciar somente Nota Fiscal de entrada | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 320 | Contranota de Produtor referencia somente NF de outro emitente | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 321 | NF-e de devolução de mercadoria não possui | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 322 | NF de produtor referenciada com data de emissão inválida [nOcor:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 323 | CNPJ autorizado para download inválido | MOC 7.0 Anexo I | offline | sim |
| 324 | CNPJ do destinatário já autorizado para download | MOC 7.0 Anexo I | offline | sim |
| 325 | CPF autorizado para download inválido | MOC 7.0 Anexo I | offline | sim |
| 326 | CPF do destinatário já autorizado para download | MOC 7.0 Anexo I | offline | sim |
| 327 | CFOP inválido para Nota Fiscal de devolução ou de retorno de mercadoria [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 328 | CFOP de devolução de mercadoria para NF-e que não é de devolução ou de retorno de mercadoria [nItem: | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 329 | Número da DI /DSI inválido | MOC 7.0 Anexo I | offline |  |
| 330 | Informar o Valor da AFRMM na importação por via marítima | MOC 7.0 Anexo I | offline | sim |
| 331 | Informar o CNPJ do adquirente ou do encomendante nesta forma de importação | MOC 7.0 Anexo I | offline | sim |
| 332 | CNPJ do adquirente ou do encomendante da importação inválido | MOC 7.0 Anexo I | offline | sim |
| 333 | Informar a UF do adquirente ou do encomendante nesta forma de importação | MOC 7.0 Anexo I | offline | sim |
| 334 | Número do processo de drawback não informado na importação | MOC 7.0 Anexo I | offline | sim |
| 335 | Número do processo de drawback na importação inválido | MOC 7.0 Anexo I | offline |  |
| 336 | Informado o grupo de exportação no item em operação que não é com exterior [nItem: nnn] | MOC 7.0 Anexo I | offline | sim |
| 337 | CFOP inválido para emitente MEI (CRT=4) [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 338 | Número do processo de drawback não informado na exportação | MOC 7.0 Anexo I | offline | sim |
| 339 | Número do processo de drawback na exportação inválido | MOC 7.0 Anexo I | offline |  |
| 340 | Não informado o grupo de exportação indireta no item | MOC 7.0 Anexo I | offline | sim |
| 341 | Número do registro de exportação inválido | MOC 7.0 Anexo I | offline |  |
| 342 | Chave de Acesso informada na Exportação Indireta com DV inválido | MOC 7.0 Anexo I | offline | sim |
| 343 | Modelo da NF-e informada na Exportação Indireta diferente de 55 | MOC 7.0 Anexo I | offline | sim |
| 344 | Duplicidade de NF-e informada na Exportação Indireta (Chave de Acesso informada mais de uma vez) | MOC 7.0 Anexo I | online |  |
| 345 | Chave de Acesso informada na Exportação Indireta não consta como NF-e referenciada | MOC 7.0 Anexo I | online |  |
| 346 | Somatório das quantidades informadas na Exportação Indireta não corresponde a quantidade total do it | MOC 7.0 Anexo I | offline | sim |
| 347 | Informada IE do substituto tributário em operação que não é interestadual | MOC 7.0 Anexo I | offline | sim |
| 348 | NFC-e com grupo RECOPI | MOC 7.0 Anexo I | offline |  |
| 349 | Número RECOPI não informado | MOC 7.0 Anexo I | offline |  |
| 350 | Número RECOPI inválido | MOC 7.0 Anexo I | offline |  |
| 351 | Valor do ICMS da Operação no CST=51 difere do produto BC e Alíquota [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 352 | Valor do ICMS Diferido no CST=51 difere do produto Valor ICMS Operação e percentual diferimento [nIt | MOC 7.0 Anexo I | offline | sim |
| 353 | Valor do ICMS no CST=51 não corresponde a diferença do ICMS operação e ICMS diferido [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 354 | Informado grupo de devolução de tributos para NF-e que não tem finalidade de devolução de mercadoria | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 355 | Informar o local de saída do Pais no caso da exportação | MOC 7.0 Anexo I | offline | sim |
| 356 | Informar o local de saída do Pais somente no caso da exportação | MOC 7.0 Anexo I | offline | sim |
| 357 | Chave de Acesso do grupo de Exportação Indireta inexistente [nRef: xxx] | MOC 7.0 Anexo I | offline |  |
| 358 | Chave de Acesso do grupo de Exportação Indireta cancelada ou denegada [nRef: xxx] | MOC 7.0 Anexo I | online |  |
| 359 | NF-e de venda a Órgão Público sem informar a Nota de Empenho | MOC 7.0 Anexo I | offline |  |
| 360 | NF-e com Nota de Empenho inválida para a UF. | MOC 7.0 Anexo I | offline |  |
| 361 | NF-e com Nota de Empenho inexistente na UF. | MOC 7.0 Anexo I | offline |  |
| 362 | Venda de combustível sem informação do Transportador | MOC 7.0 Anexo I | offline |  |
| 363 | IE do substituto tributário idêntica à IE do emitente ou do destinatário | MOC 7.0 Anexo I | offline | sim |
| 364 | Total do valor da dedução do ISS difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 365 | Total de outras retenções difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 366 | Total do desconto incondicionado ISS difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 367 | Total do desconto condicionado ISS difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 368 | Total de ISS retido difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 369 | Não informado o grupo avulsa na emissão pelo Fisco | MOC 7.0 Anexo I | offline | sim |
| 370 | Processo de emissão pelo Fisco com Tipo de Emissão inválido | MOC 7.0 Anexo I | offline | sim |
| 372 | Destinatário com identificação de estrangeiro com caracteres inválidos | MOC 7.0 Anexo I | offline | sim |
| 373 | Descrição do primeiro item diferente de NOTA FISCAL EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR F | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 374 | CFOP incompatível com o grupo de tributação [nItem: nnn] | MOC 7.0 Anexo I | offline | sim |
| 375 | NF-e com lançamento relativo a Cupom Fiscal referencia uma NFC-e [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 376 | Data do Desembaraço Aduaneiro inválida [nItem: nnn] | MOC 7.0 Anexo I | offline |  |
| 377 | Código de País do destinatário inexistente | MOC 7.0 Anexo I | offline |  |
| 378 | Grupo de Combustível sem a informação de Encerrante [nItem: nnn] | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 379 | Grupo de Encerrante na NF-e (modelo 55) para CFOP diferente de venda de combustível para consumidor  | MOC 7.0 Anexo I | offline | sim |
| 380 | Valor do Encerrante final não é superior ao Encerrante inicial [nItem: nnn] | MOC 7.0 Anexo I | offline | sim |
| 381 | Grupo de tributação ICMS90, informando dados do ICMS-ST [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 382 | CFOP não permitido para o CST informado [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 383 | Item com CSOSN indevido [nItem: nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 384 | CSOSN não permitido para a UF [nItem: nnn] | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 385 | Grupo de tributação ICMSSN900, informando dados do ICMS-ST [nItem: nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 386 | CFOP não permitido para o CSOSN informado [nItem: nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 387 | Código de Enquadramento Legal do IPI inválido [nItem: nnn] | MOC 7.0 Anexo I | offline |  |
| 388 | Código de Situação Tributária do IPI incompatível com o Código de Enquadramento Legal do IPI [nItem: | MOC 7.0 Anexo I | online |  |
| 389 | Código Município ISSQN inexistente [nItem:nnn] | MOC 7.0 Anexo I | offline | sim |
| 390 | Nota Fiscal com grupo de devolução de Tributos [nItem: nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 391 | Não informados os dados do cartão de crédito / débito nas Formas de Pagamento da Nota Fiscal [nOcor: | NT 2025.001 (NFC-e QR-Code v3) | offline | sim |
| 392 | Não informados os dados da operação de pagamento por cartão de crédito / débito | NT 2025.001 (NFC-e QR-Code v3) | online |  |
| 393 | NF-e com o grupo de Informações Suplementares | MOC 7.0 Anexo I | offline | sim |
| 394 | Nota Fiscal sem a informação do QR-Code | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 395 | Endereço do site da UF da Consulta via QR- Code diverge do previsto | NT 2026.002 (DANFE simplificado/offline) | online |  |
| 396 | Parâmetro do QR-Code inexistente: [Param: xxx] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 397 | Parâmetro do QR-Code divergente da Nota Fiscal (idDest) | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 398 | Parâmetro Versão informada no QR-Code diverge do previsto [Param: xxx]. | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 399 | Parâmetro de Identificação do destinatário no QR-Code para Nota Fiscal sem identificação do destinat | MOC 7.0 Anexo I | offline |  |
| 400 | Parâmetro do QR-Code não está no formato hexadecimal: [Nome do parâmetro do QR Code: xxx)] | MOC 7.0 Anexo I | offline |  |
| 401 | CPF do emitente inválido | MOC 7.0 Anexo I | offline | sim |
| 402 | XML da área de dados com codificação diferente de UTF-8 | MOC 7.0 Anexo I | offline |  |
| 403 | O grupo de informações da NF-e avulsa é de uso exclusivo do Fisco | MOC 7.0 Anexo I | offline | sim |
| 404 | Uso de prefixo de namespace não permitido | MOC 7.0 Anexo I | offline |  |
| 407 | Rejei ão:NFC-ecom rCodenaversão3 | NT 2025.001 (NFC-e QR-Code v3) | offline |  |
| 408 | Evento não disponível para Autor pessoa física | MOC 7.0 Anexo I | servico |  |
| 410 | UF informada no campo cUF não é atendida pelo WebService (NT 2018.004) | MOC 7.0 Anexo I | online |  |
| 417 | Total do ICMS superior ao valor limite estabelecido | MOC 7.0 Anexo I | online |  |
| 418 | Total do ICMS ST superior ao valor limite estabelecido | MOC 7.0 Anexo I | online |  |
| 434 | NF-e sem indicativo do intermediador (NT 2020.006) | MOC 7.0 Anexo I | offline | sim |
| 435 | NF-e não pode ter o indicativo do intermediador (NT 2020.006) | MOC 7.0 Anexo I | offline | sim |
| 436 | Informado 99-Outros como meio de pagamento (NT 2020.006) | MOC 7.0 Anexo I | offline | sim |
| 437 | CNPJ da instituição de pagamento inválido | NT 2025.001 (NFC-e QR-Code v3) | offline | sim |
| 438 | Obrigatória as informações do intermediador da transação para operação por site de terceiros (NT 202 | MOC 7.0 Anexo I | offline | sim |
| 439 | Informações do intermediador da transação para operação por site de terceiros preenchido indevidamen | MOC 7.0 Anexo I | offline | sim |
| 440 | CNPJ do intermediador da transação inválido (NT 2020.006) | MOC 7.0 Anexo I | offline | sim |
| 443 | Código da bandeira de cartão de crédito e/ou débito inexistente | NT 2025.001 (NFC-e QR-Code v3) | offline |  |
| 444 | NFC-e com qrCode na versão 2 para Pessoa Física | NT 2025.001 (NFC-e QR-Code v3) | offline | sim |
| 445 | Parâmetro assinatura não deve ser informado no qrCode | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 450 | Modelo da NF-e diferente de 55 | MOC 7.0 Anexo I | online |  |
| 451 | Processo de Emissão pelo Fisco incompatível com a Série da NF | MOC 7.0 Anexo I | offline | sim |
| 452 | Solicitada resposta assíncrona para Lote com somente 1 (uma) | NT 2025.001 (NFC-e QR-Code v3) | offline |  |
| 453 | Ano de inutilização não pode ser superior ao Ano atual | MOC 7.0 Anexo I | servico |  |
| 454 | Ano de inutilização não pode ser inferior a 2006 | MOC 7.0 Anexo I | servico |  |
| 455 | Órgão Autor do evento diferente da UF da Chave de Acesso | MOC 7.0 Anexo I | servico |  |
| 461 | Informado campos de percentual de GLP e/ou GLGNn e/ou GLGNi para produto diferente de GLP [nItem: 99 | MOC 7.0 Anexo I | offline | sim |
| 462 | Código Identificador do CSC no QR-Code não cadastrado na SEFAZ | MOC 7.0 Anexo I | online |  |
| 463 | Código Identificador do CSC no QR-Code foi revogado pela empresa | MOC 7.0 Anexo I | online |  |
| 464 | Código de Hash no QR-Code difere do calculado | MOC 7.0 Anexo I | offline |  |
| 465 | Número de Controle da FCI inexistente | MOC 7.0 Anexo I | online |  |
| 466 | Evento com Tipo de Autor incompatível | MOC 7.0 Anexo I | servico |  |
| 467 | Dados da NF-e divergentes do EPEC [tag: xxxx] | MOC 7.0 Anexo I | offline |  |
| 468 | NF-e com Tipo Emissão = 4, sem EPEC correspondente | MOC 7.0 Anexo I | offline |  |
| 471 | Informado NCM=00 indevidamente | MOC 7.0 Anexo I | offline | sim |
| 472 | CPF consultado difere do CPF do Certificado Digital | MOC 7.0 Anexo I | servico |  |
| 474 | Parâmetro assinatura deve ser informado no qrCode | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 476 | Código da UF diverge da UF da primeira NF-e do Lote | MOC 7.0 Anexo I | online |  |
| 477 | Código do órgão diverge do órgão do primeiro evento do Lote | MOC 7.0 Anexo I | servico |  |
| 478 | Local da entrega não informado para faturamento direto de veículos novos | MOC 7.0 Anexo I | offline |  |
| 479 | Data de Emissão anterior a data de credenciamento ou anterior a Data de Abertura do estabelecimento | MOC 7.0 Anexo I | offline |  |
| 480 | Código Município do Emitente diverge do cadastrado na UF | MOC 7.0 Anexo I | online |  |
| 481 | Código Regime Tributário do emitente diverge do cadastro na SEFAZ | MOC 7.0 Anexo I | online |  |
| 482 | Código do Município do Destinatário diverge do cadastrado na UF | MOC 7.0 Anexo I | online |  |
| 483 | Valor do desconto maior que valor do produto [nItem: nnn] | MOC 7.0 Anexo I | offline | sim |
| 484 | Chave de Acesso com tipo de emissão diferente de 4 (posição 35 da Chave de Acesso) | MOC 7.0 Anexo I | servico |  |
| 485 | Duplicidade de numeração do EPEC (Modelo, CNPJ ou CPF, Série e Número) | MOC 7.0 Anexo I | servico |  |
| 486 | Não informado o Grupo de Autorização para UF que exige a identificação do Escritório de Contabilidad | MOC 7.0 Anexo I | offline |  |
| 487 | Escritório de Contabilidade não cadastrado na SEFAZ | MOC 7.0 Anexo I | online |  |
| 488 | Vendas do Emitente incompatíveis com o Porte da Empresa | MOC 7.0 Anexo I | offline |  |
| 489 | CNPJ informado inválido (DV ou zeros) | MOC 7.0 Anexo I | offline | sim |
| 490 | CPF informado inválido (DV ou zeros) | MOC 7.0 Anexo I | servico |  |
| 491 | O tpEvento informado inválido | MOC 7.0 Anexo I | offline |  |
| 492 | O verEvento informado inválido | MOC 7.0 Anexo I | offline |  |
| 493 | Evento não atende o Schema XML específico | MOC 7.0 Anexo I | offline |  |
| 494 | Chave de Acesso inexistente [chNFe:99999999999999999999999999999999999999999999] | MOC 7.0 Anexo I | servico |  |
| 495 | CPF do Emitente com Série incompatível | MOC 7.0 Anexo I | offline | sim |
| 501 | Prazo de cancelamento superior ao previsto na Legislação | MOC 7.0 Anexo I | servico |  |
| 502 | Erro na Chave de Acesso - Campo Id não corresponde à concatenação dos campos correspondentes | MOC 7.0 Anexo I | online | sim |
| 503 | CNPJ do emitente com Série incompatível | MOC 7.0 Anexo I | offline | sim |
| 504 | Data de Entrada/Saída posterior ao permitido | MOC 7.0 Anexo I | offline |  |
| 505 | Data de Entrada/Saída anterior ao permitido | MOC 7.0 Anexo I | online |  |
| 506 | Data de Saída menor que a Data de Emissão | MOC 7.0 Anexo I | offline | sim |
| 508 | CST incompatível na operação com Não Contribuinte [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 509 | Informado código de município diferente de “9999999” para operação com o exterior | MOC 7.0 Anexo I | offline | sim |
| 510 | Operação com Exterior e Código País destinatário é 1058 (Brasil) ou não informado | MOC 7.0 Anexo I | offline | sim |
| 511 | Não é de Operação com Exterior e Código País destinatário difere de 1058 (Brasil) | MOC 7.0 Anexo I | offline | sim |
| 512 | CNPJ do Local de Retirada inválido | MOC 7.0 Anexo I | offline | sim |
| 513 | Código Município do Local de Retirada deve ser 9999999 para UF retirada = “EX”. | MOC 7.0 Anexo I | offline | sim |
| 514 | CNPJ do Local de Entrega inválido | MOC 7.0 Anexo I | offline | sim |
| 515 | Código Município do Local de Entrega deve ser 9999999 para UF entrega = “EX”. | MOC 7.0 Anexo I | offline | sim |
| 516 | Falha no schema XML – inexiste a tag raiz esperada para a mensagem | MOC 7.0 Anexo I | offline |  |
| 517 | Falha no schema XML – inexiste atributo versao na tag raiz da mensagem | MOC 7.0 Anexo I | offline |  |
| 518 | CFOP de entrada para NF-e de saída | MOC 7.0 Anexo I | offline | sim |
| 519 | CFOP de saída para NF-e de entrada | MOC 7.0 Anexo I | offline | sim |
| 520 | CFOP de Operação com Exterior e UF destinatário difere de “EX” | MOC 7.0 Anexo I | offline | sim |
| 521 | Operação Interna e UF do emitente difere da UF do destinatário/remetente contribuinte do ICMS | MOC 7.0 Anexo I | offline |  |
| 522 | Chave de Acesso referenciada com UF inválida[nOcor:nnn] | MOC 7.0 Anexo I | offline | sim |
| 523 | CFOP não é de Operação Estadual e UF emitente igual à UF destinatário [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 524 | Chave de Acesso referenciada com Ano-Mês inválido [nOcor: 999] | MOC 7.0 Anexo I | offline | sim |
| 525 | CFOP de Importação e não informado dados da DI [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 526 | Consulta a uma Chave de Acesso muito antiga | MOC 7.0 Anexo I | servico |  |
| 527 | Operação de Exportação com informação de ICMS incompatível | MOC 7.0 Anexo I | offline | sim |
| 528 | Valor do ICMS difere do produto BC e Alíquota [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 529 | CST incompatível na operação com Contribuinte Isento de Inscrição Estadual [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 530 | Operação com tributação de ISSQN sem informar a Inscrição Municipal | MOC 7.0 Anexo I | offline | sim |
| 531 | Total da BC ICMS difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 532 | Total do ICMS difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 533 | Total da BC ICMS-ST difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 534 | Total do ICMS-ST difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 535 | Total do Frete difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 536 | Total do Seguro difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 537 | Total do Desconto difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 538 | Total do IPI difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 539 | Duplicidade de NF-e com diferença na Chave de Acesso [chNFe: 999999999999999999999999999999999999999 | MOC 7.0 Anexo I | online |  |
| 540 | CPF do Local de Retirada inválido | MOC 7.0 Anexo I | offline | sim |
| 541 | CPF do Local de Entrega inválido | MOC 7.0 Anexo I | offline | sim |
| 542 | CNPJ do Transportador inválido | MOC 7.0 Anexo I | offline | sim |
| 543 | CPF do Transportador inválido | MOC 7.0 Anexo I | offline | sim |
| 544 | IE do Transportador inválida | MOC 7.0 Anexo I | offline |  |
| 545 | NF-e de devolução com valor total superior a NF-e devolvida | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 546 | NF-e de devolução com valor do ICMS superior a NF-e devolvida | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 547 | Chave de Acesso referenciada com Dígito Verificador inválido[nOcor:nnn] | MOC 7.0 Anexo I | offline | sim |
| 548 | Rejei ão:NFmodelo1referenciadacomdatade | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 549 | Rejei ão:CNPJdaNFreferenciadade rodutor | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 550 | Rejei ão:CPFdaNFreferenciadade rodutor | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 551 | IE da NF referenciada de produtor inválido | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 552 | Chave de Acesso referenciada com CNPJ/CPF inválido[nOcor:nnn] | MOC 7.0 Anexo I | offline | sim |
| 553 | Tipo autorizador do recibo diverge do Órgão Autorizador. | MOC 7.0 Anexo I | servico |  |
| 554 | IE do Emitente informada como ISENTO indevidamente | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 556 | Justificativa de entrada em contingência não deve ser informada para tipo de emissão normal | MOC 7.0 Anexo I | offline | sim |
| 557 | A Justificativa de entrada em contingência deve ser informada | MOC 7.0 Anexo I | offline | sim |
| 558 | Data de entrada em contingência posterior a data de recebimento | MOC 7.0 Anexo I | online |  |
| 559 | UF do Transportador não informada | MOC 7.0 Anexo I | offline | sim |
| 560 | CNPJ base/CPF do emitente difere do CNPJ base/CPF da primeira NF-e do lote recebido | MOC 7.0 Anexo I | offline |  |
| 561 | Mês de Emissão informado na Chave de Acesso difere do Mês de Emissão da NF-e | MOC 7.0 Anexo I | servico |  |
| 562 | Código Numérico informado na Chave de Acesso difere do Código Numérico da NF-e [chNFe:99999999999999 | MOC 7.0 Anexo I | servico |  |
| 563 | Já existe pedido de Inutilização com a mesma faixa de inutilização | MOC 7.0 Anexo I | servico |  |
| 564 | Total do Produto / Serviço difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 565 | Falha no schema XML – inexiste a tag raiz esperada para o lote de NF-e | MOC 7.0 Anexo I | offline |  |
| 566 | NF-e de devolução com valor do FCP superior a NF-e devolvida | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 567 | NF-e de devolução com valor do ICMS da UF Destino superior a NF-e devolvida | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 568 | Falha no schema XML – inexiste atributo versao na tag raiz do lote de NF-e | MOC 7.0 Anexo I | offline |  |
| 569 | Data de entrada em contingência muito atrasada | MOC 7.0 Anexo I | offline | sim |
| 570 | Tipo de Emissão 3, 6 ou 7 só é válido nas contingências SCAN/SVC | MOC 7.0 Anexo I | online |  |
| 571 | Processo de emissão pelo Fisco com Certificado de Transmissão incompatível | MOC 7.0 Anexo I | online |  |
| 572 | Erro Atributo ID do evento não corresponde a concatenação dos campos (“ID” + tpEvento + chNFe + nSeq | MOC 7.0 Anexo I | servico |  |
| 573 | Duplicidade de Evento | MOC 7.0 Anexo I | servico |  |
| 574 | O autor do evento diverge do emissor da NF-e | MOC 7.0 Anexo I | servico |  |
| 575 | O autor do evento diverge do destinatário da NF-e | MOC 7.0 Anexo I | servico |  |
| 576 | O autor do evento não é um órgão autorizado a gerar o evento | MOC 7.0 Anexo I | servico |  |
| 577 | A data do evento não pode ser menor que a data de emissão da NF-e | MOC 7.0 Anexo I | servico |  |
| 578 | A data do evento não pode ser maior que a data do processamento | MOC 7.0 Anexo I | servico |  |
| 579 | A data do evento não pode ser menor que a data de autorização para NF-e não emitida em contingência | MOC 7.0 Anexo I | servico |  |
| 580 | O evento exige uma NF-e autorizada | MOC 7.0 Anexo I | servico |  |
| 581 | NF-e de devolução com valor do FCP da UF Destino superior a NF-e devolvida | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 583 | Valor da assinatura do qrCode difere do valor calculado | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 587 | Usar somente o namespace padrão da NF-e | MOC 7.0 Anexo I | offline |  |
| 588 | Não é permitida a presença de caracteres de edição no início/fim da mensagem ou entre as tags da men | MOC 7.0 Anexo I | offline |  |
| 589 | Número do NSU informado superior ao maior NSU do Ambiente Nacional | MOC 7.0 Anexo I | servico |  |
| 590 | Informado CST para emissor do Simples Nacional (CRT=1) | MOC 7.0 Anexo I | offline | sim |
| 591 | Informado CSOSN para emissor que não é do Simples Nacional (CRT diferente de 1) | MOC 7.0 Anexo I | offline | sim |
| 592 | A NF-e deve ter pelo menos um item de produto sujeito ao ICMS. | MOC 7.0 Anexo I | offline | sim |
| 593 | CNPJ-Base consultado difere do CNPJ-Base do Certificado Digital | MOC 7.0 Anexo I | servico |  |
| 594 | O número de sequencia do evento informado é maior que o permitido | MOC 7.0 Anexo I | servico |  |
| 595 | Obrigatória a informação da justificativa do evento. | MOC 7.0 Anexo I | servico |  |
| 596 | Evento apresentado fora do prazo: [prazo vigente] | MOC 7.0 Anexo I | servico |  |
| 597 | CFOP de Importação e não informado dados de IPI | MOC 7.0 Anexo I | offline | sim |
| 598 | NF-e emitida em ambiente de homologação com Razão Social do destinatário diferente de NF-E EMITIDA E | MOC 7.0 Anexo I | offline | sim |
| 599 | CFOP de Importação e não informado dados de II [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 600 | CSOSN incompatível na operação com Não Contribuinte [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 601 | Total do II difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 602 | Total do PIS difere do somatório dos itens sujeitos ao ICMS | MOC 7.0 Anexo I | offline | sim |
| 603 | Total da COFINS difere do somatório dos itens sujeitos ao ICMS | MOC 7.0 Anexo I | offline | sim |
| 604 | Total do vOutro difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 605 | Total do vServ difere do somatório do vProd dos itens sujeitos ao ISSQN | MOC 7.0 Anexo I | offline | sim |
| 606 | Total do vBC do ISS difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 607 | Total do ISS difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 608 | Total do PIS difere do somatório dos itens sujeitos ao ISSQN | MOC 7.0 Anexo I | offline | sim |
| 609 | Total da COFINS difere do somatório dos itens sujeitos ao ISSQN | MOC 7.0 Anexo I | offline | sim |
| 610 | Total da NF difere do somatório dos Valores que compõem o valor Total da NF | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 611 | GTIN (cEAN) inválido [nItem:999] | MOC 7.0 Anexo I | offline | sim |
| 612 | GTIN da unidade tributável (cEANTrib) inválido [nItem:999] | MOC 7.0 Anexo I | offline | sim |
| 613 | Chave de Acesso difere da existente em BD | MOC 7.0 Anexo I | servico |  |
| 614 | Chave de Acesso inválida (Código UF inválido) | MOC 7.0 Anexo I | servico |  |
| 615 | Chave de Acesso inválida (Ano < 06 ou Ano maior que Ano Corrente) | MOC 7.0 Anexo I | servico |  |
| 616 | Chave de Acesso inválida (Mês < 1 ou Mês > 12) | MOC 7.0 Anexo I | servico |  |
| 617 | Chave de Acesso inválida (CNPJ/CPF zerado ou dígito inválido) | MOC 7.0 Anexo I | servico |  |
| 618 | Chave de Acesso inválida (modelo diferente de 55 e 65) | MOC 7.0 Anexo I | servico |  |
| 619 | Chave de Acesso inválida (número NF = 0) | MOC 7.0 Anexo I | servico |  |
| 621 | CPF Emitente não cadastrado | MOC 7.0 Anexo I | online |  |
| 622 | IE emitente não vinculada ao CPF | MOC 7.0 Anexo I | offline |  |
| 623 | CPF Destinatário não cadastrado | MOC 7.0 Anexo I | online |  |
| 624 | IE Destinatário não vinculada ao CPF | MOC 7.0 Anexo I | offline |  |
| 625 | Inscrição SUFRAMA deve ser informada na venda com isenção para ZFM [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 626 | CFOP de operação isenta para ZFM diferente do previsto [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 627 | O valor do ICMS desonerado deve ser informado [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 628 | Total da NF superior ao valor limite estabelecido pela SEFAZ [Limite] | MOC 7.0 Anexo I | online |  |
| 629 | Valor do Produto difere do produto Valor Unitário de Comercialização e Quantidade Comercial [nItem:  | MOC 7.0 Anexo I | offline | sim |
| 630 | Valor do Produto difere do produto Valor Unitário de Tributação e Quantidade Tributável [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 631 | CNPJ-Base do Destinatário difere do CNPJ-Base do Certificado Digital | MOC 7.0 Anexo I | servico |  |
| 632 | Solicitação fora de prazo, a NF-e não está mais disponível para download | MOC 7.0 Anexo I | servico |  |
| 633 | NF-e indisponível para download devido a ausência de Manifestação do Destinatário | MOC 7.0 Anexo I | servico |  |
| 634 | Destinatário da NF-e não tem o mesmo CNPJ raiz do solicitante do download | MOC 7.0 Anexo I | servico |  |
| 635 | NF-e com mesmo número e série já transmitida e aguardando processamento | MOC 7.0 Anexo I | offline |  |
| 636 | O tipo do evento de cancelamento não corresponde ao tipo do evento a ser cancelado | MOC 7.0 Anexo I | servico |  |
| 638 | A quantidade de Pedidos de Prorrogação 1º prazo excede o valor limite de 20 Pedidos de Prorrogação a | MOC 7.0 Anexo I | servico |  |
| 639 | A quantidade de Pedidos de Prorrogação 2° prazo excede o valor limite de 20 Pedidos de Prorrogação a | MOC 7.0 Anexo I | servico |  |
| 640 | CNPJ/CPF do interessado não possui permissão para consultar esta NF-e | MOC 7.0 Anexo I | servico |  |
| 641 | A data do evento não pode ser menor que a data de autorização para o evento | MOC 7.0 Anexo I | servico |  |
| 650 | Evento de "Ciência da Emissão" para NF-e Cancelada ou Denegada | MOC 7.0 Anexo I | servico |  |
| 651 | Evento de "Desconhecimento da Operação" para NF-e Cancelada ou Denegada | MOC 7.0 Anexo I | servico |  |
| 652 | NF-e para emitente pessoa física | MOC 7.0 Anexo I | offline |  |
| 653 | NF-e Cancelada, arquivo indisponível para download | MOC 7.0 Anexo I | servico |  |
| 654 | NF-e Denegada, arquivo indisponível para download | MOC 7.0 Anexo I | servico |  |
| 655 | Evento de Ciência da Emissão informado após a manifestação final do destinatário | MOC 7.0 Anexo I | servico |  |
| 656 | Consumo indevido pelo aplicativo da empresa [det: DESC_ERRO] | MOC 7.0 Anexo I | offline |  |
| 657 | Código do Órgão diverge do órgão autorizador | MOC 7.0 Anexo I | servico |  |
| 658 | UF do destinatário da Chave de Acesso diverge da UF autorizadora | MOC 7.0 Anexo I | servico |  |
| 659 | Ano-Mês da Data de Emissão diverge do Ano_Mês da Chave de Acesso | MOC 7.0 Anexo I | servico |  |
| 660 | CFOP de Combustível e não informado grupo de combustível da NF-e [nItem: nnn] | MOC 7.0 Anexo I | offline |  |
| 661 | NF-e já existente para o número do EPEC informado | MOC 7.0 Anexo I | servico |  |
| 662 | Numeração do EPEC está inutilizada na Base de Dados da SEFAZ | MOC 7.0 Anexo I | servico |  |
| 663 | Alíquota do ICMS com valor superior a 4 por cento na operação de saída interestadual com produtos im | MOC 7.0 Anexo I | offline |  |
| 669 | Local de retirada informado indevidamente | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 670 | Local de entrega informado indevidamente | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 672 | NF-e com DANFE Simplificado Tipo 2 com versão de qrCode não permitida | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 678 | NF referenciada com UF diferente desta NF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 679 | Chave de Acesso referenciada com Modelo inválido [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 680 | Chave de Acesso referenciada em duplicidade na NF-e [nOcor:nnn] | MOC 7.0 Anexo I | online |  |
| 681 | Proibido informar NF referenciada [nOcor: | NT 2026.002 (DANFE simplificado/offline) | online |  |
| 682 | Proibido referenciar NF de Produtor [nOcor: | NT 2026.002 (DANFE simplificado/offline) | online |  |
| 683 | Chave de Acesso referenciada com Número inválido[nOcor:nnn] | MOC 7.0 Anexo I | offline | sim |
| 684 | Duplicidade de Cupom Fiscal referenciado (Modelo, Número de Ordem e COO) [nOcor: 999] | NT 2026.002 (DANFE simplificado/offline) | online |  |
| 685 | Total do Valor Aproximado dos Tributos difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 686 | NF Complementar referencia Nota cancelada [nRef: xxx] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 687 | NF Complementar referencia uma NF-e denegada | MOC 7.0 Anexo I | online |  |
| 688 | NF referenciada de Produtor com IE inexistente [nRef: xxx] | MOC 7.0 Anexo I | online |  |
| 689 | NF referenciada de Produtor com IE não vinculada ao CNPJ/CPF informado [nRef: xxx] | MOC 7.0 Anexo I | online |  |
| 690 | Pedido de Cancelamento para NF-e com CT-e ou MDF-e | MOC 7.0 Anexo I | servico |  |
| 691 | Chave de Acesso da NF-e diverge da Chave de Acesso do EPEC [Chave EPEC: xxxxxxxxx] | MOC 7.0 Anexo I | offline |  |
| 692 | Existe EPEC registrado para esta Série e Número [Chave EPEC: xxxxxxxxxxx] | MOC 7.0 Anexo I | offline |  |
| 693 | Alíquota de ICMS superior à definida para a operação interestadual [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 694 | Não informado o grupo de ICMS para a UF de destino [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 695 | Informado indevidamente o grupo de ICMS para a UF de destino [nItem:999] | MOC 7.0 Anexo I | offline | sim |
| 696 | Operação com não contribuinte deve indicar operação com consumidor final | MOC 7.0 Anexo I | offline | sim |
| 697 | Alíquota interestadual do ICMS com origem diferente do previsto [nItem:999] | MOC 7.0 Anexo I | offline |  |
| 698 | Alíquota interestadual do ICMS incompatível com as UF envolvidas na operação [nItem:999] | MOC 7.0 Anexo I | offline |  |
| 699 | Percentual do ICMS Interestadual para a UF de destino difere do previsto para o ano da Data de Emiss | MOC 7.0 Anexo I | offline |  |
| 701 | Não informado Nota Fiscal referenciada (CFOP de Exportação Indireta) [nItem: nnn] | MOC 7.0 Anexo I | offline |  |
| 702 | NFC-e não é aceita pela UF do Emitente | MOC 7.0 Anexo I | offline |  |
| 703 | Data-Hora de Emissão posterior ao horário de recebimento | MOC 7.0 Anexo I | online |  |
| 704 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com Data-Hora de emissão atrasada | NT 2026.002 (DANFE simplificado/offline) | online |  |
| 705 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com data de entrada/saída | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 706 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 para operação de entrada | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 707 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 para operação interestadual ou com o exterior | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 708 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 não pode referenciar documento fiscal | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 709 | NFC-e com formato de DANFE inválido | MOC 7.0 Anexo I | offline | sim |
| 710 | NF-e com formato de DANFE inválido | MOC 7.0 Anexo I | offline | sim |
| 711 | NF-e com contingência off-line em operação não permitida | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 712 | NFC-e com contingência off-line para a UF | MOC 7.0 Anexo I | offline |  |
| 713 | Tipo de Emissão diferente de 6 ou 7 para contingência da SVC acessada | MOC 7.0 Anexo I | offline |  |
| 714 | NFC-e com contingência inválida (tpEmis=2, 4 (a critério da UF) ou 5) | MOC 7.0 Anexo I | online |  |
| 715 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com finalidade inválida | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 716 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 em operação não destinada a consumidor final | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 717 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 em operação não permitida | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 718 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 não deve informar IE de Substituto Tributário | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 719 | NF-e sem a identificação do destinatário | MOC 7.0 Anexo I | offline |  |
| 720 | Na operação com Exterior deve ser informada tag idEstrangeiro | MOC 7.0 Anexo I | offline | sim |
| 721 | Informado idEstrangeiro e Operação não é com consumidor final. | MOC 7.0 Anexo I | offline | sim |
| 722 | CFOP de Transporte Inexistente | MOC 7.0 Anexo I | offline |  |
| 724 | NF-e sem o nome do destinatário | MOC 7.0 Anexo I | offline |  |
| 725 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com CFOP inválido[nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 726 | NF-e sem a informação de endereço do destinatário | MOC 7.0 Anexo I | offline |  |
| 727 | Operação com Exterior e UF diferente de EX | MOC 7.0 Anexo I | offline | sim |
| 728 | NF-e sem informação da IE do destinatário | MOC 7.0 Anexo I | offline | sim |
| 729 | NFC-e com informação da IE do destinatário | MOC 7.0 Anexo I | offline | sim |
| 730 | NFC-e com Inscrição Suframa | MOC 7.0 Anexo I | offline | sim |
| 731 | CFOP de operação com Exterior e idDest <> 3 | MOC 7.0 Anexo I | offline | sim |
| 732 | CFOP de operação interestadual e idDest <> 2 | MOC 7.0 Anexo I | offline | sim |
| 733 | CFOP de operação interna e idDest <> 1 | MOC 7.0 Anexo I | offline | sim |
| 734 | NFC-e com Unidade de Comercialização inválida [nItem: 999] | MOC 7.0 Anexo I | online |  |
| 735 | NFC-e com Unidade de Tributação inválida [nItem: 999] | MOC 7.0 Anexo I | online |  |
| 736 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com grupo de Veículos novos | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 737 | Pagamento com cartão de crédito em sistema de automação não integrado | MOC 7.0 Anexo I | offline |  |
| 738 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com grupo de Armamentos | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 739 | Código de País do ISSQN Inexistente | MOC 7.0 Anexo I | offline |  |
| 740 | Item com Repasse de ICMS retido por Substituto Tributário [nItem: nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 741 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com Partilha de ICMS entre UF | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 742 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com grupo do IPI | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 743 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com grupo do II | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 745 | NF-e sem grupo do PIS [nItem:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 746 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com grupo do PIS-ST | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 748 | NF-e sem grupo da COFINS [nItem:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 749 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com grupo da COFINS-ST | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 750 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com valor total superior ao permitido para destinatário  | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 751 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com valor total superior ao permitido para destinatário  | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 752 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com valor total superior ao permitido para destinatário  | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 753 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 (tag:tpImp=6) com Frete | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 754 | NFC-e com dados do Transportador | MOC 7.0 Anexo I | offline | sim |
| 755 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados de Retenção do ICMS no Transporte | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 756 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados do veículo de Transporte | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 757 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados de Reboque do veículo de Transporte | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 758 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados do Vagão de Transporte | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 759 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados da Balsa de Transporte | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 760 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados de cobrança (Fatura, Duplicata) | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 761 | Código de Produto ANP inexistente [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 762 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados de compras (Empenho, Pedido, Contrato) | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 763 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com dados de aquisição de Cana | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 764 | Solicitada resposta síncrona para Lote com mais de uma NF-e (indSinc=1) | MOC 7.0 Anexo I | offline |  |
| 765 | Lote só poderá conter NF-e ou NFC-e | MOC 7.0 Anexo I | offline |  |
| 766 | Item com CST indevido [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 770 | CFOP Inexistente [nItem:nnn] | MOC 7.0 Anexo I | offline |  |
| 771 | Informado idEstrangeiro em operação interestadual | MOC 7.0 Anexo I | offline |  |
| 772 | Operação Interestadual e UF de destino igual à UF de origem | MOC 7.0 Anexo I | offline | sim |
| 773 | Operação Interna e UF de destino difere da UF de origem | MOC 7.0 Anexo I | offline | sim |
| 774 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 (tag:tpImp=6) com indicador de item não participante do  | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 775 | Modelo da NFC-e diferente de 65 | MOC 7.0 Anexo I | online |  |
| 776 | Solicitada resposta síncrona para | NT 2025.001 (NFC-e QR-Code v3) | offline |  |
| 777 | Obrigatória a informação do NCM completo (redação dada pela NT 2013/005 v 1.20) [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 778 | Informado NCM inexistente[nItem:nnn] | MOC 7.0 Anexo I | offline | sim |
| 779 | NFC-e com NCM incompatível [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 780 | Total da NFC-e ou NF-e com DANFE Simplificado Tipo 2 superior ao valor limite estabelecido pela SEFA | NT 2026.002 (DANFE simplificado/offline) | online |  |
| 781 | Emissor não habilitado para emissão da NFC-e | MOC 7.0 Anexo I | online |  |
| 782 | CSOSN inválido para emitente MEI (CRT=4) [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 783 | NFC-e não é autorizada pela SVC | MOC 7.0 Anexo I | offline |  |
| 784 | NFC-e não permite o evento de Carta de Correção | MOC 7.0 Anexo I | servico |  |
| 785 | NFC-e com entrega a domicílio não permitida pela UF | MOC 7.0 Anexo I | offline |  |
| 786 | NFC-e de entrega a domicílio sem dados do Transportador | MOC 7.0 Anexo I | offline | sim |
| 787 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 (tag:tpImp=6) em operação não presencial sem a identific | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 788 | NFC-e de entrega a domicílio sem o endereço do destinatário | MOC 7.0 Anexo I | offline | sim |
| 789 | NFC-e para destinatário contribuinte de ICMS | MOC 7.0 Anexo I | offline | sim |
| 790 | Operação com Exterior para destinatário Contribuinte de ICMS | MOC 7.0 Anexo I | offline | sim |
| 791 | NF-e com indicação de destinatário isento de IE, com a informação da IE do destinatário | MOC 7.0 Anexo I | offline | sim |
| 792 | Informada a IE do destinatário para operação com destinatário no Exterior | MOC 7.0 Anexo I | offline | sim |
| 793 | Valor do ICMS relativo ao Fundo de Combate à Pobreza na UF de destino difere do calculado [nItem: 99 | MOC 7.0 Anexo I | offline |  |
| 794 | NF-e com indicativo de NFC-e com entrega a domicílio | MOC 7.0 Anexo I | offline | sim |
| 795 | Total do ICMS desonerado difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 797 | Data de vencimento da parcela superior a 10 anos da data atual [nOcor: 999] | NT 2025.001 (NFC-e QR-Code v3) | offline |  |
| 798 | Valor total do ICMS relativo Fundo de Combate à Pobreza (FCP) da UF de destino difere do somatório d | MOC 7.0 Anexo I | offline | sim |
| 799 | Valor total do ICMS Interestadual da UF de destino difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 800 | Valor total do ICMS Interestadual da UF do remetente difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 805 | Rejei ão: A SEFAZdo destinatário não | NT 2025.001 (NFC-e QR-Code v3) | online |  |
| 806 | Operação com ICMS-ST sem informação do CEST [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 807 | NFC-e ou NF-e com DANFE Simplificado Tipo 2 com grupo de ICMS para a UF do destinatário | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 811 | Pedido de Prorrogação deferido impede o cancelamento da NF-e | MOC 7.0 Anexo I | servico |  |
| 812 | Regime Tributário SN, com excesso de sublimite não é permitido para Emitentes desta UF | MOC 7.0 Anexo I | offline |  |
| 813 | QR-Code com sequência de escape para o e-comercial. Usar CDATA | MOC 7.0 Anexo I | offline |  |
| 814 | Nota Fiscal com grupo de comércio exterior | MOC 7.0 Anexo I | offline | sim |
| 815 | Valor do ICMS Interestadual para UF de Destino difere do calculado [nItem: 999] (Valor Informado: XX | MOC 7.0 Anexo I | offline |  |
| 816 | Valor do ICMS Interestadual para UF do Remetente difere do calculado [nItem: 999] (Valor Informado:  | MOC 7.0 Anexo I | offline |  |
| 817 | Unidade Tributável incompatível com o NCM informado na operação com Comércio Exterior [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 827 | Obrigatório informar o tipo de autorização | MOC 7.0 Anexo I | servico |  |
| 828 | Não permitido informar o campo tipo de autorização | MOC 7.0 Anexo I | servico |  |
| 829 | Condição de uso não informado para o tipo de autorização de uso | MOC 7.0 Anexo I | servico |  |
| 830 | Não permitido preencher o campo Condição de Uso | MOC 7.0 Anexo I | servico |  |
| 840 | NCM de medicamento e não informado o grupo de medicamento (med) [nItem:nnn] | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 850 | Data de vencimento da parcela não informada ou menor que a Data de vencimento da parcela anterior [n | MOC 7.0 Anexo I | offline | sim |
| 851 | Soma do valor das parcelas difere do Valor Líquido da Fatura | MOC 7.0 Anexo I | offline | sim |
| 852 | Número da parcela inválido ou não informado [nOcor: 999] | MOC 7.0 Anexo I | offline | sim |
| 853 | Dados de cobrança não devem ser informados para pagamento à vista | NT 2025.001 (NFC-e QR-Code v3) | offline | sim |
| 854 | Unidade Tributável (tag:uTrib) incompatível com produto informado [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 855 | Somatório percentuais de GLP derivado do petróleo, GLGNn e GLGNi diferente de 100 [nItem: 999]. | MOC 7.0 Anexo I | offline | sim |
| 856 | Campo valor de partida não preenchido para produto GLP [nItem: 999]. | MOC 7.0 Anexo I | offline | sim |
| 857 | Informado Duplicata Mercantil como Forma de Pagamento | MOC 7.0 Anexo I | offline | sim |
| 858 | Grupo de Tributação informado indevidamente [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 859 | Total do FCP retido anteriormente por Substituição Tributária difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 860 | Valor do FCP informado difere de base de cálculo*alíquota [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 861 | Total do FCP difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 862 | Total do FCP ST difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 863 | Total do IPI devolvido difere do somatório dos itens | MOC 7.0 Anexo I | offline | sim |
| 864 | NF-e com indicativo de Operação presencial, fora do estabelecimento e não informada NF referenciada | MOC 7.0 Anexo I | offline | sim |
| 865 | Total dos pagamentos menor que o total da nota | NT 2025.001 (NFC-e QR-Code v3) | offline | sim |
| 866 | Ausência de troco quando o valor dos pagamentos informados for maior que o total da nota | NT 2025.001 (NFC-e QR-Code v3) | offline | sim |
| 868 | Grupos Veiculo Transporte e Reboque não devem ser informados | MOC 7.0 Anexo I | offline | sim |
| 869 | Valor do troco incorreto | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 870 | Data de validade incompatível com data de fabricação [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 871 | O campo Meio de Pagamento deve ser preenchido com a opção Sem Pagamento | MOC 7.0 Anexo I | offline | sim |
| 873 | Operação com medicamentos e não informado os campos de rastreabilidade [nItem: 999] | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 874 | Percentual de FCP inválido [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 875 | Percentual de FCPST inválido [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 876 | Operação interestadual para Consumidor Final e valor do FCP informado em campo diferente de vFCPUFDe | MOC 7.0 Anexo I | offline |  |
| 877 | Data de fabricação maior que a data de processamento [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 878 | Endereço do site da UF da Consulta por chave de acesso diverge do previsto | MOC 7.0 Anexo I | online |  |
| 879 | Informado item “Produzido em Escala NÃO Relevante” e não informado CNPJ do Fabricante [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 880 | Percentual de FCP igual a zero [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 881 | Percentual de FCPST igual a zero [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 882 | GTIN (cEAN) com prefixo inválido [nItem:999] | MOC 7.0 Anexo I | offline |  |
| 883 | GTIN (cEAN) sem informação [nItem: 999] | MOC 7.0 Anexo I | offline | sim |
| 884 | GTIN da unidade tributável (cEANTrib) com prefixo inválido [nItem:999] | MOC 7.0 Anexo I | offline |  |
| 885 | GTIN informado, mas não informado o GTIN da unidade tributável [nItem:999] | MOC 7.0 Anexo I | offline | sim |
| 886 | GTIN da unidade tributável informado, mas não informado o GTIN [nItem:999] | MOC 7.0 Anexo I | offline | sim |
| 888 | GTIN da unidade tributável (cEANTrib) sem informação [nItem:999] | MOC 7.0 Anexo I | offline | sim |
| 889 | Obrigatória a informação do GTIN para o produto [nItem: 999] | MOC 7.0 Anexo I | offline |  |
| 890 | GTIN inexistente no Cadastro Centralizado de GTIN (CCG) [nItem:999] | MOC 7.0 Anexo I | online |  |
| 891 | GTIN incompatível com a NCM [nItem:999; NCM esperada: 99999999] | MOC 7.0 Anexo I | online |  |
| 892 | GTIN incompatível com CEST [nItem:999; CEST esperado: 9999999] | MOC 7.0 Anexo I | online |  |
| 893 | GTIN da unidade tributável diverge do GTIN Contido cadastrado no CCG [nItem:999; GTIN Contido espera | MOC 7.0 Anexo I | online |  |
| 894 | GTIN da unidade tributável inexistente no Cadastro Centralizado de GTIN (CCG) [nItem:999] | MOC 7.0 Anexo I | online |  |
| 895 | GTIN da unidade tributável incompatível com a NCM [nItem:999; NCM esperada: 99999999] | MOC 7.0 Anexo I | online |  |
| 896 | GTIN da unidade tributável incompatível com CEST [nItem:999; CEST esperado: 9999999] | MOC 7.0 Anexo I | online |  |
| 897 | Código numérico em formato inválido. | MOC 7.0 Anexo I | offline | sim |
| 899 | Informado incorretamente o campo meio de pagamento | MOC 7.0 Anexo I | offline | sim |
| 900 | Data de vencimento da parcela não informada ou menor que Data de Emissão [nOcor: 999] | MOC 7.0 Anexo I | offline | sim |
| 901 | Valor do Desconto da Fatura maior que Valor Original da Fatura | MOC 7.0 Anexo I | offline | sim |
| 902 | Valor Liquido da Fatura difere do Valor Original menos o Valor do Desconto | MOC 7.0 Anexo I | offline | sim |
| 903 | Rejeição Versão informada no QR-Code (“100”) não é mais válida para a data de emissão | MOC 7.0 Anexo I | offline | sim |
| 904 | Informado indevidamente campo valor de pagamento | NT 2025.001 (NFC-e QR-Code v3) | offline | sim |
| 905 | Campos do grupo Fatura não informados | MOC 7.0 Anexo I | offline | sim |
| 906 | Não informados os campos para informações do ICMS Efetivo. [nItem: nnn] [NT 2018.005] | MOC 7.0 Anexo I | offline |  |
| 908 | Obrigatório o preenchimento do índice de mistura do Biocombustível. [nItem:999] | NT 2026.002 (DANFE simplificado/offline) | servico |  |
| 909 | Obrigatório o preenchimento do grupo de UF de origem | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 910 | Chave de Acesso NF-e Substituta inválida (<nome do campo>) [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 911 | Chave de Acesso NF-e Substituta incorreta (<nome do campo>) [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 912 | NF-e Substituta inexistente [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 913 | NF-e Substituta Denegada ou Cancelada [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 914 | Data de emissão da NF-e Substituta maior que 2 horas da data de emissão da NF-e a ser cancelada [NT  | MOC 7.0 Anexo I | servico |  |
| 915 | Valor total da NF-e Substituta difere do valor da NF-e a ser cancelada [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 916 | Valor total do ICMS da NF-e Substituta difere do valor da NF-e a ser cancelada [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 917 | Identificação do destinatário da NF-e Substituta difere da identificação do destinatário da NF-e a s | MOC 7.0 Anexo I | servico |  |
| 918 | Quantidade de itens da NF-e Substituta difere da quantidade de itens da NF-e a ser cancelada. [NT 20 | MOC 7.0 Anexo I | servico |  |
| 919 | Item da NF-e Substituta difere do mesmo item da NF-e a ser cancelada. [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 920 | Tipo de Emissão inválido no Cancelamento por Substituição [NT 2018.004] | MOC 7.0 Anexo I | servico |  |
| 922 | Contranota de Produtor só pode referenciar NF-e ou NF de Produtor Modelo 4 | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 923 | Referenciado documento de operação interna em operação interestadual. [nOcor: 999] | NT 2026.002 (DANFE simplificado/offline) | offline | sim |
| 924 | Informado Cupom Fiscal referenciado. [NT 2019.001] | MOC 7.0 Anexo I | offline |  |
| 925 | NF-e com identificação de estrangeiro e inscrição estadual informada para destinatário [NT 2019.001] | MOC 7.0 Anexo I | offline | sim |
| 926 | Operação com Exterior e país de destino igual a Brasil. [NT 2019.001] | MOC 7.0 Anexo I | offline | sim |
| 927 | Número do item fora da ordem sequencial. [NT 2019.001] | MOC 7.0 Anexo I | servico |  |
| 928 | Informado código de benefício fiscal para CST sem benefício fiscal [nItem: nnn] [NT 2019.001] | MOC 7.0 Anexo I | offline |  |
| 929 | Informado CST de diferimento sem as informações de diferimento [nItem: nnn] [NT 2019.001] | MOC 7.0 Anexo I | offline |  |
| 930 | CST com benefício fiscal e não informado o código de benefício fiscal [nItem: nnn] [NT 2019.001] | MOC 7.0 Anexo I | offline |  |
| 931 | CST não corresponde ao tipo de código de benefício fiscal [nItem: nnn] [NT 2019.001] | MOC 7.0 Anexo I | offline |  |
| 932 | Informada modalidade de determinação da BC da ST como MVA e não informado o campo pMVAST [nItem: nnn | MOC 7.0 Anexo I | offline | sim |
| 933 | Informada modalidade de determinação da BC da ST diferente de MVA e informado o campo pMVAST [nItem: | MOC 7.0 Anexo I | offline | sim |
| 934 | Não informado valor do ICMS desonerado ou o Motivo de desoneração [nItem: nnn] [NT 2019.001] | MOC 7.0 Anexo I | offline |  |
| 935 | Valor total da Base de Cálculo superior ao valor limite estabelecido [Valor Limite: R$ XXX.XXX,XX] ( | MOC 7.0 Anexo I | online |  |
| 936 | Razão Social do emitente diverge do informado no cadastro da SEFAZ | MOC 7.0 Anexo I | servico |  |
| 938 | Não informada BCST, pST e ICMSST retido na operação anterior [nItem: 999] [NT 2018.005] | MOC 7.0 Anexo I | offline |  |
| 942 | IE do local de retirada não cadastrada | NT 2026.007 (NF-e sem IE) | online |  |
| 946 | Informado código de benefício fiscal incorreto ou inexistente na UF [nItem: nnn] | MOC 7.0 Anexo I | offline |  |
| 953 | Informado ECF referenciado para CFOP 5.929 em UF que não permite essa referência | NT 2026.002 (DANFE simplificado/offline) | offline |  |
| 960 | Obrigatório o preenchimento de Grupo de Tributação do ICMS monofásica sobre combustíveis. [nItem: 99 | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 966 | Obrigatório o preenchimento da origem da mercadoria [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 970 | Código de País inexistente [local de retirada/entrega] [NT 2018.005] | MOC 7.0 Anexo I | offline |  |
| 971 | IE inválida [local de retirada/entrega] [NT 2018.005] | MOC 7.0 Anexo I | offline |  |
| 972 | Obrigatória as informações do responsável técnico [NT 2018.005] | MOC 7.0 Anexo I | offline |  |
| 973 | CNPJ do responsável técnico inválido [NT 2018.005] | MOC 7.0 Anexo I | offline | sim |
| 974 | CNPJ do responsável técnico diverge do cadastrado [NT 2018.005] | MOC 7.0 Anexo I | online |  |
| 975 | Obrigatória a informação do identificador do CSRT e do Hash do CSRT [NT 2018.005] | MOC 7.0 Anexo I | offline |  |
| 976 | Identificador do CSRT não cadastrado na SEFAZ [NT 2018.005] | MOC 7.0 Anexo I | online |  |
| 977 | Identificador do CSRT revogado [NT 2018.005] | MOC 7.0 Anexo I | online |  |
| 978 | Hash do CSRT diverge do calculado [NT 2018.005] | MOC 7.0 Anexo I | offline |  |
| 999 | Erro não catalogado (informar a mensagem de erro capturado no tratamento da exceção) | MOC 7.0 Anexo I | servico |  |
| 1000 | Município do fato gerador do IBS informado | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1001 | NF-e com finalidade de débito ou crédito somente para IBS/CBS | NT 2026.008 (valor liquido RTC) | offline | sim |
| 1002 | NF-e sem informação de ICMS / ISSQN | NT 2026.007 (NF-e sem IE) | online |  |
| 1003 | NF-e de crédito faz referência a documento | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1004 | Valor total da NF-e com IBS / CBS / IS (vNFTot) não informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1005 | Operação presencial fora do estabelecimento sem informação do município do fato gerador do IBS | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1006 | NFCe com grupo de compra governamental | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1007 | CST do IBS/CBS informado não permite informação de redução de alíquota municipal [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1008 | Rejei ão:Notadecom ra overnamentalealí uota | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1009 | Não informado tipo de nota de débito | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1010 | NF-e com referenciamento de documento a | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1011 | Não é permitido uso do Imposto Seletivo para esta classificação da operação [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1012 | É exigido o uso do Imposto Seletivo para esta classificação da operação [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1013 | É exigido o uso do Imposto Seletivo para esta classificação da operação para este NCM [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1014 | CST do Imposto Seletivo informado inexistente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1015 | Classificação Tributária do Imposto Seletivo informada inexistente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1016 | CST do Imposto Seletivo obriga informação de alíquota de Imposto Seletivo [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1017 | Obrigatório informação de alíquota específica de Imposto Seletivo [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1018 | Unidade tributável (uTrib) e Quantidade tributável (qTrib) do imposto seletivo não informados [nItem | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1019 | Valor do Imposto Seletivo difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1020 | CST do IBS/CBS informado inexistente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1021 | Grupo gIBSCBS informado indevidamente | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1022 | Grupo gIBSCBS não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1023 | Classificação Tributária do IBS/CBS informada inexistente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1024 | (mensagem truncada no PDF; ver a fonte) | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1025 | cClassTrib do IBS/CBS não permitido neste modelo de DFe [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1026 | Alíquota do IBS da UF inválida [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1027 | NF referenciada informada indevidamente | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1028 | CST do IBS/CBS informado não permite informação de redução de alíquota da CBS [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1029 | CST do IBS/CBS informado não permite informação de diferimento Estadual [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1030 | CST do IBS/CBS informado obriga informação de diferimento Estadual [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1031 | Valor do Diferimento da UF difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1032 | CST do IBS/CBS informado não permite informação de redução de alíquota Estadual [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1033 | Não informado o grupo de redução de alíquota Estadual [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1034 | Percentual de redução de alíquota da UF não é válido para este cClassTrib [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1035 | Valor da Alíquota Efetiva do IBS da UF calculado incorretamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1036 | Alíquota do IBS do Município inválida [nItem: | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1037 | Alíquota da CBS inválida [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1038 | DFeReferenciado não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1039 | nItem do DFeReferenciado informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1040 | Valor do Tributo Regular da UF difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1041 | Valor do IBS da UF difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1042 | NF-e com referenciamento a nível de item | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1043 | Índice de mistura do Biocombustível inferior ao obrigatório para esta Classificação Tributária do IB | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1044 | CST do IBS/CBS informado obriga informação de diferimento Municipal [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1045 | Valor do Diferimento do Município difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1046 | Percentual de redução de alíquota do Município não é válido para este cClassTrib [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1047 | Valor da Alíquota Efetiva do IBS do Município calculado incorretamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1048 | nItem do DFeReferenciado não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1049 | Não é permitido o uso de Crédito Presumido na NFC-e modelo 65 [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1050 | Crédito Presumido para a CBS informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1051 | Valor do Tributo Regular do Município difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1052 | Valor do IBS Municipal difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1053 | Crédito Presumido para o IBS informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1054 | Crédito Presumido para o IBS não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1055 | Código de Crédito Presumido (cCredPres) da Operação inexistente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1056 | Valor do Crédito Presumido em condição suspensiva do IBS informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1058 | Crédito Presumido para a CBS não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1059 | Índice de mistura do Biocombustível superior ao obrigatório para esta Classificação Tributária do IB | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1060 | Valor do Crédito Presumido da CBS informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1061 | CST do IBS/CBS informado obriga informação de diferimento da CBS [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1062 | Valor do Diferimento da CBS difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1063 | Percentual de redução de alíquota da CBS não é válido para este cClassTrib [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1064 | Valor da Alíquota Efetiva da CBS calculado incorretamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1065 | Classificação Tributária do IBS e da CBS informada obriga informação da tributação regular [nItem: 9 | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1066 | CST do IBS e da CBS informado no grupo de tributação regular inexistente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1067 | Classificação Tributária do IBS e da CBS informada no grupo de tributação regular inexistente [nItem | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1068 | Valor do Tributo Regular da CBS difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1069 | Valor da CBS difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1070 | Valor do IBS monofásico difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1071 | Valor da CBS monofásico difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1072 | DFe/Item referenciado em duplicidade [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1073 | Total de IS informado indevidamente | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1074 | Não informado o grupo de redução de alíquota Municipal [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1075 | Total do Imposto Seletivo difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1076 | Rejei ão:TotaldaBCdoIBSedaCBSdiferedasoma | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1077 | Total de Diferimento do IBS UF difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1078 | Total Devolvido do IBS UF difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1079 | Não informado o grupo de redução de alíquota da CBS [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1080 | Total de IBS UF difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1081 | Total de Diferimento do IBS Municipal difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1082 | Total Devolvido do IBS Municipal difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1083 | CST do IBS/CBS informado não permite informação de diferimento Municipal [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1084 | Total de IBS Municipal difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1085 | Total do IBS difere da soma do vIBS dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1086 | Total de Crédito Presumido do IBS UF difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1087 | Total de Crédito Presumido da CBS difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1088 | Total de Diferimento da CBS difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1089 | Total Devolvido da CBS difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1090 | CST do IBS/CBS informado não permite informação de diferimento da CBS [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1091 | Total de CBS difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1092 | Total do IBS monofásico difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1093 | Total da CBS monofásica difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1094 | Total da NFe difere da soma do total dos itens da Nota | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1095 | Chave de acesso referenciada deve existir e não estar cancelada [nRef: xxx] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1099 | Não é permitido o uso do código indicador do local da operação de fornecimento na NFC-e modelo 65 | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1102 | Código indicador do local de operação de fornecimento não permitido neste modelo de DFe | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1103 | Valor da Base de cálculo do Imposto Seletivo difere do somatório dos valores que a compõem [nItem: 9 | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1105 | Valor total do Item (vItem) difere do somatório dos valores que o compõem [nItem: 999] | NT 2026.008 (valor liquido RTC) | offline |  |
| 1107 | Valor do Crédito Presumido do IBS não pode ser superior a vProd [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1108 | Não informada a Tributação Monofásica Retida Anteriormente do IBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1109 | Informada indevidamente a Tributação Monofásica Retida Anteriormente do IBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1110 | Local de Retirada não informado | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1111 | Grupo de Devolução do IBS da UF informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1112 | Grupo de Devolução do IBS do Município informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1114 | Classificação Tributária do IBS e da CBS informada não permite informação da tributação regular [nIt | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1115 | Grupo IBSCBS não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1116 | Grupo gIBSCBSMono não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1117 | Total de IS não informado | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1118 | Total de IBS e CBS informado indevidamente | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1119 | Total de IBS e CBS não informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1120 | Total do IBS monofásico sujeito a retenção difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1121 | Total da CBS monofásica sujeita a retenção difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1122 | Total do IBS monofásico retido anteriormente difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1123 | Total da CBS monofásica retida anteriormente difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1124 | Valor do Crédito Presumido da CBS não pode ser superior a vProd [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1125 | Não informada a Tributação Monofásica Padrão de Combustível do IBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1126 | Informada indevidamente a Tributação Monofásica Padrão de Combustível do IBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1127 | Não informada a Tributação Monofásica de Combustível com Retenção do IBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1128 | Informada indevidamente a Tributação Monofásica de Combustível com Retenção do IBS Ad Rem [nItem: 99 | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1129 | Valor do IBS ou da CBS deve ser maior que zero na transferência de crédito. [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1130 | Mais de um documento fiscal referenciado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1131 | Grupo de transferência de crédito | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1132 | Grupo de transferência de crédito não | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1133 | Finalidade de Emissão da Nota Fiscal | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1134 | CST do IBS/CBS informado não permite informação do grupo para apropriação de crédito presumido de IB | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1135 | CST do IBS/CBS informado exige a informação do grupo para apropriação de crédito presumido de IBS so | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1136 | Não é possível repetir o Tipo de Classificação para o cálculo do crédito presumido na ZFM neste DFe  | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1137 | Valor total do Item (vItem) não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1138 | Não é permitido o uso de Crédito Presumido ZFM na NFC-e modelo 65 [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1139 | Tipo de nota de débito informado | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1140 | Rejei ão:NF-ederecebimentode a amentodoente | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1141 | Grupo de informações da composição do valor do IBS e da CBS em compras governamentais não informado  | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1142 | Soma dos valores de IBS e CBS em compras governamentais divergente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1143 | NF-e referenciada de pagamento | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1144 | Grupo de informações da composição do valor do IBS e da CBS em compras governamentais informado inde | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1145 | Tipo de nota de crédito só pode ser usado a | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1146 | Rejei ão:NF-ereferenciadade a amento | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1147 | NF-e referenciada de pagamento antecipado inexistente ou cancelada [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1148 | Não informado o grupo de informações sobre mistura de EAC com gasolina A em percentual inferior ou s | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1149 | Informado indevidamente o grupo de informações sobre mistura de EAC com gasolina A em percentual inf | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1150 | Valor do IBS do Item (vIBS) difere do | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1151 | Grupo gIBSCBSMono informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1152 | Rejei ão:Ti odeO era ãoincom atívelcomNF-ede | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1153 | NFC-e com data de previsão de entrega | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1154 | Data de previsão de entrega posterior ao permitido | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1155 | Data de previsão de entrega anterior ao permitido | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1156 | Data de previsão de entrega não permitida para a finalidade de emissão informada | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1157 | Data de previsão de entrega não permitida para a modalidade de frete informada | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1158 | Tipo de Nota de Crédito não permite o grupo para apropriação de crédito presumido de IBS sobre o sal | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1159 | Tipo de Nota de Crédito exige o grupo para apropriação de crédito presumido de IBS sobre o saldo dev | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1160 | Ano e mês referência do período de apuração superior ao ano e mês atual [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1161 | Tipo de Operação incompatível com NF-e de Crédito | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1162 | Tipo de Operação incompatível com NF-e de Débito | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1163 | Tipo de nota de crédito informado | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1164 | Não informado tipo de nota de crédito | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1165 | Não é permitido informar a classificação para subapuração do IBS na ZFM na NFC-e modelo 65 [nItem: 9 | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1166 | Classificação para subapuração do IBS na ZFM informado indevidamente. [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1167 | Classificação para subapuração do IBS na ZFM não informada [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1168 | Tipo de Nota de Débito ou Crédito | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1169 | Grupo de Ajuste de Competência informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1170 | Grupo de Ajuste de Competência não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1171 | Valor do IBS ou da CBS deve ser maior que zero no ajuste de competência [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1172 | Grupo de Estorno de Crédito informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1173 | Grupo de Estorno de Crédito não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1174 | Valor do IBS ou da CBS deve ser maior que zero no estorno de crédito [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1175 | Grupo de Crédito Presumido na Operação informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1176 | Total do IBS estornado difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1177 | Total da CBS estornada difere da soma dos itens | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1179 | CFOP inválido para Nota Fiscal de devolução ou de retorno de mercadoria emitida por MEI [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1185 | Município do Emitente não pertence à área incentivada - CBS | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1186 | Inscrição do emitente na Suframa com dígito verificador inválido | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1187 | Grupo de Devolução da CBS informado indevidamente [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1188 | Rejei ão:Percentualdedevolu ãodaCBSnão | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1189 | Rejei ão:ValordaCBSdevolvidadiferedocalculado | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1190 | Inscrição do emitente na Suframa não informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1191 | Grupo de operações em áreas incentivadas (ALC/ZFM) - CBS (alíquota zero) não permitido [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1192 | Número do processo na Suframa não informado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1193 | Emitente das NFe Referenciadas deve ser o | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1194 | Destinatário da NF-e deve ser igual ao | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1195 | Referenciado indevidamente DFe anterior em operação com ente governamental na operação de fornecimen | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1196 | Não referenciado DFe anterior em operação com ente governamental na operação de recebimento do pagam | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1197 | Referenciado mais de um DFe anterior em operação com ente governamental na operação de recebimento d | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1198 | Não referenciado DFe anterior em operação com ente governamental na operação de fornecimento com pag | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1199 | Referenciado indevidamente DFe anterior em operação com ente governamental na operação de recebiment | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1200 | cClassTrib incompatível com o tipo de Nota de Débito [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | servico | sim |
| 1201 | cClassTrib incompatível com o tipo de Nota de Crédito [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | servico | sim |
| 1202 | cClassTrib incompatível com a finalidade da nota ou com o tipo de Nota de Débito ou Crédito [nItem:  | NT 2025.002 (RTC IBS/CBS/IS) | servico | sim |
| 1203 | DFe referenciado em operação com ente governamental com tamanho inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1204 | DFe referenciado em operação com ente governamental com Dígito Verificador inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1205 | DFe referenciado em operação com ente governamental com UF inválida [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1206 | DFe referenciado em operação com ente governamental com Ano inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1207 | DFe referenciado em operação com ente governamental com Mês inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1208 | DFe referenciado em operação com ente governamental com CNPJ/CPF inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1209 | DFe referenciado em operação com ente governamental com Modelo inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1210 | DFe referenciado em operação com ente governamental com Número inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1211 | DFe referenciado em operação com ente governamental em duplicidade [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1212 | DFe referenciado em operação com ente governamental com a mesma Chave de Acesso da Nota Fiscal atual | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1213 | DFe referenciado em operação com ente governamental com tipo de emissão inválido [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1214 | DFe referenciado em operação com ente governamental deve existir e não estar cancelada [nOcor:nnn] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1215 | DFe referenciado em operação com ente governamental deve possuir o mesmo CNPJ base ou CPF do emitent | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1216 | DFe referenciado em operação com ente governamental deve ser de fornecimento com pagamento posterior | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1217 | DFe referenciado em operação com ente governamental deve ser de recebimento do pagamento com forneci | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1218 | Valor da CBS para operação fora de áreas ou regimes incentivado difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1219 | Tributação Monofásica Ad Rem do IBS informada indevidamente [nItem: 999] Observação: Tributação Mono | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1220 | Não informada Tributação Monofásica Ad Rem do IBS [nItem: 999] Observação: Vide tabela acima. | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1221 | Valor do IBS Monofásico Padrão Ad Rem difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1222 | Valor do IBS Monofásico Ad Rem com Retenção difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1223 | Valor do IBS Monofásico Ad Rem retido anteriormente difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1224 | Não informado o grupo de informações sobre mistura de EAC com gasolina A em percentual inferior ou s | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1225 | Informado indevidamente o grupo de informações sobre mistura de EAC com gasolina A em percentual inf | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1226 | Quantidade de Biocombustível (EAC) a recolher ou a ressarcir do IBS Monofásico Ad Rem difere do calc | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1227 | Valor do IBS Monofásico Ad Rem correspondente a diferença em relação ao pBioObrigatorio difere do ca | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1228 | Tributação Monofásica Ad Valorem do IBS informada indevidamente [nItem: 999] Observação: Tributação  | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1229 | Não informada Tributação Monofásica Ad Valorem do IBS [nItem: 999] Observação: Vide tabela acima. | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1230 | Não informada a Tributação Monofásica Padrão de Combustível do IBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1231 | Informada indevidamente a Tributação Monofásica Padrão de Combustível do IBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1232 | Valor do IBS Monofásico Padrão Ad Valorem Estadual difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1233 | Valor do IBS Monofásico Padrão Ad Valorem Municipal difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1234 | Valor do IBS Monofásico Padrão Ad Valorem difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1235 | Não informada a Tributação Monofásica de Combustível com Retenção do IBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1236 | Informada indevidamente a Tributação Monofásica de Combustível com Retenção do IBS Ad Valorem [nItem | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1237 | Valor do IBS Monofásico Ad Valorem com Retenção difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1238 | Não informada a Tributação Monofásica Retida Anteriormente do IBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1239 | Informada indevidamente a Tributação Monofásica Retida Anteriormente do IBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1240 | Valor do IBS Monofásico Ad Valorem retido anteriormente difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1241 | Não informado o grupo de informações sobre mistura de EAC com gasolina A em percentual inferior ou s | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1242 | Informado indevidamente o grupo de informações sobre mistura de EAC com gasolina A em percentual inf | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1243 | Quantidade de Biocombustível (EAC) a recolher ou a ressarcir do IBS Monofásico Ad Valorem difere do  | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1244 | Valor do IBS Monofásico Ad Valorem correspondente a diferença em relação ao pBioObrigatorio difere d | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1245 | Tributação Monofásica Ad Rem da CBS informada indevidamente [nItem: 999] Observação: Tributação Mono | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1246 | Não informada Tributação Monofásica Ad Rem da CBS [nItem: 999] Observação: Vide tabela acima. | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1247 | Não informada a Tributação Monofásica Padrão de Combustível da CBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1248 | Informada indevidamente a Tributação Monofásica Padrão de Combustível da CBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1249 | Valor da CBS Monofásica Padrão Ad Rem difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1250 | Não informada a Tributação Monofásica de Combustível com Retenção da CBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1251 | Informada indevidamente a Tributação Monofásica de Combustível com Retenção da CBS Ad Rem [nItem: 99 | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1252 | Valor da CBS Monofásica Ad Rem com Retenção difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1253 | Não informada a Tributação Monofásica Retida Anteriormente da CBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1254 | Informada indevidamente a Tributação Monofásica Retida Anteriormente da CBS Ad Rem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1255 | Valor da CBS Monofásica Ad Rem retido anteriormente difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1256 | Quantidade de Biocombustível (EAC) a recolher ou a ressarcir da CBS Monofásica Ad Rem difere do calc | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1257 | Valor da CBS Monofásica Ad Rem correspondente a diferença em relação ao pBioObrigatorio difere do ca | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1258 | Tributação Monofásica Ad Valorem da CBS informada indevidamente [nItem: 999] Observação: Tributação  | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1259 | Não informada Tributação Monofásica Ad Valorem da CBS [nItem: 999] Observação: Vide tabela acima. | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1260 | Não informada a Tributação Monofásica Padrão de Combustível da CBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1261 | Informada indevidamente a Tributação Monofásica Padrão de Combustível da CBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1262 | Valor da CBS Monofásica Padrão Ad Valorem difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1263 | Não informada a Tributação Monofásica de Combustível com Retenção da CBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1264 | Informada indevidamente a Tributação Monofásica de Combustível com Retenção da CBS Ad Valorem [nItem | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1265 | Valor da CBS Monofásica Ad Valorem com Retenção difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1266 | Não informada a Tributação Monofásica Retida Anteriormente da CBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1267 | Informada indevidamente a Tributação Monofásica Retida Anteriormente da CBS Ad Valorem [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1268 | Valor da CBS Monofásica Ad Valorem retido anteriormente difere do calculado [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1269 | Não informado o grupo de informações sobre mistura de EAC com gasolina A em percentual inferior ou s | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1270 | Informado indevidamente o grupo de informações sobre mistura de EAC com gasolina A em percentual inf | NT 2025.002 (RTC IBS/CBS/IS) | online | sim |
| 1271 | Quantidade de Biocombustível (EAC) a recolher ou a ressarcir da CBS Monofásica Ad Valorem difere do  | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1272 | Valor da CBS Monofásica Ad Valorem correspondente a diferença em relação ao pBioObrigatorio difere d | NT 2025.002 (RTC IBS/CBS/IS) | online |  |
| 1278 | Valor Líquido do Produto não informado [nItem: 999] | NT 2026.008 (valor liquido RTC) | offline |  |
| 1279 | Valor Líquido do Produto difere do calculado [nItem: 999] | NT 2026.008 (valor liquido RTC) | offline | sim |
| 1280 | Grupo do ICMS Previsto no Pagamento Antecipado informado indevidamente [nItem: 999] | NT 2026.008 (valor liquido RTC) | offline | sim |
| 1281 | Grupo do ICMS Previsto no Pagamento Antecipado não informado [nItem: 999] | NT 2026.008 (valor liquido RTC) | offline |  |
| 1282 | Total Líquido não informado | NT 2026.008 (valor liquido RTC) | offline | sim |
| 1283 | Total Líquido difere do somatório dos itens | NT 2026.008 (valor liquido RTC) | offline | sim |
| 1289 | Tipo de nota de débito bloqueado | NT 2025.002 (RTC IBS/CBS/IS) | servico |  |
| 1291 | CPF adicional do Emitente informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1292 | CPF adicional do Emitente inválido | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1293 | CNPJ adicional do Emitente informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1294 | CNPJ adicional do Emitente inválido | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1295 | Não é permitido o uso do Grupo de | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1296 | Grupo de informações de Contranota de | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1297 | Indicador do tipo de operação da contranota | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1298 | CNPJ Base ou CPF do Emitente da NF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1299 | CPF adicional do Destinatário informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1300 | CPF adicional do Destinatário inválido | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1301 | CNPJ adicional do Destinatário informado | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1302 | CNPJ adicional do Destinatário inválido | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1303 | Número do DPI não permitido na NFC-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1304 | Número do DPI inválido [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1305 | Grupo do Imposto de Importação não | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1306 | Indicador de Bem Móvel Usado não permitido | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1307 | Grupo IBSCBS informado indevidamente | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1308 | Grupo de Redução da Base de Cálculo | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1309 | Grupo de Redução da Base de Cálculo não | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1310 | Nenhum valor informado no Grupo de | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1311 | Valor da Redução da Base de Cálculo do | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1312 | Valor da Redução da Base de Cálculo da | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1313 | Alíquota do IBS da UF inválida na compra | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1314 | Alíquota do IBS do Município inválida na | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1315 | Indicador de enquadramento no Artigo 408 | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1316 | Indicador de enquadramento no Artigo 408 | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1317 | Nota de Perda em Estoque sem informação | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1318 | Data da perda não informada [nItem: 999] | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1319 | Data da perda informada indevidamente | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1320 | Data da perda menor que a data permitida | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1321 | Data da perda maior que a data atual [nItem: | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1322 | cClassTrib incompatível com o cCredPres | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1323 | cCredPres informado exige | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1324 | Declaração de pagamento ao fornecedor | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1325 | Declaração de pagamento ao fornecedor | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1326 | Informado mais de uma ocorrência do grupo | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1327 | DFeReferenciado não informado para | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1328 | DFe referenciado no item com a mesma | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1329 | Chave de Acesso do DFe referenciado no | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1330 | Emitente da NF-e deve ser igual ao Emitente | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1331 | Indicador do tributo a ser estornado do DF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1332 | Indicador do tributo a ser estornado do DF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1333 | Indicador do tributo a ser estornado do DF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1334 | Indicador do tributo a ser estornado do DF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1335 | Indicador do tributo a ser estornado do DF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1336 | Indicador do tributo a ser estornado do DF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1337 | Indicador do tributo a ser estornado do DF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1338 | Informada Nota Fiscal de Antecipação de | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1339 | Informado mais de uma vez uma mesma | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1340 | Nota Fiscal de Antecipação de Pagamento | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1341 | Chave de Acesso da Nota Fiscal de | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1342 | Referenciada Nota Fiscal de antecipação de | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |
| 1343 | DF-e Referenciado inexistente ou | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1344 | NF-e de devolução referencia outra NF-e | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1345 | Grupo de informações de Contranota de | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1346 | Informado grupo de informações de | NT 2025.002 (RTC IBS/CBS/IS) | offline |  |
| 1368 | Código de Crédito Presumido (cCredPres) | NT 2025.002 (RTC IBS/CBS/IS) | offline | sim |

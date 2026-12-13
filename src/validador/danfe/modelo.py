"""Modelo de dados do DANFE: cada valor exibido carrega a chave (xpath_legivel) da tag de origem."""
from __future__ import annotations

from dataclasses import dataclass

from .. import formatos as f
from ..core.leitura import ler_xml
from ..espelho import Campo, N, _Extrator, _um

_FRETE = {"0": "0-Remetente", "1": "1-Destinatário", "2": "2-Terceiros",
          "3": "3-Próprio remetente", "4": "4-Próprio destinatário", "9": "9-Sem frete"}


@dataclass(frozen=True)
class Duplicata:
    numero: Campo
    vencimento: Campo
    valor: Campo


@dataclass(frozen=True)
class DanfeModelo:
    campos: dict[str, Campo]
    itens: list[list[Campo]]
    duplicatas: list[Duplicata]
    chave_acesso: str
    chave_elemento: str
    homologacao: bool
    tem_protocolo: bool
    tem_issqn: bool
    tipo_operacao: str
    com_ibscbs: bool


def _txt(v: str) -> str:
    return v


def _tab_frete(v: str) -> str:
    return _FRETE.get(v, v)


def _texto_de(base, caminho: str) -> str:
    el = _um(base, caminho)
    return (el.text or "") if el is not None else ""


def montar_danfe(conteudo: bytes) -> DanfeModelo | None:
    arvore, _ = ler_xml(conteudo)
    if arvore is None:
        return None
    raiz = arvore.getroot()
    inf = _um(raiz, "descendant-or-self::n:infNFe")
    if inf is None:
        return None
    ide = _um(inf, "n:ide")
    if _texto_de(ide, "n:mod") != "55":
        return None
    ex = _Extrator(raiz)

    def c(base, caminho, rot, fmt=_txt) -> Campo:
        return ex.campo(base, caminho, rot, fmt) or Campo(rot, "", "", "")

    def c_ou(base, caminhos, rot, fmts) -> Campo:
        for caminho, fmt in zip(caminhos, fmts):
            achado = ex.campo(base, caminho, rot, fmt)
            if achado is not None:
                return achado
        return Campo(rot, "", "", "")

    def composto(el, linhas: list[str], rot: str) -> Campo:
        if el is None:
            return Campo(rot, "", "", "")
        return Campo(rot, "\n".join(x for x in linhas if x), "", ex.chaves[el])

    def t(el, caminho: str, fmt=_txt) -> str:
        v = _texto_de(el, caminho)
        return fmt(v) if v else ""

    emit = _um(inf, "n:emit")
    dest = _um(inf, "n:dest")
    transp = _um(inf, "n:transp")
    transporta = _um(transp, "n:transporta")
    veic = _um(transp, "n:veicTransp")
    vol = _um(transp, "n:vol")
    total = _um(inf, "n:total")
    icmstot = _um(total, "n:ICMSTot")
    issqn = _um(total, "n:ISSQNtot")
    prot = _um(raiz, "n:protNFe/n:infProt")
    ender_e = _um(emit, "n:enderEmit")
    ender_d = _um(dest, "n:enderDest")
    campos: dict[str, Campo] = {}

    campos["emit_nome"] = c(emit, "n:xNome", "Razão social do emitente")
    campos["numero"] = c(ide, "n:nNF", "Número")
    campos["serie"] = c(ide, "n:serie", "Série")
    campos["tpnf"] = c(ide, "n:tpNF", "Tipo de operação")
    campos["emitente"] = composto(emit, [
        ", ".join(x for x in (t(ender_e, "n:xLgr"), t(ender_e, "n:nro"),
                              t(ender_e, "n:xCpl")) if x),
        " - ".join(x for x in (t(ender_e, "n:xBairro"), t(ender_e, "n:CEP", f.cep)) if x),
        " - ".join(x for x in (t(ender_e, "n:xMun"), t(ender_e, "n:UF")) if x),
        f"Fone: {t(ender_e, 'n:fone')}" if t(ender_e, "n:fone") else ""], "Emitente")
    campos["natureza"] = c(ide, "n:natOp", "Natureza da operação")
    if prot is not None:
        campos["protocolo"] = Campo(
            "Protocolo de autorização de uso",
            f"{t(prot, 'n:nProt')} {t(prot, 'n:dhRecbto', f.data)}".strip(), "",
            ex.chaves[prot])
    else:
        campos["protocolo"] = Campo("Protocolo de autorização de uso", "", "", "")
    campos["ie"] = c(emit, "n:IE", "Inscrição estadual")
    campos["ie_st"] = c(emit, "n:IEST", "Inscrição estadual do subst. tributário")
    campos["cnpj"] = c_ou(emit, ["n:CNPJ", "n:CPF"], "CNPJ", [f.cnpj, f.cpf])
    campos["dest_nome"] = c(dest, "n:xNome", "Nome / razão social")
    campos["dest_cnpj"] = c_ou(dest, ["n:CNPJ", "n:CPF"], "CNPJ / CPF", [f.cnpj, f.cpf])
    campos["dest_emissao"] = c(ide, "n:dhEmi", "Data da emissão", f.data_curta)
    campos["dest_endereco"] = composto(ender_d, [", ".join(
        x for x in (t(ender_d, "n:xLgr"), t(ender_d, "n:nro"), t(ender_d, "n:xCpl")) if x)],
        "Endereço")
    campos["dest_bairro"] = c(ender_d, "n:xBairro", "Bairro / distrito")
    campos["dest_cep"] = c(ender_d, "n:CEP", "CEP", f.cep)
    campos["dest_saida"] = c(ide, "n:dhSaiEnt", "Data da entrada / saída", f.data_curta)
    campos["dest_municipio"] = c(ender_d, "n:xMun", "Município")
    campos["dest_fone"] = c(ender_d, "n:fone", "Fone / fax")
    campos["dest_uf"] = c(ender_d, "n:UF", "UF")
    campos["dest_ie"] = c(dest, "n:IE", "Inscrição estadual")
    campos["dest_hora"] = c(ide, "n:dhSaiEnt", "Hora da saída", f.hora)
    for id_, tag, rot in (("w_bc_icms", "vBC", "Base de cálculo do ICMS"),
                          ("w_icms", "vICMS", "Valor do ICMS"),
                          ("w_bc_st", "vBCST", "Base de cálculo do ICMS ST"),
                          ("w_st", "vST", "Valor do ICMS substituição"),
                          ("w_prod", "vProd", "Valor total dos produtos"),
                          ("w_frete", "vFrete", "Valor do frete"),
                          ("w_seguro", "vSeg", "Valor do seguro"),
                          ("w_desc", "vDesc", "Desconto"),
                          ("w_outras", "vOutro", "Outras despesas acessórias"),
                          ("w_ipi", "vIPI", "Valor total do IPI"),
                          ("w_nf", "vNF", "Valor total da nota")):
        campos[id_] = c(icmstot, f"n:{tag}", rot, f.decimal)
    campos["t_nome"] = c(transporta, "n:xNome", "Nome / razão social")
    campos["t_frete"] = c(transp, "n:modFrete", "Frete por conta", _tab_frete)
    campos["t_antt"] = c(veic, "n:RNTC", "Código ANTT")
    campos["t_placa"] = c(veic, "n:placa", "Placa do veículo")
    campos["t_uf"] = c(veic, "n:UF", "UF")
    campos["t_cnpj"] = c_ou(transporta, ["n:CNPJ", "n:CPF"], "CNPJ / CPF", [f.cnpj, f.cpf])
    campos["t_endereco"] = c(transporta, "n:xEnder", "Endereço")
    campos["t_municipio"] = c(transporta, "n:xMun", "Município")
    campos["t_uf2"] = c(transporta, "n:UF", "UF")
    campos["t_ie"] = c(transporta, "n:IE", "Inscrição estadual")
    campos["v_qtd"] = c(vol, "n:qVol", "Quantidade")
    campos["v_especie"] = c(vol, "n:esp", "Espécie")
    campos["v_marca"] = c(vol, "n:marca", "Marca")
    campos["v_num"] = c(vol, "n:nVol", "Numeração")
    campos["v_pbruto"] = c(vol, "n:pesoB", "Peso bruto", f.decimal)
    campos["v_pliq"] = c(vol, "n:pesoL", "Peso líquido", f.decimal)
    campos["issqn_im"] = c(emit, "n:IM", "Inscrição municipal")
    campos["issqn_serv"] = c(issqn, "n:vServ", "Valor total dos serviços", f.decimal)
    campos["issqn_bc"] = c(issqn, "n:vBC", "Base de cálculo do ISSQN", f.decimal)
    campos["issqn_v"] = c(issqn, "n:vISS", "Valor do ISSQN", f.decimal)
    adic = _um(inf, "n:infAdic")
    cpl = c(adic, "n:infCpl", "Informações complementares")
    fisco_txt = _texto_de(adic, "n:infAdFisco")
    if fisco_txt:
        cpl = Campo(cpl.rotulo, f"{cpl.exibido}\n{fisco_txt}".strip(), cpl.bruto,
                    cpl.chave or ex.chaves[_um(adic, "n:infAdFisco")])
    campos["inf_cpl"] = cpl
    campos["fisco"] = Campo("Reservado ao fisco", "", "", "")

    itens = []
    for det in inf.xpath("n:det", namespaces=N):
        prod = _um(det, "n:prod")
        icms = _um(det, "n:imposto/n:ICMS/*")
        cst = c_ou(icms, ["n:CST", "n:CSOSN"], "CST", [_txt, _txt])
        itens.append([
            c(prod, "n:cProd", "Cód. prod."), c(prod, "n:xProd", "Descrição"),
            c(prod, "n:NCM", "NCM/SH"), cst, c(prod, "n:CFOP", "CFOP"), c(prod, "n:uCom", "Unid."),
            c(prod, "n:qCom", "Quant.", f.decimal), c(prod, "n:vUnCom", "Valor unitário", f.decimal),
            c(prod, "n:vProd", "Valor total", f.decimal),
            c(icms, "n:vBC", "B.Calc.ICMS", f.decimal), c(icms, "n:vICMS", "Valor ICMS", f.decimal),
            c(det, "n:imposto/n:IPI/*/n:vIPI", "Valor IPI", f.decimal),
            c(icms, "n:pICMS", "Alíq. ICMS", f.decimal),
            c(det, "n:imposto/n:IPI/*/n:pIPI", "Alíq. IPI", f.decimal)])

    duplicatas = [Duplicata(c(d, "n:nDup", "Número"), c(d, "n:dVenc", "Vencimento", f.data_curta),
                            c(d, "n:vDup", "Valor", f.decimal))
                  for d in inf.xpath("n:cobr/n:dup", namespaces=N)]

    chave = _texto_de(prot, "n:chNFe")
    if not (len(chave) == 44 and chave.isdigit()):
        id_ = inf.get("Id", "")
        chave = id_[3:] if id_.startswith("NFe") else ""
    com_ibs = bool(inf.xpath("n:det/n:imposto/n:IBSCBS", namespaces=N)) or \
        _um(total, "n:IBSCBSTot") is not None
    return DanfeModelo(campos, itens, duplicatas, chave, ex.chaves[inf],
                       _texto_de(ide, "n:tpAmb") == "2", prot is not None, issqn is not None,
                       _texto_de(ide, "n:tpNF"), com_ibs)


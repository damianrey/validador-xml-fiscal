"""Espelho da NF-e/NFC-e: campos com a chave (xpath_legivel) do elemento de origem.

Camada sem Qt. Todo valor exibido vem literalmente de uma tag; só a formatação muda.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from html import escape

from lxml import etree

from .core.deteccao import NS_NFE
from .core.documento import chaves_elementos
from .core.leitura import ler_xml

N = {"n": NS_NFE}


@dataclass(frozen=True)
class Campo:
    rotulo: str
    exibido: str
    bruto: str
    chave: str
    dica: str = ""


@dataclass(frozen=True)
class Bloco:
    titulo: str
    campos: list[Campo] = field(default_factory=list)
    tabela: list[list[Campo]] | None = None
    colunas: tuple[str, ...] = ()


@dataclass(frozen=True)
class Espelho:
    modelo: int
    blocos: list[Bloco]


# ---------- formatação ----------
_TPAG = {"01": "Dinheiro", "02": "Cheque", "03": "Cartão de crédito", "04": "Cartão de débito",
         "05": "Crédito loja", "10": "Vale alimentação", "11": "Vale refeição",
         "12": "Vale presente", "13": "Vale combustível", "15": "Boleto",
         "16": "Depósito bancário", "17": "PIX", "18": "Transferência", "19": "Fidelidade",
         "90": "Sem pagamento", "99": "Outros"}
_MODFRETE = {"0": "Por conta do emitente", "1": "Por conta do destinatário",
             "2": "Por conta de terceiros", "3": "Próprio do remetente",
             "4": "Próprio do destinatário", "9": "Sem frete"}
_TPNF = {"0": "Entrada", "1": "Saída"}
_TPAMB = {"1": "Produção", "2": "Homologação"}


def _decimal(v: str) -> str:
    try:
        d = Decimal(v)
    except InvalidOperation:
        return v
    exp = d.as_tuple().exponent
    if not d.is_finite() or not isinstance(exp, int) or abs(exp) > 30 or d.adjusted() > 30:
        return v  # texto fora do normal fica como está no XML
    casas = max(2, -d.as_tuple().exponent) if d.as_tuple().exponent < 0 else 2
    txt = f"{d:,.{casas}f}"
    return txt.replace(",", "X").replace(".", ",").replace("X", ".")


def _cnpj(v: str) -> str:
    return f"{v[:2]}.{v[2:5]}.{v[5:8]}/{v[8:12]}-{v[12:]}" if len(v) == 14 else v


def _cpf(v: str) -> str:
    return f"{v[:3]}.{v[3:6]}.{v[6:9]}-{v[9:]}" if len(v) == 11 and v.isdigit() else v


def _cep(v: str) -> str:
    return f"{v[:5]}-{v[5:]}" if len(v) == 8 and v.isdigit() else v


def _data(v: str) -> str:
    try:
        return datetime.fromisoformat(v).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return v


def _tabela(t: dict[str, str]):
    return lambda v: f"{v} - {t[v]}" if v in t else v


def _texto(v: str) -> str:
    return v


# ---------- extração ----------
class _Extrator:
    def __init__(self, raiz: etree._Element):
        self.chaves = chaves_elementos(raiz)

    def campo(self, base: etree._Element | None, caminho: str, rotulo: str,
              fmt=_texto, dica: str = "") -> Campo | None:
        if base is None:
            return None
        achados = base.xpath(caminho, namespaces=N)
        if not achados:
            return None
        el = achados[0]
        bruto = el.text or ""
        exibido = fmt(bruto)
        partes = [p for p in (dica, f"valor no XML: {bruto}" if exibido != bruto else "") if p]
        return Campo(rotulo, exibido, bruto, self.chaves[el], " · ".join(partes))

    def campos(self, base, specs) -> list[Campo]:
        out = []
        for spec in specs:
            c = self.campo(base, *spec)
            if c is not None:
                out.append(c)
        return out


def _um(base, caminho):
    r = base.xpath(caminho, namespaces=N) if base is not None else []
    return r[0] if r else None


_ENDERECO = [("n:xLgr", "Logradouro"), ("n:nro", "Número"), ("n:xCpl", "Complemento"),
             ("n:xBairro", "Bairro"), ("n:xMun", "Município"), ("n:UF", "UF"),
             ("n:CEP", "CEP", _cep)]

_ROTULOS_TOTAL = {
    "vBC": "Base de cálculo ICMS", "vICMS": "Valor do ICMS", "vICMSDeson": "ICMS desonerado",
    "vFCP": "FCP", "vBCST": "Base de cálculo ICMS ST", "vST": "Valor do ICMS ST",
    "vFCPST": "FCP ST", "vFCPSTRet": "FCP ST retido", "vProd": "Valor total dos produtos",
    "vFrete": "Frete", "vSeg": "Seguro", "vDesc": "Desconto", "vII": "Imposto de importação",
    "vIPI": "IPI", "vIPIDevol": "IPI devolvido", "vPIS": "PIS", "vCOFINS": "COFINS",
    "vOutro": "Outras despesas", "vNF": "Valor total da nota", "vTotTrib": "Tributos aproximados",
}

_COLUNAS = ("Nº", "Código", "Descrição", "NCM", "CFOP", "Un", "Qtd", "Vl. unit.", "Vl. total",
            "CST/CSOSN", "BC ICMS", "Vl. ICMS")
_COLUNAS_IBS = ("CST IBS/CBS", "BC IBS/CBS", "Vl. IBS", "Vl. CBS")


def _vazio(rotulo: str) -> Campo:
    return Campo(rotulo, "", "", "")


def _pessoa(ex: _Extrator, el, ender: str) -> list[Campo]:
    if el is None:
        return []
    out = ex.campos(el, [("n:xNome", "Nome"), ("n:CNPJ", "CNPJ", _cnpj), ("n:CPF", "CPF", _cpf),
                         ("n:IE", "IE")])
    out += ex.campos(_um(el, ender), _ENDERECO)
    return out


def _item(ex: _Extrator, det, com_ibs: bool) -> list[Campo]:
    prod = _um(det, "n:prod")
    icms = _um(det, "n:imposto/n:ICMS/*")
    variante = etree.QName(icms).localname if icms is not None else ""
    nitem = det.get("nItem", "")

    def c(base, caminho, rot, fmt=_texto, dica=""):
        return ex.campo(base, caminho, rot, fmt, dica) or _vazio(rot)

    linha = [Campo("Nº", nitem, nitem, ex.chaves[det]),
             c(prod, "n:cProd", "Código"), c(prod, "n:xProd", "Descrição"),
             c(prod, "n:NCM", "NCM"), c(prod, "n:CFOP", "CFOP"), c(prod, "n:uCom", "Un"),
             c(prod, "n:qCom", "Qtd", _decimal), c(prod, "n:vUnCom", "Vl. unit.", _decimal),
             c(prod, "n:vProd", "Vl. total", _decimal)]
    cst = (ex.campo(icms, "n:CST", "CST/CSOSN", dica=variante)
           or ex.campo(icms, "n:CSOSN", "CST/CSOSN", dica=variante) or _vazio("CST/CSOSN"))
    linha += [cst, c(icms, "n:vBC", "BC ICMS", _decimal), c(icms, "n:vICMS", "Vl. ICMS", _decimal)]
    if com_ibs:
        ibs = _um(det, "n:imposto/n:IBSCBS")
        linha += [c(ibs, "n:CST", "CST IBS/CBS"),
                  c(ibs, "n:gIBSCBS/n:vBC", "BC IBS/CBS", _decimal),
                  c(ibs, "n:gIBSCBS/n:gIBSUF/n:vIBSUF", "Vl. IBS", _decimal),
                  c(ibs, "n:gIBSCBS/n:gCBS/n:vCBS", "Vl. CBS", _decimal)]
    return linha


def _folhas(ex: _Extrator, grupo) -> list[Campo]:
    out = []
    if grupo is None:
        return out
    for el in grupo.iter():
        if not isinstance(el.tag, str) or len(el):
            continue
        nome = etree.QName(el).localname
        bruto = el.text or ""
        exibido = _decimal(bruto) if nome.startswith(("v", "p")) else bruto
        out.append(Campo(_ROTULOS_TOTAL.get(nome, nome), exibido, bruto, ex.chaves[el],
                         f"valor no XML: {bruto}" if exibido != bruto else ""))
    return out


def montar_espelho(conteudo: bytes) -> Espelho | None:
    arvore, _ = ler_xml(conteudo)
    if arvore is None:
        return None
    raiz = arvore.getroot()
    inf = _um(raiz, "descendant-or-self::n:infNFe")
    if inf is None:
        return None
    ex = _Extrator(raiz)
    ide = _um(inf, "n:ide")
    modelo_txt = (_um(ide, "n:mod").text if _um(ide, "n:mod") is not None else "") or ""
    blocos: list[Bloco] = []

    def bloco(titulo, campos, **kw):
        if campos or kw.get("tabela"):
            blocos.append(Bloco(titulo, campos, **kw))

    bloco("Identificação", ex.campos(ide, [
        ("n:mod", "Modelo"), ("n:serie", "Série"), ("n:nNF", "Número"),
        ("n:dhEmi", "Emissão", _data, ""), ("n:natOp", "Natureza da operação"),
        ("n:tpNF", "Tipo", _tabela(_TPNF)), ("n:tpAmb", "Ambiente", _tabela(_TPAMB))]))
    bloco("Emitente", _pessoa(ex, _um(inf, "n:emit"), "n:enderEmit"))
    bloco("Destinatário", _pessoa(ex, _um(inf, "n:dest"), "n:enderDest"))
    dets = inf.xpath("n:det", namespaces=N)
    com_ibs = any(_um(d, "n:imposto/n:IBSCBS") is not None for d in dets)
    if dets:
        blocos.append(Bloco("Itens", [], [_item(ex, d, com_ibs) for d in dets],
                            _COLUNAS + (_COLUNAS_IBS if com_ibs else ())))
    total = _um(inf, "n:total")
    bloco("Totais", _folhas(ex, _um(total, "n:ICMSTot")) + _folhas(ex, _um(total, "n:IBSCBSTot")))
    transp = _um(inf, "n:transp")
    bloco("Transporte", ex.campos(transp, [
        ("n:modFrete", "Modalidade do frete", _tabela(_MODFRETE)),
        ("n:transporta/n:xNome", "Transportadora"), ("n:transporta/n:CNPJ", "CNPJ", _cnpj),
        ("n:transporta/n:CPF", "CPF", _cpf), ("n:vol/n:qVol", "Volumes"),
        ("n:vol/n:esp", "Espécie"), ("n:vol/n:pesoL", "Peso líquido", _decimal),
        ("n:vol/n:pesoB", "Peso bruto", _decimal)]))
    pag = []
    for dp in inf.xpath("n:pag/n:detPag", namespaces=N):
        pag += ex.campos(dp, [("n:tPag", "Meio de pagamento", _tabela(_TPAG)),
                              ("n:vPag", "Valor pago", _decimal)])
    pag += ex.campos(_um(inf, "n:pag"), [("n:vTroco", "Troco", _decimal)])
    bloco("Pagamento", pag)
    bloco("Informações adicionais", ex.campos(_um(inf, "n:infAdic"), [
        ("n:infAdFisco", "Interesse do fisco"), ("n:infCpl", "Complementares")]))
    prot = _um(raiz, "n:protNFe/n:infProt")
    bloco("Protocolo", ex.campos(prot, [
        ("n:chNFe", "Chave de acesso"), ("n:nProt", "Protocolo"),
        ("n:dhRecbto", "Recebimento", _data), ("n:cStat", "Situação"), ("n:xMotivo", "Motivo")]))
    try:
        modelo = int(modelo_txt)
    except ValueError:
        modelo = 0
    return Espelho(modelo, blocos)


# ---------- HTML (sem Qt) ----------
_LINK = '<a href="k:{i}">{t}</a>'  # cores vêm da folha de estilo do tema (gui)
_SEM_QUEBRA = {"Nº", "Código", "NCM", "CFOP", "Un", "Qtd", "Vl. unit.", "Vl. total", "CST/CSOSN",
               "BC ICMS", "Vl. ICMS", "CST IBS/CBS", "BC IBS/CBS", "Vl. IBS", "Vl. CBS"}


class _Indices:
    def __init__(self) -> None:
        self.chaves: list[str] = []
        self._pos: dict[str, int] = {}

    def de(self, chave: str) -> int:
        if chave not in self._pos:
            self._pos[chave] = len(self.chaves)
            self.chaves.append(chave)
        return self._pos[chave]

    def link(self, chave: str, texto: str) -> str:
        if not chave:
            return texto
        return _LINK.format(i=self.de(chave), t=texto)


MAX_ITENS_ESPELHO = 100  # tabela maior que isso deixa o QTextBrowser lento


def html_espelho(esp: Espelho, max_itens: int = MAX_ITENS_ESPELHO) -> tuple[str, list[str]]:
    ix = _Indices()
    out = ['<html><body style="font-family:Segoe UI,Arial;font-size:9pt">']
    for b in esp.blocos:
        out.append(f'<p style="margin:8px 0 2px 0"><b>{escape(b.titulo)}</b></p>')
        if b.tabela is not None:
            out.append('<table class="itens" border="1" cellspacing="0" cellpadding="3" '
                       'width="100%"><tr>')
            # cabeçalho pode quebrar (colunas ficam do tamanho do valor); a descrição tem
            # largura mínima fixa para não virar uma letra por linha
            out += [(f'<th class="cab">{escape(c).replace("/", "/ ")}</th>' if c in _SEM_QUEBRA
                     else f'<th class="cab" width="220">{escape(c)}</th>') for c in b.colunas]
            out.append("</tr>")
            for linha in b.tabela[:max_itens]:
                out.append("<tr>" + "".join(
                    f"<td{' style=\"white-space:nowrap\"' if col in _SEM_QUEBRA else ''}>"
                    f"{ix.link(c.chave, escape(c.exibido))}</td>"
                    for col, c in zip(b.colunas, linha)) + "</tr>")
            out.append("</table>")
            if len(b.tabela) > max_itens:
                out.append(f'<p class="aviso">Mostrando {max_itens} de {len(b.tabela)} '
                           "itens; os demais estão no XML ao lado.</p>")
        else:
            out.append('<table cellspacing="0" cellpadding="2">')
            for c in b.campos:
                out.append(f'<tr><td class="rot" style="white-space:nowrap">{escape(c.rotulo)}</td>'
                           f"<td>{ix.link(c.chave, escape(c.exibido))}</td></tr>")
            out.append("</table>")
    out.append("</body></html>")
    return "".join(out), ix.chaves


def _abre(el, nsmap_pai) -> str:
    nome = etree.QName(el).localname
    attrs = []
    for p, uri in el.nsmap.items():
        if nsmap_pai.get(p) != uri:
            attrs.append(f' xmlns{":" + p if p else ""}="{escape(uri)}"')
    for k, v in el.attrib.items():
        attrs.append(f' {escape(etree.QName(k).localname)}="{escape(v)}"')
    return f"&lt;{escape(nome)}{''.join(attrs)}&gt;"


def xml_formatado(conteudo: bytes) -> tuple[str, list[str]]:
    arvore, _ = ler_xml(conteudo)
    if arvore is None:
        return "", []
    raiz = arvore.getroot()
    chaves = chaves_elementos(raiz)
    ix = _Indices()
    out: list[str] = []
    cinza = '<span class="com">{}</span>'

    def especial(no, nivel: int) -> None:
        texto = escape(etree.tostring(no, encoding="unicode", with_tail=False))
        out.append("  " * nivel + cinza.format(texto) + "\n")

    def visitar(el, nivel: int, nsmap_pai: dict) -> None:
        if not isinstance(el.tag, str):
            especial(el, nivel)
            return
        nome = escape(etree.QName(el).localname)
        abre = _abre(el, nsmap_pai)
        filhos = list(el)
        pad = "  " * nivel
        if not filhos:
            texto = escape(el.text or "")
            out.append(pad + ix.link(chaves[el], f"{abre}{texto}&lt;/{nome}&gt;") + "\n")
            return
        out.append(pad + ix.link(chaves[el], abre))
        if el.text and el.text.strip():
            out.append(escape(el.text))
        out.append("\n")
        for f in filhos:
            visitar(f, nivel + 1, el.nsmap)
        out.append(pad + ix.link(chaves[el], f"&lt;/{nome}&gt;") + "\n")

    for antes in reversed(list(raiz.itersiblings(preceding=True))):
        especial(antes, 0)
    visitar(raiz, 0, {})
    corpo = "".join(out)
    return ('<html><body><pre style="font-family:Consolas,monospace;font-size:9pt">'
            f"{corpo}</pre></body></html>"), ix.chaves

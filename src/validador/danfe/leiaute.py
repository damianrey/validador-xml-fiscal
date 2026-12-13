"""Leiaute versionado do DANFE (sem Qt): medidas em mm e paginação.

Medidas do MOC 7.0, Anexo II (ver docs/superpowers/specs/2026-12-12-danfe-medidas-moc.md),
versão laser. Pintura e hover só consomem o que sai de `paginar`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import ceil
from typing import Callable

from .modelo import DanfeModelo


@dataclass(frozen=True)
class Estilo:
    fonte_pt: float = 6.0
    negrito: bool = False
    alinhamento: str = "e"  # "e" | "d" | "c"
    multilinha: bool = False
    cor: str = ""  # vazio = preto


@dataclass(frozen=True)
class Retangulo:
    x: float
    y: float
    w: float
    h: float
    tipo: str  # campo | titulo | barras | marca | tabela_cab | linha | texto
    id: str = ""
    rotulo: str = ""
    texto: str = ""
    chave: str = ""
    dica: str = ""
    estilo: Estilo = field(default_factory=Estilo)


@dataclass(frozen=True)
class Pagina:
    numero: int
    total: int
    itens: list[Retangulo]


@dataclass(frozen=True)
class QuadroFixo:
    x: float
    y: float
    w: float
    h: float
    rotulo: str = ""
    estilo: Estilo = field(default_factory=Estilo)
    grupo: str = "meio"  # canhoto | cabecalho | meio | rodape
    tipo: str = "campo"
    texto: str = ""


@dataclass(frozen=True)
class Leiaute:
    nome: str
    largura: float
    altura: float
    limite_y: float
    quadros: dict[str, QuadroFixo]
    colunas_produtos: tuple[tuple[str, float], ...]
    altura_linha_mm: float = 2.5
    padding_mm: float = 0.6
    altura_max_item_mm: float = 60.0
    folga_celula_mm: float = 2.0    # o que o widget tira da largura da coluna ao desenhar o texto
    produtos_x: float = 2.5
    produtos_y: float = 178.7
    produtos_h: float = 67.7
    cab_tabela_mm: float = 5.0
    issqn_h: float = 12.7
    cont_dy: float = -22.9          # folhas de continuação: cabeçalho sobe (sem canhoto)
    cont_titulo_y: float = 58.7
    rodape_y: float = 246.4         # topo do bloco ISSQN
    adicionais_y: float = 259.1     # topo do bloco Dados adicionais


Medir = Callable[[str, float, float, bool], int]
_MAX_LINHAS = 10_000


def medir_aproximado(texto: str, largura_mm: float, fonte_pt: float, negrito: bool) -> int:
    """Contagem aproximada de linhas (sem Qt); rápida mesmo para textos enormes."""
    char = 0.5 * fonte_pt * 0.3528 * (1.1 if negrito else 1.0)
    por_linha = max(1, int(max(largura_mm, 0.0) / char))
    total = 0
    for par in texto.split("\n"):
        total += max(1, ceil(len(par) * 1.08 / por_linha))
        if total >= _MAX_LINHAS:
            return _MAX_LINHAS
    return total


_T = Estilo(5.0, True)                       # título de bloco
_R = Estilo(6.0)                             # valor de campo
_RD = Estilo(6.0, False, "d")
_RC = Estilo(6.0, False, "c")
_ML = Estilo(6.0, False, "e", True)


def _quadros() -> dict[str, QuadroFixo]:
    d: dict[str, QuadroFixo] = {}

    def q(id_, x, y, w, h, rot="", grupo="meio", est=_R, tipo="campo", texto=""):
        d[id_] = QuadroFixo(x, y, w, h, rot, est, grupo, tipo, texto)

    c, cab, rod = "canhoto", "cabecalho", "rodape"
    # canhoto
    q("canhoto_recebemos", 2.5, 4.2, 161.0, 8.5, "", c, _ML)
    q("canhoto_nfe", 163.5, 4.2, 45.0, 17.0, "NF-e", c)
    q("canhoto_numero", 163.5, 9.0, 45.0, 6.0, "", c, Estilo(8.0, True), "texto")
    q("canhoto_serie", 163.5, 15.0, 45.0, 6.0, "", c, Estilo(8.0, True), "texto")
    q("canhoto_data", 2.5, 12.7, 41.0, 8.5, "DATA DE RECEBIMENTO", c)
    q("canhoto_assinatura", 43.5, 12.7, 120.0, 8.5, "IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR", c)
    # cabeçalho (repetido nas folhas seguintes)
    q("emitente_moldura", 2.5, 25.4, 100.0, 39.2, "", cab)
    q("emit_nome", 2.5, 25.9, 100.0, 10.0, "", cab, Estilo(12.0, True, "c", True), "texto")
    q("emitente", 2.5, 36.0, 100.0, 28.0, "", cab, Estilo(8.0, False, "c", True), "texto")
    q("danfe", 102.5, 25.4, 25.4, 39.2, "", cab)
    q("danfe_titulo", 102.5, 25.9, 25.4, 5.0, "", cab, Estilo(12.0, True, "c"), "texto", "DANFE")
    q("danfe_sub", 102.5, 30.9, 25.4, 9.0, "", cab, Estilo(6.0, True, "c", True), "texto",
      "DOCUMENTO AUXILIAR DA NOTA FISCAL ELETRÔNICA")
    q("danfe_tipo", 102.5, 40.4, 18.0, 8.0, "", cab, Estilo(6.0, False, "e", True), "texto",
      "0 - ENTRADA\n1 - SAÍDA")
    q("tpnf", 120.5, 41.4, 6.0, 6.0, "", cab, Estilo(10.0, True, "c"))
    q("numero", 102.5, 49.0, 25.4, 5.0, "", cab, Estilo(10.0, True, "c"), "texto")
    q("serie", 102.5, 54.0, 25.4, 4.8, "", cab, Estilo(10.0, True, "c"), "texto")
    q("danfe_folha", 102.5, 58.8, 25.4, 5.0, "", cab, Estilo(8.0, True, "c"), "texto")
    q("barras_moldura", 127.9, 25.4, 80.0, 14.8, "", cab)
    q("barras", 130.4, 26.9, 75.0, 11.5, "", cab, _R, "barras")
    q("chave", 127.9, 40.2, 80.0, 8.5, "CHAVE DE ACESSO", cab, Estilo(8.0, True, "c"))
    q("consulta", 127.9, 48.7, 80.0, 15.9, "", cab, Estilo(6.0, False, "c", True), "texto")
    q("natureza", 2.5, 64.6, 125.4, 8.5, "NATUREZA DA OPERAÇÃO", cab)
    q("protocolo", 127.9, 64.6, 80.0, 8.5, "PROTOCOLO DE AUTORIZAÇÃO DE USO", cab, _RC)
    q("ie", 2.5, 73.1, 68.6, 8.5, "INSCRIÇÃO ESTADUAL", cab)
    q("ie_st", 71.1, 73.1, 68.6, 8.5, "INSC. ESTADUAL DO SUBST. TRIBUT.", cab)
    q("cnpj", 139.7, 73.1, 68.6, 8.5, "CNPJ", cab)
    # destinatário
    q("titulo_dest", 2.5, 81.6, 60.0, 4.2, "", "meio", _T, "titulo", "DESTINATÁRIO / REMETENTE")
    q("dest_nome", 2.5, 85.8, 123.2, 8.5, "NOME / RAZÃO SOCIAL")
    q("dest_cnpj", 125.7, 85.8, 53.3, 8.5, "C.N.P.J. / C.P.F.")
    q("dest_emissao", 179.0, 85.8, 29.2, 8.5, "DATA DA EMISSÃO", "meio", _RC)
    q("dest_endereco", 2.5, 94.3, 101.6, 8.5, "ENDEREÇO")
    q("dest_bairro", 104.1, 94.3, 48.3, 8.5, "BAIRRO / DISTRITO")
    q("dest_cep", 152.4, 94.3, 26.7, 8.5, "CEP")
    q("dest_saida", 179.1, 94.3, 29.2, 8.5, "DATA DA ENTRADA / SAÍDA", "meio", _RC)
    q("dest_municipio", 2.5, 102.8, 71.1, 8.5, "MUNICÍPIO")
    q("dest_fone", 73.6, 102.8, 40.6, 8.5, "FONE / FAX")
    q("dest_uf", 114.2, 102.8, 11.4, 8.5, "UF")
    q("dest_ie", 125.6, 102.8, 53.3, 8.5, "INSCRIÇÃO ESTADUAL")
    q("dest_hora", 178.9, 102.8, 29.2, 8.5, "HORA DA SAÍDA", "meio", _RC)
    q("titulo_fatura", 2.5, 110.9, 60.0, 4.2, "", "meio", _T, "titulo", "FATURA / DUPLICATA")
    q("fatura", 2.5, 115.1, 205.7, 8.5, "", "meio", _R, "campo")
    q("titulo_imposto", 2.5, 123.6, 60.0, 4.2, "", "meio", _T, "titulo", "CÁLCULO DO IMPOSTO")
    q("w_bc_icms", 2.5, 127.8, 40.6, 8.5, "BASE DE CÁLCULO DO I.C.M.S.", "meio", _RD)
    q("w_icms", 43.1, 127.8, 40.6, 8.5, "VALOR DO I.C.M.S.", "meio", _RD)
    q("w_bc_st", 83.7, 127.8, 40.6, 8.5, "BASE DE CÁLCULO I.C.M.S. ST", "meio", _RD)
    q("w_st", 124.3, 127.8, 40.6, 8.5, "VALOR DO I.C.M.S. SUBSTITUIÇÃO", "meio", _RD)
    q("w_prod", 164.9, 127.8, 43.2, 8.5, "VALOR TOTAL DOS PRODUTOS", "meio", _RD)
    q("w_frete", 2.5, 136.3, 33.0, 8.5, "VALOR DO FRETE", "meio", _RD)
    q("w_seguro", 35.5, 136.3, 33.0, 8.5, "VALOR DO SEGURO", "meio", _RD)
    q("w_desc", 68.5, 136.3, 33.0, 8.5, "DESCONTO", "meio", _RD)
    q("w_outras", 101.5, 136.3, 33.0, 8.5, "OUTRAS DESPESAS ACESSÓRIAS", "meio", _RD)
    q("w_ipi", 134.5, 136.3, 33.0, 8.5, "VALOR TOTAL DO I.P.I.", "meio", _RD)
    q("w_nf", 167.5, 136.3, 40.6, 8.5, "VALOR TOTAL DA NOTA", "meio", _RD)
    # transportador
    q("titulo_transp", 2.5, 144.8, 60.0, 4.2, "", "meio", _T, "titulo",
      "TRANSPORTADOR / VOLUMES TRANSPORTADOS")
    q("t_nome", 2.5, 149.0, 90.2, 8.5, "NOME / RAZÃO SOCIAL")
    q("t_frete", 92.7, 149.0, 27.9, 8.5, "FRETE POR CONTA")
    q("t_antt", 120.6, 149.0, 17.8, 8.5, "CÓDIGO ANTT")
    q("t_placa", 138.4, 149.0, 22.9, 8.5, "PLACA DO VEÍCULO")
    q("t_uf", 161.3, 149.0, 7.6, 8.5, "UF")
    q("t_cnpj", 168.9, 149.0, 39.4, 8.5, "C.N.P.J. / C.P.F.")
    q("t_endereco", 2.5, 157.5, 90.2, 8.5, "ENDEREÇO")
    q("t_municipio", 92.7, 157.5, 68.6, 8.5, "MUNICÍPIO")
    q("t_uf2", 161.3, 157.5, 7.6, 8.5, "UF")
    q("t_ie", 168.9, 157.5, 39.4, 8.5, "INSCRIÇÃO ESTADUAL")
    q("v_qtd", 2.5, 166.0, 29.2, 8.5, "QUANTIDADE")
    q("v_especie", 31.7, 166.0, 30.5, 8.5, "ESPÉCIE")
    q("v_marca", 62.2, 166.0, 30.5, 8.5, "MARCA")
    q("v_num", 92.7, 166.0, 48.3, 8.5, "NÚMERO")
    q("v_pbruto", 141.0, 166.0, 34.3, 8.5, "PESO BRUTO", "meio", _RD)
    q("v_pliq", 175.3, 166.0, 33.0, 8.5, "PESO LÍQUIDO", "meio", _RD)
    # rodapé (ISSQN + dados adicionais): última folha
    q("titulo_issqn", 2.5, 246.4, 60.0, 4.2, "", rod, _T, "titulo", "CÁLCULO DO ISSQN")
    q("issqn_im", 2.5, 250.6, 50.8, 8.5, "INSCRIÇÃO MUNICIPAL", rod)
    q("issqn_serv", 53.3, 250.6, 50.8, 8.5, "VALOR TOTAL DOS SERVIÇOS", rod, _RD)
    q("issqn_bc", 104.1, 250.6, 50.8, 8.5, "BASE DE CÁLCULO DO ISSQN", rod, _RD)
    q("issqn_v", 154.9, 250.6, 53.3, 8.5, "VALOR DO ISSQN", rod, _RD)
    q("titulo_adicionais", 2.5, 259.1, 60.0, 4.2, "", rod, _T, "titulo", "DADOS ADICIONAIS")
    q("inf_cpl", 2.5, 263.3, 129.5, 30.7, "INFORMAÇÕES COMPLEMENTARES", rod, _ML)
    q("fisco", 132.0, 263.3, 76.2, 30.7, "RESERVADO AO FISCO", rod)
    return d


_FRACOES = (("CÓD. PROD.", 1.20), ("DESCRIÇÃO DOS PRODUTOS / SERVIÇOS", 4.30), ("NCM/SH", 1.00),
            ("CST", 0.60), ("CFOP", 0.80), ("UNID.", 0.70), ("QUANT.", 1.30),
            ("VALOR UNITÁRIO", 1.50), ("VALOR TOTAL", 1.50), ("B.CALC.ICMS", 1.30),
            ("VALOR ICMS", 1.20), ("VALOR I.P.I.", 1.10), ("ALÍQ. ICMS", 1.00), ("ALÍQ. IPI", 1.00))
_ALINH = ("e", "e", "c", "c", "c", "c", "d", "d", "d", "d", "d", "d", "d", "d")


def _colunas() -> tuple[tuple[str, float], ...]:
    soma = sum(f for _, f in _FRACOES)
    larg = [round(f * 205.7 / soma, 2) for _, f in _FRACOES]
    larg[-1] = round(205.7 - sum(larg[:-1]), 2)
    return tuple((r, l) for (r, _), l in zip(_FRACOES, larg))


LEIAUTES: dict[str, Leiaute] = {
    "moc7": Leiaute("moc7", 210.0, 297.0, 294.0, _quadros(), _colunas()),
}


def escolher_leiaute(modelo: DanfeModelo) -> str:
    """Hoje só existe o MOC 7.0; o plano 7 escolherá a NT 2026.010 pela presença de IBS/CBS."""
    return "moc7"


# ---------- paginação ----------
_CONSULTA = ("Consulta de autenticidade no portal nacional da NF-e "
             "www.nfe.fazenda.gov.br/portal ou no site da Sefaz Autorizadora")


def _cortar(texto: str, largura: float, max_linhas: int, estilo: Estilo, medir: Medir) -> str:
    if medir(texto, largura, estilo.fonte_pt, estilo.negrito) <= max_linhas:
        return texto
    lo, hi = 0, len(texto)
    while lo < hi:  # maior prefixo que, com "…", cabe
        meio = (lo + hi + 1) // 2
        if medir(texto[:meio] + "…", largura, estilo.fonte_pt, estilo.negrito) <= max_linhas:
            lo = meio
        else:
            hi = meio - 1
    return texto[:lo].rstrip() + "…"


_COLS_MULTILINHA = (0, 1)  # código e descrição quebram linha; as demais são de uma linha


def _altura_item(linha, leiaute: Leiaute, medir: Medir) -> float:
    n = max(medir(linha[col].exibido, leiaute.colunas_produtos[col][1] - leiaute.folga_celula_mm,
                  6.0, False) for col in _COLS_MULTILINHA)
    return min(max(n, 1) * leiaute.altura_linha_mm + leiaute.padding_mm,
               leiaute.altura_max_item_mm)


def _distribuir(hs: list[float], cap_unica: float, cap_p1: float, cap_cont: float,
                cap_ultima: float) -> list[tuple[int, int]]:
    """Intervalos [ini, fim) de itens por folha. Uma folha só se tudo cabe no leiaute cheio."""
    if sum(hs) <= cap_unica:
        return [(0, len(hs))]
    paginas: list[tuple[int, int]] = []
    i, cap = 0, cap_p1
    while True:
        usado, j = 0.0, i
        while j < len(hs) and usado + hs[j] <= cap + 1e-9:
            usado += hs[j]
            j += 1
        if j == i and j < len(hs):  # item mais alto que a folha: força a entrada
            j += 1
        paginas.append((i, j))
        i = j
        if sum(hs[i:]) <= cap_ultima + 1e-9:
            paginas.append((i, len(hs)))
            return paginas
        cap = cap_cont


def paginar(modelo: DanfeModelo, leiaute: Leiaute, medir: Medir = medir_aproximado) -> list[Pagina]:
    quadros = leiaute.quadros
    tem_issqn = modelo.tem_issqn
    hs = [_altura_item(linha, leiaute, medir) for linha in modelo.itens]
    cab = leiaute.cab_tabela_mm
    h_unica = leiaute.produtos_h + (0 if tem_issqn else leiaute.issqn_h)
    base_rod = leiaute.rodape_y if tem_issqn else leiaute.adicionais_y
    h_rod = leiaute.limite_y - base_rod
    cont_box_y = leiaute.cont_titulo_y + 4.2
    intervalos = _distribuir(
        hs, h_unica - cab, leiaute.limite_y - leiaute.produtos_y - cab,
        leiaute.limite_y - cont_box_y - cab, leiaute.limite_y - cont_box_y - cab - h_rod)
    total = len(intervalos)
    paginas = []
    for n, (ini, fim) in enumerate(intervalos, start=1):
        r: list[Retangulo] = []
        unica = total == 1
        ultima = n == total
        primeira = n == 1
        dy_cab = 0.0 if primeira else leiaute.cont_dy
        for id_, qd in quadros.items():
            if qd.grupo == "canhoto" and not primeira:
                continue
            if qd.grupo == "meio" and not primeira:
                continue
            if qd.grupo == "rodape":
                if not ultima or (not tem_issqn and (id_.startswith("issqn_") or id_ == "titulo_issqn")):
                    continue
            dy = dy_cab if qd.grupo == "cabecalho" else 0.0
            r.append(_retangulo(id_, qd, modelo, dy, n, total, medir))
        r += _duplicatas(modelo, quadros["fatura"]) if primeira else []
        # produtos
        if primeira:
            box_y = leiaute.produtos_y
            box_h = h_unica if unica else leiaute.limite_y - box_y
            titulo_y = box_y - 4.2
        else:
            box_y = cont_box_y
            box_h = (leiaute.limite_y - box_y) - (h_rod if ultima else 0.0)
            titulo_y = leiaute.cont_titulo_y
        r += _produtos(modelo, leiaute, ini, fim, hs, box_y, box_h, titulo_y)
        r += _marcas(modelo)
        paginas.append(Pagina(n, total, r))
    return paginas


def _retangulo(id_, qd: QuadroFixo, modelo: DanfeModelo, dy: float, n: int, total: int,
               medir: Medir) -> Retangulo:
    x, y, w, h = qd.x, qd.y + dy, qd.w, qd.h
    cm = modelo.campos.get(id_)
    campos = modelo.campos

    def r(texto="", chave="", dica="", tipo=None, est=None, rotulo=None) -> Retangulo:
        return Retangulo(x, y, w, h, tipo or qd.tipo, id_, qd.rotulo if rotulo is None else rotulo,
                         texto, chave, dica, est or qd.estilo)

    if id_ == "canhoto_recebemos":
        nome = campos["emit_nome"]
        return r(f"RECEBEMOS DE {nome.exibido} OS PRODUTOS E/OU SERVIÇOS CONSTANTES DA NOTA "
                 "FISCAL ELETRÔNICA INDICADA AO LADO", nome.chave, nome.dica)
    if id_ in ("canhoto_numero", "canhoto_serie"):
        cp = campos["numero" if id_ == "canhoto_numero" else "serie"]
        rot = "Nº" if id_ == "canhoto_numero" else "SÉRIE"
        return r(f"{rot} {cp.exibido}", cp.chave, cp.dica)
    if id_ == "numero":
        return r(f"Nº {cm.exibido}", cm.chave, cm.dica)
    if id_ == "serie":
        return r(f"SÉRIE {cm.exibido}", cm.chave, cm.dica)
    if id_ == "danfe_folha":
        return r(f"FOLHA {n}/{total}")
    if id_ == "barras":
        return r(modelo.chave_acesso, modelo.chave_elemento, "", "barras")
    if id_ == "chave":
        g = " ".join(modelo.chave_acesso[i:i + 4] for i in range(0, len(modelo.chave_acesso), 4))
        return r(g, modelo.chave_elemento if g else "")
    if id_ == "protocolo" and not modelo.tem_protocolo:
        return r("NF-e SEM AUTORIZAÇÃO DE USO", "", "",
                 est=Estilo(6.0, True, "c", False, "#c00000"))
    if id_ == "inf_cpl":
        linhas = max(1, int((h - 3.0) / 2.5))
        return r(_cortar(cm.exibido, w - 1.2, linhas, qd.estilo, medir), cm.chave, cm.dica)
    if id_ == "consulta":
        return r(_CONSULTA)
    if cm is not None:
        return r(cm.exibido, cm.chave, cm.dica)
    return r(qd.texto)


def _duplicatas(modelo: DanfeModelo, qd: QuadroFixo) -> list[Retangulo]:
    out = []
    larg = qd.w / 6
    for i, dp in enumerate(modelo.duplicatas[:12]):
        x0 = qd.x + (i % 6) * larg
        y0 = qd.y + 3.0 + (i // 6) * 2.7
        for k, (cp, w, al) in enumerate(((dp.numero, 10.0, "e"), (dp.vencimento, 11.0, "c"),
                                         (dp.valor, larg - 21.0, "d"))):
            x = x0 + (0, 10.0, 21.0)[k]
            out.append(Retangulo(x, y0, w, 2.6, "texto", f"dup{i}_{k}", "", cp.exibido,
                                 cp.chave, cp.dica, Estilo(6.0, False, al)))
    return out


def _produtos(modelo, leiaute: Leiaute, ini: int, fim: int, hs: list[float], box_y: float,
              box_h: float, titulo_y: float) -> list[Retangulo]:
    x0 = leiaute.produtos_x
    cab = leiaute.cab_tabela_mm
    out = [Retangulo(x0, titulo_y, 60.0, 4.2, "titulo", "titulo_produtos", "",
                     "DADOS DOS PRODUTOS / SERVIÇOS", "", "", _T),
           Retangulo(x0, box_y, 205.7, box_h, "campo", "produtos_moldura")]
    xs = [x0]
    for rot, larg in leiaute.colunas_produtos:
        out.append(Retangulo(xs[-1], box_y, larg, cab, "tabela_cab", "cab", "", rot, "", "",
                             Estilo(5.0, False, "c", True)))
        xs.append(xs[-1] + larg)
    for x in xs[1:-1]:
        out.append(Retangulo(x, box_y, 0.0, box_h, "linha", "separador"))
    y = box_y + cab
    for k in range(ini, fim):
        linha = modelo.itens[k]
        h = hs[k]
        for col, cp in enumerate(linha):
            out.append(Retangulo(xs[col] + 0.4, y + 0.3, xs[col + 1] - xs[col] - 0.8, h - 0.3,
                                 "texto", f"item{col}", "", cp.exibido, cp.chave, cp.dica,
                                 Estilo(6.0, False, _ALINH[col], col in _COLS_MULTILINHA)))
        y += h
    return out


def _marcas(modelo: DanfeModelo) -> list[Retangulo]:
    out = []
    if modelo.homologacao:
        out.append(Retangulo(15.0, 105.0, 180.0, 30.0, "marca", "marca_homologacao",
                             texto="SEM VALOR FISCAL",
                             estilo=Estilo(40.0, True, "c")))
    if not modelo.tem_protocolo:
        out.append(Retangulo(15.0, 150.0, 180.0, 25.0, "marca", "marca_sem_autorizacao",
                             texto="SEM AUTORIZAÇÃO DE USO", estilo=Estilo(30.0, True, "c")))
    return out

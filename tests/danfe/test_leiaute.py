import time
from decimal import Decimal

from lxml import etree

from tests.danfe._amostra import N, _completa, _e
from tests.fabrica import montar_nfe
from validador.danfe.leiaute import LEIAUTES, escolher_leiaute, paginar
from validador.danfe.modelo import montar_danfe

L = LEIAUTES["moc7"]


def _uma_linha(texto, largura, fonte, negrito):
    return 1


def _nota(n_itens: int, desc: str | None = None, cpl: str | None = None, **kw) -> bytes:
    itens = tuple((Decimal(1), Decimal(10), Decimal(10), "5102") for _ in range(n_itens))
    dados = montar_nfe(itens=itens, **kw)
    if desc is not None or cpl is not None:
        raiz = etree.fromstring(dados)
        if desc is not None:
            for x in raiz.xpath("//n:xProd", namespaces=N):
                x.text = desc
        if cpl is not None:
            inf = etree.Element(f"{{{N['n']}}}infAdic")
            _e(inf, "infCpl", cpl)
            raiz.xpath("//n:total", namespaces=N)[0].addnext(inf)
        dados = etree.tostring(raiz)
    return dados


def _por_id(pagina, id_):
    return [r for r in pagina.itens if r.id == id_]


def _todos(paginas, id_):
    return [r for p in paginas for r in p.itens if r.id == id_]


def test_leiaute_so_moc7():
    assert list(LEIAUTES) == ["moc7"]
    assert escolher_leiaute(montar_danfe(_completa())) == "moc7"
    assert L.largura == 210 and L.altura == 297
    assert abs(sum(m for _, m in L.colunas_produtos) - 205.7) < 0.05
    for id_, q in L.quadros.items():
        assert q.x >= 0 and q.x + q.w <= 210.5 and q.y + q.h <= 297, id_


def test_medidas_do_anexo():
    q = L.quadros
    assert (q["w_nf"].x, q["w_nf"].y, q["w_nf"].w, q["w_nf"].h) == (167.5, 136.3, 40.6, 8.5)
    assert (q["inf_cpl"].w, q["inf_cpl"].h) == (129.5, 30.7)
    assert (q["natureza"].x, q["natureza"].y, q["natureza"].h) == (2.5, 64.6, 8.5)
    assert (q["emitente"].x, q["dest_nome"].y, q["dest_nome"].w) == (2.5, 85.8, 123.2)


def test_pagina_unica_e_campo():
    m = montar_danfe(_completa())
    paginas = paginar(m, L)
    assert len(paginas) == 1 and paginas[0].total == 1 and paginas[0].numero == 1
    r = _por_id(paginas[0], "w_nf")[0]
    assert r.tipo == "campo" and r.texto == m.campos["w_nf"].exibido
    assert r.chave == m.campos["w_nf"].chave and r.chave
    assert _por_id(paginas[0], "danfe_folha")[0].texto == "FOLHA 1/1"


def test_ids_do_modelo_todos_viram_retangulo():
    m = montar_danfe(_completa())
    pag = paginar(m, L)[0]
    ids = {r.id for r in pag.itens}
    for id_ in m.campos:
        assert id_ in L.quadros, id_
        if not id_.startswith("issqn_"):
            assert id_ in ids, id_
    assert not any(i.startswith("issqn_") for i in ids)
    raiz = etree.fromstring(_completa())
    iss = _e(raiz.xpath("//n:total", namespaces=N)[0], "ISSQNtot")
    _e(iss, "vServ", "5.00")
    com = {r.id for r in paginar(montar_danfe(etree.tostring(raiz)), L)[0].itens}
    assert {"issqn_serv", "issqn_im", "issqn_bc", "issqn_v"} <= com


def test_paginacao_exata_e_cabecalho_repetido():
    um = paginar(montar_danfe(_nota(24)), L, _uma_linha)
    assert len(um) == 1 and len(_todos(um, "item1")) == 24
    dois = paginar(montar_danfe(_nota(25)), L, _uma_linha)
    assert [p.total for p in dois] == [2, 2]
    assert len(_por_id(dois[0], "item1")) == 25 and _por_id(dois[1], "item1") == []
    assert _por_id(dois[1], "danfe_folha")[0].texto == "FOLHA 2/2"
    assert _por_id(dois[1], "emitente") and _por_id(dois[1], "chave") and _por_id(dois[1], "natureza")
    assert not _por_id(dois[1], "dest_nome") and not _por_id(dois[1], "canhoto_recebemos")
    assert _por_id(dois[1], "inf_cpl") and not _por_id(dois[0], "inf_cpl")


def test_990_itens_e_rodape_so_na_ultima():
    paginas = paginar(montar_danfe(_nota(990)), L, _uma_linha)
    assert all(p.total == len(paginas) for p in paginas)
    assert [p.numero for p in paginas] == list(range(1, len(paginas) + 1))
    assert len(_todos(paginas, "item1")) == 990
    for p in paginas:
        for r in p.itens:
            assert r.y + r.h <= L.limite_y + 0.01, (p.numero, r.id)
    assert [bool(_por_id(p, "inf_cpl")) for p in paginas] == [False] * (len(paginas) - 1) + [True]


def test_rodape_nao_cabe_gera_folha_so_de_rodape():
    paginas = paginar(montar_danfe(_nota(100)), L, _uma_linha)
    assert len(paginas) == 3
    assert len(_por_id(paginas[2], "item1")) == 0 and _por_id(paginas[2], "inf_cpl")


def test_texto_gigante():
    inicio = time.monotonic()
    grande = "palavra " * 6250
    paginas = paginar(montar_danfe(_nota(3, desc=grande, cpl=grande)), L)
    assert time.monotonic() - inicio < 2
    for r in _todos(paginas, "item1"):
        assert r.h <= L.altura_max_item_mm + 0.01
    cpl = _por_id(paginas[-1], "inf_cpl")[0]
    assert cpl.texto.endswith("…") and len(cpl.texto) < len(grande)


def test_marcas():
    homolog = paginar(montar_danfe(_nota(100)), L, _uma_linha)
    for p in homolog:
        assert any(r.tipo == "marca" and "SEM VALOR FISCAL" in r.texto for r in p.itens)
        assert any(r.tipo == "marca" and "SEM AUTORIZAÇÃO DE USO" in r.texto for r in p.itens)
    assert "NF-e SEM AUTORIZAÇÃO DE USO" in _por_id(homolog[0], "protocolo")[0].texto
    prod = montar_danfe(montar_nfe(proc=True).replace(b"<tpAmb>2</tpAmb>", b"<tpAmb>1</tpAmb>"))
    pag = paginar(prod, L)[0]
    assert not any(r.tipo == "marca" for r in pag.itens)
    assert "135260000000001" in _por_id(pag, "protocolo")[0].texto


def test_chave_formatada_e_barras():
    m = montar_danfe(_completa())
    pag = paginar(m, L)[0]
    grupos = _por_id(pag, "chave")[0].texto.split(" ")
    assert len(grupos) == 11 and all(len(g) == 4 for g in grupos)
    b = _por_id(pag, "barras")[0]
    assert b.tipo == "barras" and b.texto == m.chave_acesso and len(b.texto) == 44
    assert b.chave == m.chave_elemento


def test_campo_ausente_vazio():
    raiz = etree.fromstring(montar_nfe())
    pag = paginar(montar_danfe(etree.tostring(raiz)), L)[0]
    r = _por_id(pag, "dest_nome")[0]
    assert r.texto == "" and r.chave == ""


def test_duplicatas_na_fatura():
    raiz = etree.fromstring(_completa())
    cobr = etree.Element(f"{{{N['n']}}}cobr")
    dup = _e(cobr, "dup")
    _e(dup, "nDup", "001")
    _e(dup, "dVenc", "2026-12-20")
    _e(dup, "vDup", "20.00")
    raiz.xpath("//n:pag", namespaces=N)[0].addprevious(cobr)
    pag = paginar(montar_danfe(etree.tostring(raiz)), L)[0]
    textos = {r.texto: r.chave for r in pag.itens if r.id.startswith("dup")}
    assert {"001", "20/12/2026", "20,00"} <= set(textos) and all(textos.values())


def test_final_medicao_usa_a_largura_realmente_desenhada():  # Important 1 e 2
    larguras = {}

    def espiao(texto, largura, fonte, negrito):
        larguras.setdefault(texto, largura)
        return 1

    cod = "7891234567890123"
    dados = _nota(1, desc="DESCRICAO LONGA")
    raiz = etree.fromstring(dados)
    raiz.xpath("//n:cProd", namespaces=N)[0].text = cod
    m = montar_danfe(etree.tostring(raiz))
    paginar(m, L, espiao)
    assert abs(larguras["DESCRICAO LONGA"] - (L.colunas_produtos[1][1] - 2.0)) < 0.01
    assert abs(larguras[cod] - (L.colunas_produtos[0][1] - 2.0)) < 0.01  # código também é medido
    pag = paginar(m, L, _uma_linha)[0]
    assert _por_id(pag, "item0")[0].estilo.multilinha
    cpl = paginar(montar_danfe(_nota(1, cpl="texto")), L, espiao)[-1]
    assert abs(larguras["texto"] - (L.quadros["inf_cpl"].w - 1.2)) < 0.01

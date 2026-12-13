from lxml import etree

from tests.danfe._amostra import N, NS, _completa, _e
from tests.fabrica import montar_cte, montar_nfe
from validador.core.documento import chaves_elementos
from validador.danfe.modelo import montar_danfe


def _todas_as_chaves(m):
    cs = list(m.campos.values()) + [c for linha in m.itens for c in linha]
    for d in m.duplicatas:
        cs += [d.numero, d.vencimento, d.valor]
    return [c.chave for c in cs if c.chave]


def test_chaves_existem_no_xml():
    dados = _completa()
    m = montar_danfe(dados)
    validas = set(chaves_elementos(etree.fromstring(dados)).values())
    chaves = _todas_as_chaves(m)
    assert chaves and all(c in validas for c in chaves)
    assert m.chave_elemento in validas


def test_valores_formatados():
    m = montar_danfe(_completa())
    assert m.campos["w_nf"].bruto == "20.00" and m.campos["w_nf"].exibido == "20,00"
    assert m.campos["emit_nome"].exibido == "EMPRESA TESTE LTDA"
    assert "Rua A" in m.campos["emitente"].exibido and m.campos["numero"].exibido == "123"
    assert m.campos["dest_cnpj"].exibido == "123.456.789-09"
    assert len(m.itens) == 1 and len(m.itens[0]) == 14
    assert m.itens[0][1].exibido == "Produto 1"


def test_ausentes_viram_quadros_vazios():
    raiz = etree.fromstring(montar_nfe())
    for el in raiz.xpath("//n:det", namespaces=N):
        el.getparent().remove(el)
    m = montar_danfe(etree.tostring(raiz))
    assert m.itens == [] and m.duplicatas == []
    assert m.campos["dest_nome"].exibido == "" and m.campos["dest_nome"].chave == ""
    assert m.campos["t_nome"].exibido == "" and m.campos["fisco"].exibido == ""
    for id_ in ("emitente", "natureza", "protocolo", "w_nf", "inf_cpl", "issqn_v", "v_pliq"):
        assert id_ in m.campos


def test_flags():
    m = montar_danfe(montar_nfe())
    assert m.homologacao and not m.tem_protocolo and not m.tem_issqn and not m.com_ibscbs
    prod = montar_danfe(montar_nfe(proc=True).replace(b"<tpAmb>2</tpAmb>", b"<tpAmb>1</tpAmb>"))
    assert not prod.homologacao and prod.tem_protocolo
    assert prod.campos["protocolo"].chave.startswith("/nfeProc/NFe/") or \
        prod.campos["protocolo"].chave.startswith("/nfeProc/protNFe")
    assert prod.chave_elemento.startswith("/nfeProc/NFe/infNFe")
    assert "135260000000001" in prod.campos["protocolo"].exibido
    raiz = etree.fromstring(montar_nfe())
    _e(raiz.xpath("//n:total", namespaces=N)[0], "ISSQNtot")
    assert montar_danfe(etree.tostring(raiz)).tem_issqn


def test_csosn_e_nao_55():
    raiz = etree.fromstring(montar_nfe())
    imp = raiz.xpath("//n:det/n:imposto", namespaces=N)[0]
    sn = _e(_e(imp, "ICMS"), "ICMSSN102")
    _e(sn, "orig", "0")
    _e(sn, "CSOSN", "102")
    m = montar_danfe(etree.tostring(raiz))
    assert m.itens[0][3].exibido == "102"
    assert montar_danfe(montar_nfe(modelo="65")) is None
    assert montar_danfe(montar_cte()) is None
    assert montar_danfe(b"nao e xml") is None


def test_chave_acesso_do_id_e_do_protocolo():
    dados = montar_nfe()
    m = montar_danfe(dados)
    id_ = etree.fromstring(dados).xpath("//n:infNFe/@Id", namespaces=N)[0]
    assert m.chave_acesso == id_[3:] and len(m.chave_acesso) == 44
    assert montar_danfe(montar_nfe(proc=True)).chave_acesso == id_[3:]


def test_duplicatas_e_infcpl_com_fisco():
    raiz = etree.fromstring(_completa())
    inf = raiz.xpath("//n:infAdic", namespaces=N)[0]
    _e(inf, "infAdFisco", "Texto do fisco")
    cobr = etree.Element(f"{{{NS}}}cobr")
    dup = _e(cobr, "dup")
    _e(dup, "nDup", "001")
    _e(dup, "dVenc", "2026-12-20")
    _e(dup, "vDup", "20.00")
    raiz.xpath("//n:pag", namespaces=N)[0].addprevious(cobr)
    m = montar_danfe(etree.tostring(raiz))
    assert len(m.duplicatas) == 1
    d = m.duplicatas[0]
    assert (d.numero.exibido, d.vencimento.exibido, d.valor.exibido) == ("001", "20/12/2026", "20,00")
    assert "Obrigado" in m.campos["inf_cpl"].exibido and "Texto do fisco" in m.campos["inf_cpl"].exibido

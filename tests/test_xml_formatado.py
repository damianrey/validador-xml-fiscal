import html
import re

from tests.fabrica import montar_nfe
from validador.espelho import xml_formatado

LINK = re.compile(r'<a href="k:(\d+)"[^>]*>(.*?)</a>', re.S)


def visivel(h: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", h))


def links(h: str):
    return [(int(i), visivel(t)) for i, t in LINK.findall(h)]


def test_uma_tag_por_linha_e_links():
    h, chaves = xml_formatado(montar_nfe())
    linhas = [l.strip() for l in visivel(h).splitlines()]
    assert "<vNF>20.00</vNF>" in linhas
    i = next(i for i, t in links(h) if t.strip() == "<vNF>20.00</vNF>")
    assert chaves[i].endswith("/ICMSTot/vNF")


def test_grupo_abre_e_fecha_com_mesmo_indice():
    h, chaves = xml_formatado(montar_nfe())
    idx = [i for i, t in links(h) if t.strip() in ("<total>", "</total>")]
    assert len(idx) == 2 and idx[0] == idx[1] and chaves[idx[0]].endswith("/total")


def test_texto_de_folha_inalterado():
    xml = montar_nfe().replace(b"</ICMSTot></total>",
                               b"</ICMSTot></total><infAdic><infCpl>  dois  espa\xc3\xa7os\n e quebra</infCpl></infAdic>")
    h, _ = xml_formatado(xml)
    assert "<infCpl>  dois  espaços\n e quebra</infCpl>" in visivel(h)


def test_comentario_mantido_sem_link():
    xml = montar_nfe().replace(b"<total>", b"<!-- nota interna --><total>")
    h, _ = xml_formatado(xml)
    assert "<!-- nota interna -->" in visivel(h)
    assert all("nota interna" not in t for _, t in links(h))


def test_xml_hostil_escapado():
    xml = (montar_nfe().replace(b"Produto 1", b"&lt;script&gt;x&lt;/script&gt;")
           .replace(b"<total>", b"<!-- <img src=x> --><total>"))
    h, _ = xml_formatado(xml)
    assert "<script" not in h and "<img" not in h
    assert "&lt;script" in h or "&amp;lt;script" in h


def test_ilegivel():
    assert xml_formatado(b"<a") == ("", [])


def test_classes_de_cor_para_tags_atributos_e_valores():
    h, _ = xml_formatado(montar_nfe())
    for classe in ("tg", "at", "av", "vl"):
        assert f'class="{classe}"' in h
    assert '<span class="vl">20.00</span>' in h
    assert ('<span class="tg">&lt;vNF</span><span class="tg">&gt;</span>'
            '<span class="vl">20.00</span>') in h
    assert visivel(h).count("<vNF>20.00</vNF>") == 1  # o texto visível não muda

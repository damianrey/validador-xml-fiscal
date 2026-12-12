from datetime import date, datetime
from pathlib import Path

from validador.base.pacote import PacoteSchemas
from validador.core.achado import Achado, Camada, ResultadoArquivo, Severidade
from validador.relatorio import gerar_html, trecho_xml

AGORA = datetime(2026, 12, 12, 10, 0)


def _pacote(confirmada=True, pl_id="PL_X"):
    return PacoteSchemas(pl_id, "nfe", "4.00", Path("."), date(2026, 1, 1), None, confirmada,
                         {}, "embutida")


def _ach(msg="Total difere", linha=7, cod="564", sev=Severidade.ERRO, cam=Camada.REGRA):
    return Achado(sev, cam, msg, "MOC 7.0", codigo_rejeicao=cod, xpath="/NFe/infNFe/total",
                  linha=linha)


def _res(nome="a.xml", achados=(), pacote_id="PL_X"):
    r = ResultadoArquivo(Path(nome), list(achados), tipo="NFE", chave="3" * 44,
                         emitente="ACME LTDA", pacote_id=pacote_id, versao_regras="1.0.0")
    r.provavel_rejeicao = next((a for a in r.achados if a.codigo_rejeicao), None)
    return r


def _xml(n=40):
    return "\n".join(f"<x{i:02d}/>" for i in range(1, n + 1)).encode()


def test_trecho_destaca_a_linha_e_mostra_contexto():
    t = trecho_xml(_xml(10), 5)
    assert [n for n, _, _ in t] == [3, 4, 5, 6, 7]
    assert [d for _, _, d in t] == [False, False, True, False, False]
    assert t[2][1] == "<x05/>"


def test_trecho_nas_bordas():
    assert [n for n, _, _ in trecho_xml(_xml(10), 1)] == [1, 2, 3]
    assert [n for n, _, _ in trecho_xml(_xml(10), 10)] == [8, 9, 10]


def test_trecho_linha_fora_do_intervalo_ou_vazio():
    assert trecho_xml(b"<a/>", 9) == [] and trecho_xml(b"", 1) == [] and trecho_xml(b"<a/>", 0) == []


def test_trecho_de_xml_minificado_e_truncado():
    t = trecho_xml(b"<a>" + b"x" * 5_000_000 + b"</a>", 1)
    assert len(t) == 1 and len(t[0][1]) <= 301 and t[0][1].endswith("…")


def test_trecho_com_bytes_invalidos_nao_levanta():
    assert trecho_xml(b"<a>\xff\xfe</a>\n<b/>", 1)[0][2] is True


def test_html_mostra_pacote_regras_e_vigencia_nao_confirmada():
    html = gerar_html([_res()], {}, [_pacote(confirmada=False)], "0.3.0", AGORA)
    assert "PL_X" in html and "1.0.0" in html and "vigência não confirmada" in html
    ok = gerar_html([_res()], {}, [_pacote(confirmada=True)], "0.3.0", AGORA)
    assert "vigência não confirmada" not in ok and "0.3.0" in ok


def test_html_resumo_e_provavel_rejeicao():
    html = gerar_html([_res(achados=[_ach()]), _res("b.xml")], {}, [_pacote()], "0.3.0", AGORA)
    assert "2 arquivos" in html and "1 com erro" in html
    assert "Provável retorno SEFAZ: 564" in html and "ACME LTDA" in html


def test_html_escapa_conteudo_hostil():
    hostil = "<script>alert(1)</script> & \""
    res = _res(nome=f"{hostil}.xml", achados=[_ach(msg=hostil)])
    html = gerar_html([res], {res.caminho: (hostil + "\n" * 8).encode()}, [_pacote()],
                      "0.3.0", AGORA)
    assert "<script" not in html.lower() and "&lt;script&gt;" in html


def test_html_inclui_trecho_so_das_linhas_apontadas_nao_o_xml_inteiro():
    res = _res(achados=[_ach(linha=7)])
    html = gerar_html([res], {res.caminho: _xml(40)}, [_pacote()], "0.3.0", AGORA)
    assert "&lt;x06/&gt;" in html and "&lt;x08/&gt;" in html and "x30" not in html


def test_html_sem_conteudo_do_arquivo_mostra_trecho_indisponivel():
    html = gerar_html([_res(achados=[_ach(linha=7)])], {}, [_pacote()], "0.3.0", AGORA)
    assert "trecho indisponível" in html


def test_html_achado_sem_linha_e_sem_pacote_nao_levanta():
    html = gerar_html([_res(achados=[_ach(linha=None)], pacote_id=None)], {}, [], "0.3.0", AGORA)
    assert "Total difere" in html

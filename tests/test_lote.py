import threading
from pathlib import Path

from tests.fabrica import montar_nfe
from validador.core.achado import Camada, Severidade
from validador.lote import executar_lote, listar_xmls


def _nfes(pasta: Path, n: int) -> list[Path]:
    arqs = []
    for i in range(n):
        f = pasta / f"n{i:02d}.xml"
        f.write_bytes(montar_nfe(nnf=str(100 + i)))
        arqs.append(f)
    return arqs


def test_listar_xmls_pasta_recursiva_e_dedup(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.xml").write_text("<a/>")
    (tmp_path / "B.XML").write_text("<a/>")
    (tmp_path / "sub" / "c.xml").write_text("<a/>")
    (tmp_path / "x.txt").write_text("x")
    plano = listar_xmls([tmp_path, tmp_path / "a.xml", tmp_path / "nao_existe"], recursivo=False)
    assert [p.name for p in plano] == ["a.xml", "B.XML"]
    rec = listar_xmls([tmp_path, tmp_path], recursivo=True)
    assert [p.name for p in rec] == ["a.xml", "B.XML", "c.xml"]


def test_lote_em_processo_unico_mantem_ordem_e_chama_callback(tmp_path, amb):
    arqs = _nfes(tmp_path, 3)
    chamadas = []
    res = executar_lote(arqs, cancelar=threading.Event(), trabalhadores=0,
                        fabrica_ambiente=lambda: amb,
                        ao_concluir=lambda f, t, r: chamadas.append((f, t, r.caminho.name)))
    assert [c[:2] for c in chamadas] == [(1, 3), (2, 3), (3, 3)]
    assert [r.caminho for r in res] == arqs


def test_lote_com_arquivos_ruins_nao_perde_os_outros(tmp_path, amb):
    (tmp_path / "vazio.xml").write_bytes(b"")
    (tmp_path / "binario.xml").write_bytes(bytes(range(256)) * 10)
    ok = tmp_path / "ok.xml"
    ok.write_bytes(montar_nfe())
    arqs = sorted(tmp_path.glob("*.xml"))
    res = executar_lote(arqs, cancelar=threading.Event(), trabalhadores=0,
                        fabrica_ambiente=lambda: amb, ao_concluir=lambda *a: None)
    por = {r.caminho.name: r for r in res}
    assert len(res) == 3 and por["ok.xml"].tem_erro is False
    assert por["vazio.xml"].tem_erro and por["binario.xml"].tem_erro


def test_cancelar_antes_de_comecar_devolve_vazio(tmp_path, amb):
    ev = threading.Event()
    ev.set()
    assert executar_lote(_nfes(tmp_path, 3), cancelar=ev, trabalhadores=0,
                         fabrica_ambiente=lambda: amb, ao_concluir=lambda *a: None) == []


def test_cancelar_no_meio_para_cedo(tmp_path, amb):
    ev = threading.Event()

    def cb(feitos, total, r):
        if feitos == 2:
            ev.set()
    res = executar_lote(_nfes(tmp_path, 20), cancelar=ev, trabalhadores=0,
                        fabrica_ambiente=lambda: amb, ao_concluir=cb)
    assert len(res) == 2


def test_lote_em_processos_reais_valida_igual_ao_processo_unico(tmp_path):
    from validador.validador import Ambiente
    arqs = _nfes(tmp_path, 4)
    unico = executar_lote(arqs, cancelar=threading.Event(), trabalhadores=0,
                          fabrica_ambiente=lambda: Ambiente.padrao(importar=False),
                          ao_concluir=lambda *a: None)
    vistos = []
    multi = executar_lote(arqs, cancelar=threading.Event(), trabalhadores=2,
                          ao_concluir=lambda f, t, r: vistos.append((f, t)))
    assert [r.caminho for r in multi] == arqs
    assert [(r.tipo, r.chave, len(r.achados)) for r in multi] == \
           [(r.tipo, r.chave, len(r.achados)) for r in unico]
    assert sorted(vistos) == [(1, 4), (2, 4), (3, 4), (4, 4)]


def test_worker_que_morre_nao_trava(tmp_path):
    from tests.lote_util import morre
    arqs = _nfes(tmp_path, 3)
    res = executar_lote(arqs, cancelar=threading.Event(), trabalhadores=2,
                        fabrica_ambiente=morre, ao_concluir=lambda *a: None)
    assert [r.caminho for r in res] == arqs
    for r in res:
        assert r.achados[0].severidade == Severidade.ERRO
        assert r.achados[0].camada == Camada.LEITURA
        assert "encerrou inesperadamente" in r.achados[0].mensagem

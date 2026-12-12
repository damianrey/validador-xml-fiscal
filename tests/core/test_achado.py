import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from validador.core.achado import Achado, Camada, ResultadoArquivo, Severidade


def test_resultado_tem_erro_e_contagem():
    a = Achado(Severidade.ERRO, Camada.REGRA, "x", "MOC")
    b = Achado(Severidade.AVISO, Camada.XSD, "y", "xsd")
    r = ResultadoArquivo(caminho=Path("a.xml"), achados=[a, b])
    assert r.tem_erro is True
    assert r.contagem[Severidade.ERRO] == 1 and r.contagem[Severidade.INFO] == 0


def test_para_dict_serializavel_em_json():
    r = ResultadoArquivo(
        Path("a.xml"),
        [Achado(Severidade.INFO, Camada.LEITURA, "m", "f")],
        dh_emi=datetime(2026, 11, 10, 10, tzinfo=timezone(timedelta(hours=-3))),
    )
    d = json.loads(json.dumps(r.para_dict()))
    assert d["achados"][0]["severidade"] == "INFO"
    assert d["dh_emi"] == "2026-11-10T10:00:00-03:00"

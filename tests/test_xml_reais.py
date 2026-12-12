"""Validação opcional com XMLs reais AUTORIZADOS (fora do repositório).

Defina VALIDADOR_XML_REAIS com uma pasta de XMLs autorizados e válidos. Falha aqui = bug do
verificador de assinatura/protocolo (C14N, cadeia), não dos XMLs.
"""
import os
from pathlib import Path

import pytest

from validador.core.achado import Camada, Severidade
from validador.validador import Ambiente, validar_pasta

PASTA = os.environ.get("VALIDADOR_XML_REAIS")

pytestmark = pytest.mark.skipif(not PASTA, reason="VALIDADOR_XML_REAIS não definida")


def test_xmls_reais_autorizados_nao_geram_erro_de_assinatura_nem_protocolo():
    amb = Ambiente.padrao()
    resultados = list(validar_pasta(Path(PASTA), amb, recursivo=True))
    assert resultados, "a pasta não tem XMLs"
    for r in resultados:
        print(f"{r.caminho.name}: {r.tipo} erros={r.contagem[Severidade.ERRO]} "
              f"avisos={r.contagem[Severidade.AVISO]}")
        for a in r.achados:
            if a.camada in (Camada.ASSINATURA, Camada.PROTOCOLO) and a.severidade != Severidade.INFO:
                print(f"   [{a.severidade}][{a.camada} {a.codigo_rejeicao or ''}] {a.mensagem}")
    for r in resultados:
        assert not any("Erro interno" in a.mensagem for a in r.achados), r.caminho
        ruins = [a for a in r.achados if a.severidade == Severidade.ERRO
                 and a.camada in (Camada.ASSINATURA, Camada.PROTOCOLO)]
        assert not ruins, (r.caminho, [a.mensagem for a in ruins])

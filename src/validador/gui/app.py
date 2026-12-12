"""Ponto de entrada da GUI (e do executável congelado)."""
from __future__ import annotations

import multiprocessing
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from ..base.paths import pasta_dados
from ..config import Config
from ..regras import motor
from ..validador import Ambiente, validar_bytes
from .dialogos import perguntar_vigencia
from .janela import JanelaPrincipal

_NFE_SINTETICA = (
    b'<?xml version="1.0" encoding="UTF-8"?>'
    b'<NFe xmlns="http://www.portalfiscal.inf.br/nfe"><infNFe versao="4.00" '
    b'Id="NFe35261112345678000195550010000001231123456780"><ide><mod>55</mod></ide>'
    b'</infNFe></NFe>')


def _dizer(msg: str) -> None:
    if sys.stdout is not None:
        print(msg)
    else:  # exe sem console: deixa o resultado em logs/selftest.txt
        (pasta_dados()[0] / "logs" / "selftest.txt").write_text(f"{msg}{chr(10)}", encoding="utf-8")


def _selftest() -> int:
    motor.carregar_regras()
    amb = Ambiente.padrao()
    n = len(amb.registro.pacotes)
    res = validar_bytes(_NFE_SINTETICA, Path("selftest.xml"), amb)
    interno = [a for a in res.achados if "Erro interno" in a.mensagem]
    if n < 1 or not motor.REGRAS or interno:
        _dizer(f"selftest FALHOU: {n} pacotes; erros internos: {len(interno)}")
        return 1
    _dizer(f"selftest ok: {n} pacotes")
    return 0


def main(argv: list[str] | None = None) -> int:
    multiprocessing.freeze_support()
    args = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in args:
        return _selftest()
    qapp = QApplication(sys.argv[:1])
    pasta, portatil = pasta_dados()
    config = Config.carregar(pasta)
    amb = Ambiente.padrao(perguntar_vigencia=lambda nome: perguntar_vigencia(None, nome))
    janela = JanelaPrincipal(amb, config, pasta)
    janela.show()
    if not portatil:
        janela.statusBar().showMessage(
            f"Sem permissão de gravação ao lado do programa; dados em {pasta}", 15000)
    janela.mostrar_avisos_iniciais()
    caminhos = [Path(a) for a in args if not a.startswith("--")]
    if caminhos:
        janela.abrir_caminhos(caminhos)
    return qapp.exec()


if __name__ == "__main__":
    sys.exit(main())

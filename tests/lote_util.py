"""Fábricas de ambiente de módulo (pickláveis) para testar o lote em processos."""
import os


def morre():
    os._exit(1)


def lento():
    import time
    time.sleep(40)

"""Exportação do relatório: HTML (arquivo) e PDF (impressão do HTML via Qt)."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QPageSize, QPdfWriter, QTextDocument


def exportar_html(html: str, destino: Path) -> None:
    destino.write_text(html, encoding="utf-8")


def exportar_pdf(html: str, destino: Path) -> None:
    destino.write_bytes(b"")  # falha cedo (OSError) se o destino não for gravável
    doc = QTextDocument()
    doc.setHtml(html)
    escritor = QPdfWriter(str(destino))
    escritor.setPageSize(QPageSize(QPageSize.A4))
    doc.print_(escritor)
    if destino.stat().st_size == 0:
        raise OSError(f"Não foi possível gerar o PDF em {destino}")

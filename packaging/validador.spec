# PyInstaller onedir: ValidadorXMLFiscal
from PyInstaller.utils.hooks import collect_submodules

raiz = SPECPATH + "/.."
excluir = ["PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
           "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuickWidgets", "PySide6.Qt3DCore",
           "PySide6.Qt3DRender", "PySide6.QtMultimedia", "PySide6.QtMultimediaWidgets",
           "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtPdfWidgets",
           "PySide6.QtSql", "PySide6.QtTest", "PySide6.QtBluetooth"]

a = Analysis(
    [raiz + "/packaging/launcher.py"],
    pathex=[raiz + "/src"],
    datas=[(raiz + "/base_embutida", "base_embutida")],
    hiddenimports=collect_submodules("validador.regras"),
    excludes=excluir,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="ValidadorXMLFiscal", console=False)
coll = COLLECT(exe, a.binaries, a.datas, name="ValidadorXMLFiscal")

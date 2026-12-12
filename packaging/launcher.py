"""Entrada do PyInstaller: import absoluto (app.py usa imports relativos)."""
import sys

from validador.gui.app import main

if __name__ == "__main__":
    sys.exit(main())

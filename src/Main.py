import sys
import os

_log_handle = None
if getattr(sys, "frozen", False):
    _base = os.path.dirname(os.path.abspath(sys.executable))
    os.chdir(_base)
    _log_handle = open(os.path.join(_base, "IE.log"), "a", encoding="utf-8", buffering=1)
    sys.stdout = _log_handle
    sys.stderr = _log_handle
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QApplication
from Views.dashboard_impl import AppWindow
from database.database import ensure_bootstrap_access
from utils.app_style import APP_STYLE

QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Noto Sans", 14))
    app.setStyleSheet(APP_STYLE)
    ensure_bootstrap_access()
    window = AppWindow()
    window.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

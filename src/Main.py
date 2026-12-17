import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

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

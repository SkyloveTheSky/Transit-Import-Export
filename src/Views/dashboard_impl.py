from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QFrame, QTabWidget

from Views.parametre_view import ParametreEntrepriseView as ParametreEntreprise
from Views.import_form import ImportMaritimeForm as ImportMaritimeForm
from Views.fournisseur_view import FournisseurView as Fournisseur
from Views.client_view import ClientView as Client
from Views.transitaire_view import TransitaireView as Transitaire

class Dashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FETRA – Dashboard")
        self.showMaximized()

        # HEADER
        self.header = QFrame()
        self.header.setFixedHeight(45)
        self.header.setStyleSheet("""
            QFrame { background-color: #111827; }
            QPushButton { color: white; background: none; border: none; font-size: 18px; padding: 0 15px; }
            QPushButton:hover { background-color: #1f2937; }
        """)
        self.btn_toggle = QPushButton("☰")
        self.btn_toggle.clicked.connect(self.toggle_sidebar)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.addWidget(self.btn_toggle)
        header_layout.addStretch()

        # SIDEBAR
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(240)
        self.sidebar.setStyleSheet("""
            QFrame { background-color: #1f2937; }
            QPushButton { color: white; background: none; border: none; padding: 14px; text-align: left; }
            QPushButton:hover { background-color: #374151; }
        """)
        self.btn_import = QPushButton("📦 Traitement de dossier")
        self.btn_param = QPushButton("⚙ Paramètres Entreprise")
        self.btn_frns = QPushButton("👥 Fournisseurs")
        self.btn_clients = QPushButton("👥 Clients")
        self.btn_transitaire = QPushButton("👥 Transitaires")
        self.btn_quit = QPushButton("❌ Quitter")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.addWidget(self.btn_import)
        sidebar_layout.addWidget(self.btn_param)
        sidebar_layout.addWidget(self.btn_clients)
        sidebar_layout.addWidget(self.btn_transitaire)
        sidebar_layout.addWidget(self.btn_frns)
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(self.btn_quit)

        # CONTENT
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.tabs.removeTab)

        # CONNEXIONS
        self.btn_import.clicked.connect(self.open_import_tab)
        self.btn_param.clicked.connect(self.open_param_tab)
        self.btn_clients.clicked.connect(self.open_clients_tab)
        self.btn_transitaire.clicked.connect(self.open_transitaire_tab)
        self.btn_frns.clicked.connect(self.open_frns_tab)
        self.btn_quit.clicked.connect(self.close)

        # LAYOUT CENTRAL
        body_layout = QHBoxLayout()
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.addWidget(self.sidebar)
        body_layout.addWidget(self.tabs)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.header)
        main_layout.addLayout(body_layout)

        self.sidebar_visible = True

    def toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        self.sidebar.setVisible(self.sidebar_visible)

    def open_import_tab(self):
        self.open_tab(ImportMaritimeForm(), "Traitement dossier")

    def open_frns_tab(self):
        self.open_tab(Fournisseur(), "Fournisseur")

    def open_clients_tab(self):
        self.open_tab(Client(), "Clients")

    def open_transitaire_tab(self):
        self.open_tab(Transitaire(), "Transitaires")

    def open_param_tab(self):
        self.open_tab(ParametreEntreprise(), "Paramètres Entreprise")

    def open_tab(self, widget, title):
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == title:
                self.tabs.setCurrentIndex(i)
                return
        index = self.tabs.addTab(widget, title)
        self.tabs.setCurrentIndex(index)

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
        self.header.setFixedHeight(56)

        # Bouton pour masquer/afficher la sidebar (menu)
        self.btn_toggle = QPushButton("☰")
        self.btn_toggle.setObjectName("MenuButton")
        self.btn_toggle.clicked.connect(self.toggle_sidebar)

        # Titre de l'application
        self.btn_title = QPushButton("FETRA – Gestion des dossiers")
        self.btn_title.setObjectName("TitleLabel")
        self.btn_title.setEnabled(False)

        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(16, 0, 16, 0)
        header_layout.setSpacing(12)
        header_layout.addWidget(self.btn_toggle)
        header_layout.addWidget(self.btn_title)
        header_layout.addStretch()

        # SIDEBAR
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(240)
        self.btn_import = QPushButton("📦  Traitement de dossier")
        self.btn_param = QPushButton("⚙  Paramètres Entreprise")
        self.btn_frns = QPushButton("🏢  Fournisseurs")
        self.btn_clients = QPushButton("👤  Clients")
        self.btn_transitaire = QPushButton("🚚  Transitaires")
        self.btn_quit = QPushButton("⏻  Quitter")

        # Appliquer une classe CSS simple via objectName (optionnel)
        for btn in [
            self.btn_import,
            self.btn_param,
            self.btn_frns,
            self.btn_clients,
            self.btn_transitaire,
            self.btn_quit,
        ]:
            btn.setObjectName("SidebarButton")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.addWidget(self.btn_import)
        sidebar_layout.addWidget(self.btn_param)
        sidebar_layout.addWidget(self.btn_clients)
        sidebar_layout.addWidget(self.btn_transitaire)
        sidebar_layout.addWidget(self.btn_frns)
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(self.btn_quit)

        # CONTENT (zone d'onglets)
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
        self.apply_styles()

    def toggle_sidebar(self):
        print(f"[Dashboard.toggle_sidebar] Classe={self.__class__.__name__}, méthode=toggle_sidebar")
        self.sidebar_visible = not self.sidebar_visible
        self.sidebar.setVisible(self.sidebar_visible)

    def apply_styles(self):
        """
        Applique un design sombre simple et moderne au dashboard.
        """
        self.setStyleSheet("""
            QWidget {
                background-color: #f9fafb;
                color: #111827;
                font-family: "Segoe UI", "Roboto", sans-serif;
                font-size: 13px;
            }

            QFrame#Header {
                background-color: #f3f4f6;
                border-bottom: 1px solid #e5e7eb;
            }

            QPushButton#MenuButton {
                color: #111827;
                background: transparent;
                border: none;
                font-size: 20px;
                padding: 0 8px;
            }

            QPushButton#MenuButton:hover {
                background-color: #111827;
            }

            QPushButton#TitleLabel {
                color: #111827;
                background: transparent;
                border: none;
                font-size: 16px;
                font-weight: 600;
                text-align: left;
            }

            QFrame#Sidebar {
                background-color: #e5e7eb;
                border-right: 1px solid #d1d5db;
            }

            QPushButton#SidebarButton {
                color: #111827;
                background: transparent;
                border: none;
                padding: 10px 18px;
                text-align: left;
            }

            QPushButton#SidebarButton:hover {
                background-color: #d1d5db;
            }

            QPushButton#SidebarButton:pressed {
                background-color: #9ca3af;
            }

            QTabWidget::pane {
                border: 1px solid #e5e7eb;
                background: #ffffff;
            }

            QTabBar::tab {
                background: #e5e7eb;
                color: #4b5563;
                padding: 6px 14px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }

            QTabBar::tab:selected {
                background: #ffffff;
                color: #111827;
            }

            QTabBar::tab:hover {
                background: #d1d5db;
            }
        """)

        # Donner des identifiants pour les styles
        self.header.setObjectName("Header")
        self.sidebar.setObjectName("Sidebar")

    def open_import_tab(self):
        print("[Dashboard.open_import_tab] Classe=Dashboard, ouvre=ImportMaritimeForm")
        self.open_tab(ImportMaritimeForm(), "Traitement dossier")

    def open_frns_tab(self):
        print("[Dashboard.open_frns_tab] Classe=Dashboard, ouvre=Fournisseur")
        self.open_tab(Fournisseur(), "Fournisseur")

    def open_clients_tab(self):
        print("[Dashboard.open_clients_tab] Classe=Dashboard, ouvre=Client")
        self.open_tab(Client(), "Clients")

    def open_transitaire_tab(self):
        print("[Dashboard.open_transitaire_tab] Classe=Dashboard, ouvre=Transitaire")
        self.open_tab(Transitaire(), "Transitaires")

    def open_param_tab(self):
        print("[Dashboard.open_param_tab] Classe=Dashboard, ouvre=ParametreEntreprise")
        self.open_tab(ParametreEntreprise(), "Paramètres Entreprise")

    def open_tab(self, widget, title):
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == title:
                self.tabs.setCurrentIndex(i)
                return
        index = self.tabs.addTab(widget, title)
        self.tabs.setCurrentIndex(index)

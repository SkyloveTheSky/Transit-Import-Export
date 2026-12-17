from PyQt5.QtWidgets import (
    QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QFrame, QStackedWidget,
    QLabel, QGridLayout,
)
from PyQt5.QtCore import Qt, QByteArray, QSize
from PyQt5.QtGui import QIcon, QPixmap, QPainter
from PyQt5.QtSvg import QSvgRenderer
from utils.action_logger import connect
from database.database import log_activity

from Views.parametre_view import ParametreEntrepriseView as ParametreEntreprise
from Views.traitement_main import TraitementMainWindow
from Views.fournisseur_view import FournisseurView as Fournisseur
from Views.client_view import ClientView as Client
from Views.transitaire_view import TransitaireView as Transitaire
from Views.suivi_view import SuiviView
from Views.users_view import UsersView
from Views.login_window import LoginWindow

ROLE_LABEL = {
    "admin": "Administrateur",
    "user": "Utilisateur",
    "consultation": "Consultation seule",
}

_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#1f2933" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</svg>"""

NAV_ICONS = {
    "menu": _SVG.format(body='<path d="M4 7h16M4 12h16M4 17h16"/>'),
    "home": _SVG.format(body='<path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-5v-6H10v6H5a1 1 0 0 1-1-1z"/>'),
    "import": _SVG.format(body='<path d="M12 4v10"/><path d="m8 10 4 4 4-4"/><path d="M5 20h14"/>'),
    "export": _SVG.format(body='<path d="M12 14V4"/><path d="m8 8 4-4 4 4"/><path d="M5 20h14"/>'),
    "suivi": _SVG.format(body='<path d="M8 6h12M8 12h12M8 18h12"/><path d="M4 6h.01M4 12h.01M4 18h.01"/>'),
    "search": _SVG.format(body='<circle cx="11" cy="11" r="6"/><path d="m20 20-3.5-3.5"/>'),
    "params": _SVG.format(body='<circle cx="12" cy="12" r="3"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M18.4 5.6 17 7M7 17l-1.4 1.4"/>'),
    "logout": _SVG.format(body='<path d="M10 7V5a1 1 0 0 1 1-1h7v16h-7a1 1 0 0 1-1-1v-2"/><path d="M13 12H4"/><path d="m7 9-3 3 3 3"/>'),
}


def svg_icon(name: str, size: int = 24) -> QIcon:
    renderer = QSvgRenderer(QByteArray(NAV_ICONS[name].encode("utf-8")))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


class Dashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.current_user = {}
        self.on_logout = None
        self._page = None
        self._current_key = None

        self.header = QFrame()
        self.header.setObjectName("Header")
        self.header.setFixedHeight(72)
        self.btn_title = QLabel("Transit")
        self.btn_title.setObjectName("Section")
        self.user_label = QLabel("Non connecté")
        self.user_label.setObjectName("Muted")

        self.btn_toggle = QPushButton()
        self.btn_toggle.setObjectName("MenuButton")
        self.btn_toggle.setFixedSize(48, 48)
        self.btn_toggle.setIcon(svg_icon("menu"))
        self.btn_toggle.setIconSize(QSize(24, 24))
        self.btn_toggle.setToolTip("Fermer le menu")
        self.btn_toggle.setCursor(Qt.PointingHandCursor)
        connect(self.btn_toggle.clicked, self.toggle_sidebar)

        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(12, 0, 20, 0)
        header_layout.setSpacing(8)
        header_layout.addWidget(self.btn_toggle)
        header_layout.addWidget(self.btn_title)
        header_layout.addStretch()
        header_layout.addWidget(self.user_label)

        self.sidebar_open = True
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(280)
        self.nav_buttons = {}
        self.nav_labels = {}
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 12, 0, 12)
        sidebar_layout.setSpacing(2)
        for key, label in (
            ("home", "Accueil"),
            ("import", "Import"),
            ("export", "Export"),
            ("suivi", "Suivi des dossiers"),
            ("search", "Recherche"),
            ("params", "Paramétrage"),
        ):
            button = self._nav_button(key, label)
            button.clicked.connect(lambda _, name=key: self.open_module(name))
            self.nav_buttons[key] = button
            sidebar_layout.addWidget(button)
        sidebar_layout.addStretch()
        self.btn_logout = self._nav_button("logout", "Déconnexion")
        connect(self.btn_logout.clicked, self.logout)
        sidebar_layout.addWidget(self.btn_logout)

        self.page_host = QVBoxLayout()
        self.page_host.setContentsMargins(0, 0, 0, 0)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self.sidebar)
        body.addLayout(self.page_host)
        main = QVBoxLayout(self)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)
        main.addWidget(self.header)

        self.confirm = QFrame()
        self.confirm.setObjectName("Card")
        confirm_row = QHBoxLayout(self.confirm)
        confirm_row.addWidget(QLabel("Fermer la session ?"))
        yes = QPushButton("Oui")
        yes.setObjectName("Primary")
        yes.clicked.connect(self._confirm_logout)
        no = QPushButton("Non")
        no.clicked.connect(lambda: self.confirm.setVisible(False))
        confirm_row.addWidget(yes)
        confirm_row.addWidget(no)
        confirm_row.addStretch()
        self.confirm.setVisible(False)
        main.addWidget(self.confirm)
        main.addLayout(body)

    def _nav_button(self, key, label):
        button = QPushButton(label)
        button.setObjectName("Nav")
        button.setCheckable(key != "logout")
        button.setIcon(svg_icon(key))
        button.setIconSize(QSize(24, 24))
        button.setCursor(Qt.PointingHandCursor)
        button.setToolTip(label)
        self.nav_labels[button] = label
        return button

    def toggle_sidebar(self):
        self.sidebar_open = not self.sidebar_open
        self.sidebar.setFixedWidth(280 if self.sidebar_open else 76)
        for button, label in self.nav_labels.items():
            button.setText(label if self.sidebar_open else "")
        self.btn_toggle.setToolTip("Fermer le menu" if self.sidebar_open else "Ouvrir le menu")

    def set_user_data(self, user_data):
        self.current_user = user_data or {}
        name = self.current_user.get("full_name") or self.current_user.get("username") or "Utilisateur"
        role = ROLE_LABEL.get(self.current_user.get("role"), "Utilisateur")
        self.user_label.setText(f"{name}  ·  {role}")
        is_admin = self.current_user.get("role") == "admin"
        self.nav_buttons["params"].setVisible(is_admin)
        self.confirm.setVisible(False)
        self.open_module("home")
        log_activity(self.current_user.get("username", ""), "Connexion", name)

    def _mark(self, key):
        for name, button in self.nav_buttons.items():
            button.setChecked(name == key)

    def show_page(self, widget, key):
        widget.setWindowFlags(Qt.Widget)
        if self._page is not None:
            self.page_host.removeWidget(self._page)
            self._page.deleteLater()
        self._page = widget
        self._current_key = key
        self.page_host.addWidget(widget)
        widget.show()
        self._mark(key if key in self.nav_buttons else "params")

    def open_module(self, key):
        role = self.current_user.get("role")
        read_only = role == "consultation"
        if key == "home":
            self.show_page(self._home_widget(), "home")
        elif key == "import":
            self.show_page(
                TraitementMainWindow(self.current_user, family="import", read_only=read_only),
                "import",
            )
        elif key == "export":
            self.show_page(
                TraitementMainWindow(self.current_user, family="export", read_only=read_only),
                "export",
            )
        elif key == "suivi":
            self.show_page(SuiviView(self.current_user), "suivi")
        elif key == "search":
            self.show_page(SuiviView(self.current_user, focus_search=True), "search")
        elif key == "params":
            if role != "admin":
                return
            self.show_page(self._params_widget(), "params")

    def _home_widget(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(8)
        name = self.current_user.get("full_name") or self.current_user.get("username") or "Utilisateur"
        hello = QLabel(f"Bonjour, {name}")
        hello.setObjectName("Title")
        intro = QLabel("Choisissez un traitement. Les données saisies servent aux documents PDF.")
        intro.setObjectName("Muted")
        layout.addWidget(hello)
        layout.addWidget(intro)
        layout.addSpacing(12)
        grid = QGridLayout()
        grid.setSpacing(12)
        modules = [
            ("Import", "Saisie fournisseur, BL/AWB, facture et articles.", "import"),
            ("Export", "Saisie client, destination et articles exportés.", "export"),
            ("Suivi des dossiers", "Statut, historique et téléchargement des PDF.", "suivi"),
            ("Recherche", "Retrouver un dossier par numéro, date ou partenaire.", "search"),
        ]
        if self.current_user.get("role") == "admin":
            modules.append(("Paramétrage", "Entreprise, partenaires et comptes.", "params"))
        for index, (title, text, key) in enumerate(modules):
            grid.addWidget(self._module_card(title, text, key), index // 3, index % 3)
        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _module_card(self, title, text, key):
        card = QFrame()
        card.setObjectName("Card")
        box = QVBoxLayout(card)
        box.setContentsMargins(16, 16, 16, 16)
        label = QLabel(title)
        label.setObjectName("Section")
        detail = QLabel(text)
        detail.setWordWrap(True)
        detail.setObjectName("Muted")
        button = QPushButton("Ouvrir")
        button.setObjectName("Primary")
        button.clicked.connect(lambda _, name=key: self.open_module(name))
        box.addWidget(label)
        box.addWidget(detail)
        box.addStretch()
        box.addWidget(button, alignment=Qt.AlignLeft)
        card.setMinimumHeight(140)
        return card

    def _params_widget(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        title = QLabel("Paramétrage")
        title.setObjectName("Title")
        note = QLabel("Réservé à l'administrateur.")
        note.setObjectName("Muted")
        layout.addWidget(title)
        layout.addWidget(note)
        row = QHBoxLayout()
        entries = (
            ("Entreprise", lambda: self.show_page(ParametreEntreprise(), "entreprise")),
            ("Clients", lambda: self.show_page(Client(), "clients")),
            ("Fournisseurs", lambda: self.show_page(Fournisseur(), "fournisseurs")),
            ("Transitaires", lambda: self.show_page(Transitaire(), "transitaires")),
            ("Utilisateurs", lambda: self.show_page(UsersView(self.current_user), "utilisateurs")),
        )
        for label, handler in entries:
            button = QPushButton(label)
            button.clicked.connect(handler)
            row.addWidget(button)
        row.addStretch()
        layout.addLayout(row)
        layout.addStretch()
        return page

    def logout(self):
        self.confirm.setVisible(True)

    def _confirm_logout(self):
        self.confirm.setVisible(False)
        log_activity(self.current_user.get("username", ""), "Déconnexion", "")
        if self.on_logout:
            self.on_logout()


class AppWindow(QWidget):
    """Fenêtre unique, agrandie, avec la barre de titre système."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Transit — Import / Export")
        self.setWindowFlags(
            Qt.Window
            | Qt.WindowTitleHint
            | Qt.WindowSystemMenuHint
            | Qt.WindowMinimizeButtonHint
            | Qt.WindowMaximizeButtonHint
            | Qt.WindowCloseButtonHint
        )
        self.setMinimumSize(1100, 700)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.stack = QStackedWidget()
        self.login = LoginWindow(on_login_success=self._enter)
        self.workspace = Dashboard()
        self.workspace.on_logout = self._leave
        self.stack.addWidget(self.login)
        self.stack.addWidget(self.workspace)
        layout.addWidget(self.stack)

    def _enter(self, user_data):
        self.workspace.set_user_data(user_data)
        self.stack.setCurrentWidget(self.workspace)

    def _leave(self):
        self.login.clear()
        self.stack.setCurrentWidget(self.login)

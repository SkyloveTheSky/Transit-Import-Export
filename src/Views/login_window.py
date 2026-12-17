from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QFrame,
)
from PyQt5.QtCore import Qt

from controllers.user_controller import UserController


class LoginWindow(QWidget):
    def __init__(self, on_login_success=None):
        super().__init__()
        self.on_login_success = on_login_success

        root = QVBoxLayout(self)
        root.setContentsMargins(32, 36, 32, 32)

        card = QFrame()
        card.setObjectName("Card")
        card.setFixedWidth(520)
        box = QVBoxLayout(card)
        box.setContentsMargins(28, 28, 28, 28)
        box.setSpacing(10)

        title = QLabel("Logiciel Transit")
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignCenter)
        subtitle = QLabel("Identifiant et mot de passe")
        subtitle.setObjectName("Muted")
        subtitle.setAlignment(Qt.AlignCenter)

        self.input_user = QLineEdit()
        self.input_user.setPlaceholderText("Nom d'utilisateur")
        self.input_pw = QLineEdit()
        self.input_pw.setPlaceholderText("Mot de passe")
        self.input_pw.setEchoMode(QLineEdit.Password)

        self.btn_login = QPushButton("Se connecter")
        self.btn_login.setObjectName("Primary")
        self.btn_login.clicked.connect(self.login)
        self.input_pw.returnPressed.connect(self.login)
        self.input_user.returnPressed.connect(self.input_pw.setFocus)

        self.error = QLabel("")
        self.error.setObjectName("Muted")
        self.error.setAlignment(Qt.AlignCenter)
        self.error.setWordWrap(True)

        box.addWidget(title)
        box.addWidget(subtitle)
        box.addSpacing(12)
        box.addWidget(QLabel("Nom d'utilisateur"))
        box.addWidget(self.input_user)
        box.addWidget(QLabel("Mot de passe"))
        box.addWidget(self.input_pw)
        box.addWidget(self.error)
        box.addSpacing(8)
        box.addWidget(self.btn_login)
        root.addStretch()
        root.addWidget(card, alignment=Qt.AlignHCenter)
        root.addStretch()
        self.input_user.setFocus()

    def clear(self):
        self.input_user.clear()
        self.input_pw.clear()
        self.error.clear()
        self.input_user.setFocus()

    def login(self):
        success, user_data, message = UserController.login(
            self.input_user.text().strip(),
            self.input_pw.text(),
            parent=self,
        )
        if success and self.on_login_success:
            self.error.clear()
            self.on_login_success(user_data)
            return
        self.error.setText(message or "Identifiant ou mot de passe incorrect.")


LoginForm = LoginWindow

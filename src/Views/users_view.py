"""Gestion des comptes : rôles Administrateur, Utilisateur, Consultation."""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
)
from database.database import list_users, update_user_role, log_activity
from controllers.user_controller import UserController

ROLES = [("admin", "Administrateur"), ("user", "Utilisateur"), ("consultation", "Consultation seule")]


class UsersView(QWidget):
    def __init__(self, user_data=None, parent=None):
        super().__init__(parent)
        self.user_data = user_data or {}
        self.users = []
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)
        title = QLabel("Utilisateurs")
        title.setObjectName("Section")
        note = QLabel("L'administrateur crée les comptes et attribue le rôle.")
        note.setObjectName("Muted")
        root.addWidget(title)
        root.addWidget(note)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Identifiant", "Nom", "E-mail", "Rôle"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        root.addWidget(self.table)

        form = QHBoxLayout()
        self.username = QLineEdit()
        self.username.setPlaceholderText("Identifiant")
        self.full_name = QLineEdit()
        self.full_name.setPlaceholderText("Nom")
        self.email = QLineEdit()
        self.email.setPlaceholderText("E-mail")
        self.password = QLineEdit()
        self.password.setPlaceholderText("Mot de passe")
        self.password.setEchoMode(QLineEdit.Password)
        self.role = QComboBox()
        for value, label in ROLES:
            self.role.addItem(label, value)
        create = QPushButton("Créer le compte")
        create.setObjectName("Primary")
        create.clicked.connect(self.create_user)
        for widget in (self.username, self.full_name, self.email, self.password, self.role, create):
            form.addWidget(widget)
        root.addLayout(form)
        self.reload()

    def reload(self):
        self.users = list_users(parent=self)
        self.table.setRowCount(len(self.users))
        for i, user in enumerate(self.users):
            self.table.setItem(i, 0, QTableWidgetItem(user["username"]))
            self.table.setItem(i, 1, QTableWidgetItem(user["full_name"] or ""))
            self.table.setItem(i, 2, QTableWidgetItem(user["email"] or ""))
            combo = QComboBox()
            for value, label in ROLES:
                combo.addItem(label, value)
            index = combo.findData(user["role"] or "user")
            combo.blockSignals(True)
            if index >= 0:
                combo.setCurrentIndex(index)
            combo.blockSignals(False)
            combo.currentIndexChanged.connect(lambda _, row=i, box=combo: self._save_role(row, box))
            self.table.setCellWidget(i, 3, combo)

    def _save_role(self, row, combo):
        if row >= len(self.users):
            return
        user = self.users[row]
        role = combo.currentData()
        if role == user["role"]:
            return
        update_user_role(user["id"], role, parent=self)
        log_activity(
            self.user_data.get("username", ""),
            "Rôle modifié",
            f"{user['username']} → {role}",
            parent=self,
        )
        user_list = list(self.users)
        # sqlite Row is not writable; refresh quietly
        self.users = list_users(parent=self)
        _ = user_list

    def create_user(self):
        ok, message = UserController.register(
            self.username.text().strip(),
            self.email.text().strip(),
            self.password.text(),
            self.full_name.text().strip(),
            parent=self,
        )
        if not ok:
            QMessageBox.warning(self, "Compte", message)
            return
        created = list_users(parent=self)
        match = next((u for u in created if u["username"] == self.username.text().strip()), None)
        if match:
            update_user_role(match["id"], self.role.currentData(), parent=self)
        log_activity(
            self.user_data.get("username", ""),
            "Compte créé",
            self.username.text().strip(),
            parent=self,
        )
        self.username.clear()
        self.full_name.clear()
        self.email.clear()
        self.password.clear()
        self.reload()
        QMessageBox.information(self, "Compte", "Compte créé.")

from PyQt5.QtWidgets import (
    QDialog, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox,
    QHBoxLayout, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from utils.action_logger import connect
import os
import sys

# Use the dedicated controller module
from controllers.client_controller import ClientController

class Client(QDialog):
    saved = pyqtSignal(dict)
    def __init__(self, nom_init: str = "", adresse_init: str = "", parent=None):
        super().__init__(parent)

        title = QLabel("Gestion des clients")
        title.setAlignment(Qt.AlignLeft)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")

        self.nom = QLineEdit()
        self.adresse = QLineEdit()

        form = QFormLayout()
        form.addRow("Nom du client", self.nom)
        form.addRow("Adresse", self.adresse)

        self.btn_save = QPushButton("ENREGISTRER")
        connect(self.btn_save.clicked, self.save_client)

        # CRUD buttons / client list
        self.list_clients = QListWidget()
        connect(self.list_clients.itemSelectionChanged, self.on_select_client)

        self.btn_new = QPushButton("NOUVEAU")
        connect(self.btn_new.clicked, self.clear_fields)
        self.btn_delete = QPushButton("SUPPRIMER")
        connect(self.btn_delete.clicked, self.delete_client)
        self.btn_update = QPushButton("METTRE À JOUR")
        connect(self.btn_update.clicked, self.save_client)
        self.btn_refresh = QPushButton("RAFRAÎCHIR")
        connect(self.btn_refresh.clicked, self.load_data)

        btn_row = QHBoxLayout()
        btn_row.addWidget(self.btn_new)
        btn_row.addWidget(self.btn_update)
        btn_row.addWidget(self.btn_delete)
        btn_row.addWidget(self.btn_refresh)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addLayout(form)
        layout.addWidget(self.btn_save)
        layout.addWidget(self.list_clients)
        layout.addLayout(btn_row)
        layout.addStretch()
        self.setLayout(layout)

        # Préremplir si des valeurs ont été fournies lors de l'instanciation
        if nom_init:
            self.nom.setText(nom_init)
        if adresse_init:
            self.adresse.setText(adresse_init)

        # Déférer le chargement pour ne pas bloquer l'UI
        QTimer.singleShot(0, self.load_data)

    def load_data(self):
        """Charge les données des clients dans la liste via ClientController"""
        print("[Client.load_data] Classe=Client, méthode=load_data, source=ClientController.get_all")
        self.list_clients.clear()
        try:
            rows = ClientController.get_all(parent=self)
            for nom, adresse in rows:
                item = QListWidgetItem(f"{nom} — {adresse}")
                item.setData(Qt.UserRole, (nom, adresse))
                self.list_clients.addItem(item)
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Impossible de charger les clients : {exc}")

    def on_select_client(self):
        print("[Client.on_select_client] Classe=Client, méthode=on_select_client, action=remplir champs depuis la liste")
        items = self.list_clients.selectedItems()
        if not items:
            return
        nom, adresse = items[0].data(Qt.UserRole)
        self.nom.setText(nom)
        self.adresse.setText(adresse)

    def clear_fields(self):
        print("[Client.clear_fields] Classe=Client, méthode=clear_fields, action=vider les champs et la sélection")
        self.nom.clear()
        self.adresse.clear()
        self.list_clients.clearSelection()

    def delete_client(self):
        """Supprime le client sélectionné ou celui du champ 'nom'"""
        print("[Client.delete_client] Classe=Client, méthode=delete_client, utilise=ClientController.delete")
        nom = self.nom.text().strip()
        if not nom:
            # try selected item
            items = self.list_clients.selectedItems()
            if not items:
                QMessageBox.warning(self, "Erreur", "Aucun client sélectionné à supprimer.")
                return
            nom = items[0].data(Qt.UserRole)[0]

        reply = QMessageBox.question(
            self, "Confirmer", f"Supprimer le client '{nom}' ?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        try:
            ClientController.delete(nom, parent=self)
            QMessageBox.information(self, "Succès", "Client supprimé.")
            self.clear_fields()
            self.load_data()
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de la suppression : {exc}")

    def save_client(self):
        """Enregistre ou met à jour les données du client via ClientController"""
        print("[Client.save_client] Classe=Client, méthode=save_client, utilise=ClientController.save")
        nom = self.nom.text().strip()
        adresse = self.adresse.text().strip()

        if not nom or not adresse:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return

        try:
            ClientController.save(nom, adresse, parent=self)
            QMessageBox.information(self, "Succès", "Données du client enregistrées avec succès.")
            # émettre signal pour les consommateurs (ex: pdf_1) et rafraîchir
            self.saved.emit({"nom": nom})
            self.accept()  # Fermer le dialogue avec le statut Accepted
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de l'enregistrement : {exc}")

from PyQt5.QtWidgets import (
    QDialog, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from utils.action_logger import connect
import os
import sys

from controllers.fournisseur_controller import FournisseurController

class Fournisseur(QDialog):
    saved = pyqtSignal(dict)
    def __init__(self, nom_init: str = "", adresse_init: str = "", parent=None):
        super().__init__(parent)

        title = QLabel("Gestion des Fournisseurs")
        title.setAlignment(Qt.AlignLeft)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")

        self.nom = QLineEdit()
        self.adresse = QLineEdit()

        form = QFormLayout()
        form.addRow("Nom du fournisseur", self.nom)
        form.addRow("Adresse", self.adresse)

        self.btn_save = QPushButton("ENREGISTRER")
        connect(self.btn_save.clicked, self.save_fournisseur)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addLayout(form)
        layout.addWidget(self.btn_save)
        layout.addStretch()
        self.setLayout(layout)

        # Préremplir si des valeurs ont été fournies lors de l'instanciation
        if nom_init:
            self.nom.setText(nom_init)
        if adresse_init:
            self.adresse.setText(adresse_init)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self.load_data)

    def load_data(self):
        """Charge les données des fournisseurs via FournisseurController"""
        print("[Fournisseur.load_data] Classe=Fournisseur, méthode=load_data, source=FournisseurController.get_all")
        try:
            rows = FournisseurController.get_all(parent=self)
            if rows:
                nom, adresse = rows[0]
                self.nom.setText(nom)
                self.adresse.setText(adresse)
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Impossible de charger les données : {exc}")

    def save_fournisseur(self):
        """Enregistre les données du fournisseur via FournisseurController"""
        print("[Fournisseur.save_fournisseur] Classe=Fournisseur, méthode=save_fournisseur, utilise=FournisseurController.save")
        nom = self.nom.text()
        adresse = self.adresse.text()

        if not nom or not adresse:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return

        try:
            FournisseurController.save(nom, adresse, parent=self)
            QMessageBox.information(self, "Succès", "Données du fournisseur enregistrées avec succès.")
            # Émettre le signal pour les consommateurs (ex: traitement.py)
            self.saved.emit({"nom": nom})
            self.accept()  # Fermer le dialogue avec le statut Accepted
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de l'enregistrement : {exc}")

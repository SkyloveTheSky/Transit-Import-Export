from PyQt5.QtWidgets import (
    QDialog, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from utils.action_logger import connect
import os
import sys

from controllers.transitaire_controller import TransitaireController

class Transitaire(QDialog):
    saved = pyqtSignal(dict)

    def __init__(self, nom: str = "", adresse: str = "", nif: str = "", stat: str = "", parent=None):
        super().__init__(parent)

        self._init_nom = nom
        self._init_adresse = adresse
        self._init_nif = nif
        self._init_stat = stat

        title = QLabel("Gestion des transitaires")
        title.setAlignment(Qt.AlignLeft)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")

        self.nom = QLineEdit()
        self.adresse = QLineEdit()
        self.nif = QLineEdit()
        self.stat = QLineEdit()

        form = QFormLayout()
        form.addRow("Nom du transitaire", self.nom)
        form.addRow("Adresse", self.adresse)
        form.addRow("NIF", self.nif)
        form.addRow("STAT", self.stat)

        self.btn_save = QPushButton("ENREGISTRER")
        connect(self.btn_save.clicked, self.save_transitaire)

        v = QVBoxLayout()
        v.addWidget(title)
        v.addLayout(form)
        v.addWidget(self.btn_save)
        self.setLayout(v)

        # Préremplir si des valeurs ont été fournies lors de l'instanciation
        self.load_data()

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self.load_data)

    def load_data(self):
        print("[Transitaire.load_data] Classe=Transitaire, méthode=load_data, action=pré-remplir champs initiaux")
        self.nom.setText(self._init_nom or "")
        self.adresse.setText(self._init_adresse or "")
        self.nif.setText(self._init_nif or "")
        self.stat.setText(self._init_stat or "")

    def save_transitaire(self):
        print("[Transitaire.save_transitaire] Classe=Transitaire, méthode=save_transitaire, utilise=TransitaireController.save")
        nom = self.nom.text().strip()
        adresse = self.adresse.text().strip()
        nif = self.nif.text().strip()
        stat = self.stat.text().strip()

        if not nom or not adresse:
            QMessageBox.warning(self, "Erreur", "Veuillez renseigner le nom et l'adresse du transitaire.")
            return

        try:
            TransitaireController.save(nom, adresse, nif=nif, stat=stat, parent=self)
            print(f"[Add_transitaire] saved: nom={nom!r}, adresse={adresse!r}, nif={nif!r}, stat={stat!r}")
            QMessageBox.information(self, "Succès", "Transitaire ajouté / mis à jour.")
            self.saved.emit({"nom": nom})
            self.accept()  # Fermer le dialogue avec le statut Accepted
        except Exception as exc:
            print(f"[Add_transitaire] error saving transitaire: {exc}")
            QMessageBox.warning(self, "Erreur", f"Impossible d'ajouter transitaire : {exc}")
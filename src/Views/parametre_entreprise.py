from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt
import os
import sys

from controllers.entreprise_controller import EntrepriseController

class ParametreEntreprise(QWidget):
    def __init__(self):
        super().__init__()

        title = QLabel("Paramètres de l’entreprise")
        title.setAlignment(Qt.AlignLeft)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")

        self.nom = QLineEdit()
        self.adresse = QLineEdit()
        self.telephone = QLineEdit()
        self.commune = QLineEdit()
        self.region = QLineEdit()
        self.responsable = QLineEdit()
        self.nif_stat = QLineEdit()

        form = QFormLayout()
        form.addRow("Nom de l’entreprise", self.nom)
        form.addRow("Adresse", self.adresse)
        form.addRow("Numéro de téléphone", self.telephone)
        form.addRow("Commune", self.commune)
        form.addRow("Région", self.region)
        form.addRow("Responsable", self.responsable)
        form.addRow("NIF/STAT ou CIN", self.nif_stat)

        self.btn_save = QPushButton("ENREGISTRER")
        self.btn_save.clicked.connect(self.save_data)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addLayout(form)
        layout.addWidget(self.btn_save)
        layout.addStretch()
        self.setLayout(layout)

        self.load_data()

    def load_data(self):
        """Charge les données de l'entreprise id=1 via EntrepriseController"""
        print("[ParametreEntreprise.load_data] Classe=ParametreEntreprise, méthode=load_data, source=EntrepriseController.get")
        try:
            row = EntrepriseController.get(parent=self)
            if row:
                self.nom.setText(row[0])
                self.adresse.setText(row[1])
                self.telephone.setText(row[2])
                self.commune.setText(row[3])
                self.region.setText(row[4])
                self.responsable.setText(row[5])
                self.nif_stat.setText(row[6])
        except Exception:
            pass

    def save_data(self):
        """Met à jour l'entreprise id=1 ou crée la ligne si elle n'existe pas via EntrepriseController"""
        print("[ParametreEntreprise.save_data] Classe=ParametreEntreprise, méthode=save_data, utilise=EntrepriseController.save")
        if not self.nom.text():
            QMessageBox.warning(self, "Erreur", "Le nom de l'entreprise est obligatoire.")
            return

        data = {
            "nom": self.nom.text(),
            "adresse": self.adresse.text(),
            "telephone": self.telephone.text(),
            "commune": self.commune.text(),
            "region": self.region.text(),
            "responsable": self.responsable.text(),
            "nif_stat": self.nif_stat.text()
        }
        try:
            EntrepriseController.save(data, parent=self)
            QMessageBox.information(self, "Succès", "Paramètres enregistrés avec succès !")
        except Exception as e:
            QMessageBox.critical(self, "Erreur DB", f"Impossible d'enregistrer :\n{e}")

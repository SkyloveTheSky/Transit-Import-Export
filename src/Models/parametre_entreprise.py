from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt
import os
import sys

# Ajouter src/database au path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../database"))
from database import get_connection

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
        """Charge les données de l'entreprise id=1"""
        conn = get_connection(parent=self)
        if not conn:
            return
        cursor = conn.cursor()
        cursor.execute("""
            SELECT nom, adresse, telephone, commune, region, responsable, nif_stat
            FROM parametre_entreprise
            WHERE id = 1
        """)
        row = cursor.fetchone()
        if row:
            self.nom.setText(row[0])
            self.adresse.setText(row[1])
            self.telephone.setText(row[2])
            self.commune.setText(row[3])
            self.region.setText(row[4])
            self.responsable.setText(row[5])
            self.nif_stat.setText(row[6])
        conn.close()

    def save_data(self):
        """Met à jour l'entreprise id=1 ou crée la ligne si elle n'existe pas"""
        if not self.nom.text():
            QMessageBox.warning(self, "Erreur", "Le nom de l'entreprise est obligatoire.")
            return

        conn = get_connection(parent=self)
        if not conn:
            return
        try:
            cursor = conn.cursor()
            # Vérifier si la ligne id=1 existe
            cursor.execute("SELECT id FROM parametre_entreprise WHERE id = 1")
            exists = cursor.fetchone()
            if exists:
                # Mettre à jour
                cursor.execute("""
                    UPDATE parametre_entreprise
                    SET nom=?, adresse=?, telephone=?, commune=?, region=?, responsable=?, nif_stat=?
                    WHERE id=1
                """, (
                    self.nom.text(), self.adresse.text(), self.telephone.text(),
                    self.commune.text(), self.region.text(), self.responsable.text(),
                    self.nif_stat.text()
                ))
            else:
                # Créer ligne id=1
                cursor.execute("""
                    INSERT INTO parametre_entreprise (id, nom, adresse, telephone, commune, region, responsable, nif_stat)
                    VALUES (1, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    self.nom.text(), self.adresse.text(), self.telephone.text(),
                    self.commune.text(), self.region.text(), self.responsable.text(),
                    self.nif_stat.text()
                ))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Succès", "Paramètres enregistrés avec succès !")
        except Exception as e:
            QMessageBox.critical(self, "Erreur DB", f"Impossible d'enregistrer :\n{e}")
            conn.close()

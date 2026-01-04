from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
import os
import sys


# Ajouter src/database au path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../database"))
try:
    from database import get_connection
except ImportError:
    # fallback si la structure change (optionnel)
    from database.database import get_connection

class Fournisseur(QWidget):
    def __init__(self, nom_init: str = "", adresse_init: str = ""):
        super().__init__()

        title = QLabel("Gestion des Fournisseurs")
        title.setAlignment(Qt.AlignLeft)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")

        self.nom = QLineEdit()
        self.adresse = QLineEdit()

        form = QFormLayout()
        form.addRow("Nom du fournisseur", self.nom)
        form.addRow("Adresse", self.adresse)

        self.btn_save = QPushButton("ENREGISTRER")
        self.btn_save.clicked.connect(self.save_fournisseur)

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

        # Ne pas charger la DB dans le constructeur (risque de bloquer l'UI)
        # self.load_data()

    def showEvent(self, event):
        super().showEvent(event)
        # Déférer le chargement dans la boucle d'événements pour ne pas bloquer l'initialisation
        QTimer.singleShot(0, self.load_data)

    def load_data(self):
        """Charge les données des fournisseurs"""
        conn = None
        try:
            conn = get_connection(parent=self)
            if not conn:
                return
            cursor = conn.cursor()
            cursor.execute("SELECT nom, adresse FROM fournisseur")
            fournisseur = cursor.fetchone()
            if fournisseur:
                self.nom.setText(fournisseur[0])
                self.adresse.setText(fournisseur[1])
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Impossible de charger les données : {exc}")
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

    def save_fournisseur(self):
        """Enregistre les données du fournisseur"""
        nom = self.nom.text()
        adresse = self.adresse.text()

        if not nom or not adresse:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return

        conn = None
        try:
            conn = get_connection(parent=self)
            if not conn:
                return
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO fournisseur (nom, adresse)
                    VALUES (?, ?)
                    ON CONFLICT(nom) DO UPDATE SET adresse=excluded.adresse
                """, (nom, adresse))
            except Exception:
                # Fallback compatible (plus ancien SQLite)
                cursor.execute(
                    "INSERT OR REPLACE INTO fournisseur (nom, adresse) VALUES (?, ?)",
                    (nom, adresse)
                )
            conn.commit()
            QMessageBox.information(self, "Succès", "Données du fournisseur enregistrées avec succès.")
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de l'enregistrement : {exc}")
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
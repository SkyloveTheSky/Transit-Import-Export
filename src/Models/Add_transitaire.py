from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
import os
import sys


# Ajouter src/database au path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../database"))
try:
    from database import get_connection
except ImportError:
    # fallback si la structure change (optionnel)
    from database.database import get_connection

class Transitaire(QWidget):
    saved = pyqtSignal(dict)

    def __init__(self, nom: str = "", adresse: str = "", nif: str = "", stat: str = ""):
        super().__init__()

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
        self.btn_save.clicked.connect(self.save_transitaire)

        v = QVBoxLayout()
        v.addWidget(title)
        v.addLayout(form)
        v.addWidget(self.btn_save)
        self.setLayout(v)

        # Préremplir si des valeurs ont été fournies lors de l'instanciation
        self.load_data()

    def showEvent(self, event):
        super().showEvent(event)
        # s'assurer que les données initiales sont chargées
        QTimer.singleShot(0, self.load_data)

    def load_data(self):
        self.nom.setText(self._init_nom or "")
        self.adresse.setText(self._init_adresse or "")
        self.nif.setText(self._init_nif or "")
        self.stat.setText(self._init_stat or "")

    def save_transitaire(self):
        nom = self.nom.text().strip()
        adresse = self.adresse.text().strip()
        nif = self.nif.text().strip()
        stat = self.stat.text().strip()

        if not nom or not adresse:
            QMessageBox.warning(self, "Erreur", "Veuillez renseigner le nom et l'adresse du transitaire.")
            return

        conn = None
        try:
            conn = get_connection(parent=self)
            if not conn:
                return
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO transitaire (nom, adresse, nif, stat)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(nom) DO UPDATE SET adresse=excluded.adresse, nif=excluded.nif, stat=excluded.stat
                """, (nom, adresse, nif or "", stat or ""))
            except Exception:
                cursor.execute(
                    "INSERT OR REPLACE INTO transitaire (nom, adresse, nif, stat) VALUES (?, ?, ?, ?)",
                    (nom, adresse, nif or "", stat or "")
                )
            conn.commit()
            print(f"[Add_transitaire] saved: nom={nom!r}, adresse={adresse!r}, nif={nif!r}, stat={stat!r}")
            QMessageBox.information(self, "Succès", "Transitaire ajouté / mis à jour.")
            # émet un signal pour prévenir
            self.saved.emit({"nom": nom})
            self.close()
        except Exception as exc:
            print(f"[Add_transitaire] error saving transitaire: {exc}")
            QMessageBox.warning(self, "Erreur", f"Impossible d'ajouter transitaire : {exc}")
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
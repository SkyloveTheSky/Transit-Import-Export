from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox, QHBoxLayout, QFileDialog
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from utils.action_logger import connect
import os
import sys
import shutil

from controllers.entreprise_controller import EntrepriseController
from utils.paths import data_dir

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

        # Logo upload
        logo_layout = QHBoxLayout()
        self.logo_label = QLabel("Logo de l'entreprise:")
        self.logo_preview = QLabel()
        self.logo_preview.setFixedSize(100, 100)
        self.logo_preview.setStyleSheet("border: 1px solid #ccc; background-color: #f9f9f9;")
        self.logo_preview.setAlignment(Qt.AlignCenter)
        self.btn_upload_logo = QPushButton("📁 Sélectionner Logo")
        connect(self.btn_upload_logo.clicked, self._on_upload_logo)
        self.logo_path = None
        logo_layout.addWidget(self.logo_label)
        logo_layout.addWidget(self.logo_preview)
        logo_layout.addWidget(self.btn_upload_logo)
        logo_layout.addStretch()

        form = QFormLayout()
        form.addRow(logo_layout)
        form.addRow("Nom de l’entreprise", self.nom)
        form.addRow("Adresse", self.adresse)
        form.addRow("Numéro de téléphone", self.telephone)
        form.addRow("Commune", self.commune)
        form.addRow("Région", self.region)
        form.addRow("Responsable", self.responsable)
        form.addRow("NIF/STAT ou CIN", self.nif_stat)

        self.btn_save = QPushButton("ENREGISTRER")
        connect(self.btn_save.clicked, self.save_data)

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
                # Charger le logo s'il existe
                if len(row) > 7 and row[7]:
                    logo_path = row[7]
                    if os.path.exists(logo_path):
                        self._display_logo(logo_path)
                        self.logo_path = logo_path
        except Exception:
            pass

    def _on_upload_logo(self):
        """Ouvre un dialogue pour sélectionner un fichier image"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Sélectionner le logo de l'entreprise",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif);;Tous les fichiers (*.*)"
        )
        if file_path:
            self.logo_path = file_path
            self._display_logo(file_path)

    def _display_logo(self, file_path):
        """Affiche l'aperçu du logo"""
        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            # Redimensionner l'image pour l'aperçu (100x100)
            scaled_pixmap = pixmap.scaledToWidth(100, Qt.SmoothTransformation)
            self.logo_preview.setPixmap(scaled_pixmap)

    def save_data(self):
        """Met à jour l'entreprise id=1 ou crée la ligne si elle n'existe pas via EntrepriseController"""
        print("[ParametreEntreprise.save_data] Classe=ParametreEntreprise, méthode=save_data, utilise=EntrepriseController.save")
        if not self.nom.text():
            QMessageBox.warning(self, "Erreur", "Le nom de l'entreprise est obligatoire.")
            return

        # Gérer le logo
        logo_dest_path = None
        if self.logo_path:
            # Créer le dossier de destination pour les logos s'il n'existe pas
            logo_folder = os.path.join(data_dir(), "logos")
            os.makedirs(logo_folder, exist_ok=True)
            
            # Copier le logo dans le dossier de destination
            filename = os.path.basename(self.logo_path)
            logo_dest_path = os.path.join(logo_folder, filename)
            try:
                shutil.copy2(self.logo_path, logo_dest_path)
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Impossible de copier le logo:\n{e}")
                return

        data = {
            "nom": self.nom.text(),
            "adresse": self.adresse.text(),
            "telephone": self.telephone.text(),
            "commune": self.commune.text(),
            "region": self.region.text(),
            "responsable": self.responsable.text(),
            "nif_stat": self.nif_stat.text(),
            "logo_path": logo_dest_path
        }
        try:
            EntrepriseController.save(data, parent=self)
            QMessageBox.information(self, "Succès", "Paramètres enregistrés avec succès !")
        except Exception as e:
            QMessageBox.critical(self, "Erreur DB", f"Impossible d'enregistrer :\n{e}")

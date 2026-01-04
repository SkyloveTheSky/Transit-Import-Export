from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QFormLayout, QVBoxLayout, QPushButton, QMessageBox,
    QHBoxLayout, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt, QTimer
import os
import sys


# Ajouter src/database au path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../database"))
from database import get_connection

class Client (QWidget):
    def __init__(self, nom_init: str = "", adresse_init: str = ""):
        super().__init__()

        title = QLabel("Gestion des clients")
        title.setAlignment(Qt.AlignLeft)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")

        self.nom = QLineEdit()
        self.adresse = QLineEdit()

        form = QFormLayout()
        form.addRow("Nom du client", self.nom)
        form.addRow("Adresse", self.adresse)

        self.btn_save = QPushButton("ENREGISTRER")
        self.btn_save.clicked.connect(self.save_client)

        # CRUD buttons / client list
        self.list_clients = QListWidget()
        self.list_clients.itemSelectionChanged.connect(self.on_select_client)

        self.btn_new = QPushButton("NOUVEAU")
        self.btn_new.clicked.connect(self.clear_fields)
        self.btn_delete = QPushButton("SUPPRIMER")
        self.btn_delete.clicked.connect(self.delete_client)
        self.btn_update = QPushButton("METTRE À JOUR")
        self.btn_update.clicked.connect(self.save_client)
        self.btn_refresh = QPushButton("RAFRAÎCHIR")
        self.btn_refresh.clicked.connect(self.load_data)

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
        """Charge les données des clients dans la liste"""
        self.list_clients.clear()
        conn = None
        try:
            conn = get_connection(parent=self)
            if not conn:
                return
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nom, adresse
                FROM client
                ORDER BY nom
            """)
            for nom, adresse in cursor.fetchall():
                item = QListWidgetItem(f"{nom} — {adresse}")
                item.setData(Qt.UserRole, (nom, adresse))
                self.list_clients.addItem(item)
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Impossible de charger les clients : {exc}")
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

    def on_select_client(self):
        items = self.list_clients.selectedItems()
        if not items:
            return
        nom, adresse = items[0].data(Qt.UserRole)
        self.nom.setText(nom)
        self.adresse.setText(adresse)

    def clear_fields(self):
        self.nom.clear()
        self.adresse.clear()
        self.list_clients.clearSelection()

    def delete_client(self):
        """Supprime le client sélectionné ou celui du champ 'nom'"""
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

        conn = None
        try:
            conn = get_connection(parent=self)
            if not conn:
                return
            cursor = conn.cursor()
            cursor.execute("DELETE FROM client WHERE nom = ?", (nom,))
            conn.commit()
            QMessageBox.information(self, "Succès", "Client supprimé.")
            self.clear_fields()
            self.load_data()
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de la suppression : {exc}")
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

    def save_client(self):
        """Enregistre ou met à jour les données du client"""
        nom = self.nom.text().strip()
        adresse = self.adresse.text().strip()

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
                    INSERT INTO client (nom, adresse)
                    VALUES (?, ?)
                    ON CONFLICT(nom) DO UPDATE SET adresse=excluded.adresse
                """, (nom, adresse))
            except Exception:
                # Fallback pour anciennes versions SQLite
                cursor.execute(
                    "INSERT OR REPLACE INTO client (nom, adresse) VALUES (?, ?)",
                    (nom, adresse)
                )
            conn.commit()
            QMessageBox.information(self, "Succès", "Données du client enregistrées avec succès.")
            self.load_data()
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de l'enregistrement : {exc}")
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

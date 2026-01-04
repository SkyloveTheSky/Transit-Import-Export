from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QTextEdit,
    QPushButton, QGridLayout, QMessageBox, QComboBox, QDateEdit
)
from PyQt5.QtCore import QDate
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os
import sys
from controllers.condtions import DossierConditions  # logique métier import/export

# Ajouter src/database au path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../database"))
from database import get_connection


class ImportMaritimeForm(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dossier Import / Export")

        layout = QGridLayout()
        layout.setHorizontalSpacing(15)
        layout.setVerticalSpacing(10)

        # ===== LISTE DÉROULANTE TYPE DOSSIER =====
        self.type_dossier = QComboBox()
        self.type_dossier.addItems([
            "Importation maritime",
            "Exportation maritime",
            "Importation Aérienne",
            "Exportation Aérienne",
        ])
        self.type_dossier.currentTextChanged.connect(self.update_partner_field)

        # ===== Champs =====
        self.dossier_no = QLineEdit()
        self.dossier_ouvert_le = QDateEdit()
        self.dossier_ouvert_le.setCalendarPopup(True)
        self.dossier_ouvert_le.setDate(QDate.currentDate())
        self.dossier_ouvert_le.setDisplayFormat("dd/MM/yyyy")
        self.traité_par = QLineEdit("FETRA")

        # Partenaire dynamique
        self.fournisseur = QLineEdit()
        self.fClient = QLineEdit()
        self.partner_label = QLabel()

        self.invoice_no = QLineEdit()
        self.adresse_fournisseur = QTextEdit()
        self.bl_ref = QLineEdit()
        self.navire = QLineEdit()
        self.port_load = QLineEdit()
        self.voyage = QLineEdit()
        self.descriptions = QTextEdit()
        self.n_bsc = QLineEdit()
        self.n_pkgs = QTextEdit()
        self.n_conteneur = QLineEdit()
        self.n_plomb = QLineEdit()
        self.eta_departure = QLineEdit()
        self.eta_arrival_tm = QLineEdit()
        self.eta_tnr = QLineEdit()
        self.eta_factory = QLineEdit()
        self.im8 = QLineEdit()
        self.im8_date = QLineEdit()
        self.im5 = QLineEdit()
        self.im5_date = QLineEdit()
        self.transitaire = QLineEdit()
        self.invoice_transitaire = QLineEdit()
        self.remarques = QTextEdit()

        # ===== Bouton =====
        self.btn_save = QPushButton("Générer PDF")
        self.btn_save.clicked.connect(self.generate_pdf)

        # ===== LAYOUT =====
        # Ligne 0
        layout.addWidget(QLabel("TYPE DE DOSSIER"), 0, 0)
        layout.addWidget(self.type_dossier, 0, 1)

        layout.addWidget(QLabel("DOSSIER N°"), 0, 2)
        layout.addWidget(self.dossier_no, 0, 3)

        layout.addWidget(QLabel("Dossier ouvert le"), 0, 4)
        layout.addWidget(self.dossier_ouvert_le, 0, 5)

        # Ligne 1
        layout.addWidget(QLabel("Traité par"), 1, 0)
        layout.addWidget(self.traité_par, 1, 1)

        # Ligne 2 : Partenaire dynamique
        layout.addWidget(self.partner_label, 2, 0)
        layout.addWidget(self.fournisseur, 2, 1)
        layout.addWidget(self.fClient, 2, 1)
        self.fClient.hide()  # caché par défaut
        layout.addWidget(QLabel("INVOICE N°"), 2, 2)
        layout.addWidget(self.invoice_no, 2, 3)

        # Ligne 3+
        layout.addWidget(QLabel("Adresse Fournisseur / Client"), 3, 0)
        layout.addWidget(self.adresse_fournisseur, 3, 1, 1, 5)

        layout.addWidget(QLabel("BL Ref"), 4, 0)
        layout.addWidget(self.bl_ref, 4, 1)
        layout.addWidget(QLabel("Navire"), 4, 2)
        layout.addWidget(self.navire, 4, 3)
        layout.addWidget(QLabel("Port of Load"), 4, 4)
        layout.addWidget(self.port_load, 4, 5)

        layout.addWidget(QLabel("N° Voyage"), 5, 0)
        layout.addWidget(self.voyage, 5, 1)
        layout.addWidget(QLabel("DESCRIPTIONS"), 5, 2)
        layout.addWidget(self.descriptions, 5, 3)
        layout.addWidget(QLabel("N° B.S.C"), 5, 4)
        layout.addWidget(self.n_bsc, 5, 5)

        layout.addWidget(QLabel("Nombre de PKGS"), 6, 0)
        layout.addWidget(self.n_pkgs, 6, 1)
        layout.addWidget(QLabel("N° Conteneur"), 6, 2)
        layout.addWidget(self.n_conteneur, 6, 3)
        layout.addWidget(QLabel("N° Plomb"), 6, 4)
        layout.addWidget(self.n_plomb, 6, 5)

        layout.addWidget(QLabel("ETD"), 7, 0)
        layout.addWidget(self.eta_departure, 7, 1)
        layout.addWidget(QLabel("ETA TM"), 7, 2)
        layout.addWidget(self.eta_arrival_tm, 7, 3)

        layout.addWidget(QLabel("ETA TNR"), 8, 0)
        layout.addWidget(self.eta_tnr, 8, 1)
        layout.addWidget(QLabel("ETA FACTORY"), 8, 2)
        layout.addWidget(self.eta_factory, 8, 3)

        layout.addWidget(QLabel("I.M 8"), 9, 0)
        layout.addWidget(self.im8, 9, 1)
        layout.addWidget(QLabel("DATE"), 9, 2)
        layout.addWidget(self.im8_date, 9, 3)

        layout.addWidget(QLabel("I.M 5"), 10, 0)
        layout.addWidget(self.im5, 10, 1)
        layout.addWidget(QLabel("DATE"), 10, 2)
        layout.addWidget(self.im5_date, 10, 3)

        layout.addWidget(QLabel("TRANSITAIRE"), 11, 0)
        layout.addWidget(self.transitaire, 11, 1)
        layout.addWidget(QLabel("#INVOICE"), 11, 2)
        layout.addWidget(self.invoice_transitaire, 11, 3)

        layout.addWidget(QLabel("AUTRES REMARQUES"), 12, 0)
        layout.addWidget(self.remarques, 12, 1, 1, 5)

        layout.addWidget(self.btn_save, 13, 5)

        self.setLayout(layout)

        # Charger infos entreprise et initialiser partenaire
        self.load_company_info()
        self.update_partner_field(self.type_dossier.currentText())

    # ===== Partenaire dynamique =====
    def update_partner_field(self, type_value):
        label_text = DossierConditions.get_partner_label(type_value)
        self.partner_label.setText(label_text)

        if DossierConditions.is_import(type_value):
            self.fClient.hide()
            self.fournisseur.show()
        else:
            self.fournisseur.hide()
            self.fClient.show()

    # ===== ENTREPRISE =====
    def load_company_info(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nom, adresse, commune, region
                FROM parametre_entreprise WHERE id = 1
            """)
            row = cursor.fetchone()
            if row:
                self.company_nom = row[0]
                self.company_adresse = f"{row[1]}\nCommune {row[2]}\nRegion {row[3]}"
            else:
                self.company_nom = ""
                self.company_adresse = ""
            conn.close()
        except Exception:
            self.company_nom = ""
            self.company_adresse = ""

    # ===== PDF =====
    def generate_pdf(self):
        try:
            folder = os.path.join(os.path.dirname(__file__), "pdfs")
            os.makedirs(folder, exist_ok=True)
            file_path = os.path.join(folder, f"{self.dossier_no.text()}_Dossier.pdf")

            c = canvas.Canvas(file_path, pagesize=A4)
            y = A4[1] - 50

            c.setFont("Helvetica-Bold", 14)
            c.drawString(50, y, self.company_nom)
            y -= 20

            c.setFont("Helvetica", 11)
            for line in self.company_adresse.splitlines():
                c.drawString(50, y, line)
                y -= 15

            y -= 10
            partner_name = self.fournisseur.text() if self.fournisseur.isVisible() else self.fClient.text()
            c.drawString(
                50, y,
                f"DOSSIER N° : {self.dossier_no.text()} ({self.type_dossier.currentText()})"
            )
            y -= 15
            c.drawString(50, y, f"{self.partner_label.text()} : {partner_name}")
            y -= 15
            c.drawString(50, y, f"INVOICE N° : {self.invoice_no.text()}")

            c.showPage()
            c.save()

            QMessageBox.information(self, "Succès", f"PDF généré : {file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))

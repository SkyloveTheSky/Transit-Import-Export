from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QTextEdit,
    QPushButton, QGridLayout, QMessageBox
)
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os
import sys

# Ajouter src/database au path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../database"))
from database import get_connection

class ImportMaritimeForm(QWidget):
    def __init__(self):
        super().__init__()

        layout = QGridLayout()
        layout.setHorizontalSpacing(15)
        layout.setVerticalSpacing(10)

        # ===== Champs PDF à remplir =====
        self.dossier_no = QLineEdit()
        self.fournisseur = QLineEdit()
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

        # ===== Bouton PDF =====
        self.btn_save = QPushButton("Générer PDF")
        self.btn_save.clicked.connect(self.generate_pdf)

        # ===== Ajouter les labels et champs =====
        layout.addWidget(QLabel("DOSSIER IMPORT MARITIME N°"), 0, 0)
        layout.addWidget(self.dossier_no, 0, 1)

        layout.addWidget(QLabel("Dossier ouvert le"), 0, 2)
        self.dossier_ouvert_le = QLineEdit()
        layout.addWidget(self.dossier_ouvert_le, 0, 3)

        layout.addWidget(QLabel("Traité par"), 0, 4)
        self.traité_par = QLineEdit("FETRA")
        layout.addWidget(self.traité_par, 0, 5)

        layout.addWidget(QLabel("FOURNISSEUR"), 1, 0)
        layout.addWidget(self.fournisseur, 1, 1)
        layout.addWidget(QLabel("INVOICE N°"), 1, 2)
        layout.addWidget(self.invoice_no, 1, 3)

        layout.addWidget(QLabel("Adresse Fournisseur"), 2, 0)
        layout.addWidget(self.adresse_fournisseur, 2, 1, 1, 5)

        layout.addWidget(QLabel("BL Ref"), 3, 0)
        layout.addWidget(self.bl_ref, 3, 1)
        layout.addWidget(QLabel("Navire"), 3, 2)
        layout.addWidget(self.navire, 3, 3)
        layout.addWidget(QLabel("Port of Load"), 3, 4)
        layout.addWidget(self.port_load, 3, 5)

        layout.addWidget(QLabel("N° Voyage"), 4, 0)
        layout.addWidget(self.voyage, 4, 1)
        layout.addWidget(QLabel("DESCRIPTIONS"), 4, 2)
        layout.addWidget(self.descriptions, 4, 3)
        layout.addWidget(QLabel("N° B.S.C"), 4, 4)
        layout.addWidget(self.n_bsc, 4, 5)

        layout.addWidget(QLabel("Nombre de PKGS"), 5, 0)
        layout.addWidget(self.n_pkgs, 5, 1)
        layout.addWidget(QLabel("N° Conteneur"), 5, 2)
        layout.addWidget(self.n_conteneur, 5, 3)
        layout.addWidget(QLabel("N° Plomb"), 5, 4)
        layout.addWidget(self.n_plomb, 5, 5)

        layout.addWidget(QLabel("Estimate Time Départure"), 6, 0)
        layout.addWidget(self.eta_departure, 6, 1)
        layout.addWidget(QLabel("Estimate Time Arrival TM"), 6, 2)
        layout.addWidget(self.eta_arrival_tm, 6, 3)

        layout.addWidget(QLabel("ETA TNR"), 7, 0)
        layout.addWidget(self.eta_tnr, 7, 1)
        layout.addWidget(QLabel("ETA FACTORY"), 7, 2)
        layout.addWidget(self.eta_factory, 7, 3)

        layout.addWidget(QLabel("I.M 8"), 8, 0)
        layout.addWidget(self.im8, 8, 1)
        layout.addWidget(QLabel("DATE"), 8, 2)
        layout.addWidget(self.im8_date, 8, 3)

        layout.addWidget(QLabel("I.M 5"), 9, 0)
        layout.addWidget(self.im5, 9, 1)
        layout.addWidget(QLabel("DATE"), 9, 2)
        layout.addWidget(self.im5_date, 9, 3)

        layout.addWidget(QLabel("TRANSITAIRE"), 10, 0)
        layout.addWidget(self.transitaire, 10, 1)
        layout.addWidget(QLabel("#INVOICE"), 10, 2)
        layout.addWidget(self.invoice_transitaire, 10, 3)

        layout.addWidget(QLabel("AUTRES REMARQUES"), 11, 0)
        layout.addWidget(self.remarques, 11, 1, 1, 5)

        layout.addWidget(self.btn_save, 12, 5)

        self.setLayout(layout)

        # Charger les infos de l'entreprise depuis la DB
        self.load_company_info()

    def load_company_info(self):
        """Charge dynamiquement les infos de l'entreprise id=1"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nom, adresse, telephone, commune, region, responsable, nif_stat
                FROM parametre_entreprise
                WHERE id = 1
            """)
            row = cursor.fetchone()
            if row:
                self.company_nom = row[0] or ""
                adresse = row[1] or ""
                commune = row[3] or ""
                region = row[4] or ""
                self.company_adresse = f"{adresse}\nCommune {commune}\nRegion {region}".strip()
            else:
                self.company_nom = ""
                self.company_adresse = ""
            conn.close()
        except Exception as e:
            self.company_nom = ""
            self.company_adresse = ""
            print("Erreur DB:", e)

    def generate_pdf(self):
        """Créer le PDF Import Maritime avec style et données automatiques"""
        try:
            pdf_folder = os.path.join(os.path.dirname(__file__), "pdfs")
            os.makedirs(pdf_folder, exist_ok=True)
            pdf_file = os.path.join(pdf_folder, f"{self.dossier_no.text() or 'GSI'}_Import_Maritime.pdf")

            c = canvas.Canvas(pdf_file, pagesize=A4)
            width, height = A4
            y = height - 50

            # ===== Informations entreprise depuis DB =====
            c.setFont("Helvetica-Bold", 14)
            c.drawString(50, y, self.company_nom)
            y -= 20
            c.setFont("Helvetica", 11)
            for line in self.company_adresse.splitlines():
                c.drawString(50, y, line)
                y -= 15

            y -= 10
            # Champs remplis par l'utilisateur
            c.drawString(50, y, f"DOSSIER IMPORT MARITIME N° : {self.dossier_no.text()}")
            c.drawString(300, y, f"Dossier ouvert le : {self.dossier_ouvert_le.text()}")
            c.drawString(500, y, f"Traité par : {self.traité_par.text()}")
            y -= 20

            c.drawString(50, y, f"FOURNISSEUR : {self.fournisseur.text()}")
            c.drawString(400, y, f"INVOICE N° : {self.invoice_no.text()}")
            y -= 20

            for line in self.adresse_fournisseur.toPlainText().splitlines():
                c.drawString(50, y, f"Adresse : {line}")
                y -= 15

            y -= 10
            c.drawString(50, y, f"BL Ref : {self.bl_ref.text()}")
            c.drawString(250, y, f"Navire : {self.navire.text()}")
            c.drawString(450, y, f"Port of Load : {self.port_load.text()}")
            y -= 20
            c.drawString(50, y, f"N° Voyage : {self.voyage.text()}")
            c.drawString(200, y, f"DESCRIPTIONS : {self.descriptions.toPlainText()}")
            c.drawString(450, y, f"N° B.S.C : {self.n_bsc.text()}")
            y -= 15
            c.drawString(50, y, f"{self.n_pkgs.toPlainText()}")
            y -= 20
            c.drawString(50, y, f"N° Conteneur : {self.n_conteneur.text()}")
            c.drawString(250, y, f"N° Plomb : {self.n_plomb.text()}")
            y -= 20

            c.drawString(50, y, f"Estimate Time Départure : {self.eta_departure.text()}")
            c.drawString(300, y, f"Estimate Time Arrival TM : {self.eta_arrival_tm.text()}")
            y -= 20
            c.drawString(50, y, f"ETA TNR : {self.eta_tnr.text()}")
            c.drawString(300, y, f"ETA FACTORY : {self.eta_factory.text()}")
            y -= 20
            c.drawString(50, y, f"I.M 8 : {self.im8.text()}")
            c.drawString(200, y, f"DATE : {self.im8_date.text()}")
            y -= 20
            c.drawString(50, y, f"I.M 5 : {self.im5.text()}")
            c.drawString(200, y, f"DATE : {self.im5_date.text()}")
            y -= 20
            c.drawString(50, y, f"TRANSITAIRE : {self.transitaire.text()}")
            c.drawString(400, y, f"#INVOICE : {self.invoice_transitaire.text()}")
            y -= 30

            c.drawString(50, y, "AUTRES REMARQUES :")
            y -= 15
            for line in self.remarques.toPlainText().splitlines():
                c.drawString(50, y, line)
                y -= 15

            c.showPage()
            c.save()
            QMessageBox.information(self, "Succès", f"PDF généré : {pdf_file}")

        except Exception as e:
            QMessageBox.critical(self, "Erreur PDF", str(e))

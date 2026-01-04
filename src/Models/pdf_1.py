# pdf.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QTextEdit,
    QPushButton, QGridLayout, QMessageBox, QComboBox, QDateEdit
)
from PyQt5.QtCore import QDate
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from datetime import datetime
import os
import sys

from controllers.condtions import DossierConditions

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

        # ===== Liste déroulante Type Dossier =====
        self.type_dossier = QComboBox()
        self.type_dossier.addItems([
            "Importation maritime",
            "Exportation maritime",
            "Importation Aérienne",
            "Exportation Aérienne",
        ])
        self.type_dossier.currentTextChanged.connect(self.update_fields)

        # ===== Champs =====
        self.dossier_no = QLineEdit()
        self.dossier_ouvert_le = QDateEdit(calendarPopup=True)
        self.dossier_ouvert_le.setDate(QDate.currentDate())
        self.dossier_ouvert_le.setDisplayFormat("dd/MM/yyyy")
        self.traité_par = QLineEdit("FETRA")
        
        # ===== Champs =====
        self.date_im8 = QDateEdit(calendarPopup=True)
        self.date_im8.setDate(QDate.currentDate())
        self.date_im8.setDisplayFormat("dd/MM/yyyy")
        
        # ===== Champs =====
        self.date_im5 = QDateEdit(calendarPopup=True)
        self.date_im5.setDate(QDate.currentDate())
        self.date_im5.setDisplayFormat("dd/MM/yyyy")

        # Partenaire dynamique
        self.fournisseur = QLineEdit()
        self.fClient = QLineEdit()
        self.partner_label = QLabel()

        # Transport dynamique
        self.navire = QLineEdit()
        self.avion = QLineEdit()
        self.transport_label = QLabel()

        self.facture_no = QLineEdit()
        self.adresse_fournisseur = QTextEdit()
        self.bl_ref = QLineEdit()
        self.port_load = QLineEdit()
        self.port_label = QLabel("Port of Load")
        self.voyage = QLineEdit()
        self.descriptions = QTextEdit()
        self.n_bsc = QLineEdit()
        self.n_pkgs = QLineEdit()
        self.n_conteneur = QLineEdit()
        self.n_plomb = QLineEdit()
        self.eta_departure = QLineEdit()
        self.eta_arrival_tm = QLineEdit()
        self.eta_tnr = QLineEdit()
        self.eta_factory = QLineEdit()
        self.im8 = QLineEdit()
        self.im5 = QLineEdit()
        self.transitaire = QLineEdit()
        self.facture_transitaire = QLineEdit()
        self.remarques = QTextEdit()

        # ===== Bouton =====
        self.btn_save = QPushButton("Générer PDF")
        self.btn_save.clicked.connect(self.generate_pdf)

        # ===== Layout =====
        self._setup_layout(layout)
        self.setLayout(layout)

        # Charger données entreprise et mettre à jour champs
        self.load_company_info()
        self.update_fields(self.type_dossier.currentText())

    # ===== Organisation layout =====
    def _setup_layout(self, layout):
        layout.addWidget(QLabel("TYPE DE DOSSIER"), 0, 0)
        layout.addWidget(self.type_dossier, 0, 1)
        layout.addWidget(QLabel("DOSSIER N°"), 0, 2)
        layout.addWidget(self.dossier_no, 0, 3)
        layout.addWidget(QLabel("Dossier ouvert le"), 0, 4)
        layout.addWidget(self.dossier_ouvert_le, 0, 5)

        layout.addWidget(QLabel("Traité par"), 1, 0)
        layout.addWidget(self.traité_par, 1, 1)

        layout.addWidget(self.partner_label, 2, 0)
        layout.addWidget(self.fournisseur, 2, 1)
        layout.addWidget(self.fClient, 2, 1)
        self.fClient.hide()
        layout.addWidget(QLabel("Facture N°"), 2, 2)
        layout.addWidget(self.facture_no, 2, 3)

        layout.addWidget(QLabel("Adresse"), 3, 0)
        layout.addWidget(self.adresse_fournisseur, 3, 1, 1, 5)

        layout.addWidget(QLabel("BL Ref"), 4, 0)
        layout.addWidget(self.bl_ref, 4, 1)

        layout.addWidget(self.transport_label, 4, 2)
        layout.addWidget(self.navire, 4, 3)
        layout.addWidget(self.avion, 4, 3)
        self.avion.hide()
        layout.addWidget(self.port_label, 4, 4)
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
        layout.addWidget(self.date_im8, 9, 3)

        layout.addWidget(QLabel("I.M 5"), 10, 0)
        layout.addWidget(self.im5, 10, 1)
        layout.addWidget(QLabel("DATE"), 10, 2)
        layout.addWidget(self.date_im5, 10, 3)

        layout.addWidget(QLabel("TRANSITAIRE"), 11, 0)
        layout.addWidget(self.transitaire, 11, 1)
        layout.addWidget(QLabel("#Facture"), 11, 2)
        layout.addWidget(self.facture_transitaire, 11, 3)

        layout.addWidget(QLabel("AUTRES REMARQUES"), 12, 0)
        layout.addWidget(self.remarques, 12, 1, 1, 5)

        layout.addWidget(self.btn_save, 13, 5)

    # ===== Mise à jour dynamique champs =====
    def update_fields(self, type_value):
        self.update_partner_field(type_value)
        self.update_transport_field(type_value)

    def update_transport_field(self, type_value):
        if DossierConditions.is_maritime(type_value):
            self.transport_label.setText("Navire")
            self.navire.show()
            self.avion.hide()
        elif DossierConditions.is_aerien(type_value):
            self.transport_label.setText("Avion")
            self.avion.show()
            self.navire.hide()
        else:
            self.transport_label.setText("Transport")
            self.navire.hide()
            self.avion.hide()

    def update_partner_field(self, type_value):
        self.partner_label.setText(DossierConditions.get_partner_label(type_value))
        if DossierConditions.is_import(type_value):
            self.fClient.hide()
            self.fournisseur.show()
        else:
            self.fournisseur.hide()
            self.fClient.show()
        self.port_label.setText(DossierConditions.get_port_label(type_value))

    # ===== Infos entreprise =====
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

    # ===== Génération PDF =====
    def generate_pdf(self):
        try:
            folder = os.path.join(os.path.dirname(__file__), "pdfs")
            os.makedirs(folder, exist_ok=True)

            type_text = self.type_dossier.currentText().replace(" ", "_")
            date_str = datetime.now().strftime("%Y%m%d")
            base_name = f"{self.dossier_no.text()}_{type_text}_{date_str}"

            version = 1
            file_path = os.path.join(folder, f"{base_name}.pdf")
            while os.path.exists(file_path):
                file_path = os.path.join(folder, f"{base_name}_v{version}.pdf")
                version += 1

            c = canvas.Canvas(file_path, pagesize=A4)
            y = A4[1] - 2*cm

            def draw_line(text, bold=False, offset=1.2):
                nonlocal y
                if y < 2*cm:
                    c.showPage()
                    y = A4[1] - 2*cm
                c.setFont("Helvetica-Bold" if bold else "Helvetica", 11)
                for line in text.splitlines():
                    c.drawString(2*cm, y, line)
                    y -= offset*cm
                y -= 0.2*cm

            # Infos entreprise
            draw_line(self.company_nom, bold=True)
            draw_line(self.company_adresse)

            # Infos dossier
            transport_name = self.navire.text() if self.navire.isVisible() else self.avion.text()
            partner_name = self.fournisseur.text() if self.fournisseur.isVisible() else self.fClient.text()

            draw_line(f"DOSSIER N° : {self.dossier_no.text()} ({self.type_dossier.currentText()})", bold=True)
            draw_line(f"{self.partner_label.text()} : {partner_name}")
            draw_line(f"{self.port_label.text()} : {self.port_load.text()}")
            draw_line(f"Facture N° : {self.facture_no.text()}")
            draw_line(f"BL Ref : {self.bl_ref.text()}")
            draw_line(f"{self.transport_label.text()} : {transport_name}")
            draw_line(f"N° Voyage : {self.voyage.text()}")
            draw_line(f"Descriptions : {self.descriptions.toPlainText()}")
            draw_line(f"N° BSC : {self.n_bsc.text()}")
            draw_line(f"Nombre de PKGS : {self.n_pkgs.text()}")
            draw_line(f"N° Conteneur : {self.n_conteneur.text()}")
            draw_line(f"N° Plomb : {self.n_plomb.text()}")
            draw_line(f"ETD : {self.eta_departure.text()}")
            draw_line(f"ETA TM : {self.eta_arrival_tm.text()}")
            draw_line(f"ETA TNR : {self.eta_tnr.text()}")
            draw_line(f"ETA FACTORY : {self.eta_factory.text()}")
            draw_line(f"I.M 8 : {self.im8.text()} - Date : {self.date_im8.text()}")
            draw_line(f"I.M 5 : {self.im5.text()} - Date : {self.date_im5.text()}")
            draw_line(f"Transitaire : {self.transitaire.text()} - facture : {self.facture_transitaire.text()}")
            draw_line(f"Remarques : {self.remarques.toPlainText()}")

            c.showPage()
            c.save()
            QMessageBox.information(self, "Succès", f"PDF généré : {file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))

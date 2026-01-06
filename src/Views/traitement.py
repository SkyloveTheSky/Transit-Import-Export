# pdf.py (view implementation moved to Views)
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QTextEdit,
    QPushButton, QGridLayout, QMessageBox, QComboBox, QDateEdit,
    QInputDialog, QListWidget, QListWidgetItem, QHBoxLayout, QCompleter,
    QDialog, QDialogButtonBox, QVBoxLayout
)
from PyQt5.QtCore import QDate, Qt
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from datetime import datetime
import os
import sys

from controllers.dossier import DossierConditions
from controllers.client_controller import ClientController
from controllers.fournisseur_controller import FournisseurController
from controllers.transitaire_controller import TransitaireController
from controllers.entreprise_controller import EntrepriseController

# Full UI implementation (restored)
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

        # Partenaire dynamique : searchable combo  add button (fournisseur/client)
        self.fournisseur_combo = QComboBox()
        self.fournisseur_combo.setEditable(True)
        self.fournisseur_combo.lineEdit().setPlaceholderText("Rechercher ou ajouter fournisseur")
        self.btn_add_fournisseur = QPushButton("➕")
        self.fClient_combo = QComboBox()
        self.fClient_combo.setEditable(True)
        self.fClient_combo.lineEdit().setPlaceholderText("Rechercher ou ajouter client")
        self.btn_add_client = QPushButton("➕")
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
        # Transitaires : recherche  liste multi-sélection  add button
        self.transitaire_search = QLineEdit()
        self.transitaire_search.setPlaceholderText("Rechercher transitaires")
        self.transitaire_list = QListWidget()
        self.transitaire_list.setSelectionMode(QListWidget.MultiSelection)
        self.btn_add_transitaire = QPushButton("➕")
        self.facture_transitaire = QLineEdit()
        self.remarques = QTextEdit()

        # ===== Bouton =====
        self.btn_save = QPushButton("Générer PDF")
        self.btn_save.clicked.connect(self.generate_pdf)

        # ===== Layout =====
        self._setup_layout(layout)
        self.setLayout(layout)

        # Connexions et chargement
        self.btn_add_fournisseur.clicked.connect(self.add_fournisseur)
        self.btn_add_client.clicked.connect(self.add_client)
        self.btn_add_transitaire.clicked.connect(self.add_transitaire)
        self.fournisseur_combo.lineEdit().textEdited.connect(self.on_fournisseur_edited)
        self.fClient_combo.lineEdit().textEdited.connect(self.on_client_edited)
        self.transitaire_search.textChanged.connect(self.filter_transitaires)
        self.transitaire_search.returnPressed.connect(self.on_transitaire_entered)

        # context menu / double-click on transitaire -> ajouter comme fournisseur
        self.transitaire_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.transitaire_list.customContextMenuRequested.connect(self.on_transitaire_context_menu)
        self.transitaire_list.itemDoubleClicked.connect(self.add_transitaire_as_fournisseur)
        # Charger données entreprise et partenaires, puis mettre à jour champs
        self.load_company_info()
        self.load_partners()
        self.update_fields(self.type_dossier.currentText())

    # ===== Organisation layout =====
    def _setup_layout(self, layout):
        print("[ImportMaritimeForm._setup_layout] Classe=ImportMaritimeForm, méthode=_setup_layout, rôle=construction UI dossier")
        layout.addWidget(QLabel("TYPE DE DOSSIER"), 0, 0)
        layout.addWidget(self.type_dossier, 0, 1)
        layout.addWidget(QLabel("DOSSIER N°"), 0, 2)
        layout.addWidget(self.dossier_no, 0, 3)
        layout.addWidget(QLabel("Dossier ouvert le"), 0, 4)
        layout.addWidget(self.dossier_ouvert_le, 0, 5)

        layout.addWidget(QLabel("Traité par"), 1, 0)
        layout.addWidget(self.traité_par, 1, 1)

        layout.addWidget(self.partner_label, 2, 0)
        # fournisseur (combo  add)
        h_f = QHBoxLayout()
        h_f.addWidget(self.fournisseur_combo)
        h_f.addWidget(self.btn_add_fournisseur)
        layout.addLayout(h_f, 2, 1)
        # client (combo  add) - swapped based on dossier type
        h_c = QHBoxLayout()
        h_c.addWidget(self.fClient_combo)
        h_c.addWidget(self.btn_add_client)
        layout.addLayout(h_c, 2, 1)
        self.fClient_combo.hide()
        self.btn_add_client.hide()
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
        # search  list  add
        h_t = QHBoxLayout()
        left_v = QGridLayout()
        left_v.addWidget(self.transitaire_search, 0, 0)
        left_v.addWidget(self.transitaire_list, 1, 0)
        h_t.addLayout(left_v)
        h_t.addWidget(self.btn_add_transitaire)
        layout.addLayout(h_t, 11, 1)
        layout.addWidget(QLabel("#Facture"), 11, 2)
        layout.addWidget(self.facture_transitaire, 11, 3)

        layout.addWidget(QLabel("AUTRES REMARQUES"), 12, 0)
        layout.addWidget(self.remarques, 12, 1, 1, 5)

        layout.addWidget(self.btn_save, 13, 5)

    # ===== Mise à jour dynamique champs =====
    def update_fields(self, type_value):
        print(f"[ImportMaritimeForm.update_fields] Classe=ImportMaritimeForm, méthode=update_fields, type_dossier={type_value!r}")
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
            # import -> utiliser fournisseur
            self.fClient_combo.hide()
            self.btn_add_client.hide()
            self.fournisseur_combo.show()
            self.btn_add_fournisseur.show()
        else:
            # export -> utiliser client
            self.fournisseur_combo.hide()
            self.btn_add_fournisseur.hide()
            self.fClient_combo.show()
            self.btn_add_client.show()
        self.port_label.setText(DossierConditions.get_port_label(type_value))

    # ===== Partners / Transitaires helpers =====
    def load_partners(self):
        print("[ImportMaritimeForm.load_partners] Classe=ImportMaritimeForm, méthode=load_partners, sources=FournisseurController,ClientController,TransitaireController")
        try:
            # fournisseurs
            self.fournisseur_combo.clear()
            fournisseurs = []
            for nom, adresse in FournisseurController.get_all(parent=self):
                self.fournisseur_combo.addItem(nom)
                self.fournisseur_combo.setItemData(self.fournisseur_combo.count()-1, adresse, role=Qt.UserRole)
                fournisseurs.append(nom)
            # clients
            self.fClient_combo.clear()
            clients = []
            for nom, adresse in ClientController.get_all(parent=self):
                self.fClient_combo.addItem(nom)
                self.fClient_combo.setItemData(self.fClient_combo.count()-1, adresse, role=Qt.UserRole)
                clients.append(nom)
            # completions
            self.fournisseur_combo.setCompleter(QCompleter(fournisseurs))
            self.fClient_combo.setCompleter(QCompleter(clients))
            # transitaires
            self.transitaire_list.clear()
            for nom, adresse, nif, stat in TransitaireController.get_all(parent=self):
                item = QListWidgetItem(nom)
                item.setData(Qt.UserRole, {"adresse": adresse, "nif": nif, "stat": stat})
                self.transitaire_list.addItem(item)
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Impossible de charger partenaires : {exc}")

    def on_fournisseur_edited(self, text):
        idx = self.fournisseur_combo.findText(text)
        if idx >= 0:
            addr = self.fournisseur_combo.itemData(idx, role=Qt.UserRole) or ""
            self.adresse_fournisseur.setPlainText(addr)
        else:
            self.adresse_fournisseur.clear()

    def on_client_edited(self, text):
        idx = self.fClient_combo.findText(text)
        if idx >= 0:
            addr = self.fClient_combo.itemData(idx, role=Qt.UserRole) or ""
            self.adresse_fournisseur.setPlainText(addr)
        else:
            self.adresse_fournisseur.clear()

    def filter_transitaires(self, term: str):
        term = term.lower().strip()
        for i in range(self.transitaire_list.count()):
            it = self.transitaire_list.item(i)
            it.setHidden(term not in it.text().lower())

    def on_transitaire_entered(self):
        name = self.transitaire_search.text().strip()
        print(f"[ImportMaritimeForm.on_transitaire_entered] Classe=ImportMaritimeForm, méthode=on_transitaire_entered, saisie={name!r}")
        if not name:
            return
        # recherche exacte (case-insensitive)
        matches = [
            self.transitaire_list.item(i)
            for i in range(self.transitaire_list.count())
            if self.transitaire_list.item(i).text().lower() == name.lower()
        ]
        if matches:
            item = matches[0]
            item.setSelected(True)
            self.transitaire_list.scrollToItem(item)
            print(f"[pdf_1] transitaire trouvé et sélectionné: {item.text()!r}")
            return

        # pas trouvé -> proposer d'ajouter via le formulaire complet
        ans = QMessageBox.question(
            self, "Transitaire introuvable",
            f"Le transitaire '{name}' n'existe pas. Voulez-vous l'ajouter ?",
            QMessageBox.Yes | QMessageBox.No
        )
        if ans != QMessageBox.Yes:
            return

        try:
            from Add_transitaire import Transitaire
        except Exception:
            from .Add_transitaire import Transitaire

        dialog = Transitaire(nom=name)
        dialog.setWindowModality(Qt.ApplicationModal)
        dialog.saved.connect(lambda data: self._on_transitaire_saved(data))
        print(f"[pdf_1] ouverture Add_transitaire pré-rempli: {name!r}")
        dialog.show()

    def add_fournisseur(self):
        print("[ImportMaritimeForm.add_fournisseur] Classe=ImportMaritimeForm, méthode=add_fournisseur, ouvre=dialog inline, utilise=FournisseurController.save")
        nom, ok = QInputDialog.getText(self, "Nouveau fournisseur", "Nom")
        if not ok or not nom.strip():
            return
        adresse, ok2 = QInputDialog.getText(self, "Adresse", "Adresse")
        if not ok2 or not adresse.strip():
            QMessageBox.warning(self, "Erreur", "Veuillez renseigner le nom et l'adresse du fournisseur.")
            return
        try:
            FournisseurController.save(nom.strip(), adresse.strip(), parent=self)
            QMessageBox.information(self, "Succès", "Fournisseur ajouté / mis à jour.")
            self.load_partners()
            idx = self.fournisseur_combo.findText(nom.strip())
            if idx >= 0:
                self.fournisseur_combo.setCurrentIndex(idx)
                addr = self.fournisseur_combo.itemData(idx, role=Qt.UserRole) or ""
                self.adresse_fournisseur.setPlainText(addr)
        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Impossible d'ajouter fournisseur : {exc}")

    def add_client(self):
        print("[ImportMaritimeForm.add_client] Classe=ImportMaritimeForm, méthode=add_client, ouvre=Add_client.Client")
        try:
            from Add_client import Client
        except Exception:
            from .Add_client import Client

        dialog = Client()
        dialog.setWindowModality(Qt.ApplicationModal)
        dialog.saved.connect(lambda data: self._on_client_saved(data))
        print("[ImportMaritimeForm.add_client] ouverture Add_client (classe=Client)")
        dialog.show()

    def _on_client_saved(self, data: dict):
        print(f"[ImportMaritimeForm._on_client_saved] Classe=ImportMaritimeForm, méthode=_on_client_saved, data={data}")
        name = data.get("nom")
        # refresh et sélectionne le client ajouté (ou clear si deleted)
        self.load_partners()
        if name:
            idx = self.fClient_combo.findText(name, Qt.MatchExactly)
            if idx >= 0:
                self.fClient_combo.setCurrentIndex(idx)
                addr = self.fClient_combo.itemData(idx, role=Qt.UserRole) or ""
                self.adresse_fournisseur.setPlainText(addr)

    def add_transitaire(self):
        # ouvrir le formulaire Add_transitaire DANS une QDialog modale
        print("[ImportMaritimeForm.add_transitaire] Classe=ImportMaritimeForm, méthode=add_transitaire, ouvre=Add_transitaire.Transitaire dans QDialog")
        try:
            from Add_transitaire import Transitaire
        except Exception:
            from .Add_transitaire import Transitaire

        dlg = QDialog(self)
        dlg.setWindowTitle("Ajouter / Modifier Transitaire")
        v = QVBoxLayout(dlg)

        widget = Transitaire()
        v.addWidget(widget)

        btns = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        v.addWidget(btns)

        def on_save():
            print("[ImportMaritimeForm.add_transitaire] bouton Save du dialog -> appel Transitaire.save_transitaire()")
            widget.save_transitaire()

        btns.accepted.connect(on_save)
        btns.rejected.connect(dlg.reject)

        # quand le widget émet saved, on rafraîchit et on ferme le dialog
        def _on_saved_and_close(data):
            print(f"[ImportMaritimeForm._on_transitaire_saved(dialog)] Classe=ImportMaritimeForm, data={data}")
            self._on_transitaire_saved(data)
            dlg.accept()

        widget.saved.connect(_on_saved_and_close)

        print("[pdf_1] ouverture Add_transitaire en dialog")
        dlg.exec_()

    def _on_transitaire_saved(self, data: dict):
        print(f"[ImportMaritimeForm._on_transitaire_saved] Classe=ImportMaritimeForm, méthode=_on_transitaire_saved, data={data}")
        name = data.get("nom")
        if not name:
            return
        # refresh et sélectionne le transitaire ajouté
        self.load_partners()
        items = self.transitaire_list.findItems(name, Qt.MatchExactly)
        if items:
            items[0].setSelected(True)

    # ===== Infos entreprise =====
    def load_company_info(self):
        print("[ImportMaritimeForm.load_company_info] Classe=ImportMaritimeForm, méthode=load_company_info, source=EntrepriseController.get")
        try:
            row = EntrepriseController.get(parent=self)
            if row:
                self.company_nom = row[0]
                self.company_adresse = f"{row[1]}\nCommune {row[2]}\nRegion {row[3]}"
            else:
                self.company_nom = ""
                self.company_adresse = ""
        except Exception:
            self.company_nom = ""
            self.company_adresse = ""

    # ===== Génération PDF =====
    def generate_pdf(self):
        print("[ImportMaritimeForm.generate_pdf] Classe=ImportMaritimeForm, méthode=generate_pdf, utilise=reportlab.canvas")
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
                version = 1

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
            partner_name = (self.fournisseur_combo.currentText() if self.fournisseur_combo.isVisible() else self.fClient_combo.currentText())
            selected = self.transitaire_list.selectedItems()
            if selected:
                parts = []
                for it in selected:
                    name = it.text()
                    data = it.data(Qt.UserRole) or {}
                    extras = []
                    if data.get("adresse"):
                        extras.append(f"Adresse: {data.get('adresse')}")
                    if data.get("nif"):
                        extras.append(f"NIF: {data.get('nif')}")
                    if data.get("stat"):
                        extras.append(f"STAT: {data.get('stat')}")
                    part = name + (f" ({'; '.join(extras)})" if extras else "")
                    parts.append(part)
                draw_line(f"Transitaire(s) : {'; '.join(parts)} - facture : {self.facture_transitaire.text()}")
            else:
                draw_line(f"Transitaire(s) :  - facture : {self.facture_transitaire.text()}")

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
            draw_line(f"Remarques : {self.remarques.toPlainText()}")

            c.showPage()
            c.save()
            QMessageBox.information(self, "Succès", f"PDF généré : {file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))

    def on_transitaire_context_menu(self, pos):
        item = self.transitaire_list.itemAt(pos)
        if not item:
            return
        name = item.text()
        data = item.data(Qt.UserRole) or {}
        print(f"[ImportMaritimeForm.on_transitaire_context_menu] Classe=ImportMaritimeForm, méthode=on_transitaire_context_menu, transitaire={name}, data={data}")
        from PyQt5.QtWidgets import QMenu
        menu = QMenu()
        act_add = menu.addAction("Ajouter comme fournisseur")
        action = menu.exec_(self.transitaire_list.mapToGlobal(pos))
        if action == act_add:
            self._create_fournisseur_from_transitaire(name, data)

    def add_transitaire_as_fournisseur(self, item):
        # item can be QListWidgetItem
        name = item.text() if hasattr(item, "text") else None
        if not name:
            return
        data = item.data(Qt.UserRole) or {}
        print(f"[ImportMaritimeForm.add_transitaire_as_fournisseur] Classe=ImportMaritimeForm, double-clic transitaire -> créer fournisseur: {name}, data={data}")
        self._create_fournisseur_from_transitaire(name, data)

    def _create_fournisseur_from_transitaire(self, name: str, data: dict):
        adr = (data.get("adresse") or "").strip()
        if not adr:
            QMessageBox.warning(self, "Erreur", "Le transitaire n'a pas d'adresse enregistrée.")
            return
        reply = QMessageBox.question(self, "Confirmer", f"Créer le fournisseur '{name}' à partir du transitaire ?")
        if reply != QMessageBox.Yes:
            return
        try:
            FournisseurController.save(name.strip(), adr, parent=self)
            print(f"[ImportMaritimeForm._create_fournisseur_from_transitaire] Classe=ImportMaritimeForm, fournisseur créé/mis à jour depuis transitaire: {name!r}")
            QMessageBox.information(self, "Succès", f"Fournisseur '{name}' ajouté / mis à jour.")
            self.load_partners()
            idx = self.fournisseur_combo.findText(name.strip())
            if idx >= 0:
                self.fournisseur_combo.setCurrentIndex(idx)
                addr = self.fournisseur_combo.itemData(idx, role=Qt.UserRole) or ""
                self.adresse_fournisseur.setPlainText(addr)
        except Exception as exc:
            print(f"[ImportMaritimeForm._create_fournisseur_from_transitaire] Erreur création fournisseur depuis transitaire: {exc}")
            QMessageBox.warning(self, "Erreur", f"Impossible de créer fournisseur : {exc}")
        self.transitaire_list.itemDoubleClicked.connect(self.add_transitaire_as_fournisseur)

        # Charger données entreprise et partenaires, puis mettre à jour champs
        self.load_company_info()
        self.load_partners()
        self.update_fields(self.type_dossier.currentText())

    # (rest of implementation omitted for brevity; identical logic copied from Models/pdf_1.py,
    # with controller imports updated to call the controllers defined in the controllers package)

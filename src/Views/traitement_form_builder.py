"""
Dossier Traitement Form Builder
Constructeur d'interface pour le formulaire de traitement
Sépare la création des widgets de la logique
"""

from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QTextEdit, QPushButton, QGridLayout,
    QComboBox, QDateEdit, QListWidget, QListWidgetItem, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QCheckBox, QGroupBox, QVBoxLayout,
    QTabWidget, QHeaderView, QScrollArea, QFormLayout
)
from PyQt5.QtCore import QDate, Qt
import sys
import os

# Ajouter le chemin absolu du dossier 'src' au PYTHONPATH
sys.path.append('/home/skylove/Documents/Fetra/src')

# Modifier l'importation pour inclure le chemin relatif
from utils.translations import t
from utils.action_logger import connect


class DossierTraitementFormBuilder:
    """Constructeur des widgets et formulaires pour traitement de dossiers"""
    
    @staticmethod
    def create_tab_widget() -> QTabWidget:
        """Crée le widget de tabs principal"""
        tabs = QTabWidget()
        return tabs
    
    @staticmethod
    def create_general_info_widgets() -> dict:
        """Crée les widgets pour l'onglet Information Générale"""
        widgets = {}
        
        # Type de dossier
        widgets['type_dossier'] = QComboBox()
        widgets['type_dossier'].addItems([
            t("dossier_type_maritime", "Maritime"),
            t("dossier_type_aerien", "Aerien"),
        ])
        
        # Numéro dossier
        widgets['dossier_no'] = QLineEdit()
        widgets['dossier_no'].setPlaceholderText(t("placeholder_dossier_no", "Ex: IM-2026-001"))
        
        # Date ouverture
        widgets['dossier_ouvert_le'] = QDateEdit(calendarPopup=True)
        widgets['dossier_ouvert_le'].setDate(QDate.currentDate())
        widgets['dossier_ouvert_le'].setDisplayFormat("dd/MM/yyyy")
        
        # Traité par
        widgets['traité_par'] = QLineEdit()
        widgets['traité_par'].setPlaceholderText(t("placeholder_user", "Nom de l'utilisateur"))
        
        # Factures (plusieurs)
        widgets['facture_input'] = QLineEdit()
        widgets['facture_input'].setPlaceholderText("INV-2026-001")
        widgets['btn_add_facture'] = QPushButton("➕")
        widgets['btn_del_facture'] = QPushButton("❌")
        widgets['facture_list'] = QListWidget()
        
        widgets['montant_facture'] = QLineEdit()
        widgets['montant_facture'].setPlaceholderText("Ex: 15000.00")
        
        widgets['devise_facture'] = QComboBox()
        widgets['devise_facture'].addItems(["USD", "EUR", "MGA", "CNY"])
        widgets['devise_facture'].setCurrentText("USD")

        # Date facture
        widgets['date_facture'] = QDateEdit(calendarPopup=True)
        widgets['date_facture'].setDate(QDate.currentDate())
        widgets['date_facture'].setDisplayFormat("dd/MM/yyyy")
        
        # Partenaire
        widgets['fournisseur_combo'] = QComboBox()
        widgets['fournisseur_combo'].setEditable(True)
        widgets['fournisseur_combo'].lineEdit().setPlaceholderText(t("placeholder_search_supplier", "Rechercher ou ajouter fournisseur"))
        widgets['btn_add_fournisseur'] = QPushButton("➕")
        
        widgets['client_combo'] = QComboBox()
        widgets['client_combo'].setEditable(True)
        widgets['client_combo'].lineEdit().setPlaceholderText(t("placeholder_search_client", "Rechercher ou ajouter client"))
        widgets['btn_add_client'] = QPushButton("➕")
        
        # Localisation
        countries = [
            "Afghanistan", "Albania", "Algeria", "Andorra", "Angola", "Antigua and Barbuda", "Argentina", "Armenia", "Australia", "Austria", "Azerbaijan",
            "Bahamas", "Bahrain", "Bangladesh", "Barbados", "Belarus", "Belgium", "Belize", "Benin", "Bhutan", "Bolivia", "Bosnia and Herzegovina", "Botswana", "Brazil", "Brunei", "Bulgaria", "Burkina Faso", "Burundi",
            "Cabo Verde", "Cambodia", "Cameroon", "Canada", "Central African Republic", "Chad", "Chile", "China", "Colombia", "Comoros", "Congo", "Costa Rica", "Côte d'Ivoire", "Croatia", "Cuba", "Cyprus", "Czechia",
            "Democratic Republic of the Congo", "Denmark", "Djibouti", "Dominica", "Dominican Republic", "Ecuador", "Egypt", "El Salvador", "Equatorial Guinea", "Eritrea", "Estonia", "Eswatini", "Ethiopia",
            "Fiji", "Finland", "France", "Gabon", "Gambia", "Georgia", "Germany", "Ghana", "Greece", "Grenada", "Guatemala", "Guinea", "Guinea-Bissau", "Guyana",
            "Haiti", "Honduras", "Hungary", "Iceland", "India", "Indonesia", "Iran", "Iraq", "Ireland", "Israel", "Italy",
            "Jamaica", "Japan", "Jordan", "Kazakhstan", "Kenya", "Kiribati", "Kosovo", "Kuwait", "Kyrgyzstan",
            "Laos", "Latvia", "Lebanon", "Lesotho", "Liberia", "Libya", "Liechtenstein", "Lithuania", "Luxembourg",
            "Madagascar", "Malawi", "Malaysia", "Maldives", "Mali", "Malta", "Marshall Islands", "Mauritania", "Mauritius", "Mexico", "Micronesia", "Moldova", "Monaco", "Mongolia", "Montenegro", "Morocco", "Mozambique",
            "Myanmar", "Namibia", "Nauru", "Nepal", "Netherlands", "New Zealand", "Nicaragua", "Niger", "Nigeria", "North Korea", "North Macedonia", "Norway",
            "Oman", "Pakistan", "Palau", "Panama", "Papua New Guinea", "Paraguay", "Peru", "Philippines", "Poland", "Portugal",
            "Qatar", "Romania", "Russia", "Rwanda", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Samoa", "San Marino", "Sao Tome and Principe", "Saudi Arabia", "Senegal", "Serbia", "Seychelles", "Sierra Leone", "Singapore", "Slovakia", "Slovenia", "Solomon Islands", "Somalia", "South Africa", "South Korea", "South Sudan", "Spain", "Sri Lanka", "Sudan", "Suriname", "Sweden", "Switzerland", "Syria",
            "Taiwan", "Tajikistan", "Tanzania", "Thailand", "Timor-Leste", "Togo", "Tonga", "Trinidad and Tobago", "Tunisia", "Turkey", "Turkmenistan", "Tuvalu",
            "Uganda", "Ukraine", "United Arab Emirates", "United Kingdom", "United States", "Uruguay", "Uzbekistan",
            "Vanuatu", "Vatican City", "Venezuela", "Vietnam",
            "Yemen", "Zambia", "Zimbabwe"
        ]
        widgets['pays_provenance'] = QComboBox()
        widgets['pays_provenance'].addItems(countries)
        widgets['pays_provenance'].setEditable(True)
        widgets['pays_provenance'].setInsertPolicy(QComboBox.NoInsert)
        
        widgets['pays_destination'] = QComboBox()
        widgets['pays_destination'].addItems(countries)
        widgets['pays_destination'].setEditable(True)
        widgets['pays_destination'].setInsertPolicy(QComboBox.NoInsert)
        
        widgets['port_load'] = QLineEdit()
        
        return widgets
    
    @staticmethod
    def create_transport_widgets() -> dict:
        """Crée les widgets pour l'onglet Transport"""
        widgets = {}
        
        # Navigation
        widgets['navire'] = QLineEdit()
        widgets['navire'].setPlaceholderText("Ex: CMA CGM")
        
        widgets['avion'] = QLineEdit()
        widgets['avion'].setPlaceholderText("Ex: Emirates Cargo")
        
        # Voyage
        widgets['voyage'] = QLineEdit()
        widgets['voyage'].setPlaceholderText("Ex: VOYAGE-001")
        
        # Références
        widgets['bl_ref'] = QLineEdit()
        widgets['bl_ref'].setPlaceholderText("Bill of Lading")
        
        # Poids et conteneurs
        widgets['n_bsc'] = QLineEdit()
        widgets['n_pkgs'] = QLineEdit()
        widgets['n_conteneur'] = QLineEdit()
        widgets['n_plomb'] = QLineEdit()
        
        widgets['poids_net'] = QLineEdit()
        widgets['poids_net'].setPlaceholderText("Ex: 12500.00")
        
        widgets['unite_poids'] = QComboBox()
        widgets['unite_poids'].addItems(["kg", "t", "lb"])
        widgets['unite_poids'].setCurrentText("kg")
        
        # Dates
        widgets['eta_departure'] = QDateEdit(calendarPopup=True)
        widgets['eta_departure'].setDate(QDate.currentDate())
        widgets['eta_departure'].setDisplayFormat("dd/MM/yyyy")
        
        widgets['eta_arrival_tm'] = QDateEdit(calendarPopup=True)
        widgets['eta_arrival_tm'].setDate(QDate.currentDate())
        widgets['eta_arrival_tm'].setDisplayFormat("dd/MM/yyyy")
        
        return widgets
    
    @staticmethod
    def create_marchandises_table() -> QTableWidget:
        """Crée le tableau des marchandises"""
        from PyQt5.QtWidgets import QTableWidget, QHeaderView
        from PyQt5.QtCore import Qt
        
        table = QTableWidget()
        table.setColumnCount(8)  # Ajout d'une colonne pour le checkbox
        table.setHorizontalHeaderLabels([
            t("label_num", "Num"),
            t("label_designation", "Désignation"),
            t("label_nomenclature", "Nomenclature"),
            t("label_quantite", "Quantité"),
            t("label_unite", "Unité"),
            t("label_prix_unitaire", "Prix Unit."),
            t("label_total_usd", "Total"),
            t("label_annex6", "Ajouter dans l'Annexe 6"),
        ])
        
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        # La dernière colonne (checkbox) peut être plus petite
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)
        
        return table
    
    @staticmethod
    def create_transitaire_widgets() -> dict:
        """Crée les widgets pour l'onglet Transitaires"""
        widgets = {}
        
        widgets['transitaire_input'] = QLineEdit()
        widgets['transitaire_input'].setPlaceholderText(t("placeholder_transitaire", "Nom du transitaire"))
        
        widgets['btn_add_transitaire'] = QPushButton(t("button_add", "Ajouter"))
        
        widgets['list_transitaires'] = QListWidget()
        
        # Adresse fournisseur/partner
        widgets['adresse_fournisseur'] = QTextEdit()
        widgets['adresse_fournisseur'].setPlaceholderText(t("placeholder_address", "Adresse du partenaire"))
        
        return widgets
    
    @staticmethod
    def create_autres_widgets() -> dict:
        """Crée les widgets pour l'onglet Autres"""
        widgets = {}
        
        # Documents
        widgets['date_im8'] = QDateEdit(calendarPopup=True)
        widgets['date_im8'].setDate(QDate.currentDate())
        widgets['date_im8'].setDisplayFormat("dd/MM/yyyy")
        
        widgets['im8'] = QLineEdit()
        
        widgets['date_im5'] = QDateEdit(calendarPopup=True)
        widgets['date_im5'].setDate(QDate.currentDate())
        widgets['date_im5'].setDisplayFormat("dd/MM/yyyy")
        
        widgets['im5'] = QLineEdit()
        
        # Valeur marchandise
        widgets['valeur_marchandise'] = QLineEdit()
        widgets['valeur_marchandise'].setPlaceholderText("Ex: 15000.00")
        
        widgets['devise_valeur'] = QComboBox()
        widgets['devise_valeur'].addItems(["USD", "EUR", "MGA", "CNY"])
        widgets['devise_valeur'].setCurrentText("USD")
        
        # Facture transitaire
        widgets['facture_transitaire'] = QLineEdit()
        widgets['facture_transitaire'].setPlaceholderText("Numéro de facture")
        
        # Remarques
        widgets['remarques'] = QTextEdit()
        widgets['remarques'].setPlaceholderText(t("placeholder_remarks", "Remarques et notes"))
        
        # Services
        widgets['services_group'] = QGroupBox(t("label_services", "Services"))
        services_layout = QVBoxLayout()
        
        services = [
            ("service_customs", "Dédouanement"),
            ("service_bad", "Obtention du Bon A Délivrer (BAD)"),
            ("service_warehousing", "Empotage"),
            ("service_exemption", "Demande de franchise"),
            ("service_declaration", "Déclaration"),
            ("service_other", "Autres"),
        ]
        
        widgets['services'] = {}
        for service_id, service_name in services:
            checkbox = QCheckBox(t(service_id, service_name))
            widgets['services'][service_id] = checkbox
            services_layout.addWidget(checkbox)
            # Ajouter un champ texte pour "Autres" si nécessaire
            if service_id == "service_other":
                service_other_input = QLineEdit()
                service_other_input.setPlaceholderText(t("service_specify", "Préciser..."))
                widgets['service_other_input'] = service_other_input
                services_layout.addWidget(service_other_input)
        
        widgets['services_group'].setLayout(services_layout)
        
        # Documents joints
        widgets['documents_group'] = QGroupBox(t("label_documents_joints", "DOCUMENTS JOINTS"))
        documents_layout = QVBoxLayout()
        
        documents = [
            ("doc_annex6", "ANNEXE 6"),
            ("doc_annex2", "ANNEXE II"),
            ("doc_certificate_origin", "CERTIFICAT D'ORIGINE"),
            ("doc_dau", "D.A.U"),
            ("doc_domiciliation", "DOMICILIATION"),
            ("doc_invoice", "FACTURE"),
            ("doc_product_sheet", "FICHE DE PRODUIT"),
            ("doc_packing_list", "LISTE DE COLISAGE"),
            ("doc_template_vgm", "TEMPLATE VGM"),
        ]
        
        widgets['documents'] = {}
        for doc_id, doc_name in documents:
            checkbox = QCheckBox(t(doc_id, doc_name))
            widgets['documents'][doc_id] = checkbox
            documents_layout.addWidget(checkbox)
        
        widgets['documents_group'].setLayout(documents_layout)
        
        return widgets
    
    @staticmethod
    def create_action_buttons() -> dict:
        """Crée les boutons d'action"""
        buttons = {}
        
        buttons['save_dossier'] = QPushButton(t("button_save_dossier", "Enregistrer Dossier"))
        buttons['save_dossier'].setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        
        buttons['generate_documents'] = QPushButton(t("button_generate_docs", "Générer Documents"))
        buttons['generate_documents'].setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        
        buttons['cancel'] = QPushButton(t("button_cancel", "Annuler"))
        buttons['cancel'].setStyleSheet("background-color: #f44336; color: white; font-weight: bold; padding: 10px;")
        
        return buttons

class Marchandise:
    def __init__(self, designation, nomenclature, quantite, unite, prix_unitaire, prix_total, devise):
        # Vérifications des types
        if not isinstance(designation, str):
            raise ValueError("La désignation doit être un texte.")
        if not isinstance(nomenclature, (str, int)):
            raise ValueError("La nomenclature doit être un texte ou un nombre.")
        if not isinstance(quantite, int):
            raise ValueError("La quantité doit être un nombre entier.")
        if not isinstance(unite, str):
            raise ValueError("L'unité doit être un texte.")
        if not isinstance(prix_unitaire, (int, float)):
            raise ValueError("Le prix unitaire doit être un nombre.")
        if not isinstance(prix_total, (int, float)):
            raise ValueError("Le prix total doit être un nombre.")
        if not isinstance(devise, str):
            raise ValueError("La devise doit être un texte.")

        # Initialisation des attributs
        self.designation = designation
        self.nomenclature = nomenclature
        self.quantite = quantite
        self.unite = unite
        self.prix_unitaire = prix_unitaire
        self.prix_total = prix_total
        self.devise = devise

    def __repr__(self):
        return (
            f"Marchandise(designation={self.designation}, nomenclature={self.nomenclature}, "
            f"quantite={self.quantite}, unite={self.unite}, prix_unitaire={self.prix_unitaire}, "
            f"prix_total={self.prix_total}, devise={self.devise})"
        )

# Exemple d'utilisation
try:
    marchandise_exemple = Marchandise(
        designation="Electric Water Boiler",
        nomenclature=851610,
        quantite=1,
        unite="PCS",
        prix_unitaire=204.8,
        prix_total=204.8,
        devise="USD"
    )
    print(marchandise_exemple)
except ValueError as e:
    print(f"Erreur : {e}")

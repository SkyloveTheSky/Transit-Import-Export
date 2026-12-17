"""
Formulaire pour Importation Maritime (IM)
Préfixe des colonnes: im_
"""

from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QMessageBox,
    QPushButton, QTabWidget, QScrollArea, QFormLayout, QHeaderView, QCheckBox, QComboBox, QDateEdit,
    QTableWidget, QTableWidgetItem, QLineEdit, QListWidget, QListWidgetItem, QDialog, QDialogButtonBox,
    QGroupBox, QTextEdit, QCompleter, QStackedWidget
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate, QSize
from PyQt5.QtGui import QFont
from datetime import datetime
from typing import Optional, Dict
import os
import sys
import inspect
import json

# Ajouter le chemin du dossier 'src' au PYTHONPATH
current_dir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
src_path = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.append(src_path)

from utils.translations import t
from utils.action_logger import connect
from utils.dossier_pdf_generator import DossierPDFGenerator

from controllers.fournisseur_controller import FournisseurController
from controllers.transitaire_controller import TransitaireController
from Views.traitement_form_builder import DossierTraitementFormBuilder


class ImportationMaritimeForm(QWidget):
    """
    Formulaire pour Importation Maritime (IM)
    Préfixe des colonnes: im_
    """
    
    # Signaux
    dossier_saved = pyqtSignal(dict)
    documents_generated = pyqtSignal(dict)
    
    def __init__(self, user_data=None):
        """
        Args:
            user_data: Données utilisateur
        """
        super().__init__()
        self.setWindowTitle("📥 Importation Maritime")
        self.user_data = user_data or {}
        self.prefix = "im_"
        self.table_name = "import_maritime"
        self.form_title = "📥 Importation Maritime"
        
        # Initialiser l'UI
        self._init_ui()
        self._load_partners_data()
        
        # Connecter les événements
        self._connect_signals()
    
    def _init_ui(self):
        """Initialise l'interface utilisateur"""
        
        # Layout principal
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Header avec le titre
        header_layout = QHBoxLayout()
        title_label = QLabel(self.form_title)
        title_font = QFont()
        title_font.setPointSize(13)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2196F3;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        main_layout.addLayout(header_layout)
        
        # Separator
        separator = QLabel("_" * 80)
        main_layout.addWidget(separator)
        
        # Créer les tabs
        builder = DossierTraitementFormBuilder()
        self.tabs = builder.create_tab_widget()
        
        # Onglet 1: Information Générale
        self._create_tab_general(builder)
        
        # Onglet 2: Transport
        self._create_tab_transport(builder)
        
        # Onglet 3: Marchandises
        self._create_tab_marchandises(builder)
        
        # Onglet 4: Transitaires & Services
        self._create_tab_transitaires(builder)
        
        # Onglet 5: Autres
        self._create_tab_autres(builder)
        
        # Ajouter les tabs au layout
        main_layout.addWidget(self.tabs)
        
        # Boutons d'action
        self._create_action_buttons(builder, main_layout)
    
    def _create_tab_general(self, builder):
        """Crée l'onglet Information Générale"""
        widgets = builder.create_general_info_widgets()
        self.general_widgets = widgets
        
        scroll = QScrollArea()
        content = QWidget()
        layout = QFormLayout(content)
        
        layout.addRow(t("label_dossier_no", "Numéro Dossier *"), widgets['dossier_no'])
        layout.addRow(t("label_date_open", "Date Ouverture"), widgets['dossier_ouvert_le'])
        layout.addRow(t("label_user", "Traité par *"), widgets['traité_par'])
        # Factures (multiples)
        facture_widget = QWidget()
        facture_vlayout = QVBoxLayout(facture_widget)
        top_layout = QHBoxLayout()
        top_layout.addWidget(widgets['facture_input'])
        top_layout.addWidget(widgets['btn_add_facture'])
        top_layout.addWidget(widgets['btn_del_facture'])
        facture_vlayout.addLayout(top_layout)
        facture_vlayout.addWidget(widgets['facture_list'])
        layout.addRow(t("label_invoice", "N° Facture"), facture_widget)
        
        # Date de la facture (sélecteur de date)
        date_layout = QHBoxLayout()
        date_layout.addWidget(widgets['date_facture'])
        layout.addRow(t("label_date_invoice", "Date Facture"), date_layout)
        
        # Fournisseur avec liste sélectionnable
        layout.addRow(QLabel(""))  # Séparateur
        layout.addRow(QLabel(t("label_supplier", "Fournisseur")))
        
        # Créer un widget avec recherche + liste + bouton ajouter
        supplier_widget = QWidget()
        supplier_vlayout = QVBoxLayout(supplier_widget)
        supplier_vlayout.setContentsMargins(0, 0, 0, 0)
        
        # Barre de recherche
        supplier_search_layout = QHBoxLayout()
        supplier_search_layout.setContentsMargins(0, 0, 0, 0)
        supplier_search = QLineEdit()
        supplier_search.setPlaceholderText("Rechercher fournisseur...")
        supplier_search_layout.addWidget(supplier_search)
        btn_add_supplier = QPushButton("➕ Ajouter")
        btn_add_supplier.setMaximumWidth(100)
        supplier_search_layout.addWidget(btn_add_supplier)
        supplier_vlayout.addLayout(supplier_search_layout)
        
        # Liste de sélection
        supplier_list = QListWidget()
        supplier_list.setSelectionMode(QListWidget.SingleSelection)
        supplier_list.setMaximumHeight(80)
        supplier_vlayout.addWidget(supplier_list)
        
        layout.addRow(supplier_widget)
        
        # Stocker les références pour les utiliser plus tard
        self.supplier_search = supplier_search
        self.supplier_list = supplier_list
        self.btn_add_supplier_new = btn_add_supplier
        widgets['supplier_list'] = supplier_list
        widgets['supplier_search'] = supplier_search
        widgets['btn_add_fournisseur'] = btn_add_supplier
        
        # Localisation
        layout.addRow(QLabel(""))  # Séparateur
        layout.addRow(t("label_origin", "Pays Provenance"), widgets['pays_provenance'])
        layout.addRow(t("label_destination", "Pays Destination"), widgets['pays_destination'])
        layout.addRow(t("label_port_load", "Port Chargement"), widgets['port_load'])
        
        scroll.setWidget(content)
        scroll.setWidgetResizable(True)
        self.tabs.addTab(scroll, t("tab_general", "Général"))
    
    def _create_tab_transport(self, builder):
        """Crée l'onglet Transport"""
        widgets = builder.create_transport_widgets()
        self.transport_widgets = widgets
        
        scroll = QScrollArea()
        content = QWidget()
        layout = QFormLayout(content)
        
        layout.addRow(t("label_vessel", "Navire"), widgets['navire'])
        layout.addRow(t("label_voyage", "Voyage"), widgets['voyage'])
        layout.addRow(t("label_bl", "Référence BL"), widgets['bl_ref'])
        
        layout.addRow(QLabel(""))  # Séparateur
        layout.addRow(t("label_bsc", "BSC"), widgets['n_bsc'])
        # Conteneurs : table permettant d'ajouter plusieurs conteneurs
        containers_label = QLabel(t("label_containers", "Conteneurs"))
        layout.addRow(containers_label)
        # Colonnes : Numéro conteneur, Numéro Plombs, Quantite, Poids Brut, Volume
        self.containers_table = QTableWidget(0, 5)
        self.containers_table.setHorizontalHeaderLabels([
            t("col_cont_num", "N° Conteneur"),
            t("col_cont_num_plomb", "N° Plombs"),
            t("col_cont_quantite", "Quantite"),
            t("col_cont_poids", "Poids Brut"),
            t("col_cont_volume", "Volume")
        ])
        self.containers_table.horizontalHeader().setStretchLastSection(True)
        self.containers_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.containers_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.containers_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.containers_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.containers_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        # Boutons pour ajouter/supprimer des conteneurs
        btn_cont_layout = QHBoxLayout()
        self.btn_add_container = QPushButton("➕ " + t("button_add_container", "Ajouter Conteneur"))
        self.btn_del_container = QPushButton("❌ " + t("button_delete_container", "Supprimer Conteneur"))
        btn_cont_layout.addWidget(self.btn_add_container)
        btn_cont_layout.addWidget(self.btn_del_container)
        layout.addRow(self.containers_table)
        layout.addRow(btn_cont_layout)
        
        layout.addRow(QLabel(""))  # Séparateur
        layout.addRow(t("label_eta_depart", "Date Départ"), widgets['eta_departure'])
        layout.addRow(t("label_eta_arrival", "Date Arrivée"), widgets['eta_arrival_tm'])
        
        scroll.setWidget(content)
        scroll.setWidgetResizable(True)
        self.tabs.addTab(scroll, t("tab_transport", "Transport"))
    
    def _create_tab_marchandises(self, builder):
        """Crée l'onglet Marchandises"""
        scroll = QScrollArea()
        content = QWidget()
        layout = QVBoxLayout(content)
        
        # Choix facture + régime (permet d'ajouter plusieurs régimes)
        top_controls = QWidget()
        top_layout = QHBoxLayout(top_controls)
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.addWidget(QLabel(t("label_select_invoice", "N° Facture")))
        self.facture_select_for_march = QComboBox()
        top_layout.addWidget(self.facture_select_for_march)
        top_layout.addWidget(QLabel(t("label_regime", "Régime")))
        self.regime_select = QComboBox()
        self.regime_select.addItems(["IM59", "IM56", "IM4"])
        top_layout.addWidget(self.regime_select)
        self.btn_add_regime = QPushButton("➕ " + t("button_add_regime", "Ajouter Régime"))
        top_layout.addWidget(self.btn_add_regime)
        layout.addWidget(top_controls)
        
        # Zone qui contiendra les régimes ajoutés (chaque régime = table de marchandises + facture)
        self.regimes_area = QScrollArea()
        self.regimes_area.setWidgetResizable(True)
        self._regimes_container = QWidget()
        self._regimes_layout = QVBoxLayout(self._regimes_container)
        self._regimes_layout.setContentsMargins(0, 0, 0, 0)
        self._regimes_layout.setSpacing(8)
        self.regimes_area.setWidget(self._regimes_container)
        layout.addWidget(self.regimes_area)
        # Liste interne pour suivre les régimes
        self.regimes = []
        
        # Connexions spécifiques
        connect(self.btn_add_regime.clicked, self._on_add_regime)
        
        scroll.setWidget(content)
        scroll.setWidgetResizable(True)
        self.tabs.addTab(scroll, t("tab_goods", "Marchandises"))
    
    def _create_tab_transitaires(self, builder):
        """Crée l'onglet Transitaires & Services"""
        scroll = QScrollArea()
        content = QWidget()
        layout = QGridLayout(content)
        layout.setSpacing(10)
        
        row = 0
        
        # ===== Transitaires =====
        layout.addWidget(QLabel("Transitaires"), row, 0)
        h_t = QHBoxLayout()
        left_v = QVBoxLayout()
        left_v.addWidget(QLabel("Rechercher:"))
        self.transitaire_search = QLineEdit()
        self.transitaire_search.setPlaceholderText("Rechercher transitaires")
        left_v.addWidget(self.transitaire_search)
        left_v.addWidget(QLabel("Sélectionner (Ctrl+clic pour multiple):"))
        self.transitaire_list = QListWidget()
        self.transitaire_list.setSelectionMode(QListWidget.MultiSelection)
        left_v.addWidget(self.transitaire_list)
        h_t.addLayout(left_v)
        self.btn_add_transitaire = QPushButton("➕")
        h_t.addWidget(self.btn_add_transitaire)
        layout.addLayout(h_t, row, 1, 3, 1)
        
        layout.addWidget(QLabel("# Facture Transitaire"), row, 2)
        self.facture_transitaire = QLineEdit()
        layout.addWidget(self.facture_transitaire, row, 3)
        row += 3
        
        # ===== Services Transitaire =====
        services_group = QGroupBox("Services Transitaire")
        services_layout = QVBoxLayout()
        
        self.service_dedouanement = QCheckBox("Dédouanement")
        self.service_dedouanement.setChecked(True)
        self.service_bad = QCheckBox("Obtention du Bon A Délivrer (BAD)")
        self.service_bad.setChecked(True)
        self.service_depotage = QCheckBox("Dépotage")
        self.service_franchise = QCheckBox("Demande de franchise")
        self.service_declaration = QCheckBox("Déclaration")
        self.service_autres = QCheckBox("Autres")
        self.service_autres_details = QLineEdit()
        self.service_autres_details.setPlaceholderText("Préciser...")
        self.service_autres_details.setEnabled(False)
        connect(self.service_autres.toggled, lambda checked: self.service_autres_details.setEnabled(checked))
        
        services_layout.addWidget(self.service_dedouanement)
        services_layout.addWidget(self.service_bad)
        services_layout.addWidget(self.service_depotage)
        services_layout.addWidget(self.service_franchise)
        services_layout.addWidget(self.service_declaration)
        services_h = QHBoxLayout()
        services_h.addWidget(self.service_autres)
        services_h.addWidget(self.service_autres_details)
        services_layout.addLayout(services_h)
        services_group.setLayout(services_layout)
        
        layout.addWidget(services_group, row, 0, 2, 4)
        row += 2
        
        scroll.setWidget(content)
        scroll.setWidgetResizable(True)
        self.tabs.addTab(scroll, t("tab_transitaires", "Transitaires & Services"))
    
    def _create_tab_autres(self, builder):
        """Crée l'onglet Autres"""
        widgets = builder.create_autres_widgets()
        self.autres_widgets = widgets
        
        scroll = QScrollArea()
        content = QWidget()
        layout = QFormLayout(content)
        
        layout.addRow(t("label_im8", "IM8 #"), widgets['im8'])
        layout.addRow(t("label_date_im8", "Date IM8"), widgets['date_im8'])
        layout.addRow(t("label_im5", "IM5 #"), widgets['im5'])
        layout.addRow(t("label_date_im5", "Date IM5"), widgets['date_im5'])
        layout.addRow(QLabel(""))
        layout.addRow(t("label_etd", "ETD"), widgets.get('etd'))
        layout.addRow(t("label_eta_tnr", "ETA TNR"), widgets.get('eta_tnr'))
        layout.addRow(t("label_eta_tmm", "ETA TMM"), widgets.get('eta_tmm'))
        layout.addRow(t("label_eta_factory", "ETA Factory"), widgets.get('eta_factory'))
        layout.addRow(QLabel(""))
        layout.addRow(t("label_valeur_marchandise", "Valeur Marchandise"), widgets['valeur_marchandise'])
        layout.addRow(t("label_devise_valeur", "Devise"), widgets['devise_valeur'])
        layout.addRow(QLabel(""))
        
        # Documents joints
        docs_group = QGroupBox(t("label_documents_joints", "Documents Joints"))
        docs_layout = QVBoxLayout()
        
        self.doc_facture = QCheckBox("Facture")
        self.doc_liste_colisage = QCheckBox("Liste de colisage")
        self.doc_annexe_1 = QCheckBox("Annexe 1")
        self.doc_annexe_6 = QCheckBox("Annexe 6")
        self.doc_attestation = QCheckBox("Attestation")
        self.doc_bsc = QCheckBox("BSC")
        self.doc_bl = QCheckBox("B/L")
        
        docs_layout.addWidget(self.doc_facture)
        docs_layout.addWidget(self.doc_liste_colisage)
        docs_layout.addWidget(self.doc_annexe_1)
        docs_layout.addWidget(self.doc_annexe_6)
        docs_layout.addWidget(self.doc_attestation)
        docs_layout.addWidget(self.doc_bsc)
        docs_layout.addWidget(self.doc_bl)
        docs_group.setLayout(docs_layout)
        layout.addRow(docs_group)
        
        layout.addRow(QLabel(""))
        layout.addRow(t("label_remarques", "Remarques"), widgets['remarques'])
        
        scroll.setWidget(content)
        scroll.setWidgetResizable(True)
        self.tabs.addTab(scroll, t("tab_autres", "Autres"))
    
    def _create_action_buttons(self, builder, main_layout):
        """Crée les boutons d'action"""
        btn_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("💾 Sauvegarder")
        self.btn_save.setMinimumHeight(35)
        connect(self.btn_save.clicked, self._on_save_dossier)
        btn_layout.addWidget(self.btn_save)
        
        self.btn_generate = QPushButton("📄 Générer Documents")
        self.btn_generate.setMinimumHeight(35)
        connect(self.btn_generate.clicked, self._on_generate_documents)
        btn_layout.addWidget(self.btn_generate)
        
        btn_layout.addStretch()
        
        btn_layout.addWidget(QPushButton("Annuler"))
        
        main_layout.addLayout(btn_layout)
    
    def _connect_signals(self):
        """Connecte les signaux aux slots"""
        
        # Type de dossier change
        connect(self.general_widgets['type_dossier'].currentTextChanged,
               self._on_type_dossier_changed)
        
        # Partenaires - Fournisseur
        connect(self.btn_add_supplier_new.clicked, self._on_add_fournisseur)
        connect(self.supplier_search.textChanged, self._filter_fournisseurs)
        
        # Factures
        connect(self.general_widgets['btn_add_facture'].clicked, self._on_add_facture)
        connect(self.general_widgets['btn_del_facture'].clicked, self._on_delete_facture)
        
        # Transitaires
        connect(self.btn_add_transitaire.clicked, self._on_add_transitaire)
        connect(self.transitaire_search.textChanged, self._filter_transitaires)
        connect(self.transitaire_search.returnPressed, self._on_transitaire_entered)
        
        # Conteneurs
        connect(self.btn_add_container.clicked, self._on_add_container)
        connect(self.btn_del_container.clicked, self._on_delete_container)
        
        # Marchandises (gestion par régimes)
        connect(self.btn_add_regime.clicked, self._on_add_regime)

    
    
    def _on_type_dossier_changed(self, text):
        """Appelé quand le type de dossier change"""
        pass
    
    def _load_partners_data(self):
        """Charge les données des partenaires"""
        try:
            # Fournisseurs
            self.supplier_list.clear()
            self.all_suppliers = {}
            fournisseurs = FournisseurController.get_all(parent=self)
            if fournisseurs:
                for fournisseur in fournisseurs:
                    nom = fournisseur[0]
                    nom_str = str(nom)
                    self.all_suppliers[nom_str] = fournisseur
                    item = QListWidgetItem(nom_str)
                    self.supplier_list.addItem(item)
            
            # Transitaires
            self.transitaire_list.clear()
            self.all_transitaires = {}
            transitaires = TransitaireController.get_all(parent=self)
            if transitaires:
                for nom, adresse, nif, stat in transitaires:
                    nom_str = str(nom)
                    self.all_transitaires[nom_str] = {'adresse': adresse, 'nif': nif, 'stat': stat}
                    item = QListWidgetItem(nom_str)
                    item.setData(Qt.UserRole, {'adresse': adresse, 'nif': nif, 'stat': stat})
                    self.transitaire_list.addItem(item)
        except Exception as e:
            print(f"Erreur chargement partenaires: {e}")
    
    def _filter_fournisseurs(self, text):
        """Filtre la liste des fournisseurs"""
        for i in range(self.supplier_list.count()):
            item = self.supplier_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())
    
    def _on_add_fournisseur(self):
        """Ajoute un fournisseur"""
        from Views.add_fournisseur import Fournisseur as FournisseurForm
        dialog = FournisseurForm(parent=self)
        if dialog.exec_() == dialog.Accepted:
            self._load_partners_data()

    
    def _on_add_facture(self):
        """Ajoute une facture à la liste"""
        text = self.general_widgets['facture_input'].text().strip()
        if not text:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer un numéro de facture")
            return
        
        self.general_widgets['facture_list'].addItem(text)
        self.general_widgets['facture_input'].clear()
        
        # Ajouter aussi à la combobox pour les régimes
        if hasattr(self, 'facture_select_for_march'):
            self.facture_select_for_march.addItem(text)
    
    def _on_delete_facture(self):
        """Supprime la facture sélectionnée"""
        current = self.general_widgets['facture_list'].currentRow()
        if current >= 0:
            item = self.general_widgets['facture_list'].takeItem(current)
            
            # Supprimer aussi de la combobox
            if hasattr(self, 'facture_select_for_march'):
                idx = self.facture_select_for_march.findText(item.text())
                if idx >= 0:
                    self.facture_select_for_march.removeItem(idx)
    
    def _on_add_transitaire(self):
        """Ajoute les transitaires sélectionnés"""
        from Views.Add_transitaire import Transitaire as TransitaireForm
        dialog = TransitaireForm(parent=self)
        if dialog.exec_() == dialog.Accepted:
            self._load_partners_data()
    
    def _filter_transitaires(self, text):
        """Filtre la liste des transitaires"""
        for i in range(self.transitaire_list.count()):
            item = self.transitaire_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())
    
    def _on_transitaire_entered(self):
        """Transitaire entré au clavier"""
        pass
    
    def _on_add_container(self):
        """Ajoute un conteneur (nouvelle ligne)"""
        row = self.containers_table.rowCount()
        self.containers_table.insertRow(row)
        
        qle_number_container = QLineEdit()
        qle_number_container.setPlaceholderText("N° Conteneur")
        qle_number_plomb = QLineEdit()
        qle_number_plomb.setPlaceholderText("N° Plomb")
        qle_qte = QLineEdit()
        qle_qte.setPlaceholderText("Quantité")
        qle_poids = QLineEdit()
        qle_poids.setPlaceholderText("Poids Brut")
        qle_vol = QLineEdit()
        qle_vol.setPlaceholderText("Volume")
        
        self.containers_table.setCellWidget(row, 0, qle_number_container)
        self.containers_table.setCellWidget(row, 1, qle_number_plomb)
        self.containers_table.setCellWidget(row, 2, qle_qte)
        self.containers_table.setCellWidget(row, 3, qle_poids)
        self.containers_table.setCellWidget(row, 4, qle_vol)
        self.containers_table.setRowHeight(row, qle_qte.sizeHint().height() + 6)
    
    def _on_delete_container(self):
        """Supprime la ligne sélectionnée dans le tableau conteneurs"""
        current_row = self.containers_table.currentRow()
        if current_row >= 0:
            self.containers_table.removeRow(current_row)
    
    def _on_add_regime(self):
        """Crée un nouveau régime"""
        facture = self.facture_select_for_march.currentText() if self.facture_select_for_march.count() > 0 else None
        regime_code = self.regime_select.currentText() if hasattr(self, 'regime_select') else None
        
        if not regime_code:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un régime")
            return
        
        regime_widget = QWidget()
        regime_layout = QVBoxLayout(regime_widget)
        header_layout = QHBoxLayout()
        header_label = QLabel(f"{regime_code} - {facture if facture else ''}")
        header_layout.addWidget(header_label)
        btn_remove = QPushButton("❌ Supprimer")
        header_layout.addWidget(btn_remove)
        regime_layout.addLayout(header_layout)
        
        regime_table = DossierTraitementFormBuilder.create_marchandises_table()
        regime_layout.addWidget(regime_table)
        
        rbtn_layout = QHBoxLayout()
        rbtn_add = QPushButton("➕ Ajouter Ligne")
        rbtn_del = QPushButton("❌ Supprimer Ligne")
        rbtn_layout.addWidget(rbtn_add)
        rbtn_layout.addWidget(rbtn_del)
        regime_layout.addLayout(rbtn_layout)
        
        def _add_line_to_regime():
            row = regime_table.rowCount()
            regime_table.insertRow(row)
            regime_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        
        def _del_line_from_regime():
            curr = regime_table.currentRow()
            if curr >= 0:
                regime_table.removeRow(curr)
        
        def _remove_regime():
            for r in list(self.regimes):
                if r.get('widget') is regime_widget:
                    self._regimes_layout.removeWidget(regime_widget)
                    regime_widget.setParent(None)
                    self.regimes.remove(r)
                    break
        
        rbtn_add.clicked.connect(_add_line_to_regime)
        rbtn_del.clicked.connect(_del_line_from_regime)
        btn_remove.clicked.connect(_remove_regime)
        
        self._regimes_layout.addWidget(regime_widget)
        self.regimes.append({
            'code': regime_code,
            'facture': facture,
            'widget': regime_widget,
            'table': regime_table
        })
    
    def _collect_form_data(self) -> dict:
        """Collecte tous les données du formulaire avec le préfixe approprié"""
        def get_date_string(date_widget):
            try:
                if hasattr(date_widget, 'date'):
                    return date_widget.date().toString('dd/MM/yyyy')
                return ""
            except Exception:
                return ""
        
        # Collecte des données avec le préfixe
        data = {
            f'{self.prefix}dossier_no': self.general_widgets['dossier_no'].text(),
            f'{self.prefix}dossier_ouvert_le': get_date_string(self.general_widgets['dossier_ouvert_le']),
            f'{self.prefix}traite_par': self.general_widgets['traité_par'].text(),
            f'{self.prefix}partner_adresse': "",
            f'{self.prefix}facture_no': self.general_widgets['facture_list'].item(0).text() if self.general_widgets['facture_list'].count() > 0 else "",
            f'{self.prefix}montant_facture': self.general_widgets.get('montant_facture', QLineEdit()).text() if hasattr(self.general_widgets.get('montant_facture'), 'text') else "",
            f'{self.prefix}devise_facture': self.general_widgets['devise_facture'].currentText(),
            f'{self.prefix}date_facture': get_date_string(self.general_widgets.get('date_facture')),
            f'{self.prefix}navire': self.transport_widgets['navire'].text(),
            f'{self.prefix}voyage': self.transport_widgets['voyage'].text(),
            f'{self.prefix}bl_ref': self.transport_widgets['bl_ref'].text(),
            f'{self.prefix}port_load': self.general_widgets['port_load'].text(),
            f'{self.prefix}pays_provenance': self.general_widgets['pays_provenance'].currentText(),
            f'{self.prefix}pays_destination': self.general_widgets['pays_destination'].currentText(),
            f'{self.prefix}eta_departure': get_date_string(self.transport_widgets['eta_departure']),
            f'{self.prefix}eta_arrival_tm': get_date_string(self.transport_widgets['eta_arrival_tm']),
            f'{self.prefix}valeur_marchandise': self.autres_widgets['valeur_marchandise'].text(),
            f'{self.prefix}devise_valeur': self.autres_widgets['devise_valeur'].currentText(),
            f'{self.prefix}facture_transitaire': self.facture_transitaire.text(),
            f'{self.prefix}remarques': self.autres_widgets['remarques'].toPlainText(),
            f'{self.prefix}conteneurs_json': json.dumps(self._collect_conteneurs_data()),
            f'{self.prefix}services_json': json.dumps(self._collect_services_data()),
            f'{self.prefix}documents_json': json.dumps(self._collect_documents_data()),
            f'{self.prefix}transitaires_json': json.dumps(self._collect_transitaires_data()),
        }
        return data
    
    def _collect_conteneurs_data(self) -> list:
        """Collecte les données des conteneurs"""
        conteneurs = []
        for row in range(self.containers_table.rowCount()):
            def _get_text(col):
                widget = self.containers_table.cellWidget(row, col)
                if widget and isinstance(widget, QLineEdit):
                    return widget.text()
                item = self.containers_table.item(row, col)
                return item.text() if item else ""
            
            conteneurs.append({
                'numero_conteneur': _get_text(0),
                'numero_plomb': _get_text(1),
                'quantite': _get_text(2),
                'poids_brut': _get_text(3),
                'volume': _get_text(4)
            })
        return conteneurs
    
    def _collect_services_data(self) -> dict:
        """Collecte les données des services (checkboxes)"""
        return {
            "dedouanement": self.service_dedouanement.isChecked(),
            "bad": self.service_bad.isChecked(),
            "depotage": self.service_depotage.isChecked(),
            "franchise": self.service_franchise.isChecked(),
            "declaration": self.service_declaration.isChecked(),
            "autres": self.service_autres.isChecked(),
            "autres_details": self.service_autres_details.text()
        }
    
    def _collect_documents_data(self) -> dict:
        """Collecte les données des documents joints (checkboxes)"""
        return {
            "facture": self.doc_facture.isChecked(),
            "liste_colisage": self.doc_liste_colisage.isChecked(),
            "annexe_1": self.doc_annexe_1.isChecked(),
            "annexe_6": self.doc_annexe_6.isChecked(),
            "attestation": self.doc_attestation.isChecked(),
            "bsc": self.doc_bsc.isChecked(),
            "bl": self.doc_bl.isChecked()
        }
    
    def _collect_transitaires_data(self) -> list:
        """Collecte les transitaires sélectionnés"""
        transitaires = []
        for item in self.transitaire_list.selectedItems():
            transitaire_name = item.text()
            transitaire_data = item.data(Qt.UserRole) or {}
            transitaires.append({
                "nom": transitaire_name,
                "adresse": transitaire_data.get("adresse", ""),
                "nif": transitaire_data.get("nif", ""),
                "stat": transitaire_data.get("stat", "")
            })
        return transitaires
    
    def _on_save_dossier(self):
        """Sauvegarde le dossier dans la base commune."""
        from utils.dossier_save import save_collected_dossier
        ok, message = save_collected_dossier(self)
        if ok:
            QMessageBox.information(self, "Succès", message)
            self.dossier_saved.emit(self._collect_form_data())
        else:
            QMessageBox.warning(self, "Erreur", message)

    def _on_generate_documents(self):
        """Génère les documents PDF"""
        data = self._collect_form_data()
        
        # Dossier de sortie
        output_folder = os.path.join(os.path.expanduser("~"), "Nova-tion", "Documents")
        
        try:
            # Générer les documents
            results = DossierPDFGenerator.generate_all_documents(data, output_folder)
            
            QMessageBox.information(
                self,
                "Succès",
                f"Documents générés avec succès dans {output_folder}"
            )
            
            self.documents_generated.emit(results)
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de la génération: {e}")

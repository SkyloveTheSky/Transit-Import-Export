"""
Formulaire principal avec système d'onglets pour gérer plusieurs dossiers
Chaque onglet représente un dossier (Import/Export Maritime/Aérien)
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTabWidget, QLabel, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import os
import sys
import inspect

# Ajouter le chemin du dossier 'src' au PYTHONPATH
current_dir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
src_path = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.append(src_path)

from utils.translations import t
from utils.action_logger import connect


class TraitementMainWindow(QWidget):
    """
    Fenêtre principale avec système d'onglets pour gérer plusieurs dossiers
    Permet d'ajouter, supprimer et gérer plusieurs onglets de traitement
    """
    
    def __init__(self, user_data=None, family=None, read_only=False):
        super().__init__()
        self.user_data = user_data or {}
        self.family = family
        self.read_only = read_only
        self.tab_count = 0
        
        # Initialiser l'UI
        self._init_ui()
    
    def _init_ui(self):
        """Initialise l'interface utilisateur"""
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        titles = {"import": "Import", "export": "Export"}
        title = QLabel(titles.get(self.family, "Dossiers import / export"))
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Bouton Ajouter nouveau dossier
        btn_new_dossier = QPushButton("Nouveau dossier")
        btn_new_dossier.setObjectName("Primary")
        btn_new_dossier.setVisible(not self.read_only)
        connect(btn_new_dossier.clicked, self._show_transport_choice)
        header_layout.addWidget(btn_new_dossier)
        
        main_layout.addLayout(header_layout)
        self.choice_row = self._build_transport_choice()
        self.choice_row.setVisible(False)
        main_layout.addWidget(self.choice_row)
        
        # Créer le QTabWidget
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self._on_tab_closed)
        main_layout.addWidget(self.tabs)
        
        # Boutons d'action en bas
        action_layout = QHBoxLayout()
        action_layout.addStretch()
        
        btn_save_all = QPushButton("Enregistrer")
        btn_save_all.setObjectName("Primary")
        btn_save_all.setVisible(not self.read_only)
        connect(btn_save_all.clicked, self._on_save_all)
        action_layout.addWidget(btn_save_all)
        
        main_layout.addLayout(action_layout)
    
    def _build_transport_choice(self):
        row_host = QWidget()
        row = QHBoxLayout(row_host)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(QLabel("Mode de transport"))
        choices = []
        if self.family != "export":
            choices += [("Maritime", "import_maritime"), ("Aérien", "import_aerien")]
        if self.family != "import":
            choices += [("Maritime", "export_maritime"), ("Aérien", "export_aerien")]
        for label, code in choices:
            button = QPushButton(label)
            button.setObjectName("ChoiceButton")
            connect(button.clicked, lambda _, value=code: self._pick_transport(value))
            row.addWidget(button)
        cancel = QPushButton("Annuler")
        connect(cancel.clicked, lambda: self.choice_row.setVisible(False))
        row.addWidget(cancel)
        row.addStretch()
        return row_host

    def _show_transport_choice(self):
        self.choice_row.setVisible(True)

    def _pick_transport(self, treatment_type):
        self.choice_row.setVisible(False)
        self._add_tab_for_type(treatment_type)
    
    def _add_tab_for_type(self, treatment_type):
        """Ajoute un nouvel onglet pour le type de traitement sélectionné"""
        self.tab_count += 1
        
        # Importer le formulaire approprié
        try:
            if treatment_type == "import_maritime":
                from Views.importation_maritime import ImportationMaritimeForm
                form = ImportationMaritimeForm(self.user_data)
                tab_title = f"Import maritime {self.tab_count}"
            elif treatment_type == "import_aerien":
                from Views.importation_aerienne import ImportationAerienneForm
                form = ImportationAerienneForm(self.user_data)
                tab_title = f"Import aérien {self.tab_count}"
            elif treatment_type == "export_maritime":
                from Views.exportation_maritime import ExportationMaritimeForm
                form = ExportationMaritimeForm(self.user_data)
                tab_title = f"Export maritime {self.tab_count}"
            elif treatment_type == "export_aerien":
                from Views.exportation_aerienne import ExportationAerienneForm
                form = ExportationAerienneForm(self.user_data)
                tab_title = f"Export aérien {self.tab_count}"
            else:
                QMessageBox.warning(self, "Erreur", "Type de traitement invalide")
                return
            
            # Le formulaire est déjà un QWidget avec un layout
            # On l'ajoute directement comme onglet
            tab_index = self.tabs.addTab(form, tab_title)
            self.tabs.setCurrentIndex(tab_index)
            
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de la création du formulaire: {e}")
    
    def _on_tab_closed(self, index):
        """Appelée quand un onglet est fermé"""
        self.tabs.removeTab(index)
    
    def _on_save_all(self):
        """Sauvegarde tous les dossiers des onglets"""
        if self.tabs.count() == 0:
            QMessageBox.information(self, "Information", "Aucun dossier à sauvegarder")
            return
        
        saved_count = 0
        error_count = 0
        
        for i in range(self.tabs.count()):
            tab_widget = self.tabs.widget(i)
            if hasattr(tab_widget, '_on_save_dossier'):
                try:
                    # Appeler la méthode _on_save_dossier du formulaire
                    tab_widget._on_save_dossier()
                    saved_count += 1
                except Exception as e:
                    print(f"Erreur sauvegarde onglet {i}: {e}")
                    error_count += 1
        
        message = f"Résultats: {saved_count} dossier(s) sauvegardé(s)"
        if error_count > 0:
            message += f", {error_count} erreur(s)"
        
        QMessageBox.information(self, "Sauvegarde", message)


from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QDialogButtonBox, QLabel

class TraitementSelectionDialog(QDialog):
    """
    Fenêtre de dialogue pour sélectionner le type de traitement
    Retourne le type sélectionné
    """
    
    def __init__(self, parent=None, family=None):
        super().__init__(parent)
        self.setWindowTitle("Type de transport")
        self.setMinimumWidth(460)
        self.selected_type = None
        self.family = family
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialise l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Titre
        title = QLabel("Mode de transport")
        title.setObjectName("Section")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        row = QHBoxLayout()
        choices = []
        if self.family != "export":
            choices += [("Maritime", "import_maritime"), ("Aérien", "import_aerien")]
        if self.family != "import":
            choices += [("Maritime", "export_maritime"), ("Aérien", "export_aerien")]
        for label, code in choices:
            button = QPushButton(label)
            button.setObjectName("ChoiceButton")
            connect(button.clicked, lambda _, value=code: self._select_type(value))
            row.addWidget(button)
        layout.addLayout(row)
    
    def _select_type(self, treatment_type):
        """Sélectionne un type et ferme la fenêtre"""
        self.selected_type = treatment_type
        self.accept()
    
    def get_selected_type(self):
        """Retourne le type sélectionné"""
        return self.selected_type

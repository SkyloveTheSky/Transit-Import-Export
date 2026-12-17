"""
Dossier Traitement View (Refactorisée)
Interface utilisateur pour le traitement des dossiers Import/Export
Utilise un système d'onglets pour gérer plusieurs dossiers simultanément

Architecture:
- traitement_main.py: Interface principale avec onglets (TraitementMainWindow)
- base_traitement_form.py: Classe générique pour tous les formulaires
- importation_maritime.py: Formulaire Importation Maritime (im_)
- importation_aerienne.py: Formulaire Importation Aérienne (ia_)
- exportation_maritime.py: Formulaire Exportation Maritime (em_)
- exportation_aerienne.py: Formulaire Exportation Aérienne (ea_)
"""

# Pour compatibilité avec les anciens imports
from Views.traitement_main import TraitementMainWindow as ImportMaritimeForm

__all__ = ['ImportMaritimeForm', 'TraitementMainWindow']

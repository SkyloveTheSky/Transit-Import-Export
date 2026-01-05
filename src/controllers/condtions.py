class DossierConditions:
    """
    Logiques conditionnelles liées au type de dossier
    """

    IMPORT_TYPES = [
        "Importation maritime",
        "Importation Aérienne"
    ]

    EXPORT_TYPES = [
        "Exportation maritime",
        "Exportation Aérienne"
    ]

    TRANSPORT_TYPES_MARITIME = [
        "Importation maritime",
        "Exportation maritime"
    ]

    TRANSPORT_TYPES_AERIENE = [
        "Exportation Aérienne",
        "Importation Aérienne"
    ]
    

    @staticmethod
    def is_import(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.IMPORT_TYPES

    @staticmethod
    def is_export(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.EXPORT_TYPES
    
    @staticmethod
    def is_aerien(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.TRANSPORT_TYPES_AERIENE

    @staticmethod
    def is_maritime(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.TRANSPORT_TYPES_MARITIME

    @staticmethod
    def get_transport_label(type_dossier: str) -> str:
        """Retourne le label transport selon le type de dossier"""
        if DossierConditions.is_maritime(type_dossier):
            return "Navire"
        elif DossierConditions.is_aerien(type_dossier):
            return "Avion"
        return "TRANSPORT"

    @staticmethod
    def get_partner_label(type_dossier: str) -> str:
        """Retourne le label partenaire selon le type de dossier"""
        if DossierConditions.is_import(type_dossier):
            return "FOURNISSEUR"
        elif DossierConditions.is_export(type_dossier):
            return "CLIENT"
        return "PARTENAIRE"

    @staticmethod
    def get_port_label(type_dossier: str) -> str:
        """Retourne le label du port selon le type de dossier"""
        if DossierConditions.is_import(type_dossier):
            return "Port of Load"
        elif DossierConditions.is_export(type_dossier):
            return "Port of Unload"
        return "Port"


# Backwards compatibility shim (kept for existing imports in code)
from typing import List, Optional

try:
    # Prefer explicit controllers package
    from .client_controller import ClientController
    from .fournisseur_controller import FournisseurController
    from .transitaire_controller import TransitaireController
    from .entreprise_controller import EntrepriseController
    from .dossier import DossierConditions
except Exception:
    # fallback to top-level imports if package import style differs
    from client_controller import ClientController
    from fournisseur_controller import FournisseurController
    from transitaire_controller import TransitaireController
    from entreprise_controller import EntrepriseController
    from dossier import DossierConditions

# Export the same public API as before
__all__ = [
    'ClientController', 'FournisseurController', 'TransitaireController', 'EntrepriseController', 'DossierConditions'
]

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


# ===== Controllers (logique métier / accès DB) =====
from typing import List, Optional
try:
    # fonctions DB centralisées (toutes les requêtes SQL sont ici)
    from database.database import (
        fetch_clients, save_client, delete_client,
        fetch_fournisseurs, save_fournisseur,
        fetch_transitaires, save_transitaire,
        fetch_entreprise, save_entreprise
    )
except Exception:
    # fallback si l'import diffère selon l'exécution
    from database import (
        fetch_clients, save_client, delete_client,
        fetch_fournisseurs, save_fournisseur,
        fetch_transitaires, save_transitaire,
        fetch_entreprise, save_entreprise
    )

try:
    from Models.entities import Client, Fournisseur, Transitaire, Entreprise
except Exception:
    # fallback si l'import diffère selon l'exécution
    from src.Models.entities import Client, Fournisseur, Transitaire, Entreprise


class ClientController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
        return fetch_clients(parent=parent)

    @staticmethod
    def save(nom: str, adresse: str, parent=None):
        return save_client(nom, adresse, parent=parent)

    @staticmethod
    def delete(nom: str, parent=None):
        return delete_client(nom, parent=parent)


class FournisseurController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
        return fetch_fournisseurs(parent=parent)

    @staticmethod
    def save(nom: str, adresse: str, parent=None):
        return save_fournisseur(nom, adresse, parent=parent)


class TransitaireController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
        return fetch_transitaires(parent=parent)

    @staticmethod
    def save(nom: str, adresse: str, nif: str = "", stat: str = "", parent=None):
        return save_transitaire(nom, adresse, nif=nif, stat=stat, parent=parent)


class EntrepriseController:
    @staticmethod
    def get(parent=None) -> Optional[tuple]:
        return fetch_entreprise(parent=parent)

    @staticmethod
    def save(data: dict, parent=None):
        return save_entreprise(data, parent=parent)

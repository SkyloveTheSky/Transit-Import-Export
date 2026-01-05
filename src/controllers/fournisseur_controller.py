from typing import List
from database.database import fetch_fournisseurs, save_fournisseur

class FournisseurController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
        return fetch_fournisseurs(parent=parent)

    @staticmethod
    def save(nom: str, adresse: str, parent=None):
        return save_fournisseur(nom, adresse, parent=parent)

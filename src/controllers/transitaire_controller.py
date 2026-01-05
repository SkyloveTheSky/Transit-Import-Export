from typing import List
from database.database import fetch_transitaires, save_transitaire

class TransitaireController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
        return fetch_transitaires(parent=parent)

    @staticmethod
    def save(nom: str, adresse: str, nif: str = "", stat: str = "", parent=None):
        return save_transitaire(nom, adresse, nif=nif, stat=stat, parent=parent)

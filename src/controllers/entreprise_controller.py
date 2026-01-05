from typing import Optional
from database.database import fetch_entreprise, save_entreprise

class EntrepriseController:
    @staticmethod
    def get(parent=None) -> Optional[tuple]:
        return fetch_entreprise(parent=parent)

    @staticmethod
    def save(data: dict, parent=None):
        return save_entreprise(data, parent=parent)

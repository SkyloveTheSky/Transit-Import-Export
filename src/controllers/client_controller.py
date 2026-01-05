from typing import List
from database.database import fetch_clients, save_client, delete_client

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

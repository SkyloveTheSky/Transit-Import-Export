"""Domain models package - exposes simple dataclasses only (Clients, Fournisseurs, Transitaires, Entreprises)
"""
from .client import Client
from .fournisseur import Fournisseur
from .transitaire import Transitaire
from .entreprise import Entreprise

__all__ = ["Client", "Fournisseur", "Transitaire", "Entreprise"]

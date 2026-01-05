from dataclasses import dataclass
from typing import Optional

@dataclass
class Client:
    nom: str
    adresse: str

@dataclass
class Fournisseur:
    nom: str
    adresse: str

@dataclass
class Transitaire:
    nom: str
    adresse: str
    nif: Optional[str] = ""
    stat: Optional[str] = ""

@dataclass
class Entreprise:
    nom: str
    adresse: str
    telephone: Optional[str] = ""
    commune: Optional[str] = ""
    region: Optional[str] = ""
    responsable: Optional[str] = ""
    nif_stat: Optional[str] = ""

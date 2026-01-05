from dataclasses import dataclass
from typing import Optional

@dataclass
class Entreprise:
    nom: str
    adresse: str
    telephone: Optional[str] = ""
    commune: Optional[str] = ""
    region: Optional[str] = ""
    responsable: Optional[str] = ""
    nif_stat: Optional[str] = ""

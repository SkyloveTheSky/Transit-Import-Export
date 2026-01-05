from dataclasses import dataclass
from typing import Optional

@dataclass
class Fournisseur:
    nom: str
    adresse: Optional[str] = ""

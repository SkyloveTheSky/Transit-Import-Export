from dataclasses import dataclass
from typing import Optional

@dataclass
class Transitaire:
    nom: str
    adresse: str
    nif: Optional[str] = ""
    stat: Optional[str] = ""

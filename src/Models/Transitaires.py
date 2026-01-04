from dataclasses import dataclass

@dataclass
class Transitaire:
    nom: str = ""
    adresse: str = ""
    nif: str = ""
    stat: str = ""

    def get_nom(self):
        return self.nom
    
    def set_nom(self, nom):
        self.nom = nom
    
    def get_adresse(self):
        return self.adresse
    
    def set_adresse(self, adresse):
        self.adresse = adresse

    def get_nif(self):
        return self.nif

    def set_nif(self, nif):
        self.nif = nif
        
    def get_stat(self):
        return self.stat
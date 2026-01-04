class Fournisseur:
    def __init__(self, nom, adresse):
        self._nom = nom
        self._adresse = adresse
    
    def get_nom(self):
        return self._nom
    
    def set_nom(self, nom):
        self._nom = nom
    
    def get_adresse(self):
        return self._adresse
    
    def set_adresse(self, adresse):
        self._adresse = adresse
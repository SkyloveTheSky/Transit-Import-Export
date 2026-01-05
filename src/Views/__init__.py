# Views package: lightweight wrappers to expose UI classes under a Views namespace
from .dashboard import Dashboard
from .client_view import ClientView
from .fournisseur_view import FournisseurView
from .transitaire_view import TransitaireView
from .parametre_view import ParametreEntrepriseView
from .import_form import ImportMaritimeForm

__all__ = [
    'Dashboard', 'ClientView', 'FournisseurView', 'TransitaireView', 'ParametreEntrepriseView', 'ImportMaritimeForm'
]

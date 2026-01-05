try:
    from .parametre_entreprise import ParametreEntreprise as ParametreEntrepriseView
except Exception:
    from src.Views.parametre_entreprise import ParametreEntreprise as ParametreEntrepriseView

__all__ = ["ParametreEntrepriseView"]

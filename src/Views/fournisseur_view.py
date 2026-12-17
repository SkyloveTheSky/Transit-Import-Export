try:
    from .add_fournisseur import Fournisseur as FournisseurView
except Exception:
    from src.Views.add_fournisseur import Fournisseur as FournisseurView

__all__ = ["FournisseurView"] 

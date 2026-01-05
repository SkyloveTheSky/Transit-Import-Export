try:
    from .Add_transitaire import Transitaire as TransitaireView
except Exception:
    from src.Views.Add_transitaire import Transitaire as TransitaireView

__all__ = ["TransitaireView"]

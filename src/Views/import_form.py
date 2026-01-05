try:
    from .traitement import ImportMaritimeForm
except Exception:
    from src.Views.traitement import ImportMaritimeForm

__all__ = ["ImportMaritimeForm"]

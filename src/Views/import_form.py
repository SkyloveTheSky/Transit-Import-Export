try:
    from .pdf_1 import ImportMaritimeForm
except Exception:
    from src.Views.pdf_1 import ImportMaritimeForm

__all__ = ["ImportMaritimeForm"]

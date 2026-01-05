try:
    from .Add_client import Client as ClientView
except Exception:
    from src.Views.Add_client import Client as ClientView

__all__ = ["ClientView"]

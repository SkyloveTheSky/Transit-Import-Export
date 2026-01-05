try:
    from .dashboard_impl import Dashboard
except Exception:
    from src.Views.dashboard_impl import Dashboard

__all__ = ["Dashboard"]

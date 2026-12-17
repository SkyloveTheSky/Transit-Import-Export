try:
    from .dashboard_impl import Dashboard, AppWindow
except Exception:
    from src.Views.dashboard_impl import Dashboard, AppWindow

__all__ = ["Dashboard", "AppWindow"]

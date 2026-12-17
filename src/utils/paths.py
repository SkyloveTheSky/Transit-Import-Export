"""Chemins du programme, en développement et dans IE.exe."""

import os
import sys


def is_frozen():
    return bool(getattr(sys, "frozen", False))


def install_dir():
    """Dossier qui contient IE.exe, ou la racine du projet en développement."""
    if is_frozen():
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def bundle_dir():
    """Dossier des fichiers embarqués par PyInstaller."""
    if is_frozen():
        return getattr(sys, "_MEIPASS", install_dir())
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def bundle_path(*parts):
    return os.path.join(bundle_dir(), *parts)


def data_dir():
    """Dossier inscriptible : logos, PDF et exports."""
    path = os.path.join(install_dir(), "data")
    os.makedirs(path, exist_ok=True)
    return path


def db_path():
    """Base SQLite. À côté de l'exécutable une fois empaqueté."""
    if is_frozen():
        return os.path.join(data_dir(), "Novation.db")
    return os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "database", "Novation.db")
    )

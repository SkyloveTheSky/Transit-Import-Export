import sqlite3
import os
from PyQt5.QtWidgets import QMessageBox

DATABASE_FOLDER = os.path.join(os.path.dirname(__file__))
DB_PATH = os.path.join(DATABASE_FOLDER, "fetra.db")
CONFIG_PATH = os.path.join(DATABASE_FOLDER, "db_config.txt")

def get_connection(parent=None):
    """Retourne une connexion SQLite et crée la DB si nécessaire"""
    try:
        os.makedirs(DATABASE_FOLDER, exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parametre_entreprise (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                adresse TEXT,
                telephone TEXT,
                commune TEXT,
                region TEXT,
                responsable TEXT,
                nif_stat TEXT
            )
        """)
        conn.commit()
        conn.close()

        # Sauvegarder chemin DB
        with open(CONFIG_PATH, "w") as f:
            f.write(DB_PATH)

        return sqlite3.connect(DB_PATH)
    except Exception as e:
        if parent:
            QMessageBox.critical(parent, "Erreur DB", f"Impossible d'accéder à la DB :\n{e}")
        return None

import sqlite3
import os
from typing import Optional
from PyQt5.QtWidgets import QMessageBox

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetra.db")

def get_connection(parent=None) -> Optional[sqlite3.Connection]:
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        ensure_tables(conn)
        return conn
    except sqlite3.Error as e:
        if parent:
            QMessageBox.critical(parent, "Erreur base de données", str(e))
        else:
            print("DB Error:", e)
        return None

def ensure_tables(conn: sqlite3.Connection):
    """
    Crée toutes les tables nécessaires si elles n'existent pas.
    Regroupe les définitions pour éviter les réécritures accidentelles.
    """
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fournisseur (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT UNIQUE NOT NULL,
            adresse TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS client (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT UNIQUE NOT NULL,
            adresse TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transitaire (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT UNIQUE NOT NULL,
            adresse TEXT,
            nif TEXT,
            stat TEXT
        )
    """)
    conn.commit()

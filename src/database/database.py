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
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parametre_entreprise (
            id INTEGER PRIMARY KEY,
            nom TEXT,
            adresse TEXT,
            telephone TEXT,
            commune TEXT,
            region TEXT,
            responsable TEXT,
            nif_stat TEXT
        )
    """)
    conn.commit()


# =========================
# Fonctions centralisées DB
# Toutes les requêtes SQL doivent être définies ici
# =========================
from typing import List, Optional


def fetch_clients(parent=None) -> List[tuple]:
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT nom, adresse FROM client ORDER BY nom")
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def save_client(nom: str, adresse: str, parent=None):
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO client (nom, adresse)
                VALUES (?, ?)
                ON CONFLICT(nom) DO UPDATE SET adresse=excluded.adresse
            """, (nom, adresse))
        except Exception:
            cursor.execute(
                "INSERT OR REPLACE INTO client (nom, adresse) VALUES (?, ?)",
                (nom, adresse)
            )
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def delete_client(nom: str, parent=None):
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM client WHERE nom = ?", (nom,))
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def fetch_fournisseurs(parent=None) -> List[tuple]:
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT nom, adresse FROM fournisseur ORDER BY nom")
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def save_fournisseur(nom: str, adresse: str, parent=None):
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO fournisseur (nom, adresse)
                VALUES (?, ?)
                ON CONFLICT(nom) DO UPDATE SET adresse=excluded.adresse
            """, (nom, adresse))
        except Exception:
            cursor.execute(
                "INSERT OR REPLACE INTO fournisseur (nom, adresse) VALUES (?, ?)",
                (nom, adresse)
            )
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def fetch_transitaires(parent=None) -> List[tuple]:
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT nom, adresse, nif, stat FROM transitaire ORDER BY nom")
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def save_transitaire(nom: str, adresse: str, nif: str = "", stat: str = "", parent=None):
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO transitaire (nom, adresse, nif, stat)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(nom) DO UPDATE SET adresse=excluded.adresse, nif=excluded.nif, stat=excluded.stat
            """, (nom, adresse, nif or "", stat or ""))
        except Exception:
            cursor.execute(
                "INSERT OR REPLACE INTO transitaire (nom, adresse, nif, stat) VALUES (?, ?, ?, ?)",
                (nom, adresse, nif or "", stat or "")
            )
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def fetch_entreprise(parent=None) -> Optional[tuple]:
    conn = get_connection(parent=parent)
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT nom, adresse, telephone, commune, region, responsable, nif_stat
            FROM parametre_entreprise
            WHERE id = 1
        """)
        return cursor.fetchone()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def save_entreprise(data: dict, parent=None):
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM parametre_entreprise WHERE id = 1")
        exists = cursor.fetchone()
        if exists:
            cursor.execute("""
                UPDATE parametre_entreprise
                SET nom=?, adresse=?, telephone=?, commune=?, region=?, responsable=?, nif_stat=?
                WHERE id=1
            """, (
                data.get("nom"), data.get("adresse"), data.get("telephone"), data.get("commune"),
                data.get("region"), data.get("responsable"), data.get("nif_stat")
            ))
        else:
            cursor.execute("""
                INSERT INTO parametre_entreprise (id, nom, adresse, telephone, commune, region, responsable, nif_stat)
                VALUES (1, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get("nom"), data.get("adresse"), data.get("telephone"), data.get("commune"),
                data.get("region"), data.get("responsable"), data.get("nif_stat")
            ))
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass

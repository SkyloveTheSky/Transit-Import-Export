import sqlite3
import os
from typing import Optional, List
from PyQt5.QtWidgets import QMessageBox

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Novation.db")

def get_connection(parent=None) -> Optional[sqlite3.Connection]:
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        # Activer les foreign keys pour que CASCADE fonctionne
        conn.execute("PRAGMA foreign_keys = ON")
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
    # Table pour les dossiers
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dossier (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dossier_no TEXT UNIQUE NOT NULL,
            type_dossier TEXT NOT NULL,
            operation_type TEXT,
            dossier_ouvert_le TEXT,
            traite_par TEXT,
            partner_nom TEXT,
            partner_adresse TEXT,
            partner_type TEXT,
            facture_no TEXT,
            montant_facture TEXT,
            devise_facture TEXT,
            bl_ref TEXT,
            port_load TEXT,
            transport_type TEXT,
            transport_nom TEXT,
            voyage TEXT,
            n_bsc TEXT,
            n_pkgs TEXT,
            n_conteneur TEXT,
            n_plomb TEXT,
            poids_net TEXT,
            unite_poids TEXT,
            valeur_marchandise TEXT,
            devise_valeur TEXT,
            pays_provenance TEXT,
            pays_destination TEXT,
            eta_departure TEXT,
            eta_arrival_tm TEXT,
            eta_tnr TEXT,
            eta_factory TEXT,
            date_im8 TEXT,
            im8 TEXT,
            date_im5 TEXT,
            im5 TEXT,
            facture_transitaire TEXT,
            remarques TEXT,
            services_json TEXT,
            documents_json TEXT,
            transitaires_json TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    # Table pour les marchandises d'un dossier
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dossier_marchandise (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dossier_id INTEGER NOT NULL,
            numero INTEGER,
            designation TEXT NOT NULL,
            nomenclature TEXT,
            quantite TEXT,
            unite TEXT,
            prix_unitaire TEXT,
            prix_total_usd TEXT,
            prix_total_eur TEXT,
            ajouter_annex6 INTEGER DEFAULT 0,
            FOREIGN KEY (dossier_id) REFERENCES dossier(id) ON DELETE CASCADE
        )
    """)
    # Ajouter la colonne ajouter_annex6 si elle n'existe pas (migration)
    try:
        cursor.execute("ALTER TABLE dossier_marchandise ADD COLUMN ajouter_annex6 INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        # La colonne existe déjà, ignorer l'erreur
        pass
    # Ajouter la colonne operation_type si elle n'existe pas (migration)
    try:
        cursor.execute("ALTER TABLE dossier ADD COLUMN operation_type TEXT")
    except sqlite3.OperationalError:
        # La colonne existe déjà, ignorer l'erreur
        pass
    try:
        cursor.execute("ALTER TABLE dossier ADD COLUMN status TEXT DEFAULT 'en_cours'")
    except sqlite3.OperationalError:
        pass
    cursor.execute("UPDATE dossier SET status = 'en_cours' WHERE status IS NULL OR status = ''")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS action_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT NOT NULL,
            detail TEXT,
            created_at TEXT
        )
    """)
    # Table pour les utilisateurs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            role TEXT DEFAULT 'user',
            created_at TEXT,
            last_login TEXT
        )
    """)
    # Table pour les traitements complétés (données de test)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS traitement_done (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dossier_no TEXT UNIQUE NOT NULL,
            type_dossier TEXT,
            operation_type TEXT,
            traite_par TEXT,
            partner_nom TEXT,
            partner_type TEXT,
            facture_no TEXT,
            montant_facture TEXT,
            devise_facture TEXT,
            transport_type TEXT,
            poids_net TEXT,
            valeur_marchandise TEXT,
            devise_valeur TEXT,
            status TEXT DEFAULT 'completed',
            created_at TEXT,
            updated_at TEXT,
            notes TEXT
        )
    """)
    # Table pour les importations maritimes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS import_maritime (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            im_dossier_no TEXT UNIQUE NOT NULL,
            im_type_dossier TEXT NOT NULL,
            im_dossier_ouvert_le TEXT,
            im_traite_par TEXT,
            im_partner_nom TEXT,
            im_partner_adresse TEXT,
            im_facture_no TEXT,
            im_montant_facture TEXT,
            im_devise_facture TEXT,
            im_date_facture TEXT,
            im_navire TEXT,
            im_voyage TEXT,
            im_bl_ref TEXT,
            im_port_load TEXT,
            im_pays_provenance TEXT,
            im_pays_destination TEXT,
            im_eta_departure TEXT,
            im_eta_arrival_tm TEXT,
            im_valeur_marchandise TEXT,
            im_devise_valeur TEXT,
            im_conteneurs_json TEXT,
            im_facture_transitaire TEXT,
            im_remarques TEXT,
            im_services_json TEXT,
            im_documents_json TEXT,
            im_transitaires_json TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    # Table pour les importations aériennes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS import_aerien (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ia_dossier_no TEXT UNIQUE NOT NULL,
            ia_type_dossier TEXT NOT NULL,
            ia_dossier_ouvert_le TEXT,
            ia_traite_par TEXT,
            ia_partner_nom TEXT,
            ia_partner_adresse TEXT,
            ia_facture_no TEXT,
            ia_montant_facture TEXT,
            ia_devise_facture TEXT,
            ia_date_facture TEXT,
            ia_avion TEXT,
            ia_voyage TEXT,
            ia_bl_ref TEXT,
            ia_port_load TEXT,
            ia_pays_provenance TEXT,
            ia_pays_destination TEXT,
            ia_eta_departure TEXT,
            ia_eta_arrival_tm TEXT,
            ia_valeur_marchandise TEXT,
            ia_devise_valeur TEXT,
            ia_conteneurs_json TEXT,
            ia_facture_transitaire TEXT,
            ia_remarques TEXT,
            ia_services_json TEXT,
            ia_documents_json TEXT,
            ia_transitaires_json TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    # Table pour les exportations maritimes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS export_maritime (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            em_dossier_no TEXT UNIQUE NOT NULL,
            em_type_dossier TEXT NOT NULL,
            em_dossier_ouvert_le TEXT,
            em_traite_par TEXT,
            em_partner_nom TEXT,
            em_partner_adresse TEXT,
            em_facture_no TEXT,
            em_montant_facture TEXT,
            em_devise_facture TEXT,
            em_date_facture TEXT,
            em_navire TEXT,
            em_voyage TEXT,
            em_bl_ref TEXT,
            em_port_load TEXT,
            em_pays_provenance TEXT,
            em_pays_destination TEXT,
            em_eta_departure TEXT,
            em_eta_arrival_tm TEXT,
            em_valeur_marchandise TEXT,
            em_devise_valeur TEXT,
            em_conteneurs_json TEXT,
            em_facture_transitaire TEXT,
            em_remarques TEXT,
            em_services_json TEXT,
            em_documents_json TEXT,
            em_transitaires_json TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    # Table pour les exportations aériennes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS export_aerien (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ea_dossier_no TEXT UNIQUE NOT NULL,
            ea_type_dossier TEXT NOT NULL,
            ea_dossier_ouvert_le TEXT,
            ea_traite_par TEXT,
            ea_partner_nom TEXT,
            ea_partner_adresse TEXT,
            ea_facture_no TEXT,
            ea_montant_facture TEXT,
            ea_devise_facture TEXT,
            ea_date_facture TEXT,
            ea_avion TEXT,
            ea_voyage TEXT,
            ea_bl_ref TEXT,
            ea_port_load TEXT,
            ea_pays_provenance TEXT,
            ea_pays_destination TEXT,
            ea_eta_departure TEXT,
            ea_eta_arrival_tm TEXT,
            ea_valeur_marchandise TEXT,
            ea_devise_valeur TEXT,
            ea_conteneurs_json TEXT,
            ea_facture_transitaire TEXT,
            ea_remarques TEXT,
            ea_services_json TEXT,
            ea_documents_json TEXT,
            ea_transitaires_json TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    conn.commit()


# =========================
# Fonctions centralisées DB
# Toutes les requêtes SQL doivent être définies ici
# =========================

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


def fetch_dossiers(parent=None) -> List[tuple]:
    """Récupère tous les dossiers"""
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, dossier_no, type_dossier, dossier_ouvert_le, partner_nom, 
                   facture_no, created_at
            FROM dossier 
            ORDER BY created_at DESC
        """)
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def fetch_dossier(dossier_no: str, parent=None) -> Optional[tuple]:
    """Récupère un dossier par son numéro"""
    conn = get_connection(parent=parent)
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM dossier WHERE dossier_no = ?", (dossier_no,))
        return cursor.fetchone()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def fetch_dossier_marchandises(dossier_id: int, parent=None) -> List[tuple]:
    """Récupère les marchandises d'un dossier"""
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT numero, designation, nomenclature, quantite, unite, 
                   prix_unitaire, prix_total_usd, prix_total_eur, ajouter_annex6
            FROM dossier_marchandise
            WHERE dossier_id = ?
            ORDER BY numero
        """, (dossier_id,))
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def save_dossier(data: dict, parent=None) -> Optional[int]:
    """Sauvegarde ou met à jour un dossier"""
    conn = get_connection(parent=parent)
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        from datetime import datetime
        
        # Vérifier si le dossier existe déjà
        cursor.execute("SELECT id FROM dossier WHERE dossier_no = ?", (data.get("dossier_no"),))
        existing = cursor.fetchone()
        
        now = datetime.now().isoformat()
        
        if existing:
            # Mise à jour
            dossier_id = existing[0]
            cursor.execute("""
                UPDATE dossier SET
                    type_dossier=?, operation_type=?, dossier_ouvert_le=?, traite_par=?,
                    partner_nom=?, partner_adresse=?, partner_type=?,
                    facture_no=?, montant_facture=?, devise_facture=?,
                    bl_ref=?, port_load=?, transport_type=?, transport_nom=?,
                    voyage=?, n_bsc=?, n_pkgs=?, n_conteneur=?, n_plomb=?,
                    poids_net=?, unite_poids=?, valeur_marchandise=?, devise_valeur=?,
                    pays_provenance=?, pays_destination=?,
                    eta_departure=?, eta_arrival_tm=?, eta_tnr=?, eta_factory=?,
                    date_im8=?, im8=?, date_im5=?, im5=?,
                    facture_transitaire=?, remarques=?,
                    services_json=?, documents_json=?, transitaires_json=?,
                    updated_at=?
                WHERE id=?
            """, (
                data.get("type_dossier"), data.get("operation_type"), data.get("dossier_ouvert_le"), data.get("traite_par"),
                data.get("partner_nom"), data.get("partner_adresse"), data.get("partner_type"),
                data.get("facture_no"), data.get("montant_facture"), data.get("devise_facture"),
                data.get("bl_ref"), data.get("port_load"), data.get("transport_type"), data.get("transport_nom"),
                data.get("voyage"), data.get("n_bsc"), data.get("n_pkgs"), data.get("n_conteneur"), data.get("n_plomb"),
                data.get("poids_net"), data.get("unite_poids"), data.get("valeur_marchandise"), data.get("devise_valeur"),
                data.get("pays_provenance"), data.get("pays_destination"),
                data.get("eta_departure"), data.get("eta_arrival_tm"), data.get("eta_tnr"), data.get("eta_factory"),
                data.get("date_im8"), data.get("im8"), data.get("date_im5"), data.get("im5"),
                data.get("facture_transitaire"), data.get("remarques"),
                data.get("services_json"), data.get("documents_json"), data.get("transitaires_json"),
                now, dossier_id
            ))
        else:
            # Insertion
            cursor.execute("""
                INSERT INTO dossier (
                    dossier_no, type_dossier, operation_type, dossier_ouvert_le, traite_par,
                    partner_nom, partner_adresse, partner_type,
                    facture_no, montant_facture, devise_facture,
                    bl_ref, port_load, transport_type, transport_nom,
                    voyage, n_bsc, n_pkgs, n_conteneur, n_plomb,
                    poids_net, unite_poids, valeur_marchandise, devise_valeur,
                    pays_provenance, pays_destination,
                    eta_departure, eta_arrival_tm, eta_tnr, eta_factory,
                    date_im8, im8, date_im5, im5,
                    facture_transitaire, remarques,
                    services_json, documents_json, transitaires_json,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get("dossier_no"), data.get("type_dossier"), data.get("operation_type"), data.get("dossier_ouvert_le"), data.get("traite_par"),
                data.get("partner_nom"), data.get("partner_adresse"), data.get("partner_type"),
                data.get("facture_no"), data.get("montant_facture"), data.get("devise_facture"),
                data.get("bl_ref"), data.get("port_load"), data.get("transport_type"), data.get("transport_nom"),
                data.get("voyage"), data.get("n_bsc"), data.get("n_pkgs"), data.get("n_conteneur"), data.get("n_plomb"),
                data.get("poids_net"), data.get("unite_poids"), data.get("valeur_marchandise"), data.get("devise_valeur"),
                data.get("pays_provenance"), data.get("pays_destination"),
                data.get("eta_departure"), data.get("eta_arrival_tm"), data.get("eta_tnr"), data.get("eta_factory"),
                data.get("date_im8"), data.get("im8"), data.get("date_im5"), data.get("im5"),
                data.get("facture_transitaire"), data.get("remarques"),
                data.get("services_json"), data.get("documents_json"), data.get("transitaires_json"),
                now, now
            ))
            dossier_id = cursor.lastrowid
        
        # Sauvegarder les marchandises
        if "marchandises" in data and dossier_id:
            # Supprimer les anciennes marchandises
            cursor.execute("DELETE FROM dossier_marchandise WHERE dossier_id = ?", (dossier_id,))
            # Insérer les nouvelles
            for marchandise in data.get("marchandises", []):
                cursor.execute("""
                    INSERT INTO dossier_marchandise (
                        dossier_id, numero, designation, nomenclature, quantite, unite,
                        prix_unitaire, prix_total_usd, prix_total_eur, ajouter_annex6
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    dossier_id,
                    marchandise.get("numero"),
                    marchandise.get("designation"),
                    marchandise.get("nomenclature"),
                    marchandise.get("quantite"),
                    marchandise.get("unite"),
                    marchandise.get("prix_unitaire"),
                    marchandise.get("prix_total_usd"),
                    marchandise.get("prix_total_eur"),
                    1 if marchandise.get("ajouter_annex6", False) else 0
                ))
        
        conn.commit()
        return dossier_id
    finally:
        try:
            conn.close()
        except Exception:
            pass


def delete_dossier(dossier_no: str, parent=None):
    """Supprime un dossier et ses marchandises"""
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dossier WHERE dossier_no = ?", (dossier_no,))
        # Les marchandises seront supprimées automatiquement grâce à ON DELETE CASCADE
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def register_user(username: str, email: str, password_hash: str, full_name: str = "", parent=None) -> Optional[int]:
    """Enregistre un nouvel utilisateur"""
    conn = get_connection(parent=parent)
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        from datetime import datetime
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, full_name, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (username, email, password_hash, full_name, now))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        try:
            conn.close()
        except Exception:
            pass


def get_user_by_username(username: str, parent=None) -> Optional[tuple]:
    """Récupère un utilisateur par son nom d'utilisateur"""
    conn = get_connection(parent=parent)
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cursor.fetchone()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def get_user_by_email(email: str, parent=None) -> Optional[tuple]:
    """Récupère un utilisateur par son email"""
    conn = get_connection(parent=parent)
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        return cursor.fetchone()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def search_dossiers(numero: str = "", type_dossier: str = "", partenaire: str = "",
                    date_texte: str = "", statut: str = "", parent=None) -> List[tuple]:
    """Recherche des dossiers par numéro, type, partenaire, date et statut."""
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, dossier_no, type_dossier, partner_nom, partner_type,
                   dossier_ouvert_le, COALESCE(status, 'en_cours') AS status,
                   created_at, updated_at, facture_no, bl_ref,
                   pays_provenance, pays_destination, transport_type
            FROM dossier
            WHERE (? = '' OR dossier_no LIKE '%' || ? || '%' COLLATE NOCASE)
              AND (
                    ? = ''
                    OR IFNULL(type_dossier, '') LIKE '%' || ? || '%' COLLATE NOCASE
                    OR IFNULL(operation_type, '') LIKE '%' || ? || '%' COLLATE NOCASE
                  )
              AND (? = '' OR IFNULL(partner_nom, '') LIKE '%' || ? || '%' COLLATE NOCASE)
              AND (
                    ? = ''
                    OR IFNULL(dossier_ouvert_le, '') LIKE '%' || ? || '%'
                    OR IFNULL(created_at, '') LIKE '%' || ? || '%'
                  )
              AND (? = '' OR COALESCE(status, 'en_cours') = ?)
            ORDER BY COALESCE(updated_at, created_at) DESC
        """, (
            numero, numero,
            type_dossier, type_dossier, type_dossier,
            partenaire, partenaire,
            date_texte, date_texte, date_texte,
            statut, statut,
        ))
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def update_dossier_status(dossier_no: str, status: str, parent=None) -> bool:
    conn = get_connection(parent=parent)
    if not conn:
        return False
    try:
        from datetime import datetime
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE dossier SET status = ?, updated_at = ? WHERE dossier_no = ?",
            (status, datetime.now().isoformat(), dossier_no),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        try:
            conn.close()
        except Exception:
            pass


def log_activity(username: str, action: str, detail: str = "", parent=None):
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        from datetime import datetime
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO action_log (username, action, detail, created_at) VALUES (?, ?, ?, ?)",
            (username or "", action, detail or "", datetime.now().isoformat()),
        )
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def fetch_activity(detail_contains: str = "", limit: int = 12, parent=None) -> List[tuple]:
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT username, action, detail, created_at
            FROM action_log
            WHERE (? = '' OR IFNULL(detail, '') LIKE '%' || ? || '%'
                   OR IFNULL(action, '') LIKE '%' || ? || '%')
            ORDER BY id DESC
            LIMIT ?
        """, (detail_contains, detail_contains, detail_contains, limit))
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def list_users(parent=None) -> List[tuple]:
    conn = get_connection(parent=parent)
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, username, email, full_name, COALESCE(role, 'user')
            FROM users ORDER BY username
        """)
        return cursor.fetchall()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def update_user_role(user_id: int, role: str, parent=None) -> bool:
    conn = get_connection(parent=parent)
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        try:
            conn.close()
        except Exception:
            pass


def ensure_bootstrap_access():
    """Garantit un administrateur local pour la connexion obligatoire."""
    import hashlib
    from datetime import datetime
    conn = get_connection()
    if not conn:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                UPDATE users SET role = 'admin'
                WHERE id = (SELECT MIN(id) FROM users)
            """)
        cursor.execute("SELECT id FROM users WHERE username = ?", ("admin",))
        if cursor.fetchone() is None:
            password_hash = hashlib.sha256("Transit2026".encode()).hexdigest()
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, full_name, role, created_at)
                VALUES (?, ?, ?, ?, 'admin', ?)
            """, ("admin", "admin@transit.local", password_hash, "Administrateur", datetime.now().isoformat()))
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass


def update_last_login(user_id: int, parent=None):
    """Met à jour la date de dernière connexion"""
    conn = get_connection(parent=parent)
    if not conn:
        return
    try:
        cursor = conn.cursor()
        from datetime import datetime
        now = datetime.now().isoformat()
        cursor.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user_id))
        conn.commit()
    finally:
        try:
            conn.close()
        except Exception:
            pass

class DossierConditions:
    """
    Logiques conditionnelles liées au type de dossier
    """

    IMPORT_TYPES = [
        "Importation maritime",
        "Importation Aérienne"
    ]

    EXPORT_TYPES = [
        "Exportation maritime",
        "Exportation Aérienne"
    ]

    TRANSPORT_TYPES_MARITIME = [
        "Importation maritime",
        "Exportation maritime"
    ]

    TRANSPORT_TYPES_AERIENE = [
        "Exportation Aérienne",
        "Importation Aérienne"
    ]
    

    @staticmethod
    def is_import(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.IMPORT_TYPES

    @staticmethod
    def is_export(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.EXPORT_TYPES
    
    @staticmethod
    def is_aerien(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.TRANSPORT_TYPES_AERIENE

    @staticmethod
    def is_maritime(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.TRANSPORT_TYPES_MARITIME

    @staticmethod
    def get_transport_label(type_dossier: str) -> str:
        """Retourne le label transport selon le type de dossier"""
        if DossierConditions.is_maritime(type_dossier):
            return "Navire"
        elif DossierConditions.is_aerien(type_dossier):
            return "Avion"
        return "TRANSPORT"

    @staticmethod
    def get_partner_label(type_dossier: str) -> str:
        """Retourne le label partenaire selon le type de dossier"""
        if DossierConditions.is_import(type_dossier):
            return "FOURNISSEUR"
        elif DossierConditions.is_export(type_dossier):
            return "CLIENT"
        return "PARTENAIRE"

    @staticmethod
    def get_port_label(type_dossier: str) -> str:
        """Retourne le label du port selon le type de dossier"""
        if DossierConditions.is_import(type_dossier):
            return "Port of Load"
        elif DossierConditions.is_export(type_dossier):
            return "Port of Unload"
        return "Port"


# ===== Controllers (logique métier / accès DB) =====
from typing import List, Optional
try:
    from database import get_connection
except Exception:
    # fallback si le module est importé différemment
    from database.database import get_connection

try:
    from Models.entities import Client, Fournisseur, Transitaire, Entreprise
except Exception:
    # fallback si l'import diffère selon l'exécution
    from src.Models.entities import Client, Fournisseur, Transitaire, Entreprise


class ClientController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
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

    @staticmethod
    def save(nom: str, adresse: str, parent=None):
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

    @staticmethod
    def delete(nom: str, parent=None):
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


class FournisseurController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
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

    @staticmethod
    def save(nom: str, adresse: str, parent=None):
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


class TransitaireController:
    @staticmethod
    def get_all(parent=None) -> List[tuple]:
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

    @staticmethod
    def save(nom: str, adresse: str, nif: str = "", stat: str = "", parent=None):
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


class EntrepriseController:
    @staticmethod
    def get(parent=None) -> Optional[tuple]:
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

    @staticmethod
    def save(data: dict, parent=None):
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

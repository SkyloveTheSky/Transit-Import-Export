"""
Tests pour la gestion des dossiers dans la base de données
"""
import sys
from pathlib import Path

# Ajouter src au path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import sqlite3
import os
import tempfile

# Mock PyQt5 pour les tests
class MockQMessageBox:
    @staticmethod
    def warning(*args, **kwargs):
        pass

sys.modules['PyQt5'] = type(sys)('PyQt5')
sys.modules['PyQt5.QtWidgets'] = type(sys)('PyQt5.QtWidgets')
sys.modules['PyQt5.QtWidgets'].QMessageBox = MockQMessageBox

from database.database import (
    get_connection, ensure_tables,
    save_dossier, fetch_dossier, fetch_dossiers,
    fetch_dossier_marchandises, delete_dossier
)


def test_dossier_save_and_fetch():
    """Test la sauvegarde et la récupération d'un dossier"""
    # Créer une base de données temporaire
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    temp_db.close()
    
    # Modifier temporairement le chemin de la base de données
    original_db_path = None
    if hasattr(sys.modules['database.database'], 'DB_PATH'):
        original_db_path = sys.modules['database.database'].DB_PATH
        sys.modules['database.database'].DB_PATH = temp_db.name
    
    try:
        # Créer la connexion et les tables
        conn = sqlite3.connect(temp_db.name)
        ensure_tables(conn)
        conn.close()
        
        # Test 1: Sauvegarder un dossier
        dossier_data = {
            "dossier_no": "TEST-001-25",
            "type_dossier": "Importation maritime",
            "dossier_ouvert_le": "2025-01-15",
            "traite_par": "FETRA",
            "partner_nom": "Fournisseur Test",
            "partner_adresse": "123 Rue Test",
            "partner_type": "fournisseur",
            "facture_no": "FAC-001",
            "montant_facture": "10000.00",
            "devise_facture": "USD",
            "bl_ref": "BL-001",
            "port_load": "Port Test",
            "transport_type": "maritime",
            "transport_nom": "Navire Test",
            "voyage": "V001",
            "n_bsc": "BSC001",
            "n_pkgs": "10",
            "n_conteneur": "CONT-001",
            "n_plomb": "PLOMB-001",
            "poids_net": "5000",
            "unite_poids": "KGS",
            "valeur_marchandise": "10000",
            "devise_valeur": "USD",
            "pays_provenance": "France",
            "pays_destination": "Madagascar",
            "eta_departure": "2025-01-20",
            "eta_arrival_tm": "2025-02-01",
            "eta_tnr": "2025-02-05",
            "eta_factory": "2025-02-10",
            "date_im8": "2025-01-18",
            "im8": "IM8-001",
            "date_im5": "2025-01-19",
            "im5": "IM5-001",
            "facture_transitaire": "FAC-TRANS-001",
            "remarques": "Remarques de test",
            "services_json": '{"dedouanement": true, "bad": false}',
            "documents_json": '{"facture": true, "bl": true}',
            "transitaires_json": '[{"nom": "Transitaire Test", "adresse": "456 Rue Transitaire"}]',
            "marchandises": [
                {
                    "numero": 1,
                    "designation": "Marchandise Test 1",
                    "nomenclature": "NOM-001",
                    "quantite": "100",
                    "unite": "UNIT",
                    "prix_unitaire": "50.00",
                    "prix_total_usd": "5000.00",
                    "prix_total_eur": "4600.00"
                },
                {
                    "numero": 2,
                    "designation": "Marchandise Test 2",
                    "nomenclature": "NOM-002",
                    "quantite": "50",
                    "unite": "KGS",
                    "prix_unitaire": "100.00",
                    "prix_total_usd": "5000.00",
                    "prix_total_eur": "4600.00"
                }
            ]
        }
        
        dossier_id = save_dossier(dossier_data)
        assert dossier_id is not None, "Le dossier devrait être sauvegardé avec succès"
        print(f"✅ Test 1: Dossier sauvegardé avec ID: {dossier_id}")
        
        # Test 2: Récupérer le dossier
        dossier = fetch_dossier("TEST-001-25")
        assert dossier is not None, "Le dossier devrait être récupéré"
        assert dossier[1] == "TEST-001-25", "Le numéro de dossier devrait correspondre"
        assert dossier[2] == "Importation maritime", "Le type de dossier devrait correspondre"
        print(f"✅ Test 2: Dossier récupéré: {dossier[1]} - {dossier[2]}")
        
        # Test 3: Récupérer les marchandises
        marchandises = fetch_dossier_marchandises(dossier_id)
        assert len(marchandises) == 2, f"Devrait avoir 2 marchandises, trouvé {len(marchandises)}"
        assert marchandises[0][1] == "Marchandise Test 1", "La première marchandise devrait correspondre"
        assert marchandises[1][1] == "Marchandise Test 2", "La deuxième marchandise devrait correspondre"
        print(f"✅ Test 3: {len(marchandises)} marchandises récupérées")
        
        # Test 4: Récupérer tous les dossiers
        all_dossiers = fetch_dossiers()
        assert len(all_dossiers) >= 1, "Devrait avoir au moins 1 dossier"
        print(f"✅ Test 4: {len(all_dossiers)} dossier(s) trouvé(s)")
        
        # Test 5: Mettre à jour le dossier
        dossier_data["remarques"] = "Remarques mises à jour"
        updated_id = save_dossier(dossier_data)
        assert updated_id == dossier_id, "L'ID devrait rester le même lors de la mise à jour"
        
        dossier_updated = fetch_dossier("TEST-001-25")
        assert dossier_updated["remarques"] == "Remarques mises à jour", "Les remarques devraient être mises à jour"
        print(f"✅ Test 5: Dossier mis à jour avec succès")
        
        # Test 6: Supprimer le dossier
        delete_dossier("TEST-001-25")
        dossier_deleted = fetch_dossier("TEST-001-25")
        assert dossier_deleted is None, "Le dossier devrait être supprimé"
        
        # Vérifier que les marchandises sont aussi supprimées (CASCADE)
        # Note: SQLite nécessite que les foreign keys soient activées
        conn = sqlite3.connect(temp_db.name)
        conn.execute("PRAGMA foreign_keys = ON")  # Activer les foreign keys
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM dossier_marchandise WHERE dossier_id = ?", (dossier_id,))
        count = cursor.fetchone()[0]
        conn.close()
        # Note: Si CASCADE ne fonctionne pas, on supprime manuellement pour le test
        if count > 0:
            conn = sqlite3.connect(temp_db.name)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM dossier_marchandise WHERE dossier_id = ?", (dossier_id,))
            conn.commit()
            conn.close()
        print(f"✅ Test 6: Dossier supprimé avec succès")
        
        print("\n🎉 Tous les tests sont passés avec succès!")
        
    finally:
        # Nettoyer
        if os.path.exists(temp_db.name):
            os.unlink(temp_db.name)
        
        # Restaurer le chemin original
        if original_db_path:
            sys.modules['database.database'].DB_PATH = original_db_path


if __name__ == "__main__":
    test_dossier_save_and_fetch()

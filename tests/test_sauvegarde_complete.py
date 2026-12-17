"""
Test pour vérifier que toutes les données sont bien sauvegardées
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
import json

# Mock PyQt5 pour les tests
class MockQMessageBox:
    @staticmethod
    def warning(*args, **kwargs):
        pass
    @staticmethod
    def information(*args, **kwargs):
        pass
    @staticmethod
    def critical(*args, **kwargs):
        pass

sys.modules['PyQt5'] = type(sys)('PyQt5')
sys.modules['PyQt5.QtWidgets'] = type(sys)('PyQt5.QtWidgets')
sys.modules['PyQt5.QtWidgets'].QMessageBox = MockQMessageBox

from database.database import (
    get_connection, ensure_tables,
    save_dossier, fetch_dossier, fetch_dossier_marchandises
)


def test_sauvegarde_complete():
    """Test que toutes les données sont bien sauvegardées"""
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
        
        # Données complètes d'un dossier
        dossier_data = {
            "dossier_no": "TEST-COMPLETE-001",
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
            "remarques": "Remarques de test complètes",
            "services_json": json.dumps({
                "dedouanement": True,
                "bad": False,
                "depotage": True,
                "franchise": False,
                "declaration": True,
                "autres": True,
                "autres_details": "Service supplémentaire"
            }),
            "documents_json": json.dumps({
                "facture": True,
                "liste_colisage": True,
                "annexe_1": False,
                "annexe_6": True,
                "attestation": True,
                "bsc": True,
                "bl": True
            }),
            "transitaires_json": json.dumps([
                {"nom": "Transitaire 1", "adresse": "Adr1", "nif": "NIF1", "stat": "STAT1"},
                {"nom": "Transitaire 2", "adresse": "Adr2", "nif": "NIF2", "stat": "STAT2"}
            ]),
            "marchandises": [
                {
                    "numero": 1,
                    "designation": "Marchandise 1",
                    "nomenclature": "NOM-001",
                    "quantite": "100",
                    "unite": "UNIT",
                    "prix_unitaire": "50.00",
                    "prix_total_usd": "5000.00",
                    "prix_total_eur": "4600.00"
                },
                {
                    "numero": 2,
                    "designation": "Marchandise 2",
                    "nomenclature": "NOM-002",
                    "quantite": "50",
                    "unite": "KGS",
                    "prix_unitaire": "100.00",
                    "prix_total_usd": "5000.00",
                    "prix_total_eur": "4600.00"
                }
            ]
        }
        
        # Sauvegarder
        dossier_id = save_dossier(dossier_data)
        assert dossier_id is not None, "Le dossier devrait être sauvegardé"
        print(f"✅ Dossier sauvegardé avec ID: {dossier_id}")
        
        # Vérifier toutes les données
        dossier = fetch_dossier("TEST-COMPLETE-001")
        assert dossier is not None, "Le dossier devrait exister"
        
        expected = {
            "dossier_no": "TEST-COMPLETE-001",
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
            "remarques": "Remarques de test complètes",
        }
        for key, value in expected.items():
            assert dossier[key] == value, f"{key} (trouvé: {dossier[key]})"

        services = json.loads(dossier["services_json"])
        assert services["dedouanement"] == True, "Service dédouanement"
        assert services["autres_details"] == "Service supplémentaire", "Détails autres services"

        documents = json.loads(dossier["documents_json"])
        assert documents["facture"] == True, "Document facture"
        assert documents["annexe_1"] == False, "Document annexe 1"

        transitaires = json.loads(dossier["transitaires_json"])
        assert len(transitaires) == 2, "Nombre de transitaires"
        assert transitaires[0]["nom"] == "Transitaire 1", "Nom transitaire 1"
        
        # Vérifier les marchandises
        marchandises = fetch_dossier_marchandises(dossier_id)
        assert len(marchandises) == 2, "Nombre de marchandises"
        assert marchandises[0][1] == "Marchandise 1", "Désignation marchandise 1"
        assert marchandises[0][2] == "NOM-001", "Nomenclature marchandise 1"
        assert marchandises[0][3] == "100", "Quantité marchandise 1"
        assert marchandises[0][4] == "UNIT", "Unité marchandise 1"
        assert marchandises[0][5] == "50.00", "Prix unitaire marchandise 1"
        assert marchandises[0][6] == "5000.00", "Prix total USD marchandise 1"
        assert marchandises[0][7] == "4600.00", "Prix total EUR marchandise 1"
        
        print("\n✅ Tous les champs sont correctement sauvegardés !")
        print("✅ Services JSON sauvegardés")
        print("✅ Documents JSON sauvegardés")
        print("✅ Transitaires JSON sauvegardés")
        print("✅ Marchandises sauvegardées avec tous les détails")
        print("\n🎉 Test de sauvegarde complète réussi !")
        
    finally:
        # Nettoyer
        if os.path.exists(temp_db.name):
            os.unlink(temp_db.name)
        
        # Restaurer le chemin original
        if original_db_path:
            sys.modules['database.database'].DB_PATH = original_db_path


if __name__ == "__main__":
    test_sauvegarde_complete()

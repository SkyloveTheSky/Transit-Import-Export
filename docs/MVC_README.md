# Réorganisation MVC

✅ Objectif : séparer la logique métier (controllers) des vues (UI) et des structures de données (models).

Structure principale ajoutée/modifiée :

- `src/controllers/condtions.py` : contient désormais `DossierConditions` **et** les controllers métier : `ClientController`, `FournisseurController`, `TransitaireController`, `EntrepriseController`.
- `src/Models/entities.py` : dataclasses pour `Client`, `Fournisseur`, `Transitaire`, `Entreprise`.
- UI (`src/Models/*.py`) : refactorées pour appeler les controllers au lieu d'exécuter SQL directement.

Points importants :
- Les controllers centralisent l'accès à la BD via `get_connection()` (défini dans `src/database/database.py`).
- **Toutes les requêtes SQL sont centralisées dans** `src/database/database.py` (fonctions `fetch_*` / `save_*` / `delete_*`).
- Les vues émettent des signaux (ex : `saved`) lorsque des modifications importantes sont effectuées.
- Tests rapides :
  - Import check : `./env/bin/python -c "import sys; sys.path.append('src'); import Models.Add_client, Models.add_fournisseur, Models.Add_transitaire, Models.parametre_entreprise, Views.import_form, controllers.condtions; print('imports OK')"`

Prochaines étapes recommandées :
- Ajouter tests unitaires pour les controllers
- Étendre les models avec méthodes de validation si nécessaire
- Nettoyer les anciens imports et la documentation utilisateur

# Transit Import / Export

Logiciel de bureau Windows pour la gestion des dossiers de transit. Il fonctionne entièrement hors ligne.

## Démarrer

Double-cliquez sur `dist/Transit-Import-Export.exe`. C'est le seul fichier à transmettre aux autres postes.

## Accès administrateur initial

Sur une installation neuve, le logiciel crée automatiquement ce compte :

- Identifiant : `admin`
- Mot de passe : `Transit2026`

Changez ce mot de passe dès la première connexion. Les comptes existants d'un poste ne sont jamais remplacés.

## Développement

Depuis le code source (Node.js requis) :

- `npm install` installe les dépendances.
- `npm start` lance le logiciel.
- `npm test` exécute les tests unitaires.
- `npm run test:e2e` exécute le test complet de l'application.
- `npm run dist` reconstruit l'exécutable.

## Données

La base SQLite, les PDF archivés et les sauvegardes se trouvent dans `%APPDATA%\Transit Import Export\donnees`. La base est créée au premier lancement.

## Organisation du code

- `app/main/main.js` : fenêtre Electron, impression et conversion PDF.
- `app/main/db.js` : base de données.
- `app/main/service.js` : actions et contrôle des droits.
- `app/main/templates.js` : modèles des documents PDF.
- `app/main/excel.js` : exports Excel.
- `app/shared/core.js` : règles métier et calculs.
- `app/shared/validate.js` : règles de saisie.
- `app/main/errors.js` : messages d'erreur.
- `app/ui/` : interface HTML, CSS et JavaScript.
- `tests/` : tests unitaires et test complet.

# Guide d'utilisation

## Première utilisation

1. Le compte administrateur « admin » est créé automatiquement au premier lancement sur un poste. Connectez-vous avec le mot de passe initial fourni à l'installation, puis remplacez-le depuis le tableau de bord ou avec l'icône en forme de clé.
2. Ouvrez Paramétrage puis Entreprise et documents. Renseignez la société, le signataire, le logo et la signature : ces informations remplissent automatiquement tous les PDF.
3. Dans l'onglet Utilisateurs, créez un compte par personne. Un utilisateur saisit les dossiers et génère les documents. Un compte en lecture seule consulte, télécharge et imprime.

## Créer un dossier

1. Ouvrez Import ou Export, cliquez sur Nouveau dossier et choisissez le mode de transport. Les libellés s'adaptent au maritime, à l'aérien ou à la route.
2. Laissez le numéro de dossier vide pour qu'il soit attribué automatiquement (par exemple SI-001-26).
3. Ajoutez autant de fournisseurs ou de clients, de factures, de BL/AWB et de conteneurs que nécessaire. Un partenaire déjà utilisé est proposé pendant la saisie et ses coordonnées se remplissent seules.
4. Les champs marqués « Auto » sont calculés à partir des autres données si vous les laissez vides.
5. Enregistrez avec le bouton Enregistrer ou Ctrl+S.

## Contrôle de la saisie

1. Pour enregistrer un dossier, la date d'ouverture et le nom d'au moins un fournisseur ou client sont obligatoires. Chaque article doit avoir une désignation, une quantité, une unité et une devise.
2. Les quantités, poids et montants doivent être des nombres positifs. Le poids net ne peut pas dépasser le poids brut et les dates de transport doivent se suivre.
3. En cas d'erreur, le champ concerné est encadré en rouge. Cliquez sur un message de la liste pour y accéder.
4. L'aperçu d'un document est toujours disponible. Sa génération et son impression demandent les informations de l'entreprise et les données propres au document.

## Saisir les marchandises

1. Dans l'onglet Marchandises, cochez les régimes puis ajoutez les articles. Saisissez la quantité et le prix unitaire pour obtenir le total, ou la quantité et le total pour obtenir le prix unitaire.
2. Le bouton Coller depuis Excel importe plusieurs lignes d'un coup, dans l'ordre : désignation, nomenclature, quantité, unité, prix unitaire, prix total, devise.
3. En import, une Annexe I est produite par régime et par devise. Cochez la colonne Annexe VI pour les articles concernés, puis indiquez la quantité utilisée par pièce.

## Intrants en export

1. L'onglet Intrants alimente à la fois l'Annexe II, l'Annexe VI et la fiche de production.
2. La quantité restante vaut la quantité entrée moins la quantité déjà consommée et la quantité à imputer. Les pourcentages sont calculés automatiquement.

## Générer les documents

1. Complétez si besoin l'onglet Ordres de transit, puis ouvrez l'onglet Documents. Le dossier est enregistré automatiquement avant toute génération.
2. Aperçu affiche le PDF et permet de le télécharger. Générer conserve une copie datée dans les documents archivés. Imprimer envoie le nombre d'exemplaires choisi à l'imprimante.
3. Le numéro d'ordre de transit est attribué à la première génération ou impression et reste le même pour ce dossier.

## Suivi, recherche et archives

1. Dans Suivi des dossiers, changez le statut directement dans la liste. L'onglet Suivi du dossier contient les étapes de traitement et l'historique des modifications.
2. Recherche / Historique permet de filtrer par numéro, partenaire et dates, et de consulter le journal des actions.
3. Un dossier archivé reste consultable dans Archives. Désarchivez-le pour le modifier. Seul un administrateur peut supprimer un dossier.
4. Les boutons Excel et PDF exportent la liste affichée.

## Sauvegardes

1. La base est sauvegardée automatiquement au démarrage, toutes les quatre heures et à la fermeture.
2. Dans Paramétrage puis Sauvegardes, l'administrateur peut exporter la base sur une clé USB ou restaurer une sauvegarde.
3. Les PDF archivés sont stockés dans le sous-dossier « documents » du dossier de données. Copiez ce dossier entier pour une sauvegarde complète.

'use strict';
/* Guide d'utilisation. */
const HELP = [
  ['Première utilisation', [
    "Le compte administrateur « admin » est créé automatiquement au premier lancement sur un poste. Connectez-vous avec le mot de passe initial fourni à l'installation, puis remplacez-le depuis le tableau de bord ou avec l'icône en forme de clé.",
    "Ouvrez Paramétrage puis Entreprise et documents. Renseignez la société, le signataire, le logo et la signature : ces informations remplissent automatiquement tous les PDF.",
    "Dans l'onglet Utilisateurs, créez un compte par personne. Un utilisateur saisit les dossiers et génère les documents. Un compte en lecture seule consulte, télécharge et imprime.",
  ]],
  ['Créer un dossier', [
    "Ouvrez Import ou Export, cliquez sur Nouveau dossier et choisissez le mode de transport. Les libellés s'adaptent au maritime, à l'aérien ou à la route.",
    "Laissez le numéro de dossier vide pour qu'il soit attribué automatiquement (par exemple SI-001-26).",
    "Ajoutez autant de fournisseurs ou de clients, de factures, de BL/AWB et de conteneurs que nécessaire. Un partenaire déjà utilisé est proposé pendant la saisie et ses coordonnées se remplissent seules.",
    "Les champs marqués « Auto » sont calculés à partir des autres données si vous les laissez vides.",
    "Enregistrez avec le bouton Enregistrer ou Ctrl+S.",
  ]],
  ['Saisir les marchandises', [
    "Dans l'onglet Marchandises, cochez les régimes puis ajoutez les articles. Saisissez la quantité et le prix unitaire pour obtenir le total, ou la quantité et le total pour obtenir le prix unitaire.",
    "Le bouton Coller depuis Excel importe plusieurs lignes d'un coup, dans l'ordre : désignation, nomenclature, quantité, unité, prix unitaire, prix total, devise.",
    "En import, une Annexe I est produite par régime et par devise. Cochez la colonne Annexe VI pour les articles concernés, puis indiquez la quantité utilisée par pièce.",
  ]],
  ['Intrants en export', [
    "L'onglet Intrants alimente à la fois l'Annexe II, l'Annexe VI et la fiche de production.",
    "La quantité restante vaut la quantité entrée moins la quantité déjà consommée et la quantité à imputer. Les pourcentages sont calculés automatiquement.",
  ]],
  ['Générer les documents', [
    "Complétez si besoin l'onglet Ordres de transit, puis ouvrez l'onglet Documents. Le dossier est enregistré automatiquement avant toute génération.",
    "Aperçu affiche le PDF et permet de le télécharger. Générer conserve une copie datée dans les documents archivés. Imprimer envoie le nombre d'exemplaires choisi à l'imprimante.",
    "Le numéro d'ordre de transit est attribué à la première génération ou impression et reste le même pour ce dossier.",
  ]],
  ['Suivi, recherche et archives', [
    "Dans Suivi des dossiers, changez le statut directement dans la liste. L'onglet Suivi du dossier contient les étapes de traitement et l'historique des modifications.",
    "Recherche / Historique permet de filtrer par numéro, partenaire et dates, et de consulter le journal des actions.",
    "Un dossier archivé reste consultable dans Archives. Désarchivez-le pour le modifier. Seul un administrateur peut supprimer un dossier.",
    "Les boutons Excel et PDF exportent la liste affichée.",
  ]],
  ['Sauvegardes', [
    "La base est sauvegardée automatiquement au démarrage, toutes les quatre heures et à la fermeture.",
    "Dans Paramétrage puis Sauvegardes, l'administrateur peut exporter la base sur une clé USB ou restaurer une sauvegarde.",
    "Les PDF archivés sont stockés dans le sous-dossier « documents » du dossier de données. Copiez ce dossier entier pour une sauvegarde complète.",
  ]],
];
function helpView(main) {
  main.replaceChildren(pageHead("Guide d'utilisation"), ...HELP.map(([t, items]) => card(t, h('ol', { class: 'help' }, items.map((i) => h('li', {}, i))))));
}

'use strict';
/* Traduit les exceptions en messages compréhensibles. */

const CODES = {
  EBUSY: 'Le fichier est ouvert dans un autre programme. Fermez-le puis réessayez.',
  EPERM: "Accès refusé. Le fichier est peut-être ouvert ailleurs ou le dossier est protégé.",
  EACCES: 'Accès refusé à ce fichier ou dossier.',
  ENOENT: 'Fichier ou dossier introuvable.',
  ENOSPC: 'Espace disque insuffisant.',
  EROFS: 'Ce support est en lecture seule.',
  ENAMETOOLONG: 'Le chemin du fichier est trop long.',
  EMFILE: 'Trop de fichiers ouverts. Redémarrez le logiciel.',
};
const SQLITE = {
  5: 'La base de données est occupée. Réessayez.',
  6: 'La base de données est occupée. Réessayez.',
  8: 'La base de données est en lecture seule.',
  10: 'Erreur de lecture ou d’écriture sur le disque.',
  11: 'La base de données est endommagée. Restaurez une sauvegarde.',
  13: 'Espace disque insuffisant.',
  14: "Impossible d'ouvrir la base de données.",
  19: 'Cette opération entre en conflit avec des données existantes.',
  26: "Ce fichier n'est pas une base de données valide.",
};

function describe(err) {
  if (err && err.user) return { error: err.message, errors: err.errors, log: false };
  const code = err && err.code;
  let error = CODES[code];
  if (code === 'ERR_SQLITE_ERROR') error = SQLITE[(err.errcode || 0) & 0xff] || 'Erreur de base de données.';
  return { error: error || 'Une erreur inattendue est survenue. Le détail a été enregistré dans erreurs.log.', log: true };
}

module.exports = { describe };

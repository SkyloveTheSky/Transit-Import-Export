/* Règles de saisie, appliquées dans l'interface et dans le processus principal. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./core'));
  else root.Validate = factory(root.Core);
})(typeof self !== 'undefined' ? self : this, function (C) {
  'use strict';

  const fail = (msg, errors) => { const e = new Error(msg); e.user = true; if (errors) e.errors = errors; throw e; };
  const isObj = (o) => o !== null && typeof o === 'object' && !Array.isArray(o);
  const own = (o, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(o, k);
  const id = (v) => (Number.isSafeInteger(v) && v > 0 ? v : fail('Identifiant invalide.'));
  const str = (v) => (typeof v === 'string' ? v.trim() : typeof v === 'number' && isFinite(v) ? String(v) : '');
  const has = (v) => str(v) !== '';
  const REQ = 'Ce champ est obligatoire.';

  function check(errors) {
    if (!errors.length) return;
    const e = errors[0];
    fail(errors.length === 1 ? `${e.label} : ${e.msg}` : `${errors.length} erreurs à corriger. ${e.label} : ${e.msg}`, errors);
  }

  /* ---------- règles élémentaires ---------- */
  const MAX = 1e13;
  const R = {
    text: (v) => (str(v).length > 200 ? '200 caractères maximum.' : ''),
    long: (v) => (str(v).length > 3000 ? '3000 caractères maximum.' : ''),
    num(v) {
      const n = C.parseNum(v);
      if (isNaN(n)) return 'Saisissez un nombre valide.';
      if (n < 0) return 'La valeur ne peut pas être négative.';
      return n > MAX ? 'Valeur trop grande.' : '';
    },
    pos: (v) => R.num(v) || (C.num(v) > 0 ? '' : 'La valeur doit être supérieure à 0.'),
    int: (v) => R.num(v) || (Number.isInteger(C.num(v)) ? '' : 'Saisissez un nombre entier.'),
    range: (a, b) => (v) => { const n = C.parseNum(v); return Number.isInteger(n) && n >= a && n <= b ? '' : `Saisissez un entier entre ${a} et ${b}.`; },
    date(v) {
      const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(str(v));
      if (!m) return 'Date invalide.';
      const t = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
      if (t.getUTCMonth() !== +m[2] - 1 || t.getUTCDate() !== +m[3]) return 'Date invalide.';
      return +m[1] < 1990 || +m[1] > 2100 ? 'La date doit être comprise entre 1990 et 2100.' : '';
    },
    email: (v) => R.text(v) || (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(str(v)) ? '' : 'Adresse e-mail invalide.'),
    phone: (v) => (/^[+\d\s().\/;,-]{3,60}$/.test(str(v)) && /\d/.test(str(v)) ? '' : 'Numéro de téléphone invalide.'),
    hs: (v) => (/^\d[\d.\s-]*$/.test(str(v)) && /^\d{4,12}$/.test(str(v).replace(/\D/g, '')) ? '' : 'La nomenclature doit contenir de 4 à 12 chiffres.'),
    cur: (v) => (/^[A-Za-z]{3}$/.test(str(v)) ? '' : 'Code devise à 3 lettres attendu (ex. USD).'),
    unit: (v) => (/^[\p{L}\d²³\/. -]{1,12}$/u.test(str(v)) ? '' : 'Unité invalide (12 caractères maximum).'),
    regime: (v) => (/^[\p{L}\d. -]{1,12}$/u.test(str(v)) ? '' : 'Régime invalide (ex. IM5).'),
    ref: (v) => (/^[\p{L}\d][\p{L}\d ._\/#-]{0,39}$/u.test(str(v)) ? '' : 'Utilisez au plus 40 lettres, chiffres ou signes - _ . / #'),
    login: (v) => (/^[\p{L}\d._@-]{3,40}$/u.test(str(v)) ? '' : 'De 3 à 40 caractères, sans espace.'),
    prefix: (v) => (/^[A-Za-z0-9]{1,10}$/.test(str(v)) ? '' : 'De 1 à 10 lettres ou chiffres.'),
    password(v) {
      if (typeof v !== 'string' || v.length < 6) return 'Le mot de passe doit contenir au moins 6 caractères.';
      if (v.length > 128) return 'Le mot de passe ne peut pas dépasser 128 caractères.';
      return v.trim() ? '' : 'Le mot de passe ne peut pas contenir uniquement des espaces.';
    },
  };

  // Collecteur d'erreurs pour un objet.
  function collector() {
    const errors = [];
    const on = (o, ctx = {}) => {
      const add = (key, label, msg) => { errors.push({ ...ctx, key, label, msg }); return false; };
      const opt = (key, label, rule = R.text) => { if (!has(o[key])) return true; const m = rule(o[key]); return m ? add(key, label, m) : true; };
      const req = (key, label, rule = R.text) => (has(o[key]) ? opt(key, label, rule) : add(key, label, REQ));
      const oneOf = (key, label, list) => (list.includes(o[key]) ? true : add(key, label, 'Choix invalide.'));
      return { add, opt, req, oneOf };
    };
    return { errors, on };
  }

  function contact(c, o) {
    c.opt('adresse', 'Adresse', R.long); c.opt('pays', 'Pays'); c.opt('nif', 'NIF'); c.opt('stat', 'STAT');
    c.opt('telephone', 'Téléphone', R.phone); c.opt('fax', 'Fax', R.phone); c.opt('email', 'E-mail', R.email);
  }

  /* ---------- comptes, partenaires, paramètres ---------- */
  function user(u) {
    if (!isObj(u)) fail('Données utilisateur invalides.');
    const { errors, on } = collector(); const c = on(u);
    c.req('identifiant', 'Identifiant', R.login); c.opt('nom', 'Nom complet'); c.opt('email', 'E-mail', R.email);
    if (!own(C.ROLES, u.role)) c.add('role', 'Rôle', 'Choix invalide.');
    if (!u.id || u.password) { const m = R.password(u.password); if (m) c.add('password', 'Mot de passe', m); }
    return errors;
  }
  function partner(p) {
    if (!isObj(p)) fail('Données du partenaire invalides.');
    if (!['fournisseur', 'client', 'transitaire'].includes(p.kind)) fail('Type de partenaire invalide.');
    const { errors, on } = collector(); const c = on(p);
    c.req('nom', 'Nom'); contact(c, p);
    return errors;
  }
  function cleanSettings(s) {
    const out = {};
    for (const [k, def] of Object.entries(C.DEFAULT_SETTINGS)) {
      const v = s[k] === undefined ? def : s[k];
      out[k] = typeof def === 'boolean' ? v !== false : str(v);
    }
    for (const k of ['prefixeImport', 'prefixeExport', 'prefixeOT']) out[k] = out[k] || C.DEFAULT_SETTINGS[k];
    return out;
  }
  function settings(s) {
    const { errors, on } = collector(); const c = on(s);
    for (const k of ['nom', 'commune', 'region', 'nif', 'stat', 'rcs', 'registreExport', 'responsable', 'qualite', 'ville', 'villeCourte', 'bureau', 'entete']) c.opt(k, 'Champ');
    c.opt('adresse', 'Adresse', R.long); c.opt('telephone', 'Téléphone', R.phone); c.opt('fax', 'Fax', R.phone); c.opt('email', 'E-mail', R.email);
    c.opt('piedPage', 'Pied de page', R.long); c.opt('texteAttestation', "Texte de l'attestation", R.long);
    if (!/^#[0-9a-fA-F]{6}$/.test(s.couleur)) c.add('couleur', 'Couleur', 'Couleur invalide.');
    for (const [k, l] of [['logo', 'Logo'], ['signature', 'Signature']]) {
      if (!s[k]) continue;
      if (!/^data:image\/(png|jpeg|gif|webp);base64,[A-Za-z0-9+/=]+$/.test(s[k])) c.add(k, l, 'Image non prise en charge (PNG, JPEG, GIF ou WebP).');
      else if (s[k].length > 6e6) c.add(k, l, 'Image trop volumineuse.');
    }
    const a = c.req('prefixeImport', 'Préfixe Import', R.prefix), b = c.req('prefixeExport', 'Préfixe Export', R.prefix);
    c.req('prefixeOT', 'Préfixe ordre de transit', R.prefix);
    if (a && b && s.prefixeImport.toUpperCase() === s.prefixeExport.toUpperCase()) c.add('prefixeExport', 'Préfixe Export', 'Doit être différent du préfixe Import.');
    c.req('sauvegardesMax', 'Sauvegardes conservées', R.range(1, 365));
    return errors;
  }

  function filters(f) {
    if (!isObj(f)) fail('Filtres invalides.');
    const out = { archive: f.archive === 'all' ? 'all' : !!f.archive };
    for (const k of ['q', 'numero', 'partenaire']) out[k] = str(f[k]).slice(0, 200);
    for (const [k, list] of [['type', C.DOCS], ['mode', C.MODES], ['statut', C.STATUTS]]) {
      if (f[k] && !own(list, f[k])) fail('Filtre invalide.');
      out[k] = f[k] || '';
    }
    for (const k of ['from', 'to']) { out[k] = str(f[k]); if (out[k] && R.date(out[k])) fail(R.date(out[k])); }
    if (out.from && out.to && out.from > out.to) fail('La date de début doit précéder la date de fin.');
    if (f.dossierId) out.dossierId = id(f.dossierId);
    out.limit = Number.isInteger(f.limit) && f.limit > 0 ? f.limit : 300;
    return out;
  }

  /* ---------- dossier ---------- */
  const ROWS = {
    partenaires: [C.newPartner, 50], factures: [C.newInvoice, 200], refs: [C.newRef, 50], conteneurs: [C.newContainer, 200],
    dau: [() => ({ id: C.uid(), regime: '', numero: '', date: '' }), 50], transitaires: [C.newForwarder, 20],
    joints: [() => ({ nom: '', nb: '1', original: true }), 100], articles: [C.newArticle, 2000], intrants: [C.newInput, 2000],
  };
  const UPPER = new Set(['devise', 'unite', 'uniteColis', 'regime']);
  function copy(src, shape) {
    const out = {};
    for (const [k, def] of Object.entries(shape)) {
      const v = src[k] === undefined || src[k] === null ? def : src[k];
      if (typeof def === 'boolean') out[k] = !!v;
      else if (!Array.isArray(def)) out[k] = UPPER.has(k) ? str(v).toUpperCase() : str(v);
    }
    return out;
  }
  // Ne conserve que les champs connus, avec le bon type.
  function clean(d) {
    const shape = C.blank(d.type, d.mode);
    const out = copy(d, shape);
    if (d.id !== undefined) out.id = d.id;
    for (const k of Object.keys(shape)) {
      if (!Array.isArray(shape[k])) continue;
      const list = d[k];
      if (!Array.isArray(list)) fail('Données du dossier invalides.');
      if (ROWS[k]) {
        const [make, max] = ROWS[k];
        if (list.length > max) fail(`Trop de lignes (${max} maximum).`);
        out[k] = list.map((r) => (isObj(r) ? copy(r, make()) : fail('Données du dossier invalides.')));
      } else out[k] = [...new Set(list.slice(0, 100).map(str).filter(Boolean))];
    }
    return out;
  }

  const LONG = ['remarques', 'instructions', 'mentions', 'notify', 'docsRetour', 'transformation', 'remarquesProd'];
  function dossier(d) {
    const { errors, on } = collector();
    const exp = d.type === 'export', air = d.mode === 'aerien';
    const who = exp ? 'Client' : 'Fournisseur';
    const at = (tab) => on(d, { tab });
    const rows = (list, tab, fn) => d[list].forEach((r, i) => fn(on(r, { tab, list, id: list === 'joints' ? r.nom : r.id, row: i + 1 }), r, i));
    const unique = (seen, c, key, label, v) => {
      const k = str(v).toLowerCase(); if (!k) return;
      if (seen.has(k)) c.add(key, label, 'Cette valeur est saisie plusieurs fois.'); seen.add(k);
    };
    const any = (r, keys) => keys.some((k) => has(r[k]));

    const g = at('general');
    if (!own(C.MODES, d.mode)) g.add('mode', 'Type de dossier', 'Choix invalide.');
    if (!own(C.STATUTS, d.statut)) g.add('statut', 'Statut', 'Choix invalide.');
    g.opt('numero', 'Dossier N°', R.ref); g.req('ouvertLe', 'Dossier ouvert le', R.date);
    for (const k of ['traitePar', 'portChargement', 'portDechargement', 'navire', 'voyage', 'compagnie', 'pays', 'bsc', 'autresService', 'tcType']) g.opt(k, 'Champ');
    g.opt('marchandise', 'Marchandise', R.long);

    let seen = new Set();
    if (!d.partenaires.length) g.add('partenaires', who, `Ajoutez au moins un ${who.toLowerCase()}.`);
    rows('partenaires', 'general', (c, p) => { c.req('nom', `${who} — nom`); unique(seen, c, 'nom', who, p.nom); contact(c, p); });
    seen = new Set();
    rows('factures', 'general', (c, f) => {
      c.opt('numero', 'N° facture');
      unique(seen, c, 'numero', 'N° facture', has(f.numero) ? `${f.partenaire}|${f.numero}` : '');
      c.opt('date', 'Date facture', R.date); c.opt('montant', 'Montant', R.num); c.opt('devise', 'Devise', R.cur);
    });
    seen = new Set();
    const ref = C.refLabel(d.type, d.mode);
    rows('refs', 'general', (c, r) => {
      c.opt('numero', ref);
      unique(seen, c, 'numero', ref, r.numero); c.opt('date', `Date ${ref}`, R.date);
    });

    g.opt('colis', 'Quantité (colis)', R.num); g.opt('uniteColis', 'Unité', R.unit);
    const grossOk = g.opt('poidsBrut', 'Poids brut', R.num);
    if (g.opt('poidsNet', 'Poids net', R.num) && grossOk && has(d.poidsNet)) {
      const gross = C.grossWeight(d);
      if (gross && C.num(d.poidsNet) > gross) g.add('poidsNet', 'Poids net', 'Le poids net ne peut pas dépasser le poids brut.');
    }
    g.opt('volume', 'Volume', R.num);
    if (!air) {
      g.opt('tcNombre', 'Nombre de conteneurs', R.range(0, 999));
      seen = new Set();
      rows('conteneurs', 'general', (c, t) => {
        c.opt('type', 'Type'); c.opt('numero', 'N° conteneur'); c.opt('plomb', 'N° plomb');
        unique(seen, c, 'numero', 'N° conteneur', t.numero);
        c.opt('qte', 'Quantité', R.num); c.opt('poids', 'Poids brut', R.num); c.opt('volume', 'Volume', R.num);
      });
    }

    let prev = null;
    for (const [k, l] of C.dates(d.type, d.mode)) {
      if (!g.opt(k, l, R.date) || !has(d[k]) || k === 'empotage') continue;
      if (prev && d[k] < prev.v) g.add(k, l, `Doit être postérieure ou égale à ${prev.l}.`);
      else prev = { v: d[k], l };
    }
    rows('dau', 'general', (c, a) => {
      if (any(a, ['numero', 'date'])) c.req('regime', 'Régime D.A.U', R.regime); else c.opt('regime', 'Régime D.A.U', R.regime);
      c.opt('numero', 'N° D.A.U');
      c.opt('date', 'Date D.A.U', R.date);
    });
    seen = new Set();
    rows('transitaires', 'general', (c, t) => { c.req('nom', 'Transitaire — nom'); unique(seen, c, 'nom', 'Transitaire', t.nom); contact(c, t); });
    rows('joints', 'general', (c, j) => { c.req('nom', 'Document joint'); c.opt('nb', `Nombre ${j.nom}`, R.range(1, 99)); });

    const a = at('articles');
    a.opt('factureTR', 'Facture transitaire'); a.opt('factureTRDate', 'Date facture transitaire', R.date);
    const a6 = !exp || !d.intrants.length;
    rows('articles', 'articles', (c, r) => {
      c.req('designation', 'Désignation', R.long); c.opt('nomenclature', 'Nomenclature', R.hs);
      c.req('qte', 'Quantité', R.pos); c.req('unite', 'Unité', R.unit);
      c.opt('pu', 'Prix unitaire', R.num); c.opt('total', 'Prix total', R.num);
      c.req('devise', 'Devise', R.cur); c.opt('regime', 'Régime', R.regime);
      if (a6 && r.annexe6) { c.opt('parPiece', 'Quantité par pièce', R.num); c.opt('refArticle', 'Référence'); c.opt('obs', 'Observations'); }
    });
    (a6 ? a : at('intrants')).opt('refArticle', 'Référence article');

    if (exp) {
      const n = at('intrants');
      rows('intrants', 'intrants', (c, r) => {
        c.req('designation', 'Intrant'); c.oneOf('categorie', 'Catégorie', ['import', 'local']);
        c.opt('decl', 'N° déclaration'); c.opt('declDate', 'Date déclaration', R.date); c.opt('refImp', 'Réf. import');
        c.opt('nomenclature', 'Nomenclature', R.hs); c.opt('pays', 'Pays');
        const ok = [c.opt('entree', 'Qté entrée', R.num), c.opt('consomme', 'Déjà consommée', R.num), c.req('qte', 'Qté à imputer', R.pos)].every(Boolean);
        if (ok && has(r.entree) && C.inputRemaining(r) < 0) c.add('qte', 'Qté à imputer', 'Dépasse la quantité disponible.');
        c.req('unite', 'Unité', R.unit); c.opt('fob', 'Valeur FOB', R.num); c.opt('parPiece', 'Quantité par pièce', R.num);
        c.opt('article', 'Référence'); c.opt('obs', 'Observations');
      });
      n.opt('prixUsine', 'Prix départ usine', R.num); n.opt('valeurDouane', 'Valeur en douane', R.num); n.opt('mainOeuvre', "Main-d'œuvre", R.num);
      n.opt('tracabilite', 'Traçabilité'); n.opt('bureau', 'Bureau de douane');
      n.opt('transformation', 'Transformation', R.long); n.opt('remarquesProd', 'Remarques', R.long);
    }
    a.opt('remarques', 'Remarques', R.long);

    const t = at('transit');
    t.opt('otNumero', 'N° ordre de transit', R.ref); t.opt('dateDoc', 'Date des documents', R.date);
    for (const k of ['typeExpedition', 'destinationFinale', 'bureau', 'acheminementPar', 'assurePar', 'expert', 'facturerA', 'livrerA', 'paiement', 'consignee', 'preCarriage', 'lieuReception', 'lieuLivraison']) if (!(exp && k === 'bureau')) t.opt(k, 'Champ');
    for (const k of LONG.slice(1, 5)) t.opt(k, 'Champ', R.long);
    if (!exp) {
      if (d.assurance === 'par') t.req('assurePar', 'Assurée par');
      if (d.acheminement.includes('par')) t.req('acheminementPar', 'Acheminé par');
    }
    const s = at('suivi');
    s.opt('debutTraitement', 'Début du traitement', R.date); s.opt('manquant', 'Dossier manquant');
    return errors;
  }

  // Conditions minimales pour émettre un document. L'aperçu reste toujours possible.
  function document(d, key, s) {
    if (!has(s && s.nom)) return "Renseignez l'entreprise dans Paramétrage.";
    if (key.startsWith('ot_') && !d.transitaires.some((t) => has(t.nom))) return 'Ajoutez un transitaire.';
    if (key === 'attestation' && !d.factures.some((f) => has(f.numero))) return 'Ajoutez une facture.';
    if (key === 'annexe1' && !d.articles.length) return 'Ajoutez au moins un article.';
    if ((key === 'annexe2' || key === 'production') && !d.intrants.length) return 'Ajoutez au moins un intrant.';
    if (key === 'annexe2' && !d.articles.length) return 'Ajoutez au moins un article.';
    if (key === 'annexe6') {
      const lines = C.annexe6Lines(d);
      if (!lines.length) return "Aucun élément coché pour l'Annexe VI.";
      if (lines.some((l) => !has(l.qte))) return 'Indiquez la quantité utilisée par pièce.';
    }
    return '';
  }

  return { R, fail, check, isObj, own, id, user, partner, settings, cleanSettings, filters, clean, dossier, document };
});

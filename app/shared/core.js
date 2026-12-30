/* Règles métier partagées entre l'interface et le processus principal. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.Core = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const ROLES = { admin: 'Administrateur', user: 'Utilisateur', lecture: 'Lecture seule' };
  const STATUTS = { en_cours: 'En cours', en_attente: 'En attente', termine: 'Terminé' };
  const MODES = { maritime: 'Maritime', aerien: 'Aérien', route: 'Route' };

  const UNITS = [
    ['PCS', 'Pièce'], ['U', 'Unité'], ['EA', 'Chaque'], ['SET', 'Ensemble'], ['PR', 'Paire'],
    ['DZ', 'Douzaine'], ['GRS', 'Grosse'], ['C', 'Centaine'], ['K', 'Millier'],
    ['KGS', 'Kilogramme'], ['KGM', 'Kilogramme (douane)'], ['G', 'Gramme'], ['MG', 'Milligramme'],
    ['T', 'Tonne'], ['LB', 'Livre'], ['OZ', 'Once'], ['CT', 'Carat'],
    ['M', 'Mètre'], ['CM', 'Centimètre'], ['MM', 'Millimètre'], ['KM', 'Kilomètre'],
    ['YD', 'Yard'], ['FT', 'Pied'], ['IN', 'Pouce'],
    ['M2', 'Mètre carré'], ['CM2', 'Centimètre carré'], ['FT2', 'Pied carré'],
    ['M3', 'Mètre cube'], ['L', 'Litre'], ['ML', 'Millilitre'], ['HL', 'Hectolitre'], ['GAL', 'Gallon'],
    ['RLX', 'Rouleau'], ['CO', 'Cône'], ['BOB', 'Bobine'], ['LOT', 'Lot'],
    ['PKGS', 'Colis'], ['CTNS', 'Cartons'], ['BOX', 'Boîte'], ['BAG', 'Sac'], ['BALE', 'Balle'],
    ['PLT', 'Palette'], ['DRM', 'Fût'], ['BTL', 'Bouteille'], ['CAN', 'Bidon'], ['CRT', 'Caisse'],
    ['BDL', 'Fardeau'], ['SHT', 'Feuille'], ['REAM', 'Rame'], ['TUBE', 'Tube'],
    ['KWH', 'Kilowattheure'], ['H', 'Heure'],
  ];
  const CURRENCIES = ['USD', 'EUR', 'MGA', 'CNY', 'GBP', 'JPY', 'CHF', 'INR', 'AED', 'ZAR', 'MUR', 'HKD', 'CAD', 'AUD', 'TRY', 'PKR', 'THB', 'KRW', 'SGD', 'MAD'];
  const TC_TYPES = ["20' ST", "40' ST", "40' HC", "45' HC", "20' RF", "40' RF", "20' OT", "40' OT", "20' FR", "40' FR"];

  const ISO = ('AD AE AF AG AI AL AM AO AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GT GU GW GY HK HN HR HT HU ID IE IL IM IN IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG US UY UZ VA VC VE VG VI VN VU WF WS XK YE YT ZA ZM ZW').split(' ');
  let _countries;
  function countries() {
    if (!_countries) {
      const dn = new Intl.DisplayNames(['fr'], { type: 'region' });
      _countries = ISO.map((c) => [c, dn.of(c)]).sort((a, b) => a[1].localeCompare(b[1], 'fr'));
    }
    return _countries;
  }
  function countryCode(name) {
    const n = String(name || '').trim().toLowerCase();
    if (!n) return '';
    const alias = { china: 'CN', usa: 'US', 'united states': 'US', turkey: 'TR', turquie: 'TR', india: 'IN', germany: 'DE', italy: 'IT', spain: 'ES', mauritius: 'MU', 'south africa': 'ZA', 'united kingdom': 'GB', uk: 'GB', japan: 'JP', 'south korea': 'KR', vietnam: 'VN' };
    if (alias[n]) return alias[n];
    const hit = countries().find(([c, l]) => c.toLowerCase() === n || l.toLowerCase() === n);
    if (hit) return hit[0];
    const en = new Intl.DisplayNames(['en'], { type: 'region' });
    return ISO.find((c) => String(en.of(c)).toLowerCase() === n) || name;
  }

  const DOCS = {
    import: [
      { key: 'couverture', label: 'Couverture dossier', copies: 2 },
      { key: 'ot_cad', label: 'Ordre de transit (transitaire)', copies: 2 },
      { key: 'ot_douane', label: 'Ordre de transit (douane)', copies: 2 },
      { key: 'attestation', label: 'Attestation de non-paiement', copies: 4 },
      { key: 'annexe1', label: 'Annexe I', copies: 4 },
      { key: 'annexe6', label: 'Annexe VI', copies: 4 },
    ],
    export: [
      { key: 'couverture', label: 'Couverture dossier', copies: 2 },
      { key: 'ot_cad', label: 'Ordre de transit (Shipping Order)', copies: 2 },
      { key: 'ot_douane', label: 'Ordre de transit (douane)', copies: 2 },
      { key: 'annexe2', label: 'Annexe II (apurement)', copies: 4 },
      { key: 'annexe6', label: 'Annexe VI', copies: 4 },
      { key: 'production', label: 'Fiche de production', copies: 4 },
    ],
  };

  const LISTS = {
    import: {
      regimes: ['IM59', 'IM56', 'IM4', 'IM5', 'IM7', 'IM8'],
      joints: ['FACTURE', 'LISTE DE COLISAGE', 'CERTIFICAT DE NON PAIEMENT', 'ANNEXE 1', 'ANNEXE 6', 'BSC', 'BL'],
      traitement: ['B.S.C', 'O.T I', 'O.T II', 'A.T.N', 'A.N.X I', 'A.N.X VI', 'A.D MIDAC', 'AUTORISATION MINISTÈRE'],
      dau: ['IM8', 'IM5'],
    },
    export: {
      regimes: ['EX1', 'EX2', 'EX3'],
      joints: ['ANNEXE 6', 'ANNEXE II', "CERTIFICAT D'ORIGINE", 'D.A.U', 'DOMICILIATION', 'FACTURE', 'FICHE DE PRODUIT', 'LISTE DE COLISAGE', 'TEMPLATE VGM'],
      traitement: ['D.O.M', 'O.T I', 'O.T II', 'FICHE DE PRODUCTION', 'A.N.X II', 'A.N.X VI', 'TEMPLATE VGM', 'AUTORISATION MINISTÈRE'],
      dau: ['EX1', 'EX3'],
    },
  };

  function services(type) {
    return ['Dédouanement', 'Obtention du Bon À Délivrer (BAD)', type === 'export' ? 'Empotage' : 'Dépotage', 'Demande de franchise', 'Déclaration', 'Autres'];
  }
  function joints(type, mode) {
    return LISTS[type].joints.map((j) => (j === 'BL' && mode === 'aerien' ? 'AWB' : j));
  }
  function dates(type, mode) {
    const air = mode === 'aerien';
    if (type === 'import') {
      return air
        ? [['d1', 'E.T.D'], ['d3', 'E.T.A TNR'], ['d4', 'E.T.A FACTORY']]
        : [['d1', 'E.T.D'], ['d2', 'E.T.A TMM'], ['d3', 'E.T.A TNR'], ['d4', 'E.T.A FACTORY']];
    }
    return [['d1', 'E.T.D FACTORY'], ['d2', air ? 'E.T.A TNR' : 'E.T.A TMM'], ['d3', air ? 'E.T.D TNR' : 'E.T.D TMM'], ['d4', 'E.T.A'], ['empotage', 'Empotage']];
  }
  function refLabel(type, mode) {
    if (type === 'export') return mode === 'aerien' ? 'AWB / Booking' : 'Booking';
    return mode === 'aerien' ? 'AWB' : mode === 'route' ? 'LTA / CMR' : 'BL';
  }

  const DEFAULT_SETTINGS = {
    nom: '', adresse: '', commune: '', region: '', telephone: '', fax: '', email: '',
    nif: '', stat: '', rcs: '', registreExport: '',
    responsable: '', qualite: '', ville: 'Antananarivo', villeCourte: 'TANA',
    bureau: '', logo: '', signature: '', couleur: '#1f3a8a', entete: '', piedPage: '',
    prefixeImport: 'SI', prefixeExport: 'SE', prefixeOT: 'OT',
    texteAttestation: 'There is no payment and no transfer money from the Consignee {consignee}\nto the above suppliers.\n\nPayment and money transfer will be between suppliers and us, then just\ndeliver the goods to {societe}.\n\nThis certificate argued that right',
    sauvegardeAuto: true, sauvegardesMax: 15,
  };

  /* ---------- nombres et dates ---------- */
  // Lecture stricte : renvoie NaN si la saisie n'est pas un nombre.
  function parseNum(v) {
    if (typeof v === 'number') return isFinite(v) ? v : NaN;
    if (typeof v !== 'string') return NaN;
    let s = v.replace(/[\s\u00a0\u202f]/g, '');
    if (/^-?\d{1,3}(\.\d{3})+,\d*$/.test(s) || /^-?\d{1,3}(\.\d{3}){2,}$/.test(s)) s = s.replace(/\./g, '').replace(',', '.');
    else if (/^-?\d{1,3}(,\d{3})+\.\d*$/.test(s) || /^-?\d{1,3}(,\d{3}){2,}$/.test(s)) s = s.replace(/,/g, '');
    else s = s.replace(',', '.');
    if (!/^-?(\d+\.?\d*|\.\d+)$/.test(s)) return NaN;
    const n = Number(s);
    return isFinite(n) ? n : NaN;
  }
  function num(v) { const n = parseNum(v); return isNaN(n) ? 0 : n; }
  const filled = (v) => v !== null && v !== undefined && String(v).trim() !== '';
  const round = (n, d = 2) => { const f = Math.pow(10, d); return Math.round((n + Number.EPSILON) * f) / f; };
  function fmt(v, d = 2, max) {
    if (!filled(v)) return '';
    return new Intl.NumberFormat('fr-FR', { minimumFractionDigits: d, maximumFractionDigits: max === undefined ? d : max })
      .format(num(v)).replace(/[\u202f\u00a0]/g, ' ');
  }
  const qty = (v) => fmt(v, 0, 3);
  const pad2 = (n) => String(n).padStart(2, '0');
  function today() { const d = new Date(); return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`; }
  function fdate(v, empty = '') {
    if (!v) return empty;
    const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(v);
    return m ? `${m[3]}/${m[2]}/${m[1]}` : v;
  }
  function longDate(v) {
    const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(v || '');
    if (!m) return v || '';
    return new Intl.DateTimeFormat('fr-FR', { day: '2-digit', month: 'long', year: 'numeric' }).format(new Date(+m[1], +m[2] - 1, +m[3]));
  }
  const uid = () => Math.random().toString(36).slice(2, 10);

  /* ---------- calculs ---------- */
  // `changed` : champ modifié. Le dernier prix saisi (pu ou total) sert de base.
  function calcArticle(a, changed) {
    const q = num(a.qte);
    if (filled(a[changed]) && isNaN(parseNum(a[changed]))) return a;
    if (changed === 'pu') a.base = 'pu';
    if (changed === 'total') a.base = 'total';
    const base = a.base || (filled(a.pu) ? 'pu' : 'total');
    if (base === 'pu') {
      if (filled(a.pu) && filled(a.qte)) a.total = String(round(q * num(a.pu), 2));
      else if (!filled(a.pu) && changed === 'pu') a.total = '';
    } else if (filled(a.total) && q) {
      a.pu = String(round(num(a.total) / q, 4));
    } else if (!filled(a.total) && changed === 'total') a.pu = '';
    return a;
  }
  const sum = (arr, f) => round((arr || []).reduce((s, x) => s + num(f(x)), 0), 4);
  function totalsByCurrency(articles) {
    const out = {};
    for (const a of articles || []) {
      const c = a.devise || '';
      out[c] = round((out[c] || 0) + num(a.total), 2);
    }
    return out;
  }
  function invoiceAmount(d, inv) {
    if (filled(inv.montant)) return num(inv.montant);
    return round(sum(d.articles.filter((a) => a.facture === inv.id || (!a.facture && d.factures[0] === inv)), (a) => a.total), 2);
  }
  function invoiceCurrency(d, inv) {
    if (inv.devise) return inv.devise;
    const a = d.articles.find((x) => x.facture === inv.id) || d.articles[0];
    return a ? a.devise : '';
  }
  function dossierValue(d) {
    const t = totalsByCurrency(d.articles);
    if (Object.values(t).some((v) => v)) return t;
    const out = {};
    for (const f of d.factures) {
      if (!filled(f.montant)) continue;
      const c = invoiceCurrency(d, f);
      out[c] = round((out[c] || 0) + num(f.montant), 2);
    }
    return out;
  }
  const valueText = (t) => Object.entries(t).filter(([, v]) => v).map(([c, v]) => `${fmt(v)} ${c}`.trim()).join(' + ');
  const mainCurrency = (d) => (Object.entries(dossierValue(d)).find(([, v]) => v) || [])[0] || (d.articles[0] && d.articles[0].devise) || 'USD';

  function containersSummary(d) {
    if (d.mode === 'aerien') return '';
    if (filled(d.tcNombre)) return `${pad2(d.tcNombre)} x ${d.tcType || ''}`.trim();
    const g = {};
    for (const c of d.conteneurs) if (c.numero || c.type) g[c.type || ''] = (g[c.type || ''] || 0) + 1;
    return Object.entries(g).map(([t, n]) => `${pad2(n)} x ${t}`.trim()).join(' + ');
  }
  const fromTc = (d, k) => (d.mode === 'aerien' ? 0 : sum(d.conteneurs, (c) => c[k]));
  function grossWeight(d) { return filled(d.poidsBrut) ? num(d.poidsBrut) : fromTc(d, 'poids'); }
  function volume(d) { return filled(d.volume) ? num(d.volume) : fromTc(d, 'volume'); }
  const weightText = (d, v) => (v ? `${qty(v)} ${d.unitePoids || 'KGS'}` : '');
  const volumeText = (d) => (volume(d) ? `${qty(volume(d))} m³` : '');
  const packagesText = (d) => (filled(d.colis) ? `${qty(d.colis)} ${d.uniteColis || ''}`.trim() : '');
  const goodsText = (d) => d.marchandise || [...new Set(d.articles.map((a) => a.designation).filter(Boolean))].join(' / ');
  const partnersText = (d) => d.partenaires.map((p) => p.nom).filter(Boolean).join(' / ');
  const refsText = (d) => d.refs.map((r) => r.numero).filter(Boolean).join(' / ');
  const invoicesText = (d) => d.factures.map((f) => f.numero).filter(Boolean).join(' / ');
  const vesselText = (d) => [d.navire, d.voyage].filter(Boolean).join(' / ');
  function dauFor(d, regime) { return d.dau.find((x) => x.regime === regime) || {}; }
  function mainRegime(d) { return d.regimes[0] || (d.articles.find((a) => a.regime) || {}).regime || ''; }
  function articleRegime(d, a) { return a.regime || mainRegime(d); }

  function inputRemaining(i) { return round(num(i.entree) - num(i.consomme) - num(i.qte), 4); }
  function exWorks(d) { return filled(d.prixUsine) ? num(d.prixUsine) : (dossierValue(d)[mainCurrency(d)] || 0); }
  function customsValue(d) { return filled(d.valeurDouane) ? num(d.valeurDouane) : exWorks(d); }
  function inputShare(d, i) { const base = exWorks(d); return base ? (num(i.fob) / base) * 100 : 0; }
  function productionTotals(d) {
    const inputs = sum(d.intrants, (i) => i.fob);
    const total = round(inputs + num(d.mainOeuvre), 4);
    return { inputs, total, qte: sum(d.intrants, (i) => i.qte), pct: (v) => (total ? (num(v) / total) * 100 : 0) };
  }
  function annexe6Lines(d) {
    if (d.type === 'export' && d.intrants.length) {
      return d.intrants.filter((i) => i.annexe6 !== false).map((i) => ({
        ref: i.article || d.refArticle || goodsText(d), designation: i.designation, unite: i.unite,
        qte: filled(i.parPiece) ? i.parPiece : (sum(d.articles, (a) => a.qte) ? round(num(i.qte) / sum(d.articles, (a) => a.qte), 4) : ''),
        obs: i.obs,
      }));
    }
    return d.articles.filter((a) => a.annexe6).map((a) => ({
      ref: a.refArticle || d.refArticle || '', designation: a.designation, unite: a.unite, qte: a.parPiece, obs: a.obs,
    }));
  }

  /* ---------- modèle ---------- */
  const newPartner = () => ({ id: uid(), nom: '', adresse: '', pays: '', nif: '', stat: '', telephone: '', email: '' });
  const newInvoice = (p) => ({ id: uid(), partenaire: p || '', numero: '', date: '', montant: '', devise: '' });
  const newRef = () => ({ id: uid(), numero: '', date: '' });
  const newContainer = (d) => ({ id: uid(), type: (d && d.tcType) || "40' HC", numero: '', plomb: '', qte: '', poids: '', volume: '' });
  const newArticle = (d) => {
    const last = d && d.articles[d.articles.length - 1];
    return {
      id: uid(), designation: '', nomenclature: '', qte: '', unite: last ? last.unite : 'PCS', pu: '', total: '', base: '',
      devise: last ? last.devise : 'USD', regime: last ? last.regime : (d ? mainRegime(d) : ''),
      facture: last ? last.facture : (d && d.factures[0] ? d.factures[0].id : ''),
      annexe6: false, parPiece: '', obs: '', refArticle: '',
    };
  };
  const newInput = (d) => ({
    id: uid(), designation: '', categorie: 'import', decl: '', declDate: '', refImp: '', nomenclature: '',
    entree: '', consomme: '', qte: '', unite: 'U', fob: '', pays: '', parPiece: '', obs: '', article: '', annexe6: true,
  });
  const newForwarder = () => ({ id: uid(), nom: '', adresse: '', nif: '', stat: '', telephone: '', fax: '', email: '' });

  function blank(type, mode, settings, user) {
    const s = Object.assign({}, DEFAULT_SETTINGS, settings || {});
    const p = newPartner();
    const L = LISTS[type];
    return {
      type, mode: mode || 'maritime', numero: '', statut: 'en_cours', archive: false,
      ouvertLe: today(), traitePar: user ? (user.nom || user.identifiant) : '',
      partenaires: [p], factures: [newInvoice(p.id)], refs: [newRef()],
      portChargement: '', portDechargement: '', navire: '', voyage: '', compagnie: '',
      pays: '', paysOrigine: type === 'export' ? 'Madagascar' : '', bsc: '',
      tcNombre: '', tcType: '', colis: '', uniteColis: 'PKGS', marchandise: '',
      poidsBrut: '', poidsNet: '', unitePoids: 'KGS', volume: '', conteneurs: [],
      d1: '', d2: '', d3: '', d4: '', empotage: '',
      dau: L.dau.map((r) => ({ id: uid(), regime: r, numero: '', date: '' })),
      transitaires: [], services: ['Dédouanement'], autresService: '',
      joints: [], traitement: [], debutTraitement: '', manquant: '',
      factureTR: '', factureTRDate: '', regimes: [], remarques: '', articles: [],
      dateDoc: '', otNumero: '',
      // Ordre de transit import
      destinationFinale: '', bureau: s.bureau || '', acheminement: [], acheminementPar: '',
      assurance: '', assurePar: '', constat: '', expert: '', facturerA: '', livrerA: '',
      instructions: '', paiement: '', mentions: '', typeExpedition: '',
      consignee: '',
      // Shipping order export
      soTypes: ['CUSTOM DOCUMENT'], notify: '', fret: '', preCarriage: '', lieuReception: '', lieuLivraison: '', docsRetour: '',
      // Annexes export
      refArticle: '', intrants: [], valeurDouane: '', prixUsine: '',
      tracabilite: '', transformation: '', mainOeuvre: '', remarquesProd: '',
    };
  }
  function normalize(d) {
    const b = blank(d.type === 'export' ? 'export' : 'import', d.mode);
    const out = Object.assign(b, d);
    for (const k of Object.keys(b)) if (out[k] === undefined || out[k] === null) out[k] = '';
    return out;
  }

  const FIELD_LABELS = {
    numero: 'N° dossier', statut: 'Statut', mode: 'Mode de transport', ouvertLe: "Date d'ouverture", traitePar: 'Traité par',
    partenaires: 'Partenaires', factures: 'Factures', refs: 'BL / AWB / Booking', portChargement: 'Port de chargement',
    portDechargement: 'Port de déchargement', navire: 'Navire / avion', voyage: 'N° voyage / vol', pays: 'Pays',
    bsc: 'BSC / domiciliation', colis: 'Colis', marchandise: 'Marchandise', poidsBrut: 'Poids brut', poidsNet: 'Poids net',
    volume: 'Volume', conteneurs: 'Conteneurs', dau: 'D.A.U', transitaires: 'Transitaires', services: 'Services',
    joints: 'Documents joints', traitement: 'Suivi du traitement', remarques: 'Remarques', articles: 'Articles',
    regimes: 'Régimes', intrants: 'Intrants', d1: 'Date 1', d2: 'Date 2', d3: 'Date 3', d4: 'Date 4', archive: 'Archivage',
    factureTR: 'Facture transitaire', manquant: 'Dossier manquant', compagnie: 'Compagnie', tcNombre: 'Nombre de conteneurs',
    tcType: 'Type de conteneur', uniteColis: 'Unité colis', unitePoids: 'Unité de poids', empotage: 'Empotage',
    autresService: 'Autres services', debutTraitement: 'Début traitement', factureTRDate: 'Date facture transitaire',
    dateDoc: 'Date des documents', otNumero: 'N° OT', destinationFinale: 'Destination finale', bureau: 'Bureau de douane',
    acheminement: 'Acheminement', acheminementPar: 'Acheminé par', assurance: 'Assurance', assurePar: 'Assuré par',
    constat: 'Constat', expert: 'Expert', facturerA: 'Facturer à', livrerA: 'Livrer à', instructions: 'Instructions',
    paiement: 'Paiement', mentions: 'Mentions spéciales', typeExpedition: "Type d'expédition", consignee: 'Consignee',
    soTypes: 'Type de Shipping Order', notify: 'Notify party', fret: 'Fret', preCarriage: 'Pre-carriage',
    lieuReception: 'Lieu de réception', lieuLivraison: 'Lieu de livraison', docsRetour: 'Documents à retourner',
    refArticle: 'Référence article', valeurDouane: 'Valeur en douane', prixUsine: 'Prix départ usine',
    tracabilite: 'Traçabilité', transformation: 'Transformation', mainOeuvre: "Main-d'œuvre", remarquesProd: 'Remarques production',
  };
  function diff(before, after) {
    const skip = new Set(['id', 'createdAt', 'updatedAt', 'createdBy', 'updatedBy']);
    const changes = [];
    for (const k of new Set([...Object.keys(before), ...Object.keys(after)])) {
      if (skip.has(k)) continue;
      const a = before[k] === undefined ? '' : before[k];
      const b = after[k] === undefined ? '' : after[k];
      if (JSON.stringify(a) === JSON.stringify(b)) continue;
      const dl = after.type && dates(after.type, after.mode).find((x) => x[0] === k);
      const label = dl ? dl[1] : FIELD_LABELS[k] || k;
      if (typeof a === 'object' || typeof b === 'object') {
        const la = Array.isArray(a) ? a.length : 0, lb = Array.isArray(b) ? b.length : 0;
        changes.push(la !== lb ? `${label} (${la} → ${lb})` : label);
      } else {
        const show = (v) => (k === 'statut' ? STATUTS[v] || v : v === '' ? '∅' : String(v).slice(0, 40));
        changes.push(`${label} : ${show(a)} → ${show(b)}`);
      }
    }
    return changes;
  }

  function can(role, action) {
    if (!Object.prototype.hasOwnProperty.call(ROLES, role)) return false;
    if (role === 'admin') return true;
    if (action === 'read') return !!ROLES[role];
    if (action === 'write') return role === 'user';
    return false;
  }

  return {
    ROLES, STATUTS, MODES, UNITS, CURRENCIES, TC_TYPES, DOCS, LISTS, DEFAULT_SETTINGS,
    countries, countryCode, services, joints, dates, refLabel,
    parseNum, num, filled, round, fmt, qty, pad2, today, fdate, longDate, uid,
    calcArticle, sum, totalsByCurrency, invoiceAmount, invoiceCurrency, dossierValue, valueText, mainCurrency,
    containersSummary, grossWeight, volume, weightText, volumeText, packagesText, goodsText, partnersText,
    refsText, invoicesText, vesselText, dauFor, mainRegime, articleRegime,
    inputRemaining, exWorks, customsValue, inputShare, productionTotals, annexe6Lines,
    newPartner, newInvoice, newRef, newContainer, newArticle, newInput, newForwarder,
    blank, normalize, diff, can,
  };
});

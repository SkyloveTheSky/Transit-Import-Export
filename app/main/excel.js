'use strict';
const ExcelJS = require('exceljs');
const C = require('../shared/core');

const MONEY = '#,##0.00';
const QTY = 'General';

function book() { const wb = new ExcelJS.Workbook(); wb.creator = 'Transit Import Export'; wb.created = new Date(); return wb; }

// cols: [titre, largeur, format?]
function sheet(wb, name, cols, rows) {
  const ws = wb.addWorksheet(name, { views: [{ state: 'frozen', ySplit: 1 }], pageSetup: { orientation: 'landscape', fitToPage: true, fitToWidth: 1, fitToHeight: 0 } });
  ws.columns = cols.map(([header, width, f]) => ({ header, width, style: f ? { numFmt: f } : {} }));
  rows.forEach((r) => ws.addRow(r));
  const h = ws.getRow(1);
  h.font = { bold: true, color: { argb: 'FFFFFFFF' } };
  h.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF1F3A8A' } };
  h.alignment = { vertical: 'middle', wrapText: true };
  h.height = 22;
  if (rows.length) ws.autoFilter = { from: { row: 1, column: 1 }, to: { row: 1, column: cols.length } };
  return ws;
}
const dt = (v) => (/^\d{4}-\d{2}-\d{2}/.test(v || '') ? new Date(v.slice(0, 10) + 'T00:00:00Z') : v || '');
const D = 'dd/mm/yyyy';
const n = (v) => (C.filled(v) ? C.num(v) : null);
const typeName = (d) => `${d.type === 'export' ? 'Export' : 'Import'} ${C.MODES[d.mode] || ''}`;

function articlesSheet(wb, list, withDossier) {
  const rows = [];
  for (const d of list) d.articles.forEach((a, i) => {
    const inv = d.factures.find((f) => f.id === a.facture) || {};
    rows.push([...(withDossier ? [d.numero] : []), i + 1, a.designation, a.nomenclature, n(a.qte), a.unite, n(a.pu), n(a.total), a.devise, C.articleRegime(d, a), inv.numero || '', a.annexe6 ? 'Oui' : 'Non']);
  });
  const cols = [...(withDossier ? [['N° dossier', 16]] : []), ['N°', 6], ['Désignation', 44], ['Nomenclature', 15], ['Quantité', 12, QTY], ['Unité', 9], ['Prix unitaire', 14, '#,##0.00##'], ['Prix total', 16, MONEY], ['Devise', 9], ['Régime', 10], ['Facture', 20], ['Annexe VI', 11]];
  const ws = sheet(wb, 'Articles', cols, rows);
  const off = withDossier ? 1 : 0;
  const all = list.flatMap((d) => d.articles);
  for (const [cur, tot] of Object.entries(C.totalsByCurrency(all))) {
    const r = []; r[off + 1] = 'TOTAL'; r[off + 3] = C.sum(all.filter((a) => (a.devise || '') === cur), (a) => a.qte); r[off + 6] = tot; r[off + 7] = cur;
    ws.addRow(r).font = { bold: true };
  }
}

function invoicesSheet(wb, list) {
  const rows = [];
  for (const d of list) for (const f of d.factures) {
    if (!f.numero && !C.filled(f.montant)) continue;
    const p = d.partenaires.find((q) => q.id === f.partenaire) || d.partenaires[0] || {};
    rows.push([d.numero, p.nom || '', p.adresse || '', f.numero, dt(f.date), C.invoiceAmount(d, f), C.invoiceCurrency(d, f)]);
  }
  sheet(wb, 'Factures', [['N° dossier', 16], ['Partenaire', 36], ['Adresse', 40], ['N° facture', 20], ['Date', 13, D], ['Montant', 16, MONEY], ['Devise', 9]], rows);
}

async function dossierWorkbook(input, s) {
  const d = C.normalize(input);
  const wb = book();
  const exp = d.type === 'export';
  const info = [
    ['Société', s.nom], ['N° dossier', d.numero], ['Type', typeName(d)], ['Statut', C.STATUTS[d.statut]],
    ["Date d'ouverture", C.fdate(d.ouvertLe)], ['Traité par', d.traitePar],
    [exp ? 'Client(s)' : 'Fournisseur(s)', C.partnersText(d)], [exp ? 'Pays de destination' : "Pays d'origine", d.pays],
    [C.refLabel(d.type, d.mode), C.refsText(d)], ['Chargement', d.portChargement], ['Déchargement', d.portDechargement],
    ['Transport', C.vesselText(d)], ['Compagnie', d.compagnie], [exp ? 'N° domiciliation' : 'N° B.S.C', d.bsc],
    ['Marchandise', C.goodsText(d)], ['Colis', C.packagesText(d)], ['Conteneurs', C.containersSummary(d)],
    ['Poids brut', C.weightText(d, C.grossWeight(d))], ['Poids net', C.weightText(d, C.num(d.poidsNet))], ['Volume', C.volumeText(d)],
    ['Valeur', C.valueText(C.dossierValue(d))],
    ...C.dates(d.type, d.mode).map(([k, l]) => [l, C.fdate(d[k])]),
    ...d.dau.map((a) => [`D.A.U ${a.regime}`, [a.numero, C.fdate(a.date)].filter(Boolean).join(' du ')]),
    ['Régimes', d.regimes.join(', ')], ['Transitaire(s)', d.transitaires.map((t) => t.nom).join(' / ')],
    ['Facture transitaire', [d.factureTR, C.fdate(d.factureTRDate)].filter(Boolean).join(' du ')],
    ['Services', d.services.map((v) => (v === 'Autres' && d.autresService ? `Autres : ${d.autresService}` : v)).join(', ')],
    ['Documents joints', d.joints.map((j) => j.nom).join(', ')], ['Remarques', d.remarques],
  ];
  const ws = sheet(wb, 'Dossier', [['Champ', 26], ['Valeur', 80]], info);
  ws.getColumn(1).font = { bold: true };
  ws.getCell('A1').font = { bold: true, color: { argb: 'FFFFFFFF' } };
  articlesSheet(wb, [d], false);
  invoicesSheet(wb, [d]);
  if (d.conteneurs.length) sheet(wb, 'Conteneurs', [['Type', 12], ['N° conteneur', 20], ['N° plomb', 20], ['Quantité', 12, QTY], ['Poids brut', 14, QTY], ['Volume (m³)', 13, QTY]],
    d.conteneurs.map((c) => [c.type, c.numero, c.plomb, n(c.qte), n(c.poids), n(c.volume)]));
  if (d.intrants.length) {
    const t = C.productionTotals(d);
    const w = sheet(wb, 'Intrants', [['Intrant', 30], ['Catégorie', 13], ['Réf. décl.', 12], ['Date décl.', 12, D], ['Réf. imp.', 20], ['Nomenclature', 14], ['Qté entrée', 13, QTY], ['Déjà consommée', 14, QTY], ['À imputer', 13, QTY], ['Unité', 8], ['Valeur FOB', 14, MONEY], ['Pays', 12], ['Restante', 13, QTY], ['% FOB', 10, '0.00##'], ['% coût', 10, MONEY], ['Qté / pc', 10, QTY]],
      d.intrants.map((i) => [i.designation, i.categorie === 'local' ? 'Achat local' : 'Importé', i.decl, dt(i.declDate), i.refImp, i.nomenclature, n(i.entree), n(i.consomme), n(i.qte), i.unite, n(i.fob), i.pays, C.inputRemaining(i), C.round(C.inputShare(d, i), 4), C.round(t.pct(i.fob), 2), n(i.parPiece)]));
    w.addRow(['TOTAL', '', '', '', '', '', '', '', t.qte, '', t.inputs]).font = { bold: true };
  }
  return Buffer.from(await wb.xlsx.writeBuffer());
}

async function listWorkbook(list) {
  const wb = book();
  sheet(wb, 'Dossiers', [['N° dossier', 16], ['Type', 17], ['Ouvert le', 13, D], ['Statut', 12], ['Archivé', 9], ['Client / Fournisseur', 36], ['Pays', 16], ['BL / AWB / Booking', 20], ['Factures', 22], ['Marchandise', 30], ['Colis', 14], ['Poids brut', 13, QTY], ['Poids net', 13, QTY], ['Valeur', 16, MONEY], ['Devise', 10], ['Transitaire', 22], ['Traité par', 18]],
    list.map((d) => {
      const v = Object.entries(C.dossierValue(d));
      return [d.numero, typeName(d), dt(d.ouvertLe), C.STATUTS[d.statut], d.archive ? 'Oui' : 'Non', C.partnersText(d), d.pays, C.refsText(d), C.invoicesText(d), C.goodsText(d), C.packagesText(d), C.grossWeight(d) || null, n(d.poidsNet), v.length > 1 ? C.valueText(Object.fromEntries(v)) : v.length ? v[0][1] : null, v.map((x) => x[0]).join(' / '), d.transitaires.map((t) => t.nom).join(' / '), d.traitePar];
    }));
  articlesSheet(wb, list, true);
  invoicesSheet(wb, list);
  return Buffer.from(await wb.xlsx.writeBuffer());
}

module.exports = { dossierWorkbook, listWorkbook };

'use strict';
/* Modèles HTML des documents, convertis en PDF par Chromium. */
const fs = require('fs');
const path = require('path');
const C = require('../shared/core');

let emblem;
function emblemSrc() {
  if (emblem === undefined) {
    try { emblem = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, '..', 'assets', 'embleme.png')).toString('base64'); } catch (e) { emblem = ''; }
  }
  return emblem;
}

const e = (v) => String(v === undefined || v === null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const ml = (v) => e(v).replace(/\n/g, '<br>');
const box = (on) => `<span class="cb">${on ? '✕' : ''}</span>`;
const dots = (v, n = 22) => (v ? `<b>${e(v)}</b>` : '.'.repeat(n));
const img = (src, cls) => (src ? `<img class="${cls}" src="${src}">` : '');
const join = (...a) => a.filter(Boolean).join(', ');

function ctx(d, s, numero) {
  const addr = join(s.adresse, s.commune ? `COMMUNE ${s.commune}` : '');
  const addrLines = [s.adresse, s.commune ? `COMMUNE ${s.commune}` : '', s.region ? `REGION ${s.region}` : ''].filter(Boolean).map(e).join('<br>');
  const date = d.dateDoc || C.today();
  return {
    d, s, numero, addr, addrLines, date, exp: d.type === 'export', air: d.mode === 'aerien',
    sig: img(s.signature, 'sig'),
    signer: [s.responsable, s.qualite].filter(Boolean).map(e).join('<br>'),
    fwd: d.transitaires[0] || {},
    p0: d.partenaires[0] || {},
  };
}

const BASE_CSS = `
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: Arial, 'Segoe UI', sans-serif; font-size: 10px; color: #000; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
table { border-collapse: collapse; width: 100%; }
td, th { vertical-align: middle; }
tr, .keep { break-inside: avoid; }
.page + .page { break-before: page; }
.c { text-align: center; } .r { text-align: right; white-space: nowrap; } .l { text-align: left; }
.cb { display: inline-block; width: 10px; height: 10px; border: 1px solid #000; font-size: 8px; line-height: 8px; text-align: center; vertical-align: -1px; margin-right: 4px; font-family: 'Segoe UI Symbol', Arial; }
.sig { display: block; max-height: 70px; max-width: 170px; margin: 4px auto; }
.logo { max-height: 80px; max-width: 200px; object-fit: contain; }
.foot { margin-top: 14px; text-align: center; font-size: 8px; color: #555; }
.grid td, .grid th { border: 1px solid #000; padding: 3px 4px; }
.mono { font-family: 'Courier New', monospace; }
`;

let docTitle = '';
function wrap(body, css, landscape, s) {
  return `<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>${e(docTitle)}</title><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<style>@page { size: A4 ${landscape ? 'landscape' : 'portrait'}; margin: 10mm; } ${BASE_CSS} ${css}</style></head>
<body>${body}${s.piedPage ? `<div class="foot">${ml(s.piedPage)}</div>` : ''}</body></html>`;
}

const letterhead = (x) => `<div class="lh">${img(x.s.logo, 'logo')}<div><div class="co">${e(x.s.nom)}</div><div class="ad">${x.addrLines}${x.s.entete ? '<br>' + ml(x.s.entete) : ''}</div></div></div>`;

/* ---------------- Couverture ---------------- */
function couverture(x) {
  const { d, s, exp, air } = x;
  const col = s.couleur;
  const dt = (v) => e(C.fdate(v, '-- / -- / --'));
  const invs = d.factures.filter((f) => f.numero || f.date);
  const rows = [];
  for (const p of d.partenaires) {
    const mine = invs.filter((f) => f.partenaire === p.id || (!d.partenaires.some((q) => q.id === f.partenaire) && p === d.partenaires[0]));
    if (!mine.length) rows.push([p, {}]);
    mine.forEach((f) => rows.push([p, f]));
  }
  if (!rows.length) rows.push([{}, {}]);
  const modeName = exp ? 'Export' : 'Import';
  const labels = exp
    ? ['ETD FACTORY', air ? 'ETA TNR' : 'ETA TMM', air ? 'ETD TNR' : 'ETD VSL TMM', 'ETA']
    : ['ESTIMATE TIME DEPARTURE', 'ESTIMATE TIME ARRIVAL TMM', 'ETA TNR', 'ETA FACTORY'];
  const spaced = (r) => e(String(r).replace(/^(IM|EX)(\d)/, (_, a, b) => `${a[0]}.${a[1]} ${b}`));
  const tcs = d.conteneurs.filter((c) => c.numero || c.plomb);
  while (!air && tcs.length < 3) tcs.push(null);
  const tcType = (t) => {
    if (!t) return '<td></td><td></td>';
    const is20 = /^20/.test(t.type), is40 = /^40/.test(t.type);
    return is20 || is40 ? `<td>20'${box(is20)}</td><td>40'${box(is40)}</td>` : `<td colspan="2">${e(t.type)}</td>`;
  };
  const body = `
  <div class="lh">${img(s.logo, 'logo')}<div><div class="co">${e(s.nom)}</div><div class="ad">${x.addrLines}${s.entete ? '<br>' + ml(s.entete) : ''}</div></div></div>
  <hr class="dbl">
  <table class="top"><tr><td><div class="no"><b>DOSSIER N° :</b> ${e(d.numero)}</div>
    <div>${modeName} Aérien ${box(air)}</div><div>${modeName} Maritime ${box(d.mode === 'maritime')}</div>${d.mode === 'route' ? `<div>${modeName} Route ${box(true)}</div>` : ''}</td>
    <td class="rt"><div><b>OUVERT LE :</b> ${dt(d.ouvertLe)}</div><div><b>AUTEUR :</b> ${e(d.traitePar)}</div></td></tr></table>
  <table class="cv"><tr><th>${exp ? 'CLIENT' : 'FOURNISSEUR'}</th><th>ADRESSE</th><th>N° FACTURE</th><th>DATE FACTURE</th></tr>
    ${rows.map(([p, f]) => `<tr><td>${e(p.nom)}</td><td>${ml(p.adresse)}</td><td>${e(f.numero)}</td><td>${dt(f.date)}</td></tr>`).join('')}</table>
  <table class="line"><tr><td><b>${e(C.refLabel(d.type, d.mode).toUpperCase())} N° :</b> ${e(C.refsText(d))}</td>
    <td><b>${air ? 'Avion / N° Vol' : d.mode === 'route' ? 'Véhicule / N°' : 'Navire / N° Voyage'} :</b> ${e(C.vesselText(d))}</td>
    <td><b>${exp ? 'N° D.O.M' : 'N° B.S.C'} :</b> ${e(d.bsc)}</td></tr></table>
  <table class="cv"><tr><th>${exp ? 'PAYS DE DESTINATION' : 'PAYS D’ORIGINE'}</th><th>${air ? 'AÉROPORT' : 'PORT'} DE CHARGEMENT</th><th>${air ? 'AÉROPORT' : 'PORT'} DE DÉCHARGEMENT</th></tr>
    <tr><td>${e(d.pays)}</td><td>${e(d.portChargement)}</td><td>${e(d.portDechargement)}</td></tr></table>
  <table class="cv"><tr><th colspan="3">DESCRIPTION ${air ? 'AWB' : 'BL'}</th></tr>
    <tr><td>${e(air ? '' : C.containersSummary(d))}</td><td>${e(C.goodsText(d))}</td><td>${e(C.packagesText(d))}</td></tr></table>
  ${air ? '' : `<table class="cv tc"><tr><th colspan="2">TYPE TC</th><th>N° TC</th><th>N° PLOMB</th><th>QUANTITÉ</th><th>POIDS BRUT</th><th>VOLUME</th></tr>
    ${tcs.map((t) => `<tr>${tcType(t)}<td>${e(t && t.numero)}</td><td>${e(t && t.plomb)}</td><td>${t && C.filled(t.qte) ? e(C.qty(t.qte) + ' ' + d.uniteColis) : ''}</td><td>${t ? e(C.weightText(d, C.num(t.poids))) : ''}</td><td>${t && C.filled(t.volume) ? e(C.qty(t.volume)) + ' m³' : ''}</td></tr>`).join('')}</table>`}
  <table class="kv">
    <tr><th>${labels[0]}</th><td>${dt(d.d1)}</td><th>${labels[1]}</th><td>${air && !exp ? '' : dt(d.d2)}</td></tr>
    <tr><th>${labels[2]}</th><td>${dt(d.d3)}</td><th>${labels[3]}</th><td>${dt(d.d4)}</td></tr>
    ${d.dau.map((a) => `<tr><th>D.A.U ${spaced(a.regime)}</th><td>${e(a.numero)}</td><th>DATE D.A.U ${spaced(a.regime)}</th><td>${dt(a.date)}</td></tr>`).join('')}
    <tr><th class="c">TRANSITAIRE</th><td>${d.transitaires.map((t) => e(t.nom)).join('<br>')}</td><th class="c">#FACTURE N° / DATE</th><td>${e([d.factureTR, C.fdate(d.factureTRDate)].filter(Boolean).join(' / '))}</td></tr>
  </table>
  <div class="bottom keep"><table class="tr">
    <tr><th>DÉBUT TRAITEMENT :</th><td>${dt(d.debutTraitement)}</td></tr>
    <tr><th>DOSSIER MANQUANT :</th><td>${e(d.manquant)}</td></tr>
    <tr><th class="c">TRAITEMENT :</th><td>${C.LISTS[d.type].traitement.map((t) => `<div>${box(d.traitement.includes(t))} - ${e(t)}</div>`).join('')}</td></tr>
  </table><div class="rem"><b>#REMARQUE :</b><p>${ml(d.remarques)}</p></div></div>
  <hr class="dbl">`;
  const css = `
  body { font-family: 'Segoe UI', Arial; font-size: 11px; }
  .lh { display: flex; gap: 18px; align-items: center; min-height: 70px; } .co { font-size: 18px; font-weight: 700; color: ${col}; } .ad { font-size: 10px; }
  .dbl { border: 0; border-top: 4px double ${col}; margin: 10px 0; }
  .top b, .line b { color: ${col}; } .top div { margin: 3px 0; } .no { font-size: 15px; } .rt { width: 32%; }
  .cv { margin: 10px 0 14px; } .cv th, .cv td { border: 1px solid #8a9bc4; padding: 4px 6px; text-align: center; }
  .cv th, .kv th, .tr th { background: #dce6f2; color: ${col}; } .cv th { font-size: 11.5px; } .cv td { height: 26px; }
  .tc td { height: 18px; padding: 2px 4px; font-size: 10px; } .line td { padding: 6px 0 0; }
  .kv th, .kv td { border: 1px solid #888; padding: 3px 6px; text-align: left; font-weight: 500; font-size: 10.5px; } .kv th { width: 27%; }
  .bottom { display: flex; gap: 10px; margin-top: 16px; } .tr { width: 72%; } .tr th { text-align: left; font-weight: 500; width: 38%; padding: 4px 6px; border-bottom: 1px solid #fff; }
  .tr td { border-bottom: 1px solid #888; padding: 4px 8px; color: ${col}; } .tr td div { margin: 5px 0; }
  .rem { flex: 1; border: 1.5px solid ${col}; border-radius: 18px; padding: 10px 12px; } .rem b { display: block; text-align: center; color: ${col}; }`;
  return wrap(body, css, false, s);
}

/* ---------------- OT douane ---------------- */
function otDouane(x) {
  const { d, s, exp, fwd } = x;
  const regime = C.mainRegime(d);
  const shipType = d.typeExpedition || `${exp ? 'EXPORT' : 'IMPORT'} ${C.MODES[d.mode].toUpperCase()} ${regime}`.trim();
  const tcs = d.conteneurs.map((c) => c.numero).filter(Boolean);
  const tcText = x.air ? '' : [C.containersSummary(d), tcs.join(', ')].filter(Boolean).join(' : ');
  const li = (k, v) => `<div>- ${k} : <b>${e(v)}</b></div>`;
  const svc = C.services(d.type);
  const body = `<div class="head"><h1>ORDRE DE TRANSIT</h1>${img(emblemSrc(), 'emb')}<div class="num">N° : <b>${e(x.numero)}</b></div></div>
  <table class="g"><tr><td class="side"><b>DONNEUR D’ORDRE :</b><div class="kind"><div>Exportation ${box(exp)}</div><div>Importation ${box(!exp)}</div></div></td>
  <td class="thick" colspan="1">${li('Raison sociale de l’entreprise (Si personne morale)', s.nom)}${li('NIF (ou CIN si personne physique)', s.nif)}${li('Madame / Monsieur', s.responsable)}${li('En qualité de', s.qualite)}${li('Adresse', x.addr)}
  <div>- Contact téléphonique : <b>${e(s.telephone)}</b> Mail : <b>${e(s.email)}</b></div></td></tr></table>
  <table class="g half"><tr><td>${li('BL ou AWB', C.refsText(d))}${li(exp ? 'N° Domiciliation' : 'N° BSC', d.bsc)}${li('Nom du Fournisseur/Client', C.partnersText(d))}${li('Type d’expédition', shipType)}
    ${exp ? li('Pays de Destination', d.pays) : li('Pays de Provenance', d.pays)}${li('Port/Aéroport d’embarquement', d.portChargement)}${li('Documents joints', d.joints.map((j) => j.nom).join(' - '))}</td>
  <td>${li('Désignation de la Marchandise', C.goodsText(d))}${li('Nombre de colis', C.packagesText(d))}${li('Nombre et référence conteneur', tcText)}${li('Poids net de la marchandise', C.weightText(d, C.num(d.poidsNet)))}${li('Valeur de la marchandise', C.valueText(C.dossierValue(d)))}</td></tr></table>
  <div class="bar"></div>
  <div class="blk">Par la présente, nous donnons l’ordre à <b>« ${e(d.transitaires.map((t) => t.nom).join(' / ')) || '…………………'} »</b> <i><b>sise au</b></i> ${e(fwd.adresse) || '…………………'}, <b>NIF</b> : ${e(fwd.nif) || '…………'} ; <b>STAT</b> : ${e(fwd.stat) || '…………'} <b>de procéder au dédouanement à l’importation/l’exportation de nos colis suivant détails ci-dessus</b>
  <div class="svc">${svc.map((v) => `<div>${box(d.services.includes(v))}${v === 'Autres' ? `Autres (à préciser) : ${e(d.autresService) || '_________________________________________'}` : e(v)}</div>`).join('')}</div></div>
  <div class="bar">MENTIONS SPÉCIALES</div>
  <div class="blk men">${d.mentions ? ml(d.mentions) : '<span class="hint">Remarques particulières <i>(par ex. produits dangereux, mentions particulières données par le client donneur d’ordre concernant l’opération de dédouanement.)</i></span>'}</div>
  <table class="g half signs keep"><tr><td><div class="sp"></div><div class="cap">Signature et cachet du Gérant/Représentant Habilité CAD</div></td>
  <td><div><b>Fait à ${e(s.villeCourte || s.ville)}, le</b> ${e(C.fdate(x.date))}</div><div class="sp">${x.sig}</div><div class="cap">Signature et cachet du Donneur d’ordre</div></td></tr></table>
  <div class="notes"><p>* Cet ordre de transit est valable uniquement pour cet envoi.</p><p>* Le donneur d’ordre soussigné certifie que les renseignements ci-dessus sont vrais et sincères. Et que les documents ci-joints sont authentiques et suffisants pour établir la nature, la valeur et l’origine des marchandises à déclarer à la douane.</p></div>`;
  const css = `body { font-family: 'Segoe UI', Arial; font-size: 11px; line-height: 1.35; }
  .head { position: relative; height: 105px; } h1 { position: absolute; left: 6px; top: 52px; margin: 0; font-size: 24px; } .emb { position: absolute; left: 50%; transform: translateX(-50%); top: 0; height: 80px; margin-left: 40px; }
  .num { position: absolute; left: 48%; bottom: 4px; }
  .g td { border: 1px solid #666; padding: 6px 8px; vertical-align: top; } .side { width: 22%; } .g td.thick { border: 2px solid #000; } .thick div { margin-bottom: 7px; }
  .kind { margin-top: 70px; font-weight: 700; font-size: 12px; } .kind .cb { width: 26px; margin-left: 6px; }
  .half { border-top: 0; } .half td { width: 50%; border-top: 0; } .bar { background: #a6a6a6; border: 1px solid #666; border-top: 0; height: 17px; text-align: center; font-weight: 700; }
  .blk { border: 1px solid #666; border-top: 0; padding: 10px 8px; } .svc { margin-top: 12px; } .men { min-height: 44px; } .hint, .cap { color: #666; }
  .signs td { vertical-align: bottom; } .sp { height: 110px; display: flex; align-items: center; justify-content: center; } .cap { text-align: center; }
  .notes { font-style: italic; font-size: 10px; margin: 6px 20px; } .notes p { margin: 4px 0; }`;
  return wrap(body, css, false, s);
}

/* ---------------- OT transitaire import ---------------- */
function otCadImport(x) {
  const { d, s, fwd, air } = x;
  const v = (t) => `<span class="v">${e(t)}</span>`;
  const party = (title, p, addr) => `<b>${title}</b><p><b>Nom / Raison sociale :</b> ${e(p.nom)}</p><p><b>Adresse :</b> ${ml(addr)}</p><p><b>NIF :</b> ${e(p.nif)}</p><p><b>N° Stat :</b> ${e(p.stat)}</p><p><b>Tél. / Fax :</b> ${e([p.telephone, p.fax].filter(Boolean).join(' / '))}</p><p><b>E-Mail :</b> ${e(p.email)}</p>`;
  const chk = (list, k, label) => `${box(list.includes(k))}${label || k}`;
  const one = (val, k, label) => `${box(val === k)}${label || k}`;
  const eta = d.d2 || d.d3 || d.d4;
  const refs = d.refs.filter((r) => r.numero).map((r) => `${e(r.numero)}${r.date ? ' du ' + e(C.fdate(r.date)) : ''}`).join(', ');
  const nature = d.articles.map((a) => a.designation).filter(Boolean);
  const natureHtml = (nature.length && nature.length <= 12 ? nature : [C.goodsText(d)]).map(e).join('<br>');
  const marks = d.conteneurs.filter((c) => c.numero).map((c) => `TC# : ${e(c.numero)}${c.plomb ? `<br>Seal# : ${e(c.plomb)}` : ''}`).join('<br>');
  const types = [...new Set(d.conteneurs.map((c) => c.type).filter(Boolean))].join(' ') || d.tcType;
  const instr = d.instructions || (d.regimes.length ? `REGIME ${d.regimes.join(', ')}` : '');
  const body = `<table class="h"><tr><td class="m"><div>${one(d.mode, 'maritime', 'MARITIME')}</div><div>${one(d.mode, 'aerien', 'AÉRIEN')}</div><div>${one(d.mode, 'route', 'COMBINÉ / ROUTE')}</div></td>
  <td class="c"><h1>ORDRE DE TRANSIT IMPORT</h1>${x.numero ? `<div><b>N° ${e(x.numero)}</b></div>` : ''}<div class="to">À LA SOCIÉTÉ ${e(d.transitaires.map((t) => t.nom).join(' / '))}</div><div>${e(fwd.adresse)}</div><div>${fwd.telephone ? 'Tél. ' + e(fwd.telephone) : ''} ${fwd.fax ? '- Fax ' + e(fwd.fax) : ''}</div></td><td class="lg">${img(s.logo, 'logo')}</td></tr></table>
  <table class="g"><tr><td class="L">${party('DONNEUR D’ORDRE / IMPORTATEUR', s, x.addr)}</td>
    <td class="np"><div class="sec"><div class="c u"><b>INSTRUCTIONS</b></div><p><b>Notre dossier N° :</b> ${v(d.numero)}</p><p><b>Destination finale :</b> ${v(d.destinationFinale || s.nom)}</p><p><b>Bureau de dédouanement :</b> ${v(d.bureau)}</p></div>
    <div class="sec"><b>Acheminement jusqu’à destination finale</b><table class="in"><tr><td>${chk(d.acheminement, 'nos soins', 'Par nos soins')}<br>${chk(d.acheminement, 'par', 'Par')} ${e(d.acheminementPar)}</td>
    <td>${['camion', 'train', 'mer', 'avion'].map((k) => chk(d.acheminement, k, 'Par ' + k)).join('<br>')}</td></tr></table></div></td></tr>
  <tr><td>${d.partenaires.map((p) => party('EXPORTATEUR', p, join(p.adresse, p.pays))).join('<br>') || party('EXPORTATEUR', {}, '')}</td>
    <td><table class="in"><tr><td><b>Marchandise</b></td><td>${one(d.assurance, 'fap', 'Assurée FAP')}<br>${one(d.assurance, 'tous', 'Assurée tous risques')}</td><td>${one(d.assurance, 'non', 'Non assurée')}<br>${one(d.assurance, 'par', 'Assurée par')} ${e(d.assurePar) || '…….'}</td></tr></table>
    <p>${one(d.constat, 'systematique', 'Constat systématique à chaque transfert de responsabilité')}</p><p>${one(d.constat, 'avarie', 'Constat en cas de perte ou avaries apparentes')}</p><p>${one(d.constat, 'aucun', 'Pas de constat')}</p></td></tr>
  <tr><td><p><b>${air ? 'LTA / AWB' : 'Connaissement'} N°</b> ${v(C.refsText(d))}</p><p><b>${air ? 'Avion' : 'M / S'} :</b> ${v(d.navire)}</p><p><b>Attendu le :</b> ${v(C.longDate(eta))}</p><p><b>${air ? 'Compagnie aérienne' : 'Compagnie de Navigation'} :</b> ${v(d.compagnie)}</p></td>
    <td class="np"><div class="sec"><b>Nom de l’Expert :</b> ${e(d.expert)}</div><div class="sec"><b>Facturer à :</b> ${e(d.facturerA || s.nom)}</div></td></tr>
  <tr><td><p><b>Vol n°</b> ${air ? v(d.voyage) : ''}</p><p><b>${air ? 'AWB' : 'BL'} n°</b> <span class="v">${refs}</span></p><p><b>Destination :</b> ${v(d.portDechargement)}</p></td>
    <td><b>Livrer la marchandise à :</b> ${ml(d.livrerA || [s.nom, s.ville].filter(Boolean).join(' - '))}</td></tr></table>
  <table class="g goods"><tr><th>Marques et nombre des colis</th><th></th><th>Nature de la marchandise</th><th>No PACKAGES</th><th>Poids BRUT</th><th>Volume</th><th>Valeur</th></tr>
    <tr><td class="v">${marks}</td><td class="c"><b>${air ? '' : e(types)}</b></td><td class="v sm">${natureHtml}</td><td class="v c">${e(C.packagesText(d))}</td><td class="v c">${e(C.weightText(d, C.grossWeight(d)))}</td><td class="v c">${e(C.volumeText(d))}</td><td class="v c">${e(C.valueText(C.dossierValue(d)))}</td></tr></table>
  <table class="g dj"><tr><td class="L"><b class="u">DOCUMENTS JOINTS :</b>${d.joints.map((j) => `<div>${e(j.nom)}</div>`).join('')}</td><td><b class="u">NUMBER</b>${d.joints.map((j) => `<div>${e(C.pad2(j.nb || 1))}</div>`).join('')}</td><td><b class="u">ORIGINAL</b>${d.joints.map((j) => `<div>${box(j.original)}</div>`).join('')}</td></tr></table>
  <div class="end keep"><b>INSTRUCTIONS PARTICULIÈRES :</b><div>${ml(instr)}</div>
  <table><tr><td style="width:45%"><div>CONDITION DE PAIEMENT : ${e(d.paiement)}</div><div class="legal">Le donneur d’ordre soussigné certifie que les renseignements ci-dessus sont vrais et sincères et que les documents ci-joints sont authentiques et suffisants pour établir la nature, la valeur et l’origine des marchandises à déclarer à la Douane.<br>Si ces renseignements / documents amenaient au contraire la Société TRANSITAIRE à établir une fausse déclaration quelconque, la responsabilité de l’infraction et ses conséquences seraient à la charge du donneur d’ordre.</div></td>
  <td class="c"><b>Fait à ${e((s.ville || '').toUpperCase())}, le ${e(C.fdate(x.date))}</b><br><b>Le donneur d’ordre</b><div class="sp">${x.sig}</div><i><b>(Signature et cachet)</b></i></td>
  <td class="c"><br><b>L’organisme à facturer</b><div class="sp"></div><i><b>(Signature et cachet)</b></i></td></tr></table></div>`;
  const css = `body { font-size: 9.5px; } p { margin: 4px 0; } .h { margin-bottom: 8px; } .h .m, .h .lg { width: 22%; } .lg { text-align: right; } .logo { max-height: 60px; max-width: 140px; }
  h1 { font-size: 15px; color: #666; margin: 0; } .to { font-weight: 700; font-size: 12px; } .u { text-decoration: underline; }
  .g td, .g th { border: 1px solid #555; padding: 5px 8px; vertical-align: top; } .g td.np { padding: 0; } .L { width: 45%; } .sec { padding: 5px 8px; } .sec + .sec { border-top: 1px solid #555; }
  .g .in td { border: 0; padding: 2px 4px; line-height: 1.6; } .v { color: ${s.couleur}; font-weight: 700; }
  .goods { margin-top: -1px; } .goods th { font-size: 9px; } .goods td { height: 110px; vertical-align: middle; font-size: 11px; } .goods td.sm { font-size: 9px; }
  .dj { margin-top: -1px; } .dj div { font-size: 8.5px; font-weight: 700; line-height: 14px; height: 14px; }
  .end { border: 1px solid #555; border-top: 0; padding: 6px 8px; } .end > div { margin-bottom: 8px; } .end td { vertical-align: top; } .legal { text-align: justify; font-size: 9px; margin-top: 4px; } .sp { height: 80px; }`;
  return wrap(body, css, false, s);
}

/* ---------------- Shipping order export ---------------- */
const EN_DOCS = { 'FACTURE': 'Commercial Invoice', 'LISTE DE COLISAGE': 'Packing List', "CERTIFICAT D'ORIGINE": 'Certificate of Origin', 'ANNEXE II': 'Annex 2', 'ANNEXE 6': 'Annex 6', 'FICHE DE PRODUIT': 'Fiche de production', 'D.A.U': 'Customs declaration', 'DOMICILIATION': 'Domiciliation', 'TEMPLATE VGM': 'VGM Template' };
function otCadExport(x) {
  const { d, s, air } = x;
  const cell = (k, val) => `<b>${k}</b><div>${ml(val)}</div>`;
  const so = ['BOOKING', 'SHIPPING INSTRUCTIONS ( FOR BL ISSUANCE)', 'CUSTOM DOCUMENT'];
  const pieces = C.sum(d.articles, (a) => a.qte);
  const units = [...new Set(d.articles.map((a) => a.unite))];
  const marks = d.conteneurs.filter((c) => c.numero).map((c) => `<div class="mk"><b>${e(c.type)}</b><br>TC# ${e(c.numero)}<br>SEAL# ${e(c.plomb)}</div>`).join('');
  const instr = d.instructions || [d.d1 ? `DELIVERY DATE ${C.fdate(d.d1)}` : '', d.empotage ? `STUFFING ${C.fdate(d.empotage)}` : ''].filter(Boolean).join('\n');
  const docRows = (list) => list.map((j) => `<tr><td>- ${e(EN_DOCS[j.nom] || j.nom)}</td><td class="c">${e(j.nb || 1)}</td><td class="c">${j.original ? 'X' : ''}</td><td class="c">${j.original ? '' : 'X'}</td></tr>`).join('');
  const ret = String(d.docsRetour || '').split('\n').filter((t) => t.trim()).map((nom) => ({ nom, nb: 1, original: true }));
  const body = `<h1>SHIPPING ORDER<br>TO ${e(d.transitaires.map((t) => t.nom).join(' / ').toUpperCase())}</h1>${x.numero ? `<div style="text-align:right;margin-bottom:4px"><b>No: ${e(x.numero)}</b></div>` : ''}
  <table class="g"><tr><td class="L">${cell('Shipper:', [s.nom, x.addr, s.region, 'MADAGASCAR'].filter(Boolean).join('\n'))}</td><td>${so.map((k) => `<div class="so">${box(d.soTypes.includes(k))}<b>${k}</b></div>`).join('')}</td></tr>
  <tr><td>${cell('Consignee:', d.partenaires.map((p) => [p.nom, p.adresse, p.pays].filter(Boolean).join('\n')).join('\n\n'))}</td><td></td></tr>
  <tr><td>${cell('Notify party:', d.notify)}</td><td><div class="c u"><b>${air ? 'AIR FREIGHT' : 'SEA FREIGHT'}</b></div><div class="so"><b>Prepaid</b> ${box(d.fret === 'prepaid')}</div><div class="so"><b>Collect</b> ${box(d.fret === 'collect')}</div></td></tr>
  <tr><td class="np"><table class="sub"><tr><td>${cell('Pre-Carriage by', d.preCarriage)}</td><td>${cell('Place of receipt', d.lieuReception)}</td></tr>
    <tr><td>${cell(air ? 'Flight / Date' : 'Ocean Ves / Voy no', C.vesselText(d))}</td><td>${cell('Port of Loading', d.portChargement)}</td></tr>
    <tr><td>${cell('Port of Discharge', d.portDechargement)}</td><td>${cell('Place of Delivery', d.lieuLivraison)}</td></tr></table></td>
    <td class="bot">${cell('Final Destination:', d.destinationFinale || d.pays)}</td></tr></table>
  <table class="g goods"><tr><th>Marks and Numbers</th><th>No of Containers and Packages</th><th>Kind of Packages<br>Description of Goods</th><th>Gross Weight</th><th>Meas. CBM</th></tr>
    <tr><td></td><td class="c">${e([air ? '' : C.containersSummary(d), C.packagesText(d)].filter(Boolean).join(' / '))}</td><td class="c">${pieces ? e(`${C.qty(pieces)} ${units.length === 1 ? units[0] : ''} OF `) : ''}${e(C.goodsText(d))}</td><td class="r">${e(C.weightText(d, C.grossWeight(d)))}</td><td class="r">${e(C.volumeText(d))}</td></tr>
    <tr><td colspan="5" class="marks">${marks}<div class="bk"><b>${air ? 'AWB' : 'BOOKING'} # &nbsp; <span>${e(C.refsText(d))}</span></b></div></td></tr>
    <tr><td colspan="5">${cell('Particular instructions:', instr)}</td></tr></table>
  <table class="g keep"><tr><td style="width:60%"><b>Submitted shipping documents with this S/O:</b><table class="in"><tr><td></td><td class="c"><b>NUMBER</b></td><td class="c"><b>ORIG</b></td><td class="c"><b>COPY</b></td></tr>${docRows(d.joints)}
    ${ret.length ? `<tr><td colspan="4" style="padding-top:8px"><b>Document to return us</b></td></tr>${docRows(ret)}` : ''}</table></td>
    <td class="c"><b>Shipper’s Signature and Chop:</b><div class="sp">${x.sig}</div>${e(C.fdate(x.date))}</td></tr></table>`;
  const css = `body { font-size: 10px; } h1 { text-align: center; text-decoration: underline; font-size: 20px; margin: 0 0 10px; }
  .g { margin-top: -1px; } .g > tbody > tr > td, .g > tbody > tr > th { border: 1px solid #000; padding: 4px 6px; vertical-align: top; } .L { width: 52%; }
  .g > tbody > tr > td.np { padding: 0; } .g > tbody > tr > td.bot { vertical-align: bottom; } .sub td { border-right: 1px solid #000; border-bottom: 1px solid #000; padding: 4px 6px; height: 34px; vertical-align: top; width: 50%; }
  .sub td:last-child { border-right: 0; } .sub tr:last-child td { border-bottom: 0; } .so { margin: 5px 0; } .so .cb { width: 40px; } .u { text-decoration: underline; }
  .marks { height: 120px; } .mk { display: inline-block; margin: 4px 18px 4px 0; } .bk { text-align: center; margin-top: 10px; } .bk span { font-size: 14px; }
  .in td { padding: 1px 3px; font-weight: 600; } .sp { min-height: 110px; display: flex; align-items: center; justify-content: center; } .sig { max-height: 110px; }`;
  return wrap(body, css, false, s);
}

/* ---------------- Attestation ---------------- */
function attestation(x) {
  const { d, s } = x;
  const text = e(s.texteAttestation || C.DEFAULT_SETTINGS.texteAttestation)
    .replace(/\{consignee\}/g, () => e(d.consignee || s.nom)).replace(/\{societe\}/g, () => e(s.nom)).replace(/\n/g, '<br>');
  const rows = d.partenaires.map((p) => {
    const invs = d.factures.filter((f) => f.partenaire === p.id || (!d.partenaires.some((q) => q.id === f.partenaire) && p === d.partenaires[0]));
    const tot = {};
    invs.forEach((f) => { const c = C.invoiceCurrency(d, f); tot[c] = (tot[c] || 0) + C.invoiceAmount(d, f); });
    return `<tr><td><b>${e(p.nom)}</b><div class="sm">${ml(join(p.adresse, p.pays))}</div></td><td class="c"><b>${e(invs.map((f) => f.numero).filter(Boolean).join(' / '))}</b></td><td class="r">${e(C.valueText(tot))}</td></tr>`;
  }).join('');
  const body = `<div class="mono">${letterhead(x)}<h1>CERTIFICATE OF NON-PAYMENT</h1><h2>TO WHOM IT MAY CONCERN</h2><p>We inform all that for the below shipment</p>
  <table><tr><th class="l">SUPPLIER</th><th>INVOICE#</th><th class="r">AMOUNT</th></tr>${rows}</table>
  <p class="txt">${text}</p><p>${e(s.ville)}, ${e(C.fdate(x.date))}</p><div class="who keep"><b><u>The Responsible</u></b>${x.sig}<div>${x.signer}</div></div></div>`;
  return wrap(body, `body { font-size: 12px; } .lh { display: flex; gap: 12px; align-items: center; } .co { font-weight: 700; font-size: 16px; } .ad { font-size: 10px; }
  h1 { text-align: center; text-decoration: underline; font-size: 15px; margin: 36px 0 40px; } h2 { font-size: 13px; margin: 0 0 16px 18%; }
  th { font-size: 10px; padding: 8px 4px; } td { vertical-align: top; padding: 8px 4px; } .sm { font-size: 10px; } .txt { margin: 50px 0 30px; line-height: 1.5; }
  .who { margin: 50px 0 0 45%; width: 40%; text-align: center; }`, false, s);
}

/* ---------------- Annexe I ---------------- */
function annexe1(x) {
  const { d, s } = x;
  const groups = new Map();
  for (const a of d.articles) {
    const k = `${C.articleRegime(d, a)}|${a.devise}`;
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(a);
  }
  if (!groups.size) groups.set(`${C.mainRegime(d)}|${C.mainCurrency(d)}`, []);
  const pages = [...groups.entries()].map(([k, arts]) => {
    const [regime, cur] = k.split('|');
    const dau = C.dauFor(d, regime);
    let n = 0, rows = '';
    const byInv = new Map();
    for (const a of arts) {
      const inv = d.factures.find((f) => f.id === a.facture) || d.factures[0] || {};
      const key = inv.numero || '';
      if (!byInv.has(key)) byInv.set(key, []);
      byInv.get(key).push(a);
    }
    for (const [inv, list] of byInv) {
      rows += `<tr><td></td><td class="inv"><b>FACTURE</b> : ${e(inv)}</td><td></td><td></td><td></td><td></td><td></td></tr>`;
      for (const a of list) rows += `<tr><td class="c"><b>${C.pad2(++n)}</b></td><td>${e(a.designation)}</td><td class="c">${e(a.nomenclature)}</td><td class="r">${e(C.qty(a.qte))}</td><td class="c"><b>${e(a.unite)}</b></td><td class="r">${e(C.fmt(a.pu, 2, 4))}</td><td class="r">${e(C.fmt(a.total))}</td></tr>`;
    }
    rows += `<tr class="fill">${'<td></td>'.repeat(7)}</tr>`;
    return `<div class="page mono"><div class="hd">${letterhead(x)}<div class="title">ANNEXE I</div></div>
    <p class="intro">Liste des marchandises à introduire suivant &nbsp; <b>${e(regime) || '……'}</b> &nbsp; N° ${dots(dau.numero, 30)} &nbsp;&nbsp; du ${dots(C.fdate(dau.date), 30)}</p>
    <table class="a"><thead><tr><th rowspan="2">N°</th><th rowspan="2" style="width:46%">Désignation commerciale des marchandises</th><th rowspan="2">Nomenclature</th><th rowspan="2">Quantité</th><th rowspan="2">Unité</th><th colspan="2">Valeur en Devise (${e(cur)})</th></tr><tr><th>Unitaire</th><th>Total</th></tr></thead>
    <tbody>${rows}</tbody><tfoot><tr><td colspan="3" class="nb"></td><td colspan="3" class="tot c">TOTAL</td><td class="tot r">${e(C.fmt(C.sum(arts, (a) => a.total)))} ${e(cur)}</td></tr></tfoot></table>
    <div class="keep"><table class="f"><tr><td>Arrêtée la présente liste au nombre de ${C.pad2(n)} article(s).</td><td class="c">${e(s.ville)}, le ${e(C.fdate(x.date))}</td></tr>
    <tr><td><b>Vu et vérifié<br>L’inspecteur de Visite</b></td><td class="c"><b><u>Le Responsable</u></b>${x.sig}<div>${x.signer}</div></td></tr></table></div></div>`;
  }).join('');
  return wrap(pages, `body { font-size: 11px; } .hd { display: flex; justify-content: space-between; align-items: center; } .lh { display: flex; gap: 12px; align-items: center; } .co { font-weight: 700; font-size: 15px; }
  .title { border: 1.5px solid #000; font-weight: 700; padding: 3px 30px; margin-right: 18%; font-size: 13px; } .intro { font-family: Arial; margin: 14px 0 10px; }
  .a { border: 1.5px solid #000; border-bottom: 0; } .a th { border: 1px solid #000; background: #eee; font-weight: 400; padding: 3px; } .a td { border-left: 1px solid #000; border-right: 1px solid #000; padding: 2px 5px; }
  .a tbody tr:last-child td { border-bottom: 1.5px solid #000; } .a { border-left: 0; border-right: 0; } .inv { padding-top: 10px !important; padding-bottom: 8px !important; } .fill td { height: 24px; }
  .a td.nb { border: 0; } .a td.tot { border: 1.5px solid #000; background: #eee; font-weight: 700; } tfoot { display: table-row-group; }
  .f { margin-top: 18px; } .f td { vertical-align: top; padding: 6px 0; } .f td:first-child { width: 55%; }`, true, s);
}

/* ---------------- Annexe VI ---------------- */
function annexe6(x) {
  const { d, s, exp } = x;
  const lines = C.annexe6Lines(d);
  const groups = new Map();
  for (const l of lines) { if (!groups.has(l.ref)) groups.set(l.ref, []); groups.get(l.ref).push(l); }
  if (!groups.size) groups.set(d.refArticle || '', [{}, {}, {}]);
  const origin = exp ? '' : C.countryCode(d.pays);
  let rows = '';
  for (const [ref, list] of groups) {
    const all = origin ? [{ head: true }, ...list] : list;
    all.forEach((l, i) => {
      rows += `<tr>${i === 0 ? `<td rowspan="${all.length}" class="c ref"><b>${ml(ref)}</b></td>` : ''}<td>${e(l.designation)}</td><td></td><td class="c">${l.head ? e(origin) : `<b>${e(l.unite)}</b>`}</td><td class="c">${e(C.fmt(l.qte, 2, 4))}</td><td>${e(l.obs)}</td></tr>`;
    });
  }
  const body = `<div class="${exp ? '' : 'mono'}">${img(s.logo, 'logo')}<h1>ANNEXE VI</h1>
  <div class="sub">FICHE TECHNIQUE relative aux<br>MODALITÉS D’APUREMENT DES MATIÈRES PREMIÈRES ET INTRANTS<br>CONCERNÉS DANS LA FABRICATION D’UN ARTICLE FINI OU SEMI-FINI${exp ? ' (1)<br><small>(Pièce jointe à l’attestation de destination)</small>' : ''}</div>
  <table class="a"><thead><tr><th style="width:16%">RÉFÉRENCE OU MODÈLE<br>DE L’ARTICLE FABRIQUÉ</th><th>DÉSIGNATIONS DES MATIÈRES<br>PREMIÈRES OU INTRANTS</th><th style="width:8%"></th><th style="width:8%">${exp ? 'UNITÉ' : 'ORIGINE'}</th><th style="width:11%">QUANTITÉ<br>UTILISÉE / PC</th><th style="width:14%">OBSERVATIONS</th></tr></thead>
  <tbody>${rows}<tr class="fill">${'<td></td>'.repeat(6)}</tr></tbody>
  <tfoot><tr><td class="nb"></td><td colspan="4" class="tot">REF <b>${e(C.invoicesText(d) || d.numero)}</b></td><td class="nb"></td></tr></tfoot></table>
  <div class="f keep"><p>Certifiés exacts les renseignements indiqués ci-dessus<br>Fait à ${e(s.ville)}, le ${e(C.fdate(x.date))}</p>
  <div class="who">Le Responsable${x.sig || '<div style="height:60px"></div>'}<div>${x.signer}</div>${exp ? '<small>(cachet de l’entreprise Franche, signature suivie du nom et de la qualité du signataire)</small>' : ''}</div></div></div>`;
  return wrap(body, `body { font-size: ${exp ? 10 : 11}px; } h1 { font-size: 16px; margin: 6px 0 4px; } .sub { font-size: ${exp ? 11 : 12}px; margin-bottom: 18px; line-height: 1.4; }
  .a th { border: 1px solid #000; background: #eee; padding: 4px; font-size: 10px; } .a td { border-left: 1px solid #000; border-right: 1px solid #000; padding: 2px 5px; } .ref { vertical-align: top; padding-top: 14px !important; }
  .fill td { height: 16px; border-bottom: 1px solid #000; } tbody tr:has(+ .fill) .ref { border-bottom: 0; } tfoot { display: table-row-group; }
  .a td.tot { border: 1px solid #000; background: #eee; text-align: right; padding: 6px 30% 6px 0; } .a td.nb { border: 0; }
  .f { margin: 26px 0 0 16%; } .who { margin-left: 45%; text-align: center; }`, !exp, s);
}

/* ---------------- Annexe II ---------------- */
function annexe2(x) {
  const { d, s } = x;
  const cur = C.mainCurrency(d);
  const regime = C.mainRegime(d) || 'E(*)';
  const dau = C.dauFor(d, regime);
  const noms = [...new Set(d.articles.map((a) => a.nomenclature).filter(Boolean))];
  const U = '<th rowspan="2" class="u">U<br>N<br>I<br>T<br>É</th>';
  const u = (t) => `<td class="c">${e(t)}</td>`;
  const n = (v) => `<td class="r">${e(C.fmt(C.num(v)))}</td>`;
  const rows = d.intrants.map((i) => `<tr><td class="c">${e(i.decl)}</td><td class="c">${e(C.fdate(i.declDate))}</td><td>${e(i.refImp)}</td><td class="c">${e(i.nomenclature)}</td>${n(i.entree)}${u(i.unite)}${n(i.consomme)}${u(i.unite)}${n(i.qte)}${u(i.unite)}${n(i.fob)}${u(cur)}${u(C.countryCode(i.pays))}${n(C.inputRemaining(i))}<td></td><td></td><td></td><td class="c">${e(C.fmt(C.inputShare(d, i), 2, 4))}</td></tr>`).join('');
  const body = `${img(s.logo, 'logo')}<table class="h"><tr><td><b>Nom de l’entreprise :</b> ${e(s.nom)}<br><b>Adresse :</b> ${e(join(x.addr, s.region))}<br><br>BUREAU DE DOUANE<br>${e(d.bureau)}</td>
  <td class="c"><b>ANNEXE II<br><span>FICHE D’APUREMENT</span></b><br><small>(À prendre à chaque déclaration d’Exportation E(*))</small></td>
  <td style="text-align:right">NIF : ${e(s.nif)}<br>STAT : ${e(s.stat)}<br><br>${e(regime)} N° ${dots(dau.numero, 18)} DU ${dots(C.fdate(dau.date), 18)}</td></tr></table>
  <table class="ref"><tr><td><b>RÉFÉRENCE : FCT N°</b> ${e(C.invoicesText(d))}</td><td><b>CLIENT :</b> ${e(C.partnersText(d))}</td><td><b>MARCHANDISES :</b> ${e(C.goodsText(d))}</td><td><b>NB PIÈCES :</b> ${e(C.qty(C.sum(d.articles, (a) => a.qte)))} ${e((d.articles[0] || {}).unite)}</td></tr></table>
  <table class="grid a"><thead><tr><th colspan="14">MATIÈRES PREMIÈRES</th><th colspan="3">PRODUITS FINIS</th><th>POURCENT</th></tr>
  <tr><th colspan="3" rowspan="2">REF. DECL.<br><br>1</th><th rowspan="2">NOMENCLATURE<br><br>2</th><th rowspan="2">QUANTITÉ ENTRÉE<br><br>3</th>${U}<th rowspan="2">QUANTITÉ DÉJÀ CONSOMMÉE<br><br>4</th>${U}<th colspan="4">À IMPUTER</th><th rowspan="2">PAYS D’ORIG<br><br>7</th><th rowspan="2">QUANTITÉ RESTANTE<br><br>8</th><th rowspan="2">NOMENCLATURE<br><br>9</th><th rowspan="2">VALEURS DOUANES (${e(cur)})<br><br>10</th><th rowspan="2">PRIX DÉPART USINE (${e(cur)})<br><br>11</th><th rowspan="2">PAR ARTICLE VAL FOB PDU<br><br>12</th></tr>
  <tr><th>QUANTITÉ<br>5</th><th class="u">UNITÉ</th><th>VALEUR FOB<br>6</th><th class="u">UNITÉ</th></tr></thead>
  <tbody><tr><td colspan="14"></td><td class="c"><b>${noms.map(e).join('<br>')}</b></td><td class="r"><b>${e(C.fmt(C.customsValue(d)))} ${e(cur)}</b></td><td class="r"><b>${e(C.fmt(C.exWorks(d)))} ${e(cur)}</b></td><td></td></tr>${rows}</tbody></table>
  <table class="t"><tr><td style="width:45%"></td><td><b>TOTAL INTRANTS</b></td><td><b>${e(C.fmt(C.sum(d.intrants, (i) => i.fob)))} ${e(cur)}</b></td></tr></table>
  <table class="f keep"><tr><td>Vu et vérifié l’exactitude des énonciations ci-dessus<br>L’inspecteur de Visite<div class="sp"></div>Signature, nom et grade du vérificateur et cachet de service</td>
  <td>À ${e((s.ville || '').toUpperCase())}, le ${e(C.fdate(x.date))}<br>LE DÉCLARANT<br>(Pour l’entreprise)<div class="sp">${x.sig}</div>${x.signer || '(Nom et qualité du signataire)'}</td></tr></table>`;
  return wrap(body, `body { font-size: 8.5px; } .logo { max-height: 40px; } .h td { width: 33%; vertical-align: top; } .h span { font-size: 12px; } .ref { margin: 10px 0 6px; }
  .a th { font-size: 7px; padding: 2px; } .a td { font-size: 7.5px; padding: 1.5px 2px; } .u { width: 14px; } .t { margin: 4px 0 12px; } .f td { text-align: center; vertical-align: top; width: 50%; } .sp { height: 70px; } .sig { max-height: 64px; }`, true, s);
}

/* ---------------- Fiche de production ---------------- */
function production(x) {
  const { d, s } = x;
  const cur = C.mainCurrency(d);
  const t = C.productionTotals(d);
  const group = (cat, label) => {
    const list = d.intrants.filter((i) => (i.categorie === 'local' ? 'local' : 'import') === cat);
    if (!list.length) return `<tr><th>${label}</th>${'<td></td>'.repeat(6)}</tr>`;
    return list.map((i, k) => `<tr>${k === 0 ? `<th rowspan="${list.length}">${label}</th>` : ''}<td>${e(i.designation)}</td><td class="c">${e(i.pays)}</td><td class="c">${e(i.unite)}</td><td class="r">${e(C.fmt(C.num(i.qte)))}</td><td class="r">${e(C.fmt(C.num(i.fob)))}</td><td class="c">${e(C.fmt(t.pct(i.fob)))}</td></tr>`).join('');
  };
  const trace = d.tracabilite || [...new Set(d.intrants.filter((i) => i.categorie !== 'local').map((i) => i.pays).filter(Boolean))].join(' / ');
  const body = `<h1>FICHE DE PRODUCTION OU DE PRODUITS</h1>
  <table class="h"><tr><th>1/ Nom et Siège de la Société</th><td>${e(join(s.nom, x.addr))}</td></tr>
  <tr><th>2/ N° de la statistique</th><td>${e(s.stat)}<br>– NIF : ${e(s.nif)} – RCS : ${e(s.rcs)}</td></tr>
  <tr><th colspan="2">3/ N° dans le registre des pays exportateurs ou sociétés exportatrices agréées à Madagascar : <span>${e(s.registreExport)}</span></th></tr>
  <tr><th colspan="2">4/ La traçabilité du produit (provenance des matières premières et matériaux CAF) : <span>${e(trace)}</span></th></tr>
  <tr><th colspan="2">5/ Le niveau de transformation : valeur ajoutée ou autres critères d’origine<br>${ml(d.transformation)}</th></tr></table>
  <table class="grid p"><thead><tr><th>Libellés</th><th>Intrant</th><th>Origine</th><th>Unité</th><th>Quantité</th><th>Valeur<br>${e(cur)}</th><th>% par rapport au coût sortie usine</th></tr></thead>
  <tbody>${group('local', 'Achat Local')}${group('import', 'Importé')}
  <tr><th colspan="4">Coût de la main-d’œuvre</th><td></td><td class="r">${e(C.fmt(C.num(d.mainOeuvre)))}</td><td class="c">${e(C.fmt(t.pct(d.mainOeuvre)))}</td></tr>
  <tr><th colspan="4">TOTAL</th><td class="r"><b>${e(C.fmt(t.qte))}</b></td><td class="r"><b>${e(C.fmt(t.total))}</b></td><td class="c"><b>${t.total ? '100,00' : ''}</b></td></tr></tbody></table>
  <div class="keep"><p>6/ Autres remarques : ${ml(d.remarquesProd)}</p><p style="width:60%">Je confirme que les informations données ci-dessus sont précises et m’engage à toutes vérifications ultérieures en cas de réclamations sur l’origine du produit</p>
  <div class="who">${e(s.ville)} le, ${e(C.fdate(x.date))}<br>Signature et Cachet de la Société${x.sig}<div>${x.signer}</div></div></div>`;
  return wrap(body, `body { font-size: 10px; } h1 { text-align: center; text-decoration: underline; font-size: 15px; } .h { margin-bottom: 12px; } .h th { text-align: left; vertical-align: top; padding: 2px 0; } .h td { padding: 2px 8px; } .h span { font-weight: 400; }
  .p thead th { background: #eee; padding: 8px 4px; } .p tbody td { padding: 2px 4px; } .who { margin: 20px 0 0 50%; text-align: center; }`, false, s);
}

/* ---------------- Liste des dossiers ---------------- */
function dossierList(rows, s, title) {
  docTitle = title;
  const body = `<h1>${e(title)}</h1><p>${e(s.nom)} — ${rows.length} dossier(s) — édité le ${e(C.fdate(C.today()))}</p>
  <table class="grid"><thead><tr><th>N° dossier</th><th>Type</th><th>Ouvert le</th><th>Client / Fournisseur</th><th>Pays</th><th>BL / AWB</th><th>Factures</th><th>Valeur</th><th>Traité par</th><th>Statut</th></tr></thead>
  <tbody>${rows.map((r) => `<tr><td><b>${e(r.numero)}</b></td><td>${r.type === 'export' ? 'Export' : 'Import'} ${e(C.MODES[r.mode])}</td><td>${e(C.fdate(r.ouvert_le))}</td><td>${e(r.partenaires)}</td><td>${e(r.pays)}</td><td>${e(r.refs)}</td><td>${e(r.factures)}</td><td class="r">${e(r.valeur)}</td><td>${e(r.traite_par)}</td><td>${e(C.STATUTS[r.statut])}${r.archive ? ' (archivé)' : ''}</td></tr>`).join('')}</tbody></table>`;
  return wrap(body, 'h1 { font-size: 16px; margin: 0; } th { background: #e5e9f0; }', true, s);
}

const RENDER = { couverture, ot_douane: otDouane, attestation, annexe1, annexe2, annexe6, production, ot_cad: (x) => (x.exp ? otCadExport(x) : otCadImport(x)) };
const LANDSCAPE = (type, key) => key === 'annexe1' || key === 'annexe2' || (key === 'annexe6' && type === 'import');

function render(key, dossier, settings, numero) {
  const d = C.normalize(dossier);
  const def = C.DOCS[d.type].find((k) => k.key === key);
  if (!def) throw new Error('Document inconnu pour ce type de dossier.');
  const s = Object.assign({}, C.DEFAULT_SETTINGS, settings);
  docTitle = `${def.label} ${d.numero}`.trim();
  return { html: RENDER[key](ctx(d, s, numero || '')), landscape: LANDSCAPE(d.type, key), label: def.label };
}

module.exports = { render, dossierList };

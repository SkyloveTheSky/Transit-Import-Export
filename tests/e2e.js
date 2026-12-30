'use strict';
/* Test complet de l'application Electron : npm run test:e2e
   Les données sont créées dans un dossier temporaire. Les boîtes de dialogue Windows
   (enregistrement, ouverture, impression) sont simulées. */
const electron = require('electron');
const { app, BrowserWindow, dialog, shell, webContents } = electron;
const fs = require('fs');
const os = require('os');
const path = require('path');
const assert = require('assert');
const ExcelJS = require('exceljs');
const C = require('../app/shared/core');
const { DEFAULT_ADMIN } = require('../app/main/db');
const { sample } = require('./fixture');

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'transit-e2e-'));
const dataDir = path.join(tmp, 'data');
const outDir = path.join(tmp, 'out');
fs.mkdirSync(outDir);
process.env.TRANSIT_DATA_DIR = dataDir;
const shots = process.env.TRANSIT_SHOTS;

const io = { files: [], prints: [], open: null, opened: [], boxes: 0, boxAnswer: 1 };
dialog.showSaveDialog = async (_, o) => { const f = path.join(outDir, path.basename(o.defaultPath)); io.files.push(f); return { canceled: false, filePath: f }; };
dialog.showOpenDialog = async () => ({ canceled: !io.open, filePaths: io.open ? [io.open] : [] });
dialog.showMessageBoxSync = () => { io.boxes++; return io.boxAnswer; };
dialog.showErrorBox = (t, m) => { console.error('ERREUR', t, m); app.exit(1); };
shell.openPath = async (p) => { io.opened.push(p); return ''; };
shell.showItemInFolder = (p) => io.opened.push(p);
app.on('web-contents-created', (_, wc) => { wc.print = (o, cb) => { io.prints.push(o); cb(true); }; });

require('../app/main/main.js');

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let win, wc, passed = 0;
const js = (code) => wc.executeJavaScript(code);
const run = (fn, ...args) => js(`(${fn})(...${JSON.stringify(args)})`);
const api = (m, ...a) => run((m, a) => api(m, ...a), m, a);

async function until(what, fn, ms = 15000) {
  const end = Date.now() + ms;
  for (;;) {
    let v; try { v = await fn(); } catch (e) { v = false; }
    if (v) return v;
    if (Date.now() > end) throw new Error(`Délai dépassé : ${what}\n${await js("document.body.innerText.slice(0, 600)")}`);
    await wait(60);
  }
}
const sees = (t) => until(t, () => run((t) => document.body.innerText.includes(t), t));
const title = (t) => until(t, () => run((t) => { const h = document.querySelector('main h1'); return !!h && h.textContent.includes(t); }, t));
const click = async (t, i) => { await until(`bouton ${t}`, () => run((t, i) => T.click(t, i), t, i === undefined ? -1 : i)); await wait(40); };
const set = (l, v, i = 0) => run((l, v, i) => T.set(l, v, i), l, v, i);
const val = (l, i = 0) => run((l, i) => T.find(l, i).value, l, i);
const tick = (l) => run((l) => T.tick(l), l);
const nav = async (v, t) => { await run((v) => document.querySelector(`[data-v="${v}"]`).click(), v); await title(t); await wait(80); };
const rows = () => js("document.querySelectorAll('main tbody tr').length");
const clearToasts = () => js("document.getElementById('toasts').replaceChildren(); 1");
const noModal = () => until('fermeture de la fenêtre', () => js("!document.querySelector('dialog')"));
const shot = async (n) => { if (shots) { await wait(300); fs.writeFileSync(path.join(shots, n + '.png'), (await wc.capturePage()).toPNG()); } };
async function exported(btn, check) {
  const n = io.files.length;
  await click(btn);
  await until(`export ${btn}`, () => io.files.length > n);
  const f = io.files[n];
  await until('fichier écrit', () => fs.existsSync(f));
  await check(f);
}
const isPdf = (f) => assert.equal(fs.readFileSync(f).subarray(0, 5).toString(), '%PDF-');
const isXlsx = async (f) => { const wb = new ExcelJS.Workbook(); await wb.xlsx.readFile(f); assert.ok(wb.worksheets.length >= 3); };
async function login(id, pw) { await sees('Se connecter'); await set('Identifiant', id); await set('Mot de passe', pw); await click('Se connecter'); await title('Bienvenue'); }
async function logout() { await click('Se déconnecter'); await sees('Se connecter'); }
async function step(name, fn) {
  try { await clearToasts(); await fn(); passed++; console.log(`  ok  ${name}`); } catch (e) { console.error(`  ÉCHEC  ${name}\n${e.stack || e}`); throw e; }
}

function helpers() {
  const scope = () => [...document.querySelectorAll('dialog')].pop() || document;
  const labelOf = (e) => e.getAttribute('aria-label') || ((e.closest('label') || {}).querySelector ? (e.closest('label').querySelector('span') || {}).textContent : '');
  window.T = {
    find(l, i = 0) {
      const e = [...scope().querySelectorAll('input,select,textarea')].filter((x) => labelOf(x) === l)[i];
      if (!e) throw new Error('Champ introuvable : ' + l);
      return e;
    },
    set(l, v, i) {
      const e = T.find(l, i);
      if (e.matches(':disabled')) throw new Error('Champ désactivé : ' + l);
      e.value = v;
      e.dispatchEvent(new Event('input', { bubbles: true }));
      e.dispatchEvent(new Event('change', { bubbles: true }));
    },
    click(t, i) {
      const all = [...scope().querySelectorAll('button')].filter((b) => !b.dataset.busy && !b.matches(':disabled') && (b.textContent.trim() === t || b.getAttribute('aria-label') === t));
      const b = all.at(i);
      if (!b) return false;
      b.click(); return true;
    },
    tick(l) {
      const c = [...scope().querySelectorAll('.check')].find((x) => x.textContent === l);
      if (!c) throw new Error('Case introuvable : ' + l);
      c.firstChild.click();
    },
  };
}

async function fillAll() {
  // Saisit une valeur dans chaque champ visible de l'onglet.
  return run(() => {
    let n = 0;
    const all = [...document.querySelectorAll('main fieldset input, main fieldset textarea, main fieldset select')];
    for (const e of [...all.filter((x) => x.type !== 'checkbox'), ...all.filter((x) => x.type === 'checkbox')]) {
      if (!e.isConnected) continue;
      if (e.type === 'checkbox') { if (!e.checked && !/^(IM|EX)\d/.test(e.parentElement.textContent)) e.click(); n++; continue; }
      if (['mode', 'numero', 'otNumero', 'categorie', 'facture'].includes(e.dataset.k) || !e.dataset.k || e.dataset.k === 'v') continue;
      if (e.value) continue;
      if (e.tagName === 'SELECT') e.selectedIndex = 1;
      else if (e.type === 'date') e.value = '2026-12-15';
      else if (e.classList.contains('num')) e.value = { entree: '100', consomme: '10', poidsNet: '10', tcNombre: '2' }[e.dataset.k] || '12';
      else e.value = { pays: 'Chine', devise: 'USD', email: 'a@example.com', telephone: '034 00 000 00', fax: '020 22 000 00', nomenclature: '52081200', regime: 'IM5' }[e.dataset.k] || `Val ${e.dataset.k} ${++n}`;
      e.dispatchEvent(new Event('input', { bubbles: true }));
      e.dispatchEvent(new Event('change', { bubbles: true }));
      n++;
    }
    return n;
  });
}

async function scenario() {
  const yy = String(new Date().getFullYear()).slice(2);
  const PW = 'Nouveau2026';
  let impId, expId;

  await step('connexion avec le compte administrateur initial', async () => {
    await sees('Se connecter');
    await until('logo', () => js("document.querySelector('.mark img').naturalWidth > 0"));
    await shot('login');
    await set('Identifiant', 'admin'); await set('Mot de passe', 'mauvais'); await click('Se connecter');
    await sees('Identifiant ou mot de passe incorrect.');
    await login(DEFAULT_ADMIN.identifiant, DEFAULT_ADMIN.password);
    await sees('Vous utilisez le mot de passe initial');
    await shot('dash-initial');
  });

  await step('changement du mot de passe', async () => {
    await click('Changer le mot de passe');
    await set('Mot de passe actuel', DEFAULT_ADMIN.password); await set('Nouveau mot de passe', PW); await set('Confirmation', 'autre');
    await click('Enregistrer'); await sees('ne correspondent pas');
    await set('Confirmation', PW); await click('Enregistrer'); await noModal();
    assert.equal(await js("!!document.getElementById('pw-notice')"), false);
  });

  await step("paramètres de l'entreprise, logo et signature", async () => {
    await click('Configurer'); await title('Paramétrage');
    await set('Préfixe Export', 'SI'); await click('Enregistrer les paramètres'); await sees('Doit être différent');
    await set('Préfixe Export', 'SE');
    await set('Raison sociale', 'SOCIETE TEST'); await set('Adresse', 'Lot 1'); await set('NIF', '123'); await set('STAT', '456');
    await set('Nom du responsable', 'Resp Test'); await set('Qualité', 'Gérant'); await set('Couleur des documents', '#aa0000');
    await set('Pied de page', 'Pied de page test');
    const b64 = fs.readFileSync(path.join(__dirname, '..', 'app', 'assets', 'embleme.png')).toString('base64');
    await run((b64) => {
      for (const inp of document.querySelectorAll('input[type=file]')) {
        const dt = new DataTransfer();
        dt.items.add(new File([Uint8Array.from(atob(b64), (c) => c.charCodeAt(0))], 'a.png', { type: 'image/png' }));
        inp.files = dt.files; inp.dispatchEvent(new Event('change'));
      }
    }, b64);
    await until('images', () => js("document.querySelectorAll('.img-box img').length === 2"));
    await click('Utilisateurs'); await click('Annuler'); await noModal();
    await click('Enregistrer les paramètres'); await sees('Paramètres enregistrés.');
    const s = await api('settings.get');
    assert.equal(s.nom, 'SOCIETE TEST'); assert.ok(s.logo.startsWith('data:image/png') && s.signature);
  });

  await step('gestion des utilisateurs', async () => {
    await click('Utilisateurs'); await sees('Dernière connexion');
    for (const [id, role] of [['agent', 'user'], ['lecteur', 'lecture'], ['temp', 'user']]) {
      await click('Ajouter'); await set('Identifiant', id); await set('Nom complet', `Nom ${id}`); await set('Rôle', role); await set('Mot de passe', 'secret12');
      await click('Enregistrer'); await noModal(); await sees(`Nom ${id}`);
    }
    await click('Supprimer', 2); await click('Supprimer'); await until('suppression', async () => (await rows()) === 3);
  });

  await step('répertoire des partenaires', async () => {
    await click('Partenaires');
    await click('Ajouter'); await set('Nom', 'FOURNISSEUR A'); await set('Adresse', 'Rue A'); await set('Pays', 'Chine'); await click('Enregistrer'); await sees('FOURNISSEUR A');
    await click('Modifier'); await set('Téléphone', '0102'); await click('Enregistrer'); await sees('0102');
    await click('Transitaires'); await click('Ajouter'); await set('Nom', 'TRANSIT A'); await set('NIF', '999'); await click('Enregistrer'); await sees('TRANSIT A');
    await click('Clients'); await click('Ajouter'); await set('Nom', 'A SUPPRIMER'); await click('Enregistrer'); await sees('A SUPPRIMER');
    await click('Supprimer'); await click('Supprimer'); await sees('Aucun partenaire');
  });

  await step('création complète d’un dossier Import', async () => {
    await nav('import', 'Dossiers Import');
    await click('Nouveau dossier'); await click('Maritime'); await title('Nouveau dossier Import');
    await click('Enregistrer'); await sees('à corriger avant');
    await shot('errors');
    await set('Fournisseur — nom', 'fournisseur a');
    assert.equal(await val('Adresse'), 'Rue A');
    assert.equal(await val("Pays de provenance / d'origine"), 'Chine');
    await set('N° facture', 'F-001');
    await click('Ajouter une facture'); await click('Ajouter un fournisseur'); await click('Ajouter un BL');
    await click('Ajouter un conteneur'); await click('Ajouter un conteneur'); await click('Ajouter un transitaire');
    await set('Transitaire — nom', 'TRANSIT A');
    await tick('FACTURE'); await tick('BL');
    await set('Autre document', 'Licence'); await click('Ajouter'); await sees('LICENCE');
    await fillAll();
    await click('Marchandises');
    await tick('IM5');
    await click('Ajouter un article');
    await set('Désignation', 'TISSU'); await set('Quantité', '10'); await set('Prix unitaire', '2,5');
    assert.equal(await val('Prix total'), '25');
    await set('Prix total', '40'); assert.equal(await val('Prix unitaire'), '4');
    await sees('40,00 USD');
    await click('Coller depuis Excel');
    await set('Lignes à coller', 'Désignation\tNomenclature\tQuantité\nBOUTON\t96062100\t100\tPCS\t0,5\t\tUSD\nFIL\t52041100\t4\tKGS\t\t20\tUSD');
    await click('Importer'); await sees('110,00 USD');
    await click('Tout cocher / décocher pour l’Annexe VI'); await sees('Annexe VI — quantités par pièce');
    await fillAll();
    // Enregistrement au clavier, puis modification sans changer d'onglet.
    await run(() => document.dispatchEvent(new KeyboardEvent('keydown', { key: 's', ctrlKey: true })));
    await title(`SI-001-${yy}`);
    await set('Désignation', 'TISSU MODIFIE'); await tick('IM4');
    await click('Ordres de transit'); await fillAll();
    await click('Suivi'); await fillAll();
    await click('Enregistrer'); await sees('enregistré.');
    const [r] = await api('dossiers.list', { type: 'import' });
    impId = r.id;
    const d = await api('dossiers.get', impId);
    assert.equal(d.articles[0].designation, 'TISSU MODIFIE');
    assert.deepEqual(d.regimes, ['IM5', 'IM4']);
    assert.equal(d.partenaires.length, 2); assert.equal(d.factures.length, 3); assert.equal(d.refs.length, 2); assert.equal(d.conteneurs.length, 2);
    assert.equal(d.transitaires[0].nif, '999'); assert.equal(d.joints.length, 4); assert.ok(d.expert && d.traitement.length);
  });

  await step('suppression de lignes et abandon des modifications', async () => {
    await click('Marchandises'); await click('Supprimer');
    await run(() => document.querySelector('[data-v="dash"]').click());
    await click('Annuler'); await noModal();
    win.close(); await until('confirmation de fermeture', () => io.boxes === 1);
    assert.equal(win.isDestroyed(), false);
    await click('Retour'); await click('Quitter'); await title('Dossiers Import');
    assert.equal((await api('dossiers.get', impId)).articles.length, 3);
  });

  await step('création complète d’un dossier Export', async () => {
    await nav('export', 'Dossiers Export');
    await click('Nouveau dossier'); await click('Maritime'); await title('Nouveau dossier Export');
    await click('Ajouter un conteneur'); await click('Ajouter un transitaire'); await tick('FACTURE');
    await fillAll();
    await click('Marchandises'); await tick('EX3'); await click('Ajouter un article'); await fillAll();
    await click('Intrants'); await click('Ajouter un intrant'); await click('Ajouter un intrant'); await fillAll();
    await set('Catégorie', 'local', 1); await sees('78,00');
    await set('Qté à imputer', '500'); await click('Enregistrer'); await sees('Dépasse la quantité disponible.');
    await set('Qté à imputer', '12');
    await shot('intrants');
    await click('Ordres de transit'); await fillAll();
    await click('Suivi'); await fillAll();
    await click('Enregistrer'); await title(`SE-001-${yy}`);
    expId = (await api('dossiers.list', { type: 'export' }))[0].id;
    const d = await api('dossiers.get', expId);
    assert.equal(d.intrants[1].categorie, 'local'); assert.ok(d.fret && d.mainOeuvre);
  });

  for (const type of ['import', 'export']) {
    await step(`documents ${type} : aperçu, génération, téléchargement, impression, Excel`, async () => {
      const id = type === 'import' ? impId : expId;
      await run((id) => go('dossier', { id, tab: 'docs' }), id);
      await exported('Exporter en Excel', isXlsx);
      await click('Aperçu', 0); await until('aperçu', () => js("!!document.querySelector('iframe.pdf')"));
      await until('lecteur PDF', () => webContents.getAllWebContents().some((w) => w.getURL().startsWith('chrome-extension://') || w.getType() === 'webview' || w.mainFrame.framesInSubtree.some((f) => /chrome-extension|blob:/.test(f.url))), 8000);
      await exported('Télécharger', isPdf);
      await click('Fermer'); await noModal();
      const n = io.prints.length;
      await click('Imprimer', 0); await until('impression', () => io.prints.length > n);
      assert.equal(io.prints[n].copies, 2);
      await click('Générer la sélection');
      await until('6 documents', async () => (await rows()) === 6, 60000);
      await exported('Télécharger', isPdf);
      await click('Voir'); await until('lecture', () => js("!!document.querySelector('iframe.pdf')")); await click('Fermer'); await noModal();
    });
  }

  await step('modes aérien et route, PDF multipage', async () => {
    for (const type of ['import', 'export']) for (const mode of ['aerien', 'route']) {
      await run((type, mode) => go('dossier', { type, mode }), type, mode);
      await title('Nouveau dossier');
      if (mode === 'aerien') await sees('N° de vol');
      for (const t of await js("[...document.querySelectorAll('.tabs button')].map(b => b.textContent)")) await click(t);
    }
    await run((id) => go('dossier', { id }), impId);
    await set('Type de dossier', 'aerien'); await sees('AWB');
    await set('Type de dossier', 'maritime');
    const big = sample('import');
    for (let i = 0; i < 120; i++) big.articles.push({ ...big.articles[0], id: 'x' + i });
    const saved = await api('dossiers.save', big);
    const [doc] = await api('docs.generate', saved.id, ['annexe1']);
    const pdf = fs.readFileSync(path.join(dataDir, 'documents', doc.file), 'latin1');
    assert.ok((pdf.match(/\/Type\s*\/Page\b/g) || []).length > 2, 'PDF multipage');
    await api('dossiers.delete', saved.id);
  });

  await step('suivi, duplication, archivage', async () => {
    await run((id) => go('dossier', { id }), impId);
    await click('Dupliquer'); await title(`SI-003-${yy}`);
    await nav('suivi', 'Suivi des dossiers');
    await until('3 lignes', async () => (await rows()) === 3);
    await set(`Statut SI-001-${yy}`, 'termine'); await sees('Terminé');
    await set('Statut', 'termine'); await until('filtre', async () => (await rows()) === 1);
    await exported('Excel', isXlsx); await exported('PDF', isPdf);
    await click('Archiver'); await click('Archiver'); await sees('Aucun dossier trouvé.');
    await nav('archives', 'Archives'); await until('archive', async () => (await rows()) === 1);
    await run(() => document.querySelector('main tbody tr').click()); await sees('Archivé');
    assert.equal(await run(() => T.find('Traité par').matches(':disabled')), true);
    await click('Désarchiver'); await sees('Enregistrer');
    await click('Archiver'); await click('Archiver'); await title('Dossiers Import');
    await nav('archives', 'Archives'); await click('Désarchiver'); await sees('Aucun dossier archivé.');
  });

  await step('recherche avancée et historique', async () => {
    await nav('recherche', 'Recherche');
    await until('3 lignes', async () => (await rows()) === 3);
    await set('Client / Fournisseur', 'FOURNISSEUR A'); await until('2 lignes', async () => (await rows()) === 2);
    await set('N° de dossier', 'SI-003'); await until('1 ligne', async () => (await rows()) === 1);
    await set('Ouvert du', '2099-01-01'); await sees('Aucun dossier trouvé.');
    await set('au', '2000-01-01'); await sees('La date de début doit précéder');
    await click('Historique des actions');
    await set("Rechercher dans l'historique", 'Archivage'); await until('filtre historique', () => js("document.querySelector('main tbody') && !document.querySelector('main tbody').innerText.includes('Connexion')"));
    await run(() => document.querySelector('main tbody tr').click()); await sees('Historique du dossier');
  });

  await step('tableau de bord et aide', async () => {
    await nav('dash', 'Bienvenue');
    assert.equal(await js("document.querySelector('.big').textContent"), '2');
    await run(() => document.querySelectorAll('.sum-stats button')[2].click()); await title('Suivi');
    await until('1 terminé', async () => (await rows()) === 1);
    await nav('aide', 'Guide');
  });

  await step('rôle utilisateur standard', async () => {
    await logout(); await login('agent', 'secret12');
    await nav('param', 'Paramétrage');
    assert.equal(await js("document.querySelectorAll('.tabs button').length"), 1);
    await run((id) => go('dossier', { id }), impId);
    assert.equal(await js("!!document.querySelector('[aria-label=\"Supprimer le dossier\"]')"), false);
    await set('Traité par', 'Agent'); await click('Enregistrer'); await sees('enregistré.');
    await assert.rejects(api('dossiers.delete', impId));
  });

  await step('rôle lecture seule', async () => {
    await logout(); await login('lecteur', 'secret12');
    await nav('import', 'Dossiers Import');
    assert.equal(await js("document.querySelector('main').innerText.includes('Nouveau dossier')"), false);
    await run((id) => go('dossier', { id }), impId);
    assert.equal(await run(() => T.find('Traité par').matches(':disabled')), true);
    await click('Documents'); await exported('Exporter en Excel', isXlsx);
    await assert.rejects(api('docs.generate', impId, ['couverture']));
  });

  await step('sauvegarde, export et restauration', async () => {
    await logout(); await login('admin', PW);
    await nav('param', 'Paramétrage'); await click('Sauvegardes');
    await click('Sauvegarder maintenant'); await sees('Sauvegarde créée.');
    await exported('Exporter la base', (f) => { io.open = f; });
    await click('Ouvrir le dossier'); await until('dossier', () => io.opened.includes(dataDir));
    const dup = (await api('dossiers.list', { numero: 'SI-003' }))[0];
    await run((id) => go('dossier', { id }), dup.id);
    await click('Supprimer le dossier'); await click('Supprimer'); await title('Dossiers Import');
    await run(() => go('param', { tab: 'bak' }));
    await click('Restaurer depuis un fichier'); await click('Restaurer'); await sees('Se connecter');
    await login('admin', PW);
    assert.equal((await api('dossiers.list')).length, 3);
    await run(() => go('param', { tab: 'bak' }));
    await click('Restaurer', 0); await click('Restaurer'); await sees('Se connecter');
  });

  await step('erreurs de saisie et erreurs techniques', async () => {
    await login('admin', PW);
    await run((id) => go('dossier', { id, tab: 'articles' }), impId);
    await set('Quantité', 'abc'); await click('Documents'); await click('Aperçu', 0);
    await sees('Saisissez un nombre valide.');
    assert.equal(await run(() => T.find('Quantité').classList.contains('invalid')), true);
    await set('Quantité', '10'); await click('Enregistrer'); await sees('enregistré.');
    await click('Coller depuis Excel'); await set('Lignes à coller', 'X\t5208\t-3'); await click('Importer'); await sees('Ligne 1');
    await click('Annuler'); await noModal();
    await click('Documents');
    await set('Exemplaires Couverture dossier', '0'); await click('Imprimer', 0); await sees('entre 1 et 50');
    const real = dialog.showSaveDialog;
    dialog.showSaveDialog = async () => ({ canceled: false, filePath: path.join(outDir, 'absent', 'x.xlsx') });
    await click('Exporter en Excel'); await sees('Fichier ou dossier introuvable.');
    dialog.showSaveDialog = real;
    const log = path.join(dataDir, 'erreurs.log');
    assert.match(fs.readFileSync(log, 'utf8'), /export.dossierXlsx/);
    fs.rmSync(log);
  });

  await step('aucune erreur dans le journal', async () => {
    const log = path.join(dataDir, 'erreurs.log');
    assert.equal(fs.existsSync(log) ? fs.readFileSync(log, 'utf8') : '', '');
  });
}

app.whenReady().then(async () => {
  let code = 0;
  try {
    win = await until('fenêtre', () => BrowserWindow.getAllWindows()[0]);
    wc = win.webContents;
    wc.setBackgroundThrottling(false);
    wc.on('console-message', (e) => { if (e.level === 'error' && !/Autofill/.test(e.message)) console.log('  console :', e.message); });
    await until('chargement', () => js("!!document.querySelector('.login')"));
    await js(`(${helpers})(); 1`);
    await scenario();
    console.log(`${passed} scénarios réussis.`);
  } catch (e) { code = 1; console.error(e.message); }
  app.exit(code);
});
process.on('exit', () => { try { fs.rmSync(tmp, { recursive: true, force: true }); } catch (e) { /* ignoré */ } });

const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const ExcelJS = require('exceljs');
const C = require('../app/shared/core');
const T = require('../app/main/templates');
const { Store, DEFAULT_ADMIN } = require('../app/main/db');
const { createService } = require('../app/main/service');
const { settings, sample } = require('./fixture');

function setup(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'transit-test-'));
  const store = new Store(dir);
  t.after(() => { store.close(); fs.rmSync(dir, { recursive: true, force: true }); });
  const out = {};
  const call = createService(store, {
    toPdf: async (html) => Buffer.from(html), print: async (html) => { out.printed = html; return true; },
    saveFile: async (name, buf) => { out[name] = buf; out.last = buf; return name; },
  });
  return { store, out, api: (m, ...a) => call(m, a) };
}

test('calcul dans les deux sens', () => {
  const a = C.calcArticle({ qte: '4', pu: '2,5', total: '' }, 'pu');
  assert.equal(a.total, '10');
  a.total = '30'; C.calcArticle(a, 'total');
  assert.equal(a.pu, '7.5');
  a.qte = '6'; C.calcArticle(a, 'qte');
  assert.equal(a.pu, '5');
  assert.equal(C.num('1 234,50'), 1234.5);
  assert.equal(C.num('1,234.50'), 1234.5);
});

test('tous les modèles se génèrent', () => {
  for (const type of ['import', 'export']) for (const mode of Object.keys(C.MODES)) for (const { key } of C.DOCS[type]) {
    for (const d of [sample(type, mode), C.blank(type, mode)]) {
      const { html } = T.render(key, { ...d, numero: 'X-1' }, settings, 'OT-1');
      assert.ok(!/undefined|NaN|\[object/.test(html), `${type} ${mode} ${key}`);
    }
  }
  const d = sample('import'); d.partenaires[0].nom = '<script>';
  assert.ok(!T.render('couverture', d, settings).html.includes('<script>'));
});

test('cycle de vie et droits', async (t) => {
  const { api, store, out } = setup(t);
  assert.equal(store.ensureAdmin(), true);
  assert.equal(store.ensureAdmin(), false);
  await assert.rejects(api('dossiers.list'));
  const admin = await api('auth.login', DEFAULT_ADMIN.identifiant, DEFAULT_ADMIN.password);
  assert.equal(admin.role, 'admin');
  assert.equal(admin.defaultPassword, true);
  await api('auth.password', DEFAULT_ADMIN.password, 'secret1');
  assert.equal(store.ensureAdmin(), false);
  await assert.rejects(api('auth.login', 'admin', DEFAULT_ADMIN.password));
  assert.equal((await api('auth.login', 'admin', 'secret1')).defaultPassword, false);
  await api('settings.save', settings);
  await api('users.save', { identifiant: 'lecteur', password: 'secret2', role: 'lecture' });

  const yy = String(new Date().getFullYear()).slice(2);
  const d = await api('dossiers.save', sample('import'));
  assert.equal(d.numero, `SI-001-${yy}`);
  assert.equal((await api('partners.list', 'fournisseur')).length, 2);
  await api('dossiers.status', d.id, 'termine');
  assert.equal((await api('dossiers.list', { partenaire: 'shanghai', statut: 'termine' })).length, 1);
  assert.equal((await api('history.list', { dossierId: d.id, from: C.today(), to: C.today() })).length, 2);

  await api('docs.print', d.id, 'ot_cad', 2);
  const docs = await api('docs.generate', d.id, ['ot_douane', 'annexe1']);
  assert.equal(docs[0].numero, `OT-001-${yy}`);
  assert.ok(out.printed.includes(docs[0].numero));

  const e = await api('dossiers.save', sample('export'));
  await api('export.dossierXlsx', e.id);
  const wb = new ExcelJS.Workbook(); await wb.xlsx.load(out.last);
  assert.ok(wb.getWorksheet('Intrants'));
  await api('export.listXlsx', {});

  await api('dossiers.archive', d.id, true);
  await assert.rejects(api('dossiers.save', d));
  assert.equal((await api('dash.get')).stats.archives, 1);

  await api('auth.logout');
  await assert.rejects(api('auth.login', 'lecteur', 'faux'));
  await api('auth.login', 'lecteur', 'secret2');
  await assert.rejects(api('dossiers.save', e));
  await assert.rejects(api('users.list'));
  assert.ok(await api('docs.read', docs[0].id));

  await api('auth.login', 'admin', 'secret1');
  await api('backup.create');
  await api('dossiers.delete', e.id);
  assert.ok(await api('backup.restore', store.listBackups()[0].name));
  assert.equal(store.getDossier(e.id).numero, e.numero);
});

test('droits, recherche et sauvegardes', async (t) => {
  const { api, store } = setup(t);
  store.ensureAdmin();
  const admin = await api('auth.login', 'ADMIN', DEFAULT_ADMIN.password);
  await assert.rejects(api('users.delete', admin.id));
  await assert.rejects(api('users.save', { ...admin, role: 'user' }));
  await assert.rejects(api('users.save', { identifiant: 'x', role: 'user', password: '123' }));
  await assert.rejects(api('settings.save', { logo: 'http://example.com/a.png' }));
  const agent = await api('users.save', { identifiant: 'agent', role: 'user', password: 'secret2' });

  const a = await api('dossiers.save', { ...sample('import'), numero: 'MANUEL-1', ouvertLe: '2026-01-15' });
  await assert.rejects(api('dossiers.save', { ...sample('import'), numero: 'manuel-1' }));
  const b = await api('dossiers.duplicate', a.id);
  assert.notEqual(a.numero, b.numero);
  assert.equal(b.dau[1].numero, '');
  assert.equal((await api('dossiers.list', { from: '2026-01-01', to: '2026-01-31' })).length, 1);
  assert.equal((await api('dossiers.list', { numero: 'MANUEL' })).length, 1);
  assert.equal((await api('dossiers.list', { q: 'INV-2026-002' })).length, 2);
  await assert.rejects(api('docs.preview', a.id, 'annexe2'));

  await api('settings.save', { sauvegardesMax: 2 });
  for (let i = 0; i < 4; i++) store.autoBackup();
  assert.equal(store.listBackups().length, 2);
  const bad = path.join(store.dir, 'bad.db'); fs.writeFileSync(bad, 'nope');
  assert.throws(() => store.restore(bad));

  await api('auth.login', 'agent', 'secret2');
  await api('dossiers.status', a.id, 'en_attente');
  await assert.rejects(api('dossiers.delete', a.id));
  await assert.rejects(api('settings.save', {}));
  await assert.rejects(api('backup.list'));
  store.saveUser({ ...agent, actif: false });
  await assert.rejects(api('dossiers.list'));
  await assert.rejects(api('auth.login', 'agent', 'secret2'));
});

test('règles de saisie', () => {
  const V = require('../app/shared/validate');
  for (const [s, n] of [['1 234,5', 1234.5], ['1.234,5', 1234.5], ['1,234,567', 1234567], [',5', 0.5]]) assert.equal(C.parseNum(s), n);
  for (const s of ['12abc', '1.2.3', '--1', 'Infinity', '']) assert.ok(isNaN(C.parseNum(s)), s);
  assert.ok(V.R.date('2026-02-30')); assert.equal(V.R.date('2024-02-29'), '');
  assert.ok(V.R.email('a@b')); assert.ok(V.R.phone('abc')); assert.equal(V.R.hs('5208.12.00'), '');

  const keys = (type, fn) => { const d = sample(type); fn(d); return V.dossier(V.clean(d)).map((e) => e.key); };
  for (const t of ['import', 'export']) for (const m of Object.keys(C.MODES)) assert.deepEqual(V.dossier(V.clean(sample(t, m))), []);
  assert.deepEqual(V.dossier(V.clean(C.blank('import', 'maritime'))).map((e) => e.key), ['nom']);
  assert.deepEqual(keys('import', (d) => { d.poidsNet = '99999'; }), ['poidsNet']);
  assert.deepEqual(keys('import', (d) => { d.d2 = '2026-01-01'; }), ['d2']);
  assert.deepEqual(keys('import', (d) => { d.articles[0].qte = '0'; d.articles[1].devise = 'US'; }), ['qte', 'devise']);
  assert.deepEqual(keys('import', (d) => { d.refs.push({ ...d.refs[0], id: 'z' }); }), ['numero']);
  assert.deepEqual(keys('import', (d) => { d.assurance = 'par'; }), ['assurePar']);
  assert.deepEqual(keys('export', (d) => { d.intrants[0].qte = '16000'; }), ['qte']);
  assert.deepEqual(keys('import', (d) => { d.mode = 'aerien'; d.conteneurs[0].poids = 'x'; }), []);
  assert.throws(() => V.clean({ ...sample('import'), articles: 'x' }));
  assert.equal(V.clean({ ...sample('import'), pirate: 1 }).pirate, undefined);
  assert.ok(V.user({ identifiant: 'abc', role: 'toString', password: 'secret1' }).length);
  assert.ok(V.document(sample('import'), 'couverture', {}));
});

test('gestion des erreurs', async (t) => {
  const { describe } = require('../app/main/errors');
  const { createService: make } = require('../app/main/service');
  const { store } = setup(t);
  store.ensureAdmin(); store.saveSettings(settings);
  let n = 0;
  const call = make(store, { toPdf: async () => { if (++n === 2) throw new TypeError('interne'); return Buffer.from('x'); } });
  const api = (m, ...a) => call(m, a);
  await api('auth.login', 'admin', DEFAULT_ADMIN.password);
  const d = await api('dossiers.save', { ...sample('import'), otNumero: 'OT-A' });
  await assert.rejects(api('docs.generate', d.id, ['couverture', 'annexe1']), (e) => describe(e).log && !describe(e).error.includes('interne'));
  assert.equal(store.listDocuments(d.id).length, 0);
  await assert.rejects(api('dossiers.save', { ...sample('import'), otNumero: 'ot-a' }), (e) => e.errors[0].key === 'otNumero');
  await assert.rejects(api('docs.print', d.id, 'couverture', 99));
  await assert.rejects(api('dossiers.get', '1 OR 1'));
  await assert.rejects(api('dossiers.save', null));
  await assert.rejects(api('constructor'));
  await assert.rejects(api('backup.restore', '../transit.db'));
  await assert.rejects(api('export.listXlsx', { q: '%' }), /Aucun dossier/);
  const [doc] = await api('docs.generate', d.id, ['couverture']);
  fs.rmSync(store.docPath(doc));
  await assert.rejects(api('docs.read', doc.id), /introuvable/);
  assert.match(describe({ code: 'EBUSY' }).error, /autre programme/);
  assert.throws(() => store.run('INSERT INTO counters VALUES (1,1),(1,2)'), (e) => /conflit/.test(describe(e).error));
});

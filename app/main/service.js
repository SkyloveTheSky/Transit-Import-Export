'use strict';
/* API exposée à l'interface. Les droits sont contrôlés ici, côté processus principal. */
const fs = require('fs');
const path = require('path');
const C = require('../shared/core');
const T = require('./templates');
const X = require('./excel');
const { DEFAULT_ADMIN } = require('./db');
const V = require('../shared/validate');
const { fail } = V;

const safe = (s) => String(s).replace(/[^\w.-]+/g, '_');

// io : { toPdf(html, landscape), print(html, landscape, copies), saveFile(name, buffer, ext), openFile(ext), openPath(p), showInFolder(p) }
function createService(store, io) {
  let session = null;
  const who = () => session.identifiant;

  const me = () => {
    if (!session) fail('Session expirée. Reconnectez-vous.');
    const u = store.user(session.id);
    if (!u || !u.actif) { session = null; fail('Session expirée. Reconnectez-vous.'); }
    session = u;
    return u;
  };
  const need = (perm, fn) => (...args) => {
    const u = me();
    if (!C.can(u.role, perm)) fail("Vous n'avez pas les droits nécessaires pour cette action.");
    return fn(...args);
  };

  function readDoc(docId) {
    const doc = store.getDocument(V.id(docId));
    const file = store.docPath(doc);
    if (!fs.existsSync(file)) fail('Le fichier PDF de ce document est introuvable. Générez-le à nouveau.');
    return { doc, buf: fs.readFileSync(file) };
  }
  function ready(id, keys) {
    const d = store.getDossier(V.id(id));
    if (!Array.isArray(keys) || !keys.length) fail('Sélectionnez au moins un document.');
    const st = store.settings();
    for (const key of keys) {
      const def = C.DOCS[d.type].find((k) => k.key === key) || fail('Document inconnu pour ce type de dossier.');
      const miss = V.document(d, key, st);
      if (miss) fail(`${def.label} : ${miss}`);
    }
    return d;
  }
  function build(id, key, assign) {
    const d = store.getDossier(V.id(id));
    if (!C.DOCS[d.type].some((k) => k.key === key)) fail('Document inconnu pour ce type de dossier.');
    let numero;
    if (assign) numero = store.docNumber(d, key);
    else {
      numero = key.startsWith('ot_') ? (d.otNumero || store.assignedOT(d.id) || store.peekNumber(store.settings().prefixeOT || 'OT').numero) : `${d.numero}/${key.toUpperCase()}`;
    }
    return { d, numero, ...T.render(key, d, store.settings(), numero) };
  }

  const api = {
    'app.state': () => ({ user: session }),
    'auth.login': (id, pw) => {
      try { session = store.login(id, pw); } catch (e) { store.log(String(id || '').slice(0, 60), 'Connexion refusée'); throw e; }
      store.log(who(), 'Connexion');
      session = { ...session, defaultPassword: pw === DEFAULT_ADMIN.password };
      return session;
    },
    'auth.logout': () => { if (session) store.log(who(), 'Déconnexion'); session = null; },
    'auth.password': need('read', (o, n) => { store.changePassword(session.id, o, n); store.log(who(), 'Changement de mot de passe'); }),

    'dash.get': need('read', () => ({ stats: store.stats(), recent: store.listDossiers().slice(0, 6), activity: store.history({ limit: 8 }) })),

    'settings.get': need('read', () => store.settings()),
    'settings.save': need('admin', (s) => { const r = store.saveSettings(s); store.log(who(), 'Paramètres modifiés'); return r; }),

    'users.list': need('admin', () => store.listUsers()),
    'users.save': need('admin', (u) => {
      V.check(V.user(u));
      if (u.id === session.id && (u.role !== 'admin' || u.actif === false)) fail('Vous ne pouvez pas retirer vos propres droits.');
      const r = store.saveUser(u);
      store.log(who(), u.id ? 'Compte modifié' : 'Création du compte', `${r.identifiant} (${C.ROLES[r.role]})`);
      return r;
    }),
    'users.delete': need('admin', (id) => {
      V.id(id);
      if (id === session.id) fail('Vous ne pouvez pas supprimer votre propre compte.');
      store.log(who(), 'Compte supprimé', store.deleteUser(id).identifiant);
    }),

    'partners.list': need('read', (kind) => store.listPartners(typeof kind === 'string' ? kind : '')),
    'partners.save': need('write', (p) => { const r = store.savePartner(p); store.log(who(), 'Partenaire enregistré', `${r.kind} : ${r.nom}`); return r; }),
    'partners.delete': need('admin', (pid) => { const p = store.deletePartner(V.id(pid)); store.log(who(), 'Partenaire supprimé', `${p.kind} : ${p.nom}`); }),

    'dossiers.list': need('read', (f) => store.listDossiers(f || {})),
    'dossiers.get': need('read', (id) => store.getDossier(V.id(id))),
    'dossiers.next': need('write', (type) => (V.own(C.DOCS, type) ? store.nextNumber(type) : fail('Type de dossier invalide.'))),
    'dossiers.save': need('write', (d) => store.saveDossier(d, who())),
    'dossiers.status': need('write', (id, s) => store.setStatus(V.id(id), s, who())),
    'dossiers.archive': need('write', (id, on) => store.setArchive(V.id(id), !!on, who())),
    'dossiers.duplicate': need('write', (id) => store.duplicate(V.id(id), who())),
    'dossiers.delete': need('admin', (id) => store.deleteDossier(V.id(id), who())),
    'history.list': need('read', (f) => store.history(f || {})),

    'docs.list': need('read', (id) => store.listDocuments(V.id(id))),
    'docs.preview': need('read', async (id, key) => { const b = build(id, key, false); return (await io.toPdf(b.html, b.landscape)).toString('base64'); }),
    'docs.generate': need('write', async (id, keys) => {
      const d = ready(id, keys);
      if (d.archive) fail('Ce dossier est archivé. Désarchivez-le pour générer de nouveaux documents.');
      const user = who();
      const built = [];
      for (const key of new Set(keys)) {
        const b = build(id, key, true);
        built.push({ ...b, key, pdf: await io.toPdf(b.html, b.landscape) });
      }
      const out = [];
      try {
        store.tx(() => { for (const b of built) out.push(store.addDocument(b.d, b.key, b.label, b.numero, b.pdf, user)); });
      } catch (e) {
        for (const doc of out) fs.rmSync(store.docPath(doc), { force: true });
        throw e;
      }
      return out;
    }),
    'docs.print': need('read', async (id, key, copies) => {
      ready(id, [key]);
      const n = C.parseNum(copies);
      if (!Number.isInteger(n) || n < 1 || n > 50) fail("Le nombre d'exemplaires doit être un entier entre 1 et 50.");
      const user = who();
      const b = build(id, key, C.can(session.role, 'write'));
      const ok = await io.print(b.html, b.landscape, n);
      if (ok) store.log(user, 'Impression', `${b.d.numero} — ${b.label} (${n} ex.)`, b.d.id);
      return ok;
    }),
    'docs.read': need('read', (docId) => readDoc(docId).buf.toString('base64')),
    'docs.download': need('read', (docId) => {
      const { doc, buf } = readDoc(docId);
      const d = store.getDossier(doc.dossier_id);
      return io.saveFile(`${safe(d.numero)}_${doc.doc_key}.pdf`, buf, 'pdf');
    }),
    'docs.savePreview': need('read', async (id, key) => {
      ready(id, [key]);
      const b = build(id, key, C.can(session.role, 'write'));
      return io.saveFile(`${safe(b.d.numero)}_${key}.pdf`, await io.toPdf(b.html, b.landscape), 'pdf');
    }),

    'export.dossierXlsx': need('read', async (id) => {
      const d = store.getDossier(V.id(id));
      const user = who();
      const f = await io.saveFile(`${safe(d.numero)}.xlsx`, await X.dossierWorkbook(d, store.settings()), 'xlsx');
      if (f) store.log(user, 'Export Excel', d.numero, d.id);
      return f;
    }),
    'export.listXlsx': need('read', async (filters) => {
      const list = store.listDossiers(filters || {}).map((r) => store.getDossier(r.id));
      if (!list.length) fail('Aucun dossier à exporter.');
      const user = who();
      const f = await io.saveFile(`dossiers_${C.today()}.xlsx`, await X.listWorkbook(list), 'xlsx');
      if (f) store.log(user, 'Export Excel', `${list.length} dossier(s)`);
      return f;
    }),
    'export.listPdf': need('read', async (filters, title) => {
      const rows = store.listDossiers(filters || {});
      if (!rows.length) fail('Aucun dossier à exporter.');
      const user = who();
      const f = await io.saveFile(`dossiers_${C.today()}.pdf`, await io.toPdf(T.dossierList(rows, store.settings(), (typeof title === 'string' && title.slice(0, 100)) || 'Liste des dossiers'), true), 'pdf');
      if (f) store.log(user, 'Export PDF', `${rows.length} dossier(s)`);
      return f;
    }),

    'backup.list': need('admin', () => ({ dir: store.dir, items: store.listBackups() })),
    'backup.create': need('admin', () => { store.log(who(), 'Sauvegarde manuelle'); store.backup(); }),
    'backup.export': need('admin', () => io.saveFile(`transit_${C.today()}.db`, fs.readFileSync(store.file), 'db')),
    'backup.restore': need('admin', async (name) => {
      if (name && !store.listBackups().some((b) => b.name === name)) fail('Sauvegarde introuvable.');
      const file = name ? path.join(store.backupDir, name) : await io.openFile('db');
      if (!file) return false;
      const u = who();
      store.restore(file);
      store.log(u, 'Restauration', path.basename(file));
      session = null;
      return true;
    }),
    'app.openData': need('admin', () => io.openPath(store.dir)),
    'app.reveal': need('read', (p) => io.showInFolder(p)),
  };

  return async (method, args) => {
    if (!V.own(api, method)) fail('Action inconnue.');
    if (args !== undefined && !Array.isArray(args)) fail('Requête invalide.');
    return api[method](...(args || []));
  };
}

module.exports = { createService };

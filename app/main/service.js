'use strict';
/* API exposée à l'interface. Les droits sont contrôlés ici, côté processus principal. */
const fs = require('fs');
const path = require('path');
const C = require('../shared/core');
const T = require('./templates');
const X = require('./excel');
const { DEFAULT_ADMIN } = require('./db');

const safe = (s) => String(s).replace(/[^\w.-]+/g, '_');

// io : { toPdf(html, landscape), print(html, landscape, copies), saveFile(name, buffer, ext), openFile(ext), openPath(p), showInFolder(p) }
function createService(store, io) {
  let session = null;
  const who = () => session.identifiant;

  const me = () => {
    if (!session) throw new Error('Session expirée. Reconnectez-vous.');
    const u = store.user(session.id);
    if (!u || !u.actif) { session = null; throw new Error('Session expirée. Reconnectez-vous.'); }
    session = u;
    return u;
  };
  const need = (perm, fn) => (...args) => {
    const u = me();
    if (!C.can(u.role, perm)) throw new Error("Vous n'avez pas les droits nécessaires pour cette action.");
    return fn(...args);
  };

  function build(id, key, assign) {
    const d = store.getDossier(id);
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
      if (u.id === session.id && (u.role !== 'admin' || u.actif === false)) throw new Error('Vous ne pouvez pas retirer vos propres droits.');
      const r = store.saveUser(u);
      store.log(who(), u.id ? 'Compte modifié' : 'Création du compte', `${r.identifiant} (${C.ROLES[r.role]})`);
      return r;
    }),
    'users.delete': need('admin', (id) => {
      if (id === session.id) throw new Error('Vous ne pouvez pas supprimer votre propre compte.');
      store.log(who(), 'Compte supprimé', store.deleteUser(id).identifiant);
    }),

    'partners.list': need('read', (kind) => store.listPartners(kind)),
    'partners.save': need('write', (p) => { const r = store.savePartner(p); store.log(who(), 'Partenaire enregistré', `${r.kind} : ${r.nom}`); return r; }),
    'partners.delete': need('admin', (pid) => { const p = store.deletePartner(pid); store.log(who(), 'Partenaire supprimé', `${p.kind} : ${p.nom}`); }),

    'dossiers.list': need('read', (f) => store.listDossiers(f || {})),
    'dossiers.get': need('read', (id) => store.getDossier(id)),
    'dossiers.next': need('write', (type) => store.nextNumber(type)),
    'dossiers.save': need('write', (d) => store.saveDossier(d, who())),
    'dossiers.status': need('write', (id, s) => store.setStatus(id, s, who())),
    'dossiers.archive': need('write', (id, on) => store.setArchive(id, !!on, who())),
    'dossiers.duplicate': need('write', (id) => store.duplicate(id, who())),
    'dossiers.delete': need('admin', (id) => store.deleteDossier(id, who())),
    'history.list': need('read', (f) => store.history(f || {})),

    'docs.list': need('read', (id) => store.listDocuments(id)),
    'docs.preview': need('read', async (id, key) => { const b = build(id, key, false); return (await io.toPdf(b.html, b.landscape)).toString('base64'); }),
    'docs.generate': need('write', async (id, keys) => {
      const out = [];
      for (const key of keys) {
        const b = build(id, key, true);
        out.push(store.addDocument(b.d, key, b.label, b.numero, await io.toPdf(b.html, b.landscape), who()));
      }
      return out;
    }),
    'docs.print': need('read', async (id, key, copies) => {
      const b = build(id, key, C.can(session.role, 'write'));
      const n = Math.max(1, Math.min(50, parseInt(copies, 10) || 1));
      const ok = await io.print(b.html, b.landscape, n);
      if (ok) store.log(who(), 'Impression', `${b.d.numero} — ${b.label} (${n} ex.)`, b.d.id);
      return ok;
    }),
    'docs.read': need('read', (docId) => fs.readFileSync(store.docPath(store.getDocument(docId))).toString('base64')),
    'docs.download': need('read', (docId) => {
      const doc = store.getDocument(docId);
      const d = store.getDossier(doc.dossier_id);
      return io.saveFile(`${safe(d.numero)}_${doc.doc_key}.pdf`, fs.readFileSync(store.docPath(doc)), 'pdf');
    }),
    'docs.savePreview': need('read', async (id, key) => {
      const b = build(id, key, C.can(session.role, 'write'));
      return io.saveFile(`${safe(b.d.numero)}_${key}.pdf`, await io.toPdf(b.html, b.landscape), 'pdf');
    }),

    'export.dossierXlsx': need('read', async (id) => {
      const d = store.getDossier(id);
      const f = await io.saveFile(`${safe(d.numero)}.xlsx`, await X.dossierWorkbook(d, store.settings()), 'xlsx');
      if (f) store.log(who(), 'Export Excel', d.numero, d.id);
      return f;
    }),
    'export.listXlsx': need('read', async (filters) => {
      const list = store.listDossiers(filters || {}).map((r) => store.getDossier(r.id));
      const f = await io.saveFile(`dossiers_${C.today()}.xlsx`, await X.listWorkbook(list), 'xlsx');
      if (f) store.log(who(), 'Export Excel', `${list.length} dossier(s)`);
      return f;
    }),
    'export.listPdf': need('read', async (filters, title) => {
      const rows = store.listDossiers(filters || {});
      const f = await io.saveFile(`dossiers_${C.today()}.pdf`, await io.toPdf(T.dossierList(rows, store.settings(), title || 'Liste des dossiers'), true), 'pdf');
      if (f) store.log(who(), 'Export PDF', `${rows.length} dossier(s)`);
      return f;
    }),

    'backup.list': need('admin', () => ({ dir: store.dir, items: store.listBackups() })),
    'backup.create': need('admin', () => { store.log(who(), 'Sauvegarde manuelle'); store.backup(); }),
    'backup.export': need('admin', () => io.saveFile(`transit_${C.today()}.db`, fs.readFileSync(store.file), 'db')),
    'backup.restore': need('admin', async (name) => {
      const file = name ? path.join(store.backupDir, path.basename(name)) : await io.openFile('db');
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
    if (!Object.prototype.hasOwnProperty.call(api, method)) throw new Error('Action inconnue.');
    return api[method](...(args || []));
  };
}

module.exports = { createService };

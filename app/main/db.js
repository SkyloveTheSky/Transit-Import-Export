'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { DatabaseSync } = require('node:sqlite');
const C = require('../shared/core');
const V = require('../shared/validate');

const now = () => new Date().toISOString();
const { fail } = V;
const like = (v) => '%' + String(v).replace(/[\\%_]/g, '\\$&') + '%';
const LIKE = "LIKE ? ESCAPE '\\'";
const MAGIC = { png: [0x89, 0x50, 0x4e, 0x47], jpeg: [0xff, 0xd8, 0xff], gif: [0x47, 0x49, 0x46], webp: [0x52, 0x49, 0x46, 0x46] };
const DEFAULT_ADMIN = { identifiant: 'admin', password: 'Transit2026' };

function hashPassword(pw) {
  const salt = crypto.randomBytes(16).toString('hex');
  return `scrypt$${salt}$${crypto.scryptSync(pw, salt, 64).toString('hex')}`;
}
function checkPassword(pw, stored) {
  const [, salt, hash] = String(stored).split('$');
  if (!salt || !hash) return false;
  const a = crypto.scryptSync(String(pw), salt, 64);
  const b = Buffer.from(hash, 'hex');
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}
function validPassword(pw) { const m = V.R.password(pw); if (m) fail(m); }

class Store {
  constructor(dir) {
    this.dir = dir;
    this.file = path.join(dir, 'transit.db');
    this.backupDir = path.join(dir, 'sauvegardes');
    this.docDir = path.join(dir, 'documents');
    for (const d of [dir, this.backupDir, this.docDir]) fs.mkdirSync(d, { recursive: true });
    this.open();
  }

  open() {
    this.db = new DatabaseSync(this.file);
    this.db.exec(`
      PRAGMA foreign_keys = ON;
      PRAGMA journal_mode = DELETE;
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, identifiant TEXT UNIQUE NOT NULL COLLATE NOCASE,
        nom TEXT DEFAULT '', email TEXT DEFAULT '', role TEXT NOT NULL, hash TEXT NOT NULL,
        actif INTEGER DEFAULT 1, created_at TEXT, last_login TEXT);
      CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
      CREATE TABLE IF NOT EXISTS partners (
        id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, nom TEXT NOT NULL COLLATE NOCASE,
        data TEXT NOT NULL, UNIQUE(kind, nom));
      CREATE TABLE IF NOT EXISTS dossiers (
        id INTEGER PRIMARY KEY AUTOINCREMENT, numero TEXT UNIQUE NOT NULL COLLATE NOCASE,
        type TEXT NOT NULL, mode TEXT, statut TEXT, archive INTEGER DEFAULT 0,
        ouvert_le TEXT, partenaires TEXT, pays TEXT, refs TEXT, factures TEXT, marchandise TEXT,
        traite_par TEXT, valeur TEXT, data TEXT NOT NULL,
        created_at TEXT, updated_at TEXT, created_by TEXT, updated_by TEXT);
      CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT, user TEXT, action TEXT, detail TEXT, dossier_id INTEGER);
      CREATE INDEX IF NOT EXISTS idx_history_dossier ON history(dossier_id);
      CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT, dossier_id INTEGER REFERENCES dossiers(id) ON DELETE CASCADE,
        doc_key TEXT, label TEXT, numero TEXT, file TEXT, at TEXT, user TEXT);
      CREATE TABLE IF NOT EXISTS counters (key TEXT PRIMARY KEY, value INTEGER);
    `);
  }
  close() { if (this.db) { this.db.close(); this.db = null; } }
  all(sql, ...p) { return this.db.prepare(sql).all(...p).map((r) => ({ ...r })); }
  get(sql, ...p) { const r = this.db.prepare(sql).get(...p); return r ? { ...r } : null; }
  run(sql, ...p) { return this.db.prepare(sql).run(...p); }
  tx(fn) {
    this.db.exec('BEGIN');
    try { const r = fn(); this.db.exec('COMMIT'); return r; } catch (e) { try { this.db.exec('ROLLBACK'); } catch (x) { /* déjà annulée */ } throw e; }
  }

  /* ----- utilisateurs ----- */
  // Compte administrateur initial, créé uniquement sur une installation neuve.
  ensureAdmin() {
    if (this.hasUsers()) return false;
    this.saveUser({ identifiant: DEFAULT_ADMIN.identifiant, nom: 'Administrateur', role: 'admin', actif: true, password: DEFAULT_ADMIN.password });
    this.log(DEFAULT_ADMIN.identifiant, 'Création du compte', `${DEFAULT_ADMIN.identifiant} (Administrateur initial)`);
    return true;
  }
  hasUsers() { return this.get('SELECT COUNT(*) n FROM users').n > 0; }
  publicUser(u) { return u && { id: u.id, identifiant: u.identifiant, nom: u.nom, email: u.email, role: u.role, actif: !!u.actif, lastLogin: u.last_login }; }
  listUsers() { return this.all('SELECT * FROM users ORDER BY identifiant').map((u) => this.publicUser(u)); }
  user(id) { return this.publicUser(this.get('SELECT * FROM users WHERE id=?', id)); }

  saveUser(u) {
    V.check(V.user(u));
    if (u.id) V.id(u.id);
    u = { ...u, nom: String(u.nom || '').trim(), email: String(u.email || '').trim() };
    const identifiant = String(u.identifiant).trim();
    const dup = this.get('SELECT id FROM users WHERE identifiant=?', identifiant);
    if (dup && dup.id !== u.id) V.check([{ key: 'identifiant', label: 'Identifiant', msg: 'Cet identifiant existe déjà.' }]);
    const actif = u.actif === false ? 0 : 1;
    if (u.id) {
      const old = this.get('SELECT * FROM users WHERE id=?', u.id) || fail('Utilisateur introuvable.');
      if (old.role === 'admin' && (u.role !== 'admin' || !actif)) this.guardLastAdmin(u.id);
      let hash = old.hash;
      if (u.password) { validPassword(u.password); hash = hashPassword(u.password); }
      this.run('UPDATE users SET identifiant=?, nom=?, email=?, role=?, hash=?, actif=? WHERE id=?', identifiant, u.nom || '', u.email || '', u.role, hash, actif, u.id);
      return this.user(u.id);
    }
    validPassword(u.password);
    const r = this.run('INSERT INTO users (identifiant, nom, email, role, hash, actif, created_at) VALUES (?,?,?,?,?,?,?)',
      identifiant, u.nom || '', u.email || '', u.role, hashPassword(u.password), actif, now());
    return this.user(Number(r.lastInsertRowid));
  }
  guardLastAdmin(id) {
    if (!this.get("SELECT COUNT(*) n FROM users WHERE role='admin' AND actif=1 AND id<>?", id).n) fail('Il faut conserver au moins un administrateur actif.');
  }
  deleteUser(id) {
    const u = this.user(id) || fail('Utilisateur introuvable.');
    if (u.role === 'admin') this.guardLastAdmin(id);
    this.run('DELETE FROM users WHERE id=?', id);
    return u;
  }
  login(identifiant, pw) {
    if (typeof identifiant !== 'string' || typeof pw !== 'string' || !identifiant.trim() || !pw) fail("Saisissez l'identifiant et le mot de passe.");
    if (identifiant.length > 100 || pw.length > 128) fail('Identifiant ou mot de passe incorrect.');
    const u = this.get('SELECT * FROM users WHERE identifiant=?', identifiant.trim());
    if (!u || !checkPassword(pw, u.hash)) fail('Identifiant ou mot de passe incorrect.');
    if (!u.actif) fail('Ce compte est désactivé.');
    this.run('UPDATE users SET last_login=? WHERE id=?', now(), u.id);
    return this.user(u.id);
  }
  changePassword(id, oldPw, newPw) {
    const u = this.get('SELECT * FROM users WHERE id=?', id);
    if (typeof oldPw !== 'string' || !checkPassword(oldPw, u.hash)) fail('Mot de passe actuel incorrect.');
    validPassword(newPw);
    if (oldPw === newPw) fail("Le nouveau mot de passe doit être différent de l'ancien.");
    this.run('UPDATE users SET hash=? WHERE id=?', hashPassword(newPw), id);
  }

  /* ----- paramètres ----- */
  settings() {
    const r = this.get("SELECT value FROM settings WHERE key='app'");
    return Object.assign({}, C.DEFAULT_SETTINGS, r ? JSON.parse(r.value) : {});
  }
  saveSettings(s) {
    if (!V.isObj(s)) fail('Paramètres invalides.');
    const full = V.cleanSettings(s);
    V.check(V.settings(full));
    const clean = {};
    for (const k of Object.keys(C.DEFAULT_SETTINGS)) clean[k] = full[k];
    for (const k of ['logo', 'signature']) {
      if (!clean[k]) continue;
      const [, type, b64] = /^data:image\/(\w+);base64,(.*)$/.exec(clean[k]);
      const buf = Buffer.from(b64.slice(0, 16), 'base64');
      if (!MAGIC[type].every((b, i) => buf[i] === b)) fail("Le fichier choisi n'est pas une image valide.");
    }
    clean.sauvegardesMax = C.num(clean.sauvegardesMax);
    this.run("INSERT INTO settings (key, value) VALUES ('app', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", JSON.stringify(clean));
    return clean;
  }

  /* ----- partenaires ----- */
  listPartners(kind) {
    const rows = kind ? this.all('SELECT * FROM partners WHERE kind=? ORDER BY nom', kind) : this.all('SELECT * FROM partners ORDER BY nom');
    return rows.map((r) => ({ ...JSON.parse(r.data), pid: r.id, kind: r.kind, nom: r.nom }));
  }
  savePartner(p) {
    V.check(V.partner(p));
    if (p.pid !== undefined && !this.get('SELECT id FROM partners WHERE id=?', V.id(p.pid))) fail('Partenaire introuvable.');
    const nom = String(p.nom).trim();
    const dup = this.get('SELECT id FROM partners WHERE kind=? AND nom=?', p.kind, nom);
    if (dup && dup.id !== p.pid) V.check([{ key: 'nom', label: 'Nom', msg: `« ${nom} » existe déjà.` }]);
    const { pid, kind } = p;
    const data = {};
    for (const k of ['adresse', 'pays', 'nif', 'stat', 'telephone', 'fax', 'email']) if (p[k] !== undefined) data[k] = String(p[k] || '').trim();
    data.nom = nom;
    if (pid) { this.run('UPDATE partners SET nom=?, data=? WHERE id=?', nom, JSON.stringify(data), pid); return { ...data, pid, kind }; }
    const r = this.run('INSERT INTO partners (kind, nom, data) VALUES (?,?,?)', kind, nom, JSON.stringify(data));
    return { ...data, pid: Number(r.lastInsertRowid), kind };
  }
  deletePartner(pid) {
    const p = this.get('SELECT * FROM partners WHERE id=?', pid) || fail('Partenaire introuvable.');
    this.run('DELETE FROM partners WHERE id=?', pid);
    return p;
  }
  rememberPartners(d) {
    const add = (kind, p) => {
      const nom = String(p.nom || '').trim();
      if (nom && !this.get('SELECT id FROM partners WHERE kind=? AND nom=?', kind, nom)) this.savePartner({ ...p, kind, pid: undefined });
    };
    d.partenaires.forEach((p) => add(d.type === 'export' ? 'client' : 'fournisseur', p));
    d.transitaires.forEach((p) => add('transitaire', p));
  }

  /* ----- numérotation ----- */
  peekNumber(prefix) {
    const yy = String(new Date().getFullYear()).slice(2);
    const key = `${prefix}-${yy}`;
    let n = (this.get('SELECT value FROM counters WHERE key=?', key) || { value: 0 }).value + 1;
    const make = (i) => `${prefix}-${String(i).padStart(3, '0')}-${yy}`;
    while (this.get('SELECT id FROM dossiers WHERE numero=?', make(n))) n++;
    return { key, n, numero: make(n) };
  }
  prefixFor(type) { const s = this.settings(); return (type === 'export' ? s.prefixeExport : s.prefixeImport) || (type === 'export' ? 'SE' : 'SI'); }
  nextNumber(type) { return this.peekNumber(this.prefixFor(type)).numero; }
  bump(key, n) { this.run('INSERT INTO counters (key, value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=MAX(value, excluded.value)', key, n); }
  takeNumber(prefix) { const p = this.peekNumber(prefix); this.bump(p.key, p.n); return p.numero; }

  /* ----- dossiers ----- */
  listDossiers(f = {}) {
    f = V.filters(f);
    const where = [], p = [];
    if (f.archive !== 'all') { where.push('archive=?'); p.push(f.archive ? 1 : 0); }
    if (f.type) { where.push('type=?'); p.push(f.type); }
    if (f.mode) { where.push('mode=?'); p.push(f.mode); }
    if (f.statut) { where.push('statut=?'); p.push(f.statut); }
    if (f.from) { where.push('ouvert_le>=?'); p.push(f.from); }
    if (f.to) { where.push('ouvert_le<=?'); p.push(f.to); }
    if (f.partenaire) { where.push(`partenaires ${LIKE}`); p.push(like(f.partenaire)); }
    if (f.numero) { where.push(`numero ${LIKE}`); p.push(like(f.numero)); }
    if (f.q) {
      where.push(`(numero||' '||partenaires||' '||pays||' '||refs||' '||factures||' '||marchandise||' '||traite_par) ${LIKE}`);
      p.push(like(f.q));
    }
    return this.all(`SELECT id, numero, type, mode, statut, archive, ouvert_le, partenaires, pays, refs, factures, marchandise, traite_par, valeur, updated_at, updated_by
      FROM dossiers ${where.length ? 'WHERE ' + where.join(' AND ') : ''} ORDER BY ouvert_le DESC, id DESC`, ...p);
  }
  getDossier(id) {
    const r = this.get('SELECT * FROM dossiers WHERE id=?', Number(id)) || fail('Dossier introuvable.');
    return Object.assign(C.normalize(JSON.parse(r.data)), {
      id: r.id, numero: r.numero, statut: r.statut, archive: !!r.archive,
      createdAt: r.created_at, updatedAt: r.updated_at, createdBy: r.created_by, updatedBy: r.updated_by,
    });
  }
  saveDossier(input, user) {
    if (!V.isObj(input)) fail('Données du dossier invalides.');
    if (!V.own(C.DOCS, input.type)) fail('Type de dossier invalide.');
    if (input.id !== undefined) V.id(input.id);
    const d = V.clean(C.normalize(input));
    V.check(V.dossier(d));
    return this.tx(() => {
      const before = d.id ? this.getDossier(d.id) : null;
      if (before && before.archive) fail('Ce dossier est archivé. Désarchivez-le pour le modifier.');
      if (before && before.type !== d.type) fail("Le type d'un dossier ne peut pas être modifié.");
      if (d.otNumero) {
        const self = d.id || 0;
        const used = this.get("SELECT 1 x FROM settings WHERE key LIKE 'ot:%' AND key<>? AND value=? COLLATE NOCASE", `ot:${self}`, d.otNumero)
          || this.get("SELECT 1 x FROM dossiers WHERE id<>? AND json_extract(data,'$.otNumero')=? COLLATE NOCASE", self, d.otNumero);
        if (used) V.check([{ tab: 'transit', key: 'otNumero', label: 'N° ordre de transit', msg: 'Ce numéro est déjà utilisé par un autre dossier.' }]);
      }
      if (!d.numero) d.numero = this.nextNumber(d.type);
      const dup = this.get('SELECT id FROM dossiers WHERE numero=?', d.numero);
      if (dup && dup.id !== d.id) V.check([{ tab: 'general', key: 'numero', label: 'Dossier N°', msg: `Le numéro ${d.numero} est déjà utilisé.` }]);
      d.archive = false;
      const { id, createdAt, updatedAt, createdBy, updatedBy, ...data } = d;
      const cols = [d.numero, d.type, d.mode, d.statut, d.ouvertLe || '', C.partnersText(d), d.pays || '', C.refsText(d),
        C.invoicesText(d), C.goodsText(d).slice(0, 300), d.traitePar || '', C.valueText(C.dossierValue(d)), JSON.stringify(data)];
      let newId = id;
      if (before) {
        const changes = C.diff(before, { ...data, archive: false });
        if (!changes.length) return before;
        this.run(`UPDATE dossiers SET numero=?, type=?, mode=?, statut=?, ouvert_le=?, partenaires=?, pays=?, refs=?, factures=?, marchandise=?, traite_par=?, valeur=?, data=?, updated_at=?, updated_by=? WHERE id=?`,
          ...cols, now(), user, id);
        this.log(user, 'Modification', `${d.numero} — ${changes.join(' ; ')}`.slice(0, 1500), id);
      } else {
        const r = this.run(`INSERT INTO dossiers (numero, type, mode, statut, ouvert_le, partenaires, pays, refs, factures, marchandise, traite_par, valeur, data, created_at, updated_at, created_by, updated_by)
          VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`, ...cols, now(), now(), user, user);
        newId = Number(r.lastInsertRowid);
        const m = /^(.+)-(\d+)-(\d{2})$/.exec(d.numero);
        if (m && m[1] === this.prefixFor(d.type)) this.bump(`${m[1]}-${m[3]}`, Number(m[2]));
        this.log(user, 'Création', d.numero, newId);
      }
      this.rememberPartners(d);
      return this.getDossier(newId);
    });
  }
  setStatus(id, statut, user) {
    if (!V.own(C.STATUTS, statut)) fail('Statut invalide.');
    const d = this.getDossier(id);
    if (d.archive) fail('Ce dossier est archivé. Désarchivez-le pour le modifier.');
    if (d.statut === statut) return d;
    this.tx(() => {
      this.run("UPDATE dossiers SET statut=?, data=json_set(data,'$.statut',?), updated_at=?, updated_by=? WHERE id=?", statut, statut, now(), user, d.id);
      this.log(user, 'Modification', `${d.numero} — Statut : ${C.STATUTS[d.statut]} → ${C.STATUTS[statut]}`, d.id);
    });
    return this.getDossier(id);
  }
  setArchive(id, on, user) {
    const d = this.getDossier(id);
    this.run('UPDATE dossiers SET archive=?, updated_at=?, updated_by=? WHERE id=?', on ? 1 : 0, now(), user, d.id);
    this.log(user, on ? 'Archivage' : 'Désarchivage', d.numero, d.id);
    return this.getDossier(id);
  }
  duplicate(id, user) {
    const d = this.getDossier(id);
    delete d.id;
    Object.assign(d, { numero: '', statut: 'en_cours', archive: false, ouvertLe: C.today(), otNumero: '', dateDoc: '', traitement: [] });
    d.dau = d.dau.map((x) => ({ ...x, numero: '', date: '' }));
    return this.saveDossier(d, user);
  }
  deleteDossier(id, user) {
    const d = this.getDossier(id);
    const docs = this.listDocuments(id);
    this.run('DELETE FROM dossiers WHERE id=?', d.id);
    this.run('UPDATE history SET dossier_id=NULL WHERE dossier_id=?', d.id);
    this.run('DELETE FROM settings WHERE key=?', `ot:${d.id}`);
    for (const doc of docs) { try { fs.rmSync(this.docPath(doc), { force: true }); } catch (e) { /* fichier verrouillé */ } }
    this.log(user, 'Suppression', d.numero, null);
  }
  stats() {
    const rows = this.all('SELECT type, statut, COUNT(*) n FROM dossiers WHERE archive=0 GROUP BY type, statut');
    const out = { import: { total: 0 }, export: { total: 0 }, archives: this.get('SELECT COUNT(*) n FROM dossiers WHERE archive=1').n };
    for (const t of ['import', 'export']) for (const s of Object.keys(C.STATUTS)) out[t][s] = 0;
    for (const r of rows) if (out[r.type]) { out[r.type][r.statut] = r.n; out[r.type].total += r.n; }
    return out;
  }

  /* ----- historique ----- */
  log(user, action, detail = '', dossierId = null) {
    this.run('INSERT INTO history (at, user, action, detail, dossier_id) VALUES (?,?,?,?,?)', now(), user || '', action, detail || '', dossierId);
  }
  history(f = {}) {
    f = V.filters(f);
    const where = [], p = [];
    if (f.dossierId) { where.push('dossier_id=?'); p.push(Number(f.dossierId)); }
    if (f.q) { where.push(`(user||' '||action||' '||detail) ${LIKE}`); p.push(like(f.q)); }
    const local = (v, t) => { const x = new Date(`${v}T${t}`); return isNaN(x) ? v : x.toISOString(); };
    if (f.from) { where.push('at>=?'); p.push(local(f.from, '00:00:00')); }
    if (f.to) { where.push('at<=?'); p.push(local(f.to, '23:59:59.999')); }
    p.push(Math.min(Number(f.limit) || 300, 5000));
    return this.all(`SELECT * FROM history ${where.length ? 'WHERE ' + where.join(' AND ') : ''} ORDER BY id DESC LIMIT ?`, ...p);
  }

  /* ----- documents ----- */
  assignedOT(id) {
    const r = this.get('SELECT value FROM settings WHERE key=?', `ot:${id}`);
    if (r) return r.value;
    const prev = this.get("SELECT numero FROM documents WHERE dossier_id=? AND doc_key IN ('ot_douane','ot_cad') ORDER BY id DESC", id);
    return prev ? prev.numero : '';
  }
  docNumber(d, key) {
    if (key === 'ot_douane' || key === 'ot_cad') {
      if (d.otNumero) return d.otNumero;
      const prev = this.assignedOT(d.id);
      if (prev) return prev;
      let numero;
      do numero = this.takeNumber(this.settings().prefixeOT || 'OT');
      while (this.get("SELECT 1 x FROM dossiers WHERE id<>? AND json_extract(data,'$.otNumero')=? COLLATE NOCASE", d.id, numero));
      this.run("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", `ot:${d.id}`, numero);
      return numero;
    }
    return `${d.numero}/${key.toUpperCase()}`;
  }
  docPath(doc) { return path.join(this.docDir, path.basename(doc.file)); }
  addDocument(d, key, label, numero, buffer, user) {
    const safe = d.numero.replace(/[^\w.-]+/g, '_');
    const file = `${safe}_${key}_${Date.now()}_${C.uid()}.pdf`;
    fs.writeFileSync(path.join(this.docDir, file), buffer);
    try {
      const r = this.run('INSERT INTO documents (dossier_id, doc_key, label, numero, file, at, user) VALUES (?,?,?,?,?,?,?)', d.id, key, label, numero, file, now(), user);
      this.log(user, 'Génération PDF', `${d.numero} — ${label} (${numero})`, d.id);
      return this.getDocument(Number(r.lastInsertRowid));
    } catch (e) { fs.rmSync(path.join(this.docDir, file), { force: true }); throw e; }
  }
  listDocuments(id) { return this.all('SELECT * FROM documents WHERE dossier_id=? ORDER BY id DESC', Number(id)); }
  getDocument(id) { return this.get('SELECT * FROM documents WHERE id=?', Number(id)) || fail('Document introuvable.'); }

  /* ----- sauvegardes ----- */
  backup(target) {
    const stamp = new Date().toISOString().replace(/[:T]/g, '-').slice(0, 19);
    const file = target || path.join(this.backupDir, `transit_${stamp}_${C.uid().slice(0, 3)}.db`);
    fs.rmSync(file, { force: true });
    this.db.exec(`VACUUM INTO '${file.replace(/'/g, "''")}'`);
    return file;
  }
  listBackups() {
    return fs.readdirSync(this.backupDir).filter((f) => f.endsWith('.db'))
      .map((f) => { const s = fs.statSync(path.join(this.backupDir, f)); return { name: f, size: s.size, at: s.mtime.toISOString() }; })
      .sort((a, b) => b.at.localeCompare(a.at));
  }
  autoBackup() {
    const s = this.settings();
    if (!s.sauvegardeAuto || !this.hasUsers()) return;
    this.backup();
    const max = Math.max(1, C.num(s.sauvegardesMax) || 15);
    for (const b of this.listBackups().slice(max)) fs.rmSync(path.join(this.backupDir, b.name), { force: true });
  }
  restore(file) {
    let test;
    try {
      test = new DatabaseSync(file, { readOnly: true });
      if (test.prepare('PRAGMA quick_check').get().quick_check !== 'ok') throw new Error('corrompu');
      for (const t of ['settings', 'partners', 'history', 'documents', 'counters']) test.prepare(`SELECT COUNT(*) FROM ${t}`).get();
      for (const r of test.prepare('SELECT data FROM dossiers').all()) JSON.parse(r.data);
      if (!test.prepare("SELECT COUNT(*) n FROM users WHERE role='admin' AND actif=1").get().n) throw new Error('vide');
    } catch (e) { fail("Ce fichier n'est pas une sauvegarde valide."); } finally { if (test) test.close(); }
    const tmp = this.file + '.restore';
    fs.copyFileSync(file, tmp);
    fs.chmodSync(tmp, 0o666);
    const safety = this.backup();
    this.close();
    try {
      fs.copyFileSync(tmp, this.file);
      this.open();
    } catch (e) {
      this.close();
      fs.copyFileSync(safety, this.file);
      this.open();
      throw e;
    } finally { fs.rmSync(tmp, { force: true }); }
  }
}

module.exports = { Store, DEFAULT_ADMIN };

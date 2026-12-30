'use strict';
/* Paramétrage : entreprise, partenaires, utilisateurs, sauvegardes. */

function readImage(file) {
  if (!/^image\/(png|jpeg|gif|webp)$/.test(file.type)) return Promise.reject(new Error('Format non pris en charge. Choisissez une image PNG, JPEG, GIF ou WebP.'));
  if (file.size > 10 * 1024 * 1024) return Promise.reject(new Error('Image trop volumineuse (10 Mo maximum).'));
  return new Promise((res, rej) => {
    const url = URL.createObjectURL(file);
    const im = new Image();
    im.onload = () => {
      const k = Math.min(1, 800 / Math.max(im.width, im.height));
      const c = document.createElement('canvas');
      c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
      c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      res(c.toDataURL('image/png'));
    };
    im.onerror = () => { URL.revokeObjectURL(url); rej(new Error('Image illisible.')); };
    im.src = url;
  });
}

function imagePicker(s, key, label, touch) {
  const box = h('div', { class: 'img-pick' });
  const draw = () => box.replaceChildren(
    h('span', { class: 'lbl' }, label),
    h('div', { class: 'img-box' }, s[key] ? h('img', { src: s[key], alt: label }) : h('span', { class: 'muted' }, 'Aucune image')),
    h('div', { class: 'actions' },
      h('label', { class: 'btn soft' }, 'Choisir…', h('input', { type: 'file', accept: 'image/png,image/jpeg,image/gif,image/webp', hidden: true, 'aria-label': label, onchange: async (ev) => {
        try { if (ev.target.files[0]) { s[key] = await readImage(ev.target.files[0]); touch(); draw(); } } catch (e) { toast(e.message, 'error'); }
      } })),
      s[key] ? btn('Retirer', () => { s[key] = ''; touch(); draw(); }, { kind: 'ghost' }) : null));
  draw();
  return box;
}

function companyPanel() {
  const s = { ...S.settings };
  let dirty = false;
  const touch = () => { dirty = true; };
  const F = (l, k, o = {}) => field(l, s, k, { ...o, onChange: touch });
  const save = async () => { S.settings = await submit(panel, s, V.settings(V.cleanSettings(s)), () => api('settings.save', s)); Object.assign(s, S.settings); panel.querySelectorAll('[data-k]').forEach((el) => { el.value = s[el.dataset.k]; }); dirty = false; toast('Paramètres enregistrés.'); };
  S.leave = async () => !dirty || confirmBox('Les paramètres modifiés ne sont pas enregistrés. Quitter ?', 'Quitter', 'danger');
  S.isDirty = () => dirty;
  S.save = () => save().catch((e) => toast(e.message, 'error'));
  const panel = h('div', {},
    card("Entreprise (donneur d'ordre)", grid(
      F('Raison sociale', 'nom', { span: 2 }), F('Téléphone', 'telephone'), F('Fax', 'fax'),
      F('Adresse', 'adresse', { span: 2 }), F('Commune', 'commune'), F('Région', 'region'),
      F('E-mail', 'email', { span: 2 }), F('NIF', 'nif'), F('STAT', 'stat'),
      F('RCS', 'rcs', { span: 2 }), F('N° registre des exportateurs', 'registreExport', { span: 2 }))),
    card('Signataire', grid(
      F('Nom du responsable', 'responsable'), F('Qualité', 'qualite'), F('Ville', 'ville'), F('Ville abrégée', 'villeCourte'),
      F('Bureau de douane par défaut', 'bureau', { span: 2 }))),
    card('Apparence des documents',
      h('div', { class: 'cols' }, imagePicker(s, 'logo', 'Logo', touch), imagePicker(s, 'signature', 'Signature et cachet', touch)),
      grid(F('Couleur des documents', 'couleur', { type: 'color' }), F('Ligne d’en-tête supplémentaire', 'entete', { span: 3 }), F('Pied de page', 'piedPage', { type: 'textarea', rows: 2, span: 4 }),
        F("Texte de l'attestation de non-paiement", 'texteAttestation', { type: 'textarea', rows: 8, span: 4, hint: '{consignee} et {societe} sont remplacés automatiquement.' }))),
    card('Numérotation et sauvegarde', grid(
      F('Préfixe Import', 'prefixeImport'), F('Préfixe Export', 'prefixeExport'), F('Préfixe ordre de transit', 'prefixeOT'),
      F('Sauvegardes conservées', 'sauvegardesMax', { type: 'num' })),
      check('Sauvegarde automatique', s.sauvegardeAuto, (on) => { s.sauvegardeAuto = on; touch(); })),
    h('div', { class: 'actions end sticky' }, btn('Enregistrer les paramètres', save, { icon: 'save', kind: 'primary' })));
  return panel;
}

function partnersPanel() {
  let kind = 'fournisseur';
  const box = h('div', {});
  const edit = (p) => {
    const o = { ...(kind === 'transitaire' ? C.newForwarder() : C.newPartner()), kind, ...p };
    const form = grid(
      field('Nom', o, 'nom', { span: 4 }), field('Adresse', o, 'adresse', { span: 4 }),
      kind === 'transitaire' ? field('Fax', o, 'fax', { span: 2 }) : field('Pays', o, 'pays', { span: 2, list: 'dl-pays' }),
      field('Téléphone', o, 'telephone', { span: 2 }), field('NIF', o, 'nif', { span: 2 }), field('STAT', o, 'stat', { span: 2 }), field('E-mail', o, 'email', { span: 4 }));
    modal(p ? `Modifier ${p.nom}` : `Nouveau ${kind}`, form, [
      { label: 'Annuler', fn: () => {} },
      { label: 'Enregistrer', kind: 'primary', fn: async () => { await submit(form, o, V.partner(o), () => api('partners.save', o)); await loadPartners(); draw(); toast('Partenaire enregistré.'); } },
    ]);
  };
  const draw = () => {
    const list = S.partners.filter((p) => p.kind === kind);
    box.replaceChildren(card(null,
      h('div', { class: 'count' }, h('div', { class: 'seg' }, [['fournisseur', 'Fournisseurs'], ['client', 'Clients'], ['transitaire', 'Transitaires']].map(([k, l]) => btn(l, () => { kind = k; draw(); }, { kind: k === kind ? 'on' : '' }))),
        can('write') ? btn('Ajouter', () => edit(), { icon: 'plus', kind: 'primary' }) : null),
      list.length ? h('table', { class: 'table' }, h('thead', {}, h('tr', {}, ['Nom', 'Adresse', kind === 'transitaire' ? 'NIF' : 'Pays', 'Téléphone', 'E-mail', ''].map((t) => h('th', {}, t)))),
        h('tbody', {}, list.map((p) => h('tr', {}, h('td', {}, h('b', {}, p.nom)), h('td', {}, p.adresse), h('td', {}, kind === 'transitaire' ? p.nif : p.pays), h('td', {}, p.telephone), h('td', {}, p.email),
          h('td', { class: 'row-actions' }, can('write') ? btn('', () => edit(p), { icon: 'edit', kind: 'ghost', title: 'Modifier' }) : null,
            can('admin') ? btn('', async () => { if (await confirmBox(`Supprimer ${p.nom} du répertoire ?`, 'Supprimer', 'danger')) { await api('partners.delete', p.pid); await loadPartners(); draw(); } }, { icon: 'trash', kind: 'ghost danger-text', title: 'Supprimer' }) : null)))))
        : empty('Aucun partenaire. Ceux saisis dans les dossiers sont ajoutés ici automatiquement.')));
  };
  draw();
  return box;
}

function usersPanel() {
  const box = h('div', {});
  const edit = (u) => {
    const o = { identifiant: '', nom: '', email: '', role: 'user', actif: true, ...u, password: '' };
    const form = grid(
      field('Identifiant', o, 'identifiant', { span: 2 }), field('Nom complet', o, 'nom', { span: 2 }),
      field('E-mail', o, 'email', { span: 2 }), field('Rôle', o, 'role', { span: 2, type: 'select', options: Object.entries(C.ROLES) }),
      field(u ? 'Nouveau mot de passe' : 'Mot de passe', o, 'password', { span: 4, type: 'password', hint: u ? 'Laissez vide pour conserver le mot de passe actuel.' : '6 caractères minimum.' }),
      check('Compte actif', o.actif, (on) => { o.actif = on; }));
    modal(u ? `Modifier ${u.identifiant}` : 'Nouvel utilisateur', form, [
      { label: 'Annuler', fn: () => {} },
      { label: 'Enregistrer', kind: 'primary', fn: async () => { const r = await submit(form, o, V.user(o), () => api('users.save', o)); if (r.id === S.user.id) { S.user = { ...r, defaultPassword: S.user.defaultPassword && !o.password }; sideEl.querySelector('.me b').textContent = r.nom || r.identifiant; } await draw(); toast('Utilisateur enregistré.'); } },
    ]);
  };
  const draw = async () => {
    const list = await api('users.list');
    box.replaceChildren(card(null, h('div', { class: 'count' }, h('span', { class: 'muted' }, 'Administrateur : tous les droits. Utilisateur : saisie et génération. Lecture seule : consultation.'), btn('Ajouter', () => edit(), { icon: 'plus', kind: 'primary' })),
      h('table', { class: 'table' }, h('thead', {}, h('tr', {}, ['Identifiant', 'Nom', 'Rôle', 'État', 'Dernière connexion', ''].map((t) => h('th', {}, t)))),
        h('tbody', {}, list.map((u) => h('tr', {}, h('td', {}, h('b', {}, u.identifiant)), h('td', {}, u.nom), h('td', {}, C.ROLES[u.role]), h('td', {}, u.actif ? 'Actif' : 'Désactivé'), h('td', {}, dtm(u.lastLogin)),
          h('td', { class: 'row-actions' }, btn('', () => edit(u), { icon: 'edit', kind: 'ghost', title: 'Modifier' }),
            u.id !== S.user.id ? btn('', async () => { if (await confirmBox(`Supprimer le compte ${u.identifiant} ?`, 'Supprimer', 'danger')) { await api('users.delete', u.id); await draw(); } }, { icon: 'trash', kind: 'ghost danger-text', title: 'Supprimer' }) : null)))))));
  };
  draw().catch((e) => box.replaceChildren(empty(e.message)));
  return box;
}

function backupPanel() {
  const box = h('div', {});
  const restore = async (name) => {
    if (!(await confirmBox('Remplacer les données actuelles par cette sauvegarde ? Une copie de sécurité sera créée avant.', 'Restaurer', 'danger'))) return;
    if (await api('backup.restore', name)) { S.user = null; S.leave = null; toast('Sauvegarde restaurée. Reconnectez-vous.'); showLogin(); }
  };
  const draw = async () => {
    const { dir, items } = await api('backup.list');
    box.replaceChildren(card('Données et sauvegardes', h('p', { class: 'muted' }, `Emplacement : ${dir}`),
      h('div', { class: 'actions' }, btn('Sauvegarder maintenant', async () => { await api('backup.create'); await draw(); toast('Sauvegarde créée.'); }, { icon: 'save', kind: 'primary' }),
        btn('Exporter la base', async () => savedToast(await api('backup.export')), { icon: 'down' }),
        btn('Restaurer depuis un fichier', () => restore(), { icon: 'archive' }), btn('Ouvrir le dossier', () => api('app.openData'), { icon: 'file' })),
      items.length ? h('table', { class: 'table gap-top' }, h('thead', {}, h('tr', {}, ['Date', 'Fichier', 'Taille', ''].map((t) => h('th', {}, t)))),
        h('tbody', {}, items.map((b) => h('tr', {}, h('td', {}, dtm(b.at)), h('td', {}, b.name), h('td', {}, `${Math.ceil(b.size / 1024)} Ko`), h('td', { class: 'row-actions' }, btn('Restaurer', () => restore(b.name))))))) : empty('Aucune sauvegarde.')));
  };
  draw().catch((e) => box.replaceChildren(empty(e.message)));
  return box;
}

function settingsView(main, params) {
  const T = { ...(can('admin') ? { ent: ['Entreprise et documents', companyPanel] } : {}), part: ['Partenaires', partnersPanel], ...(can('admin') ? { users: ['Utilisateurs', usersPanel], bak: ['Sauvegardes', backupPanel] } : {}) };
  const render = (k) => {
    S.leave = S.isDirty = S.save = null;
    main.replaceChildren(pageHead('Paramétrage'), tabs(Object.entries(T).map(([id, v]) => [id, v[0]]), k, async (n) => { if (n !== k && (!S.leave || (await S.leave()))) render(n); }), T[k][1]());
  };
  render(T[params.tab] ? params.tab : Object.keys(T)[0]);
}

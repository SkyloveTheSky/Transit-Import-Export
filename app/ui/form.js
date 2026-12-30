'use strict';
/* Formulaire de traitement d'un dossier Import ou Export. */

async function formView(main, params) {
  const d = params.id ? await api('dossiers.get', params.id) : C.blank(params.type, params.mode || 'maritime', S.settings, S.user);
  const exp = d.type === 'export';
  const kind = exp ? 'client' : 'fournisseur';
  const who = exp ? 'Client' : 'Fournisseur';
  const L = C.LISTS[d.type];
  const editable = can('write') && !d.archive;
  const next = d.id ? '' : await api('dossiers.next', d.type);
  let dirty = false;
  let errors = [];
  let tab = params.tab || 'general';

  const head = h('div', { class: 'form-head' });
  const nav = h('div', {});
  const body = h('div', { class: 'form-body' });
  const state = h('span', { class: 'dirty' });

  const touch = () => { if (!editable) return; dirty = true; state.textContent = 'Modifications non enregistrées'; };
  const F = (label, key, o = {}) => field(label, d, key, { ...o, onChange: (v, el) => { touch(); if (o.onChange) o.onChange(v, el); } });
  const G = (obj, label, key, o = {}) => field(label, obj, key, { ...o, onChange: (v, el) => { touch(); if (o.onChange) o.onChange(v, el); } });
  const I = (obj, key, label, o = {}) => input(obj, key, { ...o, label, onChange: (v, el) => { touch(); if (o.onChange) o.onChange(v, el); } });
  const many = (arr, list) => h('div', { class: 'checks' }, list.map((it) => { const [v, l] = Array.isArray(it) ? it : [it, it]; return check(l, arr.includes(v), (on) => { toggleIn(arr, v, on); touch(); }); }));
  const addBtn = (label, fn) => (editable ? btn(label, () => { fn(); touch(); renderBody(); }, { icon: 'plus', kind: 'soft' }) : null);
  const delBtn = (arr, item, after) => (editable ? btn('', () => { arr.splice(arr.indexOf(item), 1); if (after) after(item); touch(); renderBody(); }, { icon: 'trash', kind: 'ghost danger-text', title: 'Supprimer' }) : null);
  const sel = (opts) => ({ type: 'select', options: [['', '—'], ...opts] });

  // Remplit les coordonnées sur place, sans reconstruire le formulaire, pour conserver le focus.
  function nameField(label, obj, k) {
    const f = G(obj, label, 'nom', { list: `dl-${k}`, span: 2 });
    const el = f.querySelector('input');
    el.addEventListener('change', () => {
      const hit = S.partners.find((p) => p.kind === k && p.nom.toLowerCase() === String(obj.nom).trim().toLowerCase());
      if (!hit) return;
      const box = el.closest('.sub');
      for (const key of Object.keys(obj)) {
        if (key === 'id') continue;
        obj[key] = hit[key] || '';
        const inp = box.querySelector(`.grid [data-k="${key}"]`);
        if (inp) { inp.value = obj[key]; clearError(inp); }
      }
      if (k !== 'transitaire' && !d.pays && hit.pays) {
        d.pays = hit.pays;
        const inp = [...body.querySelectorAll('[data-k="pays"]')].find((x) => !x.closest('.sub'));
        if (inp) inp.value = d.pays;
      }
      if (k === 'transitaire') box.querySelector('.sub-head b').textContent = obj.nom;
      touch();
    });
    return f;
  }

  // Tableau éditable. cols : [titre, clé, options] ou [titre, fonction(item, i)]
  function editor(arr, cols, make, addLabel, o = {}) {
    const table = h('table', { class: 'table edit' },
      h('thead', {}, h('tr', {}, cols.map((c) => h('th', { style: c[2] && c[2].w ? `width:${c[2].w}` : null }, c[0])), h('th', { class: 'w0' }))),
      h('tbody', {}, arr.map((item, i) => h('tr', {}, cols.map((c) => h('td', {}, typeof c[1] === 'function' ? c[1](item, i) : I(item, c[1], c[0], c[2] || {}))), h('td', {}, delBtn(arr, item, o.after))))));
    return h('div', {}, arr.length ? h('div', { class: 'scroll' }, table) : h('p', { class: 'muted' }, o.empty || 'Aucune ligne.'),
      h('div', { class: 'actions' }, addBtn(addLabel, () => arr.push(make())), o.extra || null));
  }

  /* ---------- Général ---------- */
  function general() {
    const air = d.mode === 'aerien', road = d.mode === 'route';
    const port = air ? 'Aéroport' : road ? 'Lieu' : 'Port';
    const ref = C.refLabel(d.type, d.mode);
    const partners = d.partenaires.map((p, i) => {
      const invs = d.factures.filter((f) => f.partenaire === p.id || (i === 0 && !d.partenaires.some((q) => q.id === f.partenaire)));
      const dropInv = (f) => d.articles.forEach((a) => { if (a.facture === f.id) a.facture = ''; });
      return h('div', { class: 'sub' },
        h('div', { class: 'sub-head' }, h('b', {}, `${who} ${i + 1}`), delBtn(d.partenaires, p, () => invs.forEach((f) => { d.factures.splice(d.factures.indexOf(f), 1); dropInv(f); }))),
        grid(
          nameField(`${who} — nom`, p, kind),
          G(p, 'Pays', 'pays', { list: 'dl-pays' }),
          G(p, 'Téléphone', 'telephone'),
          G(p, 'Adresse', 'adresse', { span: 4 }),
          G(p, 'NIF', 'nif'), G(p, 'N° STAT', 'stat'), G(p, 'E-mail', 'email', { span: 2 })),
        h('div', { class: 'scroll' }, h('table', { class: 'table edit' },
          h('thead', {}, h('tr', {}, ['N° facture', 'Date facture', 'Montant', 'Devise', ''].map((t) => h('th', {}, t)))),
          h('tbody', {}, invs.map((f) => h('tr', {},
            h('td', {}, I(f, 'numero', 'N° facture')), h('td', {}, I(f, 'date', 'Date facture', { type: 'date' })),
            h('td', {}, I(f, 'montant', 'Montant', { type: 'num', placeholder: C.invoiceAmount(d, { ...f, montant: '' }) ? `Auto : ${C.fmt(C.invoiceAmount(d, { ...f, montant: '' }))}` : 'Auto (somme des articles)' })),
            h('td', {}, I(f, 'devise', 'Devise', { list: 'dl-devise', placeholder: 'Auto' })),
            h('td', { class: 'w0' }, delBtn(d.factures, f, dropInv))))))),
        h('div', { class: 'actions' }, addBtn('Ajouter une facture', () => d.factures.push(C.newInvoice(p.id)))));
    });

    const jointNames = [...new Set([...C.joints(d.type, d.mode), ...d.joints.map((j) => j.nom)])];
    const custom = { v: '' };
    return [
      card('Dossier', grid(
        F('Type de dossier', 'mode', { type: 'select', options: Object.entries({ maritime: 'maritime', aerien: 'aérienne', route: 'routière' }).map(([k, l]) => [k, `${exp ? 'Exportation' : 'Importation'} ${l}`]), onChange: (m) => {
          d.joints.forEach((j) => { if (j.nom === 'BL' && m === 'aerien') j.nom = 'AWB'; else if (j.nom === 'AWB' && m !== 'aerien') j.nom = 'BL'; });
          renderBody();
        } }),
        F('Dossier N°', 'numero', { placeholder: next ? `${next} (automatique)` : '' }),
        F('Dossier ouvert le', 'ouvertLe', { type: 'date' }),
        F('Traité par', 'traitePar'))),
      card(exp ? 'Clients et factures' : 'Fournisseurs et factures', partners,
        addBtn(`Ajouter un ${who.toLowerCase()}`, () => { const p = C.newPartner(); d.partenaires.push(p); d.factures.push(C.newInvoice(p.id)); })),
      card('Transport',
        editor(d.refs, [[`${ref} réf.`, 'numero'], [`Date ${ref}`, 'date', { type: 'date' }]], C.newRef, `Ajouter un ${ref}`),
        grid(
          F(`${port} de chargement`, 'portChargement'), F(`${port} de déchargement`, 'portDechargement'),
          F(air ? 'Avion' : road ? 'Véhicule' : 'Navire', 'navire'), F(air ? 'N° de vol' : 'N° voyage', 'voyage'),
          F(exp ? 'Pays de destination' : "Pays de provenance / d'origine", 'pays', { list: 'dl-pays' }),
          F(exp ? 'N° domiciliation' : 'N° B.S.C', 'bsc'),
          F(air ? 'Compagnie aérienne' : road ? 'Transporteur' : 'Compagnie de navigation', 'compagnie', { span: 2 }))),
      card('Marchandise',
        grid(
          F('Type de marchandise', 'marchandise', { span: 2, placeholder: 'Auto : désignations des articles' }),
          F('Quantité (colis)', 'colis', { type: 'num' }), F('Unité', 'uniteColis', { list: 'dl-unite' }),
          F('Poids brut', 'poidsBrut', { type: 'num', placeholder: air ? '' : 'Auto : somme conteneurs' }), F('Poids net', 'poidsNet', { type: 'num' }),
          F('Unité de poids', 'unitePoids', { type: 'select', options: ['KGS', 'T', 'LB', 'G'] }), F('Volume (m³)', 'volume', { type: 'num', placeholder: air ? '' : 'Auto : somme conteneurs' }),
          air ? null : F('Nombre de conteneurs', 'tcNombre', { type: 'num', placeholder: 'Auto' }),
          air ? null : F('Type de conteneur', 'tcType', { list: 'dl-tc' })),
        air ? null : [h('h4', {}, 'Conteneurs et plombs'), editor(d.conteneurs, [
          ['Type', 'type', { list: 'dl-tc', w: '110px' }], ['N° conteneur', 'numero'], ['N° plomb', 'plomb'],
          ['Quantité', 'qte', { type: 'num' }], ['Poids brut', 'poids', { type: 'num' }], ['Volume (m³)', 'volume', { type: 'num' }],
        ], () => C.newContainer(d), 'Ajouter un conteneur', { empty: 'Aucun conteneur.' })]),
      h('div', { class: 'cols' },
        card('Dates', grid(...C.dates(d.type, d.mode).map(([k, l]) => F(l, k, { type: 'date', span: 2 })))),
        card('Déclarations D.A.U', editor(d.dau, [['Régime', 'regime', { list: `dl-reg-${d.type}`, w: '110px' }], ['N° D.A.U', 'numero'], ['Date', 'date', { type: 'date' }]],
          () => ({ id: C.uid(), regime: '', numero: '', date: '' }), 'Ajouter un D.A.U'))),
      card('Transitaires',
        d.transitaires.map((t) => h('div', { class: 'sub' },
          h('div', { class: 'sub-head' }, h('b', {}, t.nom || 'Transitaire'), delBtn(d.transitaires, t)),
          grid(nameField('Transitaire — nom', t, 'transitaire'),
            G(t, 'NIF', 'nif'), G(t, 'STAT', 'stat'), G(t, 'Adresse', 'adresse', { span: 4 }),
            G(t, 'Téléphone', 'telephone'), G(t, 'Fax', 'fax'), G(t, 'E-mail', 'email', { span: 2 })))),
        addBtn('Ajouter un transitaire', () => d.transitaires.push(C.newForwarder()))),
      h('div', { class: 'cols' },
        card('Services', many(d.services, C.services(d.type)), F('Autres services (préciser)', 'autresService', { onChange: (v) => { if (v && !d.services.includes('Autres')) { d.services.push('Autres'); const cb = [...body.querySelectorAll('.check')].find((c) => c.textContent === 'Autres'); if (cb) cb.firstChild.checked = true; } } })),
        card('Documents joints',
          h('table', { class: 'table edit compact' }, h('thead', {}, h('tr', {}, ['Document', 'Nombre', 'Original'].map((t) => h('th', {}, t)))),
            h('tbody', {}, jointNames.map((n) => {
              const j = d.joints.find((x) => x.nom === n);
              return h('tr', {}, h('td', {}, check(n, !!j, (on) => { if (on) d.joints.push({ nom: n, nb: '1', original: true }); else d.joints.splice(d.joints.indexOf(j), 1); touch(); renderBody(); })),
                h('td', { class: 'w80' }, j ? I(j, 'nb', `Nombre ${n}`, { type: 'num' }) : ''), h('td', { class: 'w80' }, j ? I(j, 'original', `Original ${n}`, { type: 'checkbox' }) : ''));
            }))),
          editable ? h('div', { class: 'inline gap-top' }, input(custom, 'v', { placeholder: 'Autre document…', label: 'Autre document' }),
            btn('Ajouter', () => { const n = custom.v.trim().toUpperCase(); if (!n) throw new Error('Saisissez le nom du document.'); if (jointNames.includes(n)) throw new Error('Ce document figure déjà dans la liste.'); { d.joints.push({ nom: n, nb: '1', original: true }); touch(); renderBody(); } }, { icon: 'plus', kind: 'soft' })) : null)),
    ];
  }

  /* ---------- Marchandises ---------- */
  function pasteArticles() {
    const o = { txt: '' };
    const area = input(o, 'txt', { type: 'textarea', rows: 12, label: 'Lignes à coller' });
    area.maxLength = 500000;
    modal('Coller depuis Excel', h('div', {},
      h('p', { class: 'muted' }, 'Copiez des lignes dans Excel dans cet ordre : Désignation, Nomenclature, Quantité, Unité, Prix unitaire, Prix total, Devise.'),
      area), [
      { label: 'Annuler', fn: () => {} },
      { label: 'Importer', kind: 'primary', fn: () => {
        const added = [];
        const tmp = { ...d, articles: [...d.articles] };
        o.txt.split(/\r?\n/).forEach((line, i) => {
          if (!line.trim()) return;
          const c = line.split('\t').map((s, j) => (j >= 4 && j <= 5 ? s.replace(/[$€£]|\b(USD|EUR|MGA)\b/gi, '') : s).trim());
          if (i === 0 && c[2] && !/\d/.test(c[2])) return; // ligne d'en-tête
          const bad = (m) => { throw new Error(`Ligne ${i + 1} : ${m}`); };
          if (c.length < 3) bad('au moins 3 colonnes sont attendues.');
          if (!c[0]) bad('désignation manquante.');
          for (const [j, r, l] of [[1, 'hs', 'nomenclature'], [2, 'pos', 'quantité'], [4, 'num', 'prix unitaire'], [5, 'num', 'prix total']]) {
            if (j === 2 && !c[2]) bad('quantité manquante.');
            const m = c[j] && V.R[r](c[j]); if (m) bad(`${l} — ${m}`);
          }
          const a = C.newArticle(tmp);
          Object.assign(a, { designation: c[0], nomenclature: c[1], qte: c[2], unite: (c[3] || a.unite).toUpperCase(), pu: c[4] || '', total: c[5] || '', devise: (c[6] || a.devise).toUpperCase() });
          const m = V.R.unit(a.unite) || V.R.cur(a.devise); if (m) bad(m);
          if (!a.total || !a.pu) C.calcArticle(a, a.pu ? 'pu' : 'total'); else a.base = 'pu';
          tmp.articles.push(a); added.push(a);
        });
        const n = added.length;
        if (!n) throw new Error('Aucune ligne reconnue.');
        d.articles.push(...added);
        touch(); renderBody(); toast(`${n} article(s) ajouté(s).`);
      } },
    ]);
  }

  function articles() {
    const totals = h('div', { class: 'totals' });
    const refresh = () => {
      const units = [...new Set(d.articles.map((a) => a.unite))];
      totals.replaceChildren(h('span', {}, `${d.articles.length} article(s)`), h('span', {}, `Quantité : ${C.qty(C.sum(d.articles, (a) => a.qte))} ${units.length === 1 ? units[0] : ''}`), h('b', {}, `Total : ${C.valueText(C.totalsByCurrency(d.articles)) || '0,00'}`));
    };
    const calc = (a, key, label) => I(a, key, label, { type: 'num', onChange: (v, el) => {
      C.calcArticle(a, key);
      const tr = el.closest('tr');
      for (const k of ['pu', 'total']) if (k !== key) { const o = tr.querySelector(`[data-k="${k}"]`); if (o.value !== a[k]) { o.value = a[k]; clearError(o); } }
      refresh();
    } });
    const invOpts = d.factures.map((f, i) => [f.id, f.numero || `Facture ${i + 1}`]);
    const showA6 = !exp || !d.intrants.length;
    const cols = [
      ...(showA6 ? [['Annexe VI', 'annexe6', { type: 'checkbox' }]] : []),
      ['N°', (a, i) => C.pad2(i + 1)],
      ['Désignation', 'designation', { w: '24%' }], ['Nomenclature', 'nomenclature'],
      ['Quantité', (a) => calc(a, 'qte', 'Quantité')], ['Unité', 'unite', { list: 'dl-unite', onChange: refresh }],
      ['Prix unitaire', (a) => calc(a, 'pu', 'Prix unitaire')], ['Prix total', (a) => calc(a, 'total', 'Prix total')],
      ['Devise', 'devise', { list: 'dl-devise', onChange: refresh }], ['Régime', 'regime', { list: `dl-reg-${d.type}` }],
      ...(d.factures.length > 1 ? [['Facture', 'facture', { type: 'select', options: invOpts }]] : []),
    ];
    refresh();
    const a6 = d.articles.filter((a) => a.annexe6);
    const table = editor(d.articles, cols, () => C.newArticle(d), 'Ajouter un article', {
      empty: 'Aucun article.',
      extra: editable ? [btn('Coller depuis Excel', pasteArticles, { icon: 'paste', kind: 'soft' }),
        showA6 && d.articles.length ? btn('Tout cocher / décocher pour l’Annexe VI', () => { const on = !d.articles.every((a) => a.annexe6); d.articles.forEach((a) => { a.annexe6 = on; }); touch(); renderBody(); }, { kind: 'soft' }) : null] : null,
    });
    table.addEventListener('change', (ev) => { if (ev.target.dataset.k === 'annexe6') renderBody(); });
    return [
      h('div', { class: 'cols' },
        card(`Régime ${exp ? 'E.X' : 'I.M'}`, many(d.regimes, L.regimes),
          grid(F('Facture transitaire N°', 'factureTR', { span: 2 }), F('Date facture transitaire', 'factureTRDate', { type: 'date', span: 2 }))),
        card('Autres remarques', input(d, 'remarques', { type: 'textarea', rows: 6, label: 'Autres remarques', onChange: touch }))),
      card('Liste et détail des marchandises', table, totals),
      showA6 && a6.length ? card('Annexe VI — quantités par pièce',
        grid(F("Référence ou modèle de l'article fabriqué (par défaut)", 'refArticle', { span: 2 })),
        h('table', { class: 'table edit' }, h('thead', {}, h('tr', {}, ['Désignation', 'Quantité utilisée / pc', 'Référence spécifique', 'Observations'].map((t) => h('th', {}, t)))),
          h('tbody', {}, a6.map((a) => h('tr', {}, h('td', {}, a.designation), h('td', {}, I(a, 'parPiece', 'Quantité par pièce', { type: 'num' })), h('td', {}, I(a, 'refArticle', 'Référence spécifique', { placeholder: d.refArticle })), h('td', {}, I(a, 'obs', 'Observations'))))))) : null,
    ];
  }

  /* ---------- Intrants (export) ---------- */
  function inputs() {
    const cur = C.mainCurrency(d);
    const totals = h('div', { class: 'totals' });
    const outs = [];
    const refresh = () => {
      outs.forEach((f) => f());
      const t = C.productionTotals(d);
      totals.replaceChildren(h('span', {}, `Intrants : ${C.fmt(t.inputs)} ${cur}`), h('b', {}, `Coût total : ${C.fmt(t.total)} ${cur}`));
    };
    const out = (fn) => (i) => { const s = h('span', { class: 'calc' }); const f = () => { s.textContent = fn(i); }; f(); outs.push(f); return s; };
    const n = { type: 'num', onChange: refresh };
    const t1 = editor(d.intrants, [
      ['Intrant', 'designation', { w: '24%', onChange: refresh }], ['Catégorie', 'categorie', { type: 'select', options: [['import', 'Importé'], ['local', 'Achat local']] }],
      ['N° déclaration', 'decl'], ['Date déclaration', 'declDate', { type: 'date' }], ['Réf. import', 'refImp'], ['Nomenclature', 'nomenclature'],
      ['Pays d’origine', 'pays', { list: 'dl-pays' }],
    ], () => C.newInput(d), 'Ajouter un intrant', { empty: 'Aucun intrant. Ces lignes alimentent l’Annexe II, l’Annexe VI et la fiche de production.' });
    const cols2 = [
      ['Intrant', out((i) => i.designation)], ['Qté entrée', 'entree', n], ['Déjà consommée', 'consomme', n], ['Qté à imputer', 'qte', n], ['Unité', 'unite', { list: 'dl-unite' }],
      [`Valeur FOB (${cur})`, 'fob', n], ['Restant', out((i) => C.fmt(C.inputRemaining(i)))], ['% FOB/PDU', out((i) => C.fmt(C.inputShare(d, i)))],
    ];
    const t2 = d.intrants.length ? h('div', {}, h('h4', {}, 'Quantités et valeurs'), h('div', { class: 'scroll' }, h('table', { class: 'table edit' },
      h('thead', {}, h('tr', {}, cols2.map((c) => h('th', {}, c[0])))),
      h('tbody', {}, d.intrants.map((i) => h('tr', {}, cols2.map((c) => h('td', {}, typeof c[1] === 'function' ? c[1](i) : I(i, c[1], c[0], c[2]))))))))) : null;
    refresh();
    return [
      card('Intrants et matières premières', t1, t2, totals),
      d.intrants.length ? card('Annexe VI', grid(F("Référence ou modèle de l'article fabriqué", 'refArticle', { span: 2, placeholder: C.goodsText(d) })),
        h('table', { class: 'table edit' }, h('thead', {}, h('tr', {}, ['Inclure', 'Intrant', 'Quantité utilisée / pc', 'Référence spécifique', 'Observations'].map((t) => h('th', {}, t)))),
          h('tbody', {}, d.intrants.map((i) => h('tr', {}, h('td', { class: 'w80' }, I(i, 'annexe6', 'Inclure', { type: 'checkbox' })), h('td', {}, out((x) => x.designation)(i)),
            h('td', {}, I(i, 'parPiece', 'Quantité par pièce', { type: 'num', placeholder: 'Auto' })), h('td', {}, I(i, 'article', 'Référence spécifique')), h('td', {}, I(i, 'obs', 'Observations'))))))) : null,
      h('div', { class: 'cols' },
        card('Annexe II — produits finis', grid(
          F(`Prix départ usine (${cur})`, 'prixUsine', { ...n, span: 2, placeholder: `Auto : ${C.fmt(C.exWorks({ ...d, prixUsine: '' }))}` }),
          F(`Valeur en douane (${cur})`, 'valeurDouane', { ...n, span: 2, placeholder: 'Auto : prix départ usine' }),
          F('Bureau de douane', 'bureau', { span: 4 }))),
        card('Fiche de production', grid(
          F(`Coût de la main-d'œuvre (${cur})`, 'mainOeuvre', { ...n, span: 2 }),
          F('Traçabilité du produit', 'tracabilite', { span: 2, placeholder: 'Auto : pays des intrants' }),
          F('Niveau de transformation', 'transformation', { type: 'textarea', span: 4 }),
          F('Autres remarques', 'remarquesProd', { type: 'textarea', span: 4, rows: 2 })))),
    ];
  }

  /* ---------- Ordres de transit ---------- */
  function transit() {
    const s = S.settings;
    return [
      card('Ordres de transit', grid(
        F('N° ordre de transit', 'otNumero', { placeholder: 'Automatique' }),
        F('Date des documents', 'dateDoc', { type: 'date', hint: "Vide : date du jour" }),
        F("Type d'expédition (douane)", 'typeExpedition', { span: 2, placeholder: `Auto : ${exp ? 'EXPORT' : 'IMPORT'} ${C.MODES[d.mode].toUpperCase()} ${C.mainRegime(d)}` }),
        F('Mentions spéciales (douane)', 'mentions', { type: 'textarea', span: 4 }))),
      exp ? card('Shipping Order', many(d.soTypes, ['BOOKING', 'SHIPPING INSTRUCTIONS ( FOR BL ISSUANCE)', 'CUSTOM DOCUMENT']), grid(
        F('Fret', 'fret', sel([['prepaid', 'Prepaid'], ['collect', 'Collect']])),
        F('Pre-carriage by', 'preCarriage'), F('Place of receipt', 'lieuReception'), F('Place of delivery', 'lieuLivraison'),
        F('Final destination', 'destinationFinale', { span: 2, placeholder: d.pays }),
        F('Notify party', 'notify', { type: 'textarea', span: 4 }),
        F('Particular instructions', 'instructions', { type: 'textarea', span: 2, placeholder: 'Auto : dates de livraison et d’empotage' }),
        F('Documents to return us (un par ligne)', 'docsRetour', { type: 'textarea', span: 2 })))
        : [card('Ordre de transit au transitaire',
          grid(F('Destination finale', 'destinationFinale', { span: 2, placeholder: s.nom }), F('Bureau de dédouanement', 'bureau', { span: 2 })),
          h('h4', {}, "Acheminement jusqu'à destination finale"),
          many(d.acheminement, [['nos soins', 'Par nos soins'], ['par', 'Par un tiers'], ['camion', 'Par camion'], ['train', 'Par train'], ['mer', 'Par mer'], ['avion', 'Par avion']]),
          grid(
            F('Acheminé par (tiers)', 'acheminementPar'),
            F('Assurance', 'assurance', sel([['fap', 'Assurée FAP'], ['tous', 'Tous risques'], ['non', 'Non assurée'], ['par', 'Assurée par…']])),
            F('Assurée par', 'assurePar'), F("Nom de l'expert", 'expert'),
            F('Constat', 'constat', { ...sel([['systematique', 'Systématique à chaque transfert'], ['avarie', 'En cas de perte ou avarie'], ['aucun', 'Pas de constat']]), span: 2 }),
            F('Facturer à', 'facturerA', { span: 2, placeholder: s.nom }),
            F('Livrer la marchandise à', 'livrerA', { span: 2, placeholder: [s.nom, s.ville].filter(Boolean).join(' - ') }),
            F('Condition de paiement', 'paiement', { span: 2 }),
            F('Instructions particulières', 'instructions', { type: 'textarea', span: 4, placeholder: 'Auto : régimes cochés' }))),
        card('Attestation de non-paiement', grid(F('Consignee', 'consignee', { span: 2, placeholder: s.nom })))],
    ];
  }

  /* ---------- Suivi ---------- */
  function follow() {
    const hist = h('div', {});
    if (d.id) api('history.list', { dossierId: d.id }).then((r) => hist.replaceChildren(historyTable(r)), (e) => hist.replaceChildren(empty(e.message)));
    else hist.append(empty("L'historique apparaîtra après l'enregistrement."));
    return [
      card('Traitement', grid(F('Début du traitement', 'debutTraitement', { type: 'date' }), F('Dossier manquant', 'manquant', { span: 3 })), many(d.traitement, L.traitement)),
      card('Historique du dossier', d.id ? h('p', { class: 'muted' }, `Créé le ${dtm(d.createdAt)} par ${d.createdBy} — modifié le ${dtm(d.updatedAt)} par ${d.updatedBy}`) : null, hist),
    ];
  }

  /* ---------- Cycle de vie ---------- */
  let saving = null;
  function save(silent) {
    if (!saving) saving = doSave(silent).finally(() => { saving = null; });
    return saving;
  }
  const target = (er) => (!er.list ? d : d[er.list].find((o) => (er.list === 'joints' ? o.nom : o.id) === er.id));
  function reject(list) {
    errors = list;
    if (!list.some((er) => er.tab === tab)) { tab = list[0].tab; main.scrollTop = 0; }
    renderBody(true);
    showErrors(body, errors, target);
  }
  async function doSave(silent) {
    let r;
    try {
      V.check(V.dossier(V.clean(d)));
      r = await api('dossiers.save', d);
    } catch (e) { if (e.errors && e.errors.length) reject(e.errors); throw e; }
    errors = [];
    const box = body.querySelector('.errbox'); if (box) box.remove();
    body.querySelectorAll('.invalid').forEach(clearError);
    // Les tableaux restent liés aux champs affichés : on ne reprend que les valeurs simples.
    for (const [k, v] of Object.entries(r)) {
      if (!Array.isArray(v)) d[k] = v;
      else v.forEach((row, i) => { if (V.isObj(row) && d[k][i]) Object.assign(d[k][i], row); });
    }
    for (const el of body.querySelectorAll('fieldset [data-k]')) {
      const o = BOUND.get(el);
      if (o && el.type !== 'checkbox' && el.tagName !== 'SELECT') el.value = o[el.dataset.k] ?? '';
    }
    dirty = false; state.textContent = '';
    renderHead();
    await loadPartners().catch(() => {});
    if (!silent) toast(`Dossier ${d.numero} enregistré.`);
    return d.id;
  }
  const getId = async () => (editable && (dirty || !d.id) ? save(true) : d.id);

  function renderHead() {
    const status = editable ? I(d, 'statut', 'Statut', { type: 'select', options: Object.entries(C.STATUTS) }) : badge(d.statut);
    head.replaceChildren(
      h('div', { class: 'inline' }, btn('', () => go(d.archive ? 'archives' : d.type), { icon: 'back', kind: 'ghost', title: 'Retour' }),
        h('div', {}, h('h1', {}, d.numero || `Nouveau dossier ${exp ? 'Export' : 'Import'}`), h('div', { class: 'inline' }, typeTag(d.type, d.mode), h('span', { class: 'muted' }, C.partnersText(d)), state))),
      h('div', { class: 'actions' }, d.archive ? h('span', { class: 'badge' }, 'Archivé') : null, status,
        d.id && can('write') ? btn('', async () => { const id = await getId(); const c = await api('dossiers.duplicate', id); toast(`Copie ${c.numero} créée.`); go('dossier', { id: c.id }); }, { icon: 'copy', title: 'Dupliquer' }) : null,
        d.id && can('write') ? btn(d.archive ? 'Désarchiver' : '', async () => {
          const id = await getId();
          if (!d.archive && !(await confirmBox(`Archiver le dossier ${d.numero} ?`, 'Archiver'))) return;
          await api('dossiers.archive', id, !d.archive); toast(d.archive ? 'Dossier désarchivé.' : 'Dossier archivé.');
          go(d.archive ? 'dossier' : d.type, d.archive ? { id } : {});
        }, { icon: 'archive', title: d.archive ? 'Désarchiver' : 'Archiver' }) : null,
        d.id && can('admin') ? btn('', async () => {
          if (!(await confirmBox(`Supprimer définitivement le dossier ${d.numero} et ses documents ?`, 'Supprimer', 'danger'))) return;
          await api('dossiers.delete', d.id); dirty = false; toast('Dossier supprimé.'); go(d.type);
        }, { icon: 'trash', kind: 'danger-text', title: 'Supprimer le dossier' }) : null,
        editable ? btn('Enregistrer', () => save(), { icon: 'save', kind: 'primary', title: 'Enregistrer (Ctrl+S)' }) : null));
  }

  const TABS = { general: ['Général', general], articles: ['Marchandises', articles], ...(exp ? { intrants: ['Intrants', inputs] } : {}), transit: ['Ordres de transit', transit], suivi: ['Suivi', follow], docs: ['Documents', () => docsPanel(d, getId)] };
  if (!TABS[tab]) tab = 'general';
  function renderBody(keep) {
    const y = main.scrollTop;
    if (errors.length && !keep) { try { errors = V.dossier(V.clean(d)); } catch (e) { errors = []; } }
    nav.replaceChildren(tabs(Object.entries(TABS).map(([k, v]) => [k, v[0]]), tab, (k) => { tab = k; main.scrollTop = 0; renderBody(); }));
    const content = TABS[tab][1]();
    const box = errors.length && tab !== 'docs' ? h('div', { class: 'errbox', role: 'alert' }, h('b', {}, `${errors.length} erreur(s) à corriger avant d'enregistrer`),
      h('ul', {}, errors.slice(0, 8).map((er) => h('li', {}, h('a', { onclick: () => { tab = er.tab; renderBody(); showErrors(body, [er, ...errors], target); } }, `${er.label}${er.row ? ' (ligne ' + er.row + ')' : ''}`), ` : ${er.msg}`))),
      errors.length > 8 ? h('div', {}, `… et ${errors.length - 8} autre(s).`) : null) : '';
    body.replaceChildren(box, tab === 'docs' ? content : h('fieldset', { disabled: !editable }, content));
    main.scrollTop = y;
    if (errors.length) showErrors(body, errors, target, !keep);
  }

  S.leave = async () => !dirty || confirmBox('Des modifications ne sont pas enregistrées. Quitter ce dossier ?', 'Quitter', 'danger');
  S.isDirty = () => dirty;
  S.save = editable ? () => save().catch((e) => toast(e.message, 'error')) : null;
  markNav(d.archive ? 'archives' : d.type);
  main.replaceChildren(head, nav, body);
  renderHead(); renderBody();
}

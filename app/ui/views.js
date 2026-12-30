'use strict';
/* Tableau de bord, listes, suivi et recherche. */

function historyTable(rows, link) {
  if (!rows.length) return empty('Aucune action enregistrée.');
  return h('div', { class: 'scroll' }, h('table', { class: 'table' },
    h('thead', {}, h('tr', {}, ['Date', 'Utilisateur', 'Action', 'Détail'].map((t) => h('th', {}, t)))),
    h('tbody', {}, rows.map((r) => h('tr', { class: link && r.dossier_id ? 'click' : '', onclick: link && r.dossier_id ? () => go('dossier', { id: r.dossier_id, tab: 'suivi' }) : null },
      h('td', { class: 'nowrap' }, dtm(r.at)), h('td', {}, r.user), h('td', { class: 'nowrap' }, h('b', {}, r.action)), h('td', { class: 'detail' }, r.detail))))));
}

function dossierTable(rows, o = {}) {
  if (!rows.length) return empty(o.empty || 'Aucun dossier trouvé.', o.action);
  const reload = o.reload || (() => {});
  const cols = ['N° dossier', 'Type', 'Ouvert le', o.who || 'Client / Fournisseur', 'Pays', 'BL / AWB', 'Valeur', 'Traité par', 'Statut', ''];
  return h('div', { class: 'scroll' }, h('table', { class: 'table' },
    h('thead', {}, h('tr', {}, cols.map((t) => h('th', {}, t)))),
    h('tbody', {}, rows.map((r) => {
      const live = can('write') && !r.archive;
      const st = live && o.quick ? input(r, 'statut', { type: 'select', options: Object.entries(C.STATUTS), label: `Statut ${r.numero}`, onChange: async (v) => { try { await api('dossiers.status', r.id, v); toast(`${r.numero} : ${C.STATUTS[v]}`); } catch (e) { toast(e.message, 'error'); } reload(); } }) : badge(r.statut);
      return h('tr', { class: 'click', onclick: () => go('dossier', { id: r.id }) },
        h('td', { class: 'nowrap' }, h('b', {}, r.numero), r.archive && o.showArchived ? h('span', { class: 'badge' }, 'Archivé') : null),
        h('td', {}, typeTag(r.type, r.mode)), h('td', { class: 'nowrap' }, C.fdate(r.ouvert_le)),
        h('td', {}, r.partenaires), h('td', {}, r.pays), h('td', {}, r.refs), h('td', { class: 'nowrap' }, r.valeur), h('td', {}, r.traite_par),
        h('td', { onclick: (ev) => { if (st.tagName === 'SELECT') ev.stopPropagation(); } }, st),
        h('td', { class: 'row-actions' },
          btn('', () => go('dossier', { id: r.id, tab: 'docs' }), { icon: 'file', kind: 'ghost', title: 'Documents' }),
          o.quick && can('write') ? btn(r.archive ? 'Désarchiver' : '', async () => {
            if (!r.archive && !(await confirmBox(`Archiver le dossier ${r.numero} ?`, 'Archiver'))) return;
            await api('dossiers.archive', r.id, !r.archive); toast(r.archive ? 'Dossier désarchivé.' : 'Dossier archivé.'); reload();
          }, { icon: 'archive', kind: 'ghost', title: r.archive ? 'Désarchiver' : 'Archiver' }) : null));
    }))));
}

function newDossier(type) {
  const m = modal(`Nouveau dossier ${type === 'export' ? 'Export' : 'Import'}`, h('div', { class: 'pick' },
    Object.entries(C.MODES).map(([k, l]) => btn(l, () => { m.close(); return go('dossier', { type, mode: k }); }, { icon: MODE_ICON[k] }))), [], { size: 'small' });
}

async function dashView(main) {
  const { stats, recent, activity } = await api('dash.get');
  const tiles = [['import', 'Import', 'import'], ['export', 'Export', 'export'], ['suivi', 'Suivi', 'list'], ['recherche', 'Recherche', 'search'], ['param', 'Paramétrage', 'settings']];
  const summary = (t, label) => {
    const s = stats[t];
    return h('section', { class: 'card summary' },
      h('div', { class: 'sum-head' }, h('div', { class: `sum-ic ${t}` }, icon(t)), h('div', {}, h('span', { class: 'muted' }, `Dossiers ${label}`), h('div', { class: 'big' }, s.total)),
        can('write') ? btn('Nouveau', () => newDossier(t), { icon: 'plus', kind: 'soft' }) : null),
      h('div', { class: 'bar' }, Object.keys(C.STATUTS).map((k) => h('i', { class: k, style: `flex:${s[k]}` }))),
      h('div', { class: 'sum-stats' }, Object.entries(C.STATUTS).map(([k, l]) => h('button', { type: 'button', onclick: () => go('suivi', { type: t, statut: k }) }, h('b', {}, s[k]), badge(k)))));
  };
  main.replaceChildren(
    pageHead(`Bienvenue, ${S.user.nom || S.user.identifiant}`, `Nous sommes le ${C.longDate(C.today())}. ${stats.archives} dossier(s) archivé(s).`),
    S.user.defaultPassword ? h('div', { class: 'notice inline', id: 'pw-notice' }, h('span', { class: 'grow' }, 'Vous utilisez le mot de passe initial. Remplacez-le par un mot de passe personnel.'), btn('Changer le mot de passe', changePassword, { icon: 'key' })) : '',
    can('admin') && !S.settings.nom ? h('div', { class: 'notice inline' }, h('span', { class: 'grow' }, "Renseignez les informations de l'entreprise pour remplir automatiquement les documents."), btn('Configurer', () => go('param'), { icon: 'settings' })) : '',
    h('div', { class: 'tiles' }, tiles.map(([k, l, ic]) => h('button', { type: 'button', class: `tile ${k}`, onclick: () => go(k) }, icon(ic), h('span', {}, l)))),
    h('div', { class: 'cols' }, summary('import', 'Import'), summary('export', 'Export')),
    card('Dossiers récents', dossierTable(recent, { empty: 'Aucun dossier pour le moment. Créez votre premier dossier Import ou Export.' })),
    card('Activité récente', historyTable(activity, true)));
}

function listView(main, cfg, preset = {}) {
  const f = { q: '', type: '', mode: '', statut: '', numero: '', partenaire: '', from: '', to: '', archive: false, ...cfg.fixed, ...preset };
  const out = h('div', {});
  const count = h('span', { class: 'muted' });
  const filters = () => ({ ...f, archive: f.archive === '1' ? true : f.archive === '0' ? false : f.archive });
  let seq = 0;
  const load = async () => {
    const n = ++seq;
    let rows;
    try { rows = await api('dossiers.list', filters()); } catch (e) { if (n === seq) { count.textContent = ''; out.replaceChildren(empty(e.message)); } return; }
    if (n !== seq) return;
    count.textContent = `${rows.length} dossier(s)`;
    out.replaceChildren(dossierTable(rows, { reload: load, quick: true, who: cfg.who, empty: cfg.empty, showArchived: f.archive === 'all', action: cfg.create && can('write') ? btn('Créer un dossier', () => newDossier(cfg.create), { icon: 'plus', kind: 'primary' }) : null }));
  };
  const later = debounce(load);
  const all = (label, obj) => ({ type: 'select', options: [['', label], ...Object.entries(obj)], onChange: load });
  const txt = (label, key, o = {}) => field(label, f, key, { onChange: later, ...o });
  const typeSel = () => field('Type', f, 'type', all('Tous', { import: 'Import', export: 'Export' }));
  const bar = cfg.advanced ? h('div', { class: 'grid' },
    txt('N° de dossier', 'numero'), txt('Client / Fournisseur', 'partenaire', { list: 'dl-all' }),
    field('Ouvert du', f, 'from', { type: 'date', onChange: load }), field('au', f, 'to', { type: 'date', onChange: load }),
    typeSel(), field('Transport', f, 'mode', all('Tous', C.MODES)), field('Statut', f, 'statut', all('Tous', C.STATUTS)),
    field('Périmètre', f, 'archive', { type: 'select', options: [['all', 'Tous les dossiers'], ['0', 'Actifs'], ['1', 'Archivés']], onChange: load }),
    txt('Mot-clé (BL, facture, marchandise, pays…)', 'q', { span: 4 }))
    : h('div', { class: 'filters' },
      input(f, 'q', { placeholder: 'Rechercher un dossier, un partenaire, un BL…', label: 'Rechercher', onChange: later }),
      cfg.fixed && cfg.fixed.type ? null : input(f, 'type', { ...all('Import et Export', { import: 'Import', export: 'Export' }), label: 'Type' }),
      input(f, 'mode', { ...all('Tous transports', C.MODES), label: 'Transport' }),
      input(f, 'statut', { ...all('Tous statuts', C.STATUTS), label: 'Statut' }));
  datalist('dl-all', [...new Set(S.partners.filter((p) => p.kind !== 'transitaire').map((p) => p.nom))]);
  const actions = [
    btn('Excel', async () => savedToast(await api('export.listXlsx', filters())), { icon: 'sheet' }),
    btn('PDF', async () => savedToast(await api('export.listPdf', filters(), cfg.title)), { icon: 'down' }),
    cfg.create && can('write') ? btn('Nouveau dossier', () => newDossier(cfg.create), { icon: 'plus', kind: 'primary' }) : null,
  ];
  const panel = card(null, bar, h('div', { class: 'count' }, count, cfg.advanced ? actions : null), out);
  load();
  if (cfg.advanced) return panel;
  main.replaceChildren(pageHead(cfg.title, cfg.sub, ...actions), panel);
}

function searchView(main, params) {
  let tab = params.tab || 'dossiers';
  const render = () => {
    let panel;
    if (tab === 'dossiers') panel = listView(null, { title: 'Résultats de recherche', advanced: true }, { archive: 'all' });
    else {
      const f = { q: '', from: '', to: '' };
      const out = h('div', {});
      const load = async () => { try { out.replaceChildren(historyTable(await api('history.list', f), true)); } catch (e) { out.replaceChildren(empty(e.message)); } };
      panel = card(null, h('div', { class: 'filters' },
        input(f, 'q', { placeholder: 'Utilisateur, action, dossier…', label: "Rechercher dans l'historique", onChange: debounce(load) }),
        input(f, 'from', { type: 'date', label: 'Du', onChange: load }), input(f, 'to', { type: 'date', label: 'Au', onChange: load })), out);
      load();
    }
    main.replaceChildren(pageHead('Recherche et historique'), tabs([['dossiers', 'Recherche avancée'], ['historique', 'Historique des actions']], tab, (k) => { tab = k; render(); }), panel);
  };
  render();
}

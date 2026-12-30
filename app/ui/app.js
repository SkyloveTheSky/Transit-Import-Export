'use strict';
/* Démarrage, connexion et navigation. */
const root = document.getElementById('app');
let mainEl, sideEl;

const VIEWS = {
  dash: dashView,
  import: (m, p) => listView(m, { title: 'Dossiers Import', create: 'import', who: 'Fournisseur', fixed: { type: 'import' } }, p),
  export: (m, p) => listView(m, { title: 'Dossiers Export', create: 'export', who: 'Client', fixed: { type: 'export' } }, p),
  suivi: (m, p) => listView(m, { title: 'Suivi des dossiers', sub: 'Changez le statut directement dans la liste.' }, p),
  recherche: searchView,
  archives: (m, p) => listView(m, { title: 'Archives', empty: 'Aucun dossier archivé.', fixed: { archive: true } }, p),
  param: settingsView,
  aide: helpView,
  dossier: formView,
};

function markNav(view) { sideEl.querySelectorAll('[data-v]').forEach((b) => b.classList.toggle('on', b.dataset.v === view)); }

async function go(view, params = {}) {
  if (S.leave && !(await S.leave())) return;
  S.leave = S.isDirty = S.save = null;
  const m = h('main', {});
  mainEl.replaceWith(m); mainEl = m;
  markNav(view);
  try { await VIEWS[view](m, params); } catch (e) { const bug = e.name !== 'Error'; if (bug) window.bridge.log(`${view}: ${e.stack || e}`); m.replaceChildren(empty(bug ? "Impossible d'afficher cette page." : e.message, btn('Tableau de bord', () => go('dash')))); }
}

function changePassword() {
  const o = { a: '', b: '', c: '' };
  modal('Changer mon mot de passe', h('div', { class: 'stack' },
    field('Mot de passe actuel', o, 'a', { type: 'password' }), field('Nouveau mot de passe', o, 'b', { type: 'password', hint: '6 caractères minimum.' }), field('Confirmation', o, 'c', { type: 'password' })), [
    { label: 'Annuler', fn: () => {} },
    { label: 'Enregistrer', kind: 'primary', fn: async () => { if (!o.a) throw new Error('Saisissez le mot de passe actuel.'); const m = V.R.password(o.b); if (m) throw new Error(m); if (o.b !== o.c) throw new Error('Les mots de passe ne correspondent pas.'); await api('auth.password', o.a, o.b); S.user.defaultPassword = false; const n = document.getElementById('pw-notice'); if (n) n.remove(); toast('Mot de passe modifié.'); } },
  ], { size: 'small' });
}

async function showLogin() {
  S.leave = S.isDirty = S.save = null;
  document.querySelectorAll('dialog').forEach((d) => d.remove());
  const o = { identifiant: '', password: '' };
  const err = h('div', { class: 'form-error', role: 'alert' });
  const submit = h('button', { type: 'submit', class: 'btn primary wide-btn' }, 'Se connecter');
  const form = h('form', { class: 'login-card stack', onsubmit: async (ev) => {
    ev.preventDefault(); err.textContent = ''; submit.disabled = true;
    try {
      S.user = await api('auth.login', o.identifiant, o.password);
      await start();
    } catch (e) { err.textContent = e.message; } finally { submit.disabled = false; }
  } },
    h('h1', {}, 'Connexion'),
    h('p', { class: 'muted' }, 'Identifiez-vous pour accéder aux dossiers.'),
    field('Identifiant', o, 'identifiant'),
    field('Mot de passe', o, 'password', { type: 'password' }),
    err, submit);
  root.replaceChildren(h('div', { class: 'login' },
    h('div', { class: 'login-side' }, h('div', { class: 'brand' }, h('span', { class: 'mark' }, h('img', { src: '../assets/Transit.svg', alt: '' })), 'Transit'), h('h2', {}, 'Gestion des dossiers Import et Export'), h('p', {}, 'Saisissez une fois, générez tous vos documents et suivez chaque dossier.')),
    h('div', { class: 'login-main' }, form)));
  form.querySelector('input').focus();
}

async function start(view = 'dash') {
  S.settings = await api('settings.get');
  await loadPartners();
  const items = [['dash', 'Tableau de bord', 'home'], ['import', 'Import', 'import'], ['export', 'Export', 'export'], ['suivi', 'Suivi des dossiers', 'list'], ['recherche', 'Recherche / Historique', 'search'], ['archives', 'Archives', 'archive'], ['param', 'Paramétrage', 'settings'], ['aide', 'Aide', 'help']];
  sideEl = h('aside', {},
    h('div', { class: 'brand' }, h('span', { class: 'mark' }, h('img', { src: '../assets/Transit.svg', alt: '' })), 'Transit'),
    h('nav', {}, items.map(([v, l, ic]) => h('button', { type: 'button', 'data-v': v, onclick: () => go(v) }, icon(ic), l))),
    h('div', { class: 'me' }, h('div', {}, h('b', {}, S.user.nom || S.user.identifiant), h('small', {}, C.ROLES[S.user.role])),
      btn('', changePassword, { icon: 'key', kind: 'ghost', title: 'Changer mon mot de passe' }),
      btn('', async () => { if (S.leave && !(await S.leave())) return; await api('auth.logout'); S.user = null; showLogin(); }, { icon: 'logout', kind: 'ghost', title: 'Se déconnecter' })));
  mainEl = h('main', {});
  root.replaceChildren(h('div', { class: 'shell' }, sideEl, mainEl));
  await go(view);
}

document.addEventListener('keydown', (ev) => { if (ev.ctrlKey && ev.key.toLowerCase() === 's') { ev.preventDefault(); if (S.save && !document.querySelector('dialog[open]')) S.save(); } });
window.addEventListener('beforeunload', (ev) => { if (S.isDirty && S.isDirty()) { ev.preventDefault(); ev.returnValue = false; } });

datalist('dl-unite', C.UNITS);
datalist('dl-devise', C.CURRENCIES);
datalist('dl-tc', C.TC_TYPES);
datalist('dl-pays', C.countries().map((c) => c[1]));
for (const t of ['import', 'export']) datalist(`dl-reg-${t}`, C.LISTS[t].regimes);

api('app.state').then((st) => { if (st.user) { S.user = st.user; return start(); } return showLogin(); }).catch((e) => root.replaceChildren(empty(e.message)));

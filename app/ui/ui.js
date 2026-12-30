'use strict';
/* Outils d'interface. */
const C = window.Core;
const V = window.Validate;
const BOUND = new WeakMap();
const S = { user: null, settings: {}, partners: [], leave: null };

async function api(method, ...args) {
  let r;
  try { r = await window.bridge.call(method, args); } catch (e) { window.bridge.log(String(e)); throw new Error('Le logiciel ne répond pas. Redémarrez-le.'); }
  if (!r.ok) {
    if (/^Session expirée/.test(r.error) && S.user) { S.user = null; S.leave = null; showLogin(); }
    const err = new Error(r.error); err.errors = r.errors; throw err;
  }
  return r.data;
}
const can = (perm) => !!S.user && C.can(S.user.role, perm);

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else if (k === 'html') el.innerHTML = v;
    else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'selected') el[k] = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat(Infinity)) if (c !== null && c !== undefined && c !== false) el.append(c instanceof Node ? c : String(c));
  return el;
}

const ICONS = {
  home: 'M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10', import: 'M12 3v12m-5-5l5 5 5-5M4 20h16', export: 'M12 16V4m-5 5l5-5 5 5M4 20h16',
  list: 'M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01', search: 'M11 18a7 7 0 100-14 7 7 0 000 14zm10 3l-5-5',
  archive: 'M3 4h18v4H3zM5 8v12h14V8M10 12h4', settings: 'M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0M16 4v4M10 10v4M18 16v4',
  help: 'M12 21a9 9 0 100-18 9 9 0 000 18zM9.5 9a2.5 2.5 0 115 .5c0 1.5-2.5 2-2.5 3.5M12 17h.01', logout: 'M9 21H5V3h4M16 17l5-5-5-5M21 12H9',
  plus: 'M12 5v14M5 12h14', trash: 'M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13', eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zm10 3a3 3 0 100-6 3 3 0 000 6z',
  print: 'M6 9V3h12v6M6 18H3V9h18v9h-3M6 14h12v7H6z', down: 'M12 3v12m-5-5l5 5 5-5M4 21h16', file: 'M14 3H6v18h12V7zM14 3v4h4',
  save: 'M5 3h11l3 3v15H5zM8 3v5h7V3M8 21v-7h8v7', ship: 'M3 17l2 4h14l2-4-9-3zM6 15V9h12v6M10 9V5h4v4', plane: 'M21 16v-2l-8-5V3.5a1.5 1.5 0 00-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z',
  truck: 'M2 6h12v10H2zM14 10h4l3 3v3h-7M6 19a2 2 0 100-4 2 2 0 000 4zm11 0a2 2 0 100-4 2 2 0 000 4z', x: 'M6 6l12 12M18 6L6 18',
  copy: 'M9 9h11v11H9zM5 15H4V4h11v1', edit: 'M4 20h4L19 9l-4-4L4 16z', sheet: 'M4 4h16v16H4zM4 10h16M4 15h16M10 4v16', key: 'M14 10a4 4 0 11-8 0 4 4 0 018 0zm-1 3l7 7m-3-3l2-2',
  back: 'M15 18l-6-6 6-6', paste: 'M9 4h6v3H9zM9 5H5v16h14V5h-4',
};
function icon(name) {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('class', 'ic'); s.setAttribute('aria-hidden', 'true');
  const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  p.setAttribute('d', ICONS[name] || ''); s.append(p);
  return s;
}
const MODE_ICON = { maritime: 'ship', aerien: 'plane', route: 'truck' };

function btn(label, fn, o = {}) {
  const b = h('button', { type: 'button', class: `btn ${o.kind || ''} ${label ? '' : 'icon-only'}`, title: o.title || null, 'aria-label': label || o.title, disabled: o.disabled }, o.icon ? icon(o.icon) : null, label || null);
  b.addEventListener('click', async (ev) => {
    ev.stopPropagation();
    if (b.dataset.busy) return;
    b.dataset.busy = '1';
    try { await fn(ev); } catch (err) {
      if (err instanceof TypeError || err instanceof ReferenceError || err instanceof RangeError) { window.bridge.log(String(err.stack)); toast('Une erreur inattendue est survenue.', 'error'); }
      else toast(err.message, 'error');
    } finally { delete b.dataset.busy; }
  });
  return b;
}

function toast(msg, kind = 'ok', action) {
  const t = h('div', { class: `toast ${kind}` }, h('span', {}, msg), action ? btn(action.label, action.fn, { kind: 'link' }) : null);
  const host = document.getElementById('toasts');
  while (host.children.length > 3) host.firstChild.remove();
  host.append(t);
  // Repasse au-dessus des fenêtres modales ouvertes.
  if (host.showPopover) { host.popover = 'manual'; if (host.matches(':popover-open')) host.hidePopover(); host.showPopover(); }
  setTimeout(() => t.remove(), kind === 'error' || action ? 6000 : 3000);
}
function savedToast(file) { if (file) toast('Fichier enregistré.', 'ok', { label: 'Afficher', fn: () => api('app.reveal', file) }); }

function modal(title, body, actions = [], o = {}) {
  const dlg = h('dialog', { class: `modal ${o.size || ''}` });
  const close = () => { dlg.close(); dlg.remove(); if (o.onClose) o.onClose(); };
  dlg.addEventListener('cancel', (ev) => { ev.preventDefault(); close(); });
  dlg.append(
    h('header', {}, h('h2', {}, title), btn('', close, { icon: 'x', kind: 'ghost', title: 'Fermer' })),
    h('div', { class: 'modal-body' }, body),
  );
  if (actions.length) dlg.append(h('footer', {}, actions.map((a) => btn(a.label, async () => { if ((await a.fn()) !== false) close(); }, a))));
  document.body.append(dlg);
  dlg.showModal();
  const first = dlg.querySelector('.modal-body input, .modal-body textarea');
  if (first) first.focus();
  return { close, el: dlg };
}
function confirmBox(message, label = 'Confirmer', kind = 'primary') {
  return new Promise((res) => {
    modal('Confirmation', h('p', {}, message), [
      { label: 'Annuler', fn: () => res(false) },
      { label, kind, fn: () => res(true) },
    ], { size: 'small', onClose: () => res(false) });
  });
}

/* ----- champs liés à un objet ----- */
function input(obj, key, o = {}) {
  const type = o.type || 'text';
  let el;
  const fire = () => o.onChange && o.onChange(obj[key], el);
  if (type === 'select') {
    el = h('select', {}, o.options.map((op) => { const [v, l] = Array.isArray(op) ? op : [op, op]; return h('option', { value: v }, l); }));
    if (obj[key] && ![...el.options].some((op) => op.value === obj[key])) el.append(h('option', { value: obj[key] }, obj[key]));
    el.value = obj[key] ?? '';
    el.addEventListener('change', () => { obj[key] = el.value; fire(); });
  } else if (type === 'checkbox') {
    el = h('input', { type: 'checkbox', checked: !!obj[key] });
    el.addEventListener('change', () => { obj[key] = el.checked; fire(); });
  } else {
    el = type === 'textarea' ? h('textarea', { rows: o.rows || 3 }) : h('input', { type: type === 'num' ? 'text' : type, inputmode: type === 'num' ? 'decimal' : null, list: o.list || null, autocomplete: 'off' });
    if (type === 'num') el.classList.add('num');
    else if (type === 'date') { el.min = '1990-01-01'; el.max = '2100-12-31'; }
    else el.maxLength = type === 'textarea' ? 3000 : type === 'password' ? 128 : 200;
    el.value = obj[key] ?? '';
    if (o.placeholder) el.placeholder = o.placeholder;
    el.addEventListener('input', () => { clearError(el); obj[key] = el.value; fire(); });
    const live = type === 'num' ? V.R.num : { email: V.R.email, telephone: V.R.phone, fax: V.R.phone, nomenclature: V.R.hs, devise: V.R.cur }[key];
    if (live) el.addEventListener('blur', () => { const m = C.filled(el.value) && live(el.value); if (m) markError(el, m); });
  }
  if (type === 'select') el.addEventListener('change', () => clearError(el));
  el.dataset.k = key;
  BOUND.set(el, obj);
  if (o.label) el.setAttribute('aria-label', o.label);
  if (o.disabled) el.disabled = true;
  return el;
}
function clearError(el) {
  el.classList.remove('invalid'); el.removeAttribute('aria-invalid'); el.removeAttribute('title');
  const n = el.nextElementSibling; if (n && n.classList.contains('err')) n.remove();
}
function markError(el, msg) {
  clearError(el);
  el.classList.add('invalid'); el.setAttribute('aria-invalid', 'true'); el.title = msg;
  if (el.closest('.field')) el.after(h('small', { class: 'err' }, msg));
}
// Affiche les erreurs sur les champs visibles. resolve(err) renvoie l'objet lié.
function showErrors(rootEl, errors, resolve, noFocus) {
  const els = [...rootEl.querySelectorAll('[data-k]')];
  els.forEach(clearError);
  let first = null;
  for (const er of errors) {
    const obj = resolve(er);
    const el = els.find((x) => x.dataset.k === er.key && BOUND.get(x) === obj);
    if (el) { markError(el, er.msg); first = first || el; }
  }
  if (first && !noFocus) first.focus();
}
// Valide avant l'appel, puis reporte aussi les erreurs renvoyées par le serveur.
async function submit(rootEl, obj, errors, fn) {
  showErrors(rootEl, errors, () => obj);
  V.check(errors);
  try { return await fn(); } catch (e) { if (e.errors) showErrors(rootEl, e.errors, () => obj); throw e; }
}
function field(label, obj, key, o = {}) {
  return h('label', { class: `field ${o.span ? 'span' + o.span : ''}` }, h('span', {}, label), input(obj, key, o), o.hint ? h('small', {}, o.hint) : null);
}
function check(label, checked, fn) {
  return h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: !!checked, onchange: (ev) => fn(ev.target.checked) }), h('span', {}, label));
}
function toggleIn(arr, v, on) { const i = arr.indexOf(v); if (on && i < 0) arr.push(v); if (!on && i >= 0) arr.splice(i, 1); }

const badge = (st) => h('span', { class: `badge ${st}` }, C.STATUTS[st] || st);
const typeTag = (t, m) => h('span', { class: `tag ${t}`, title: C.MODES[m] }, icon(MODE_ICON[m]), t === 'export' ? 'Export' : 'Import');
const dtm = (iso) => (iso ? new Date(iso).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }) : '');
const card = (title, ...kids) => h('section', { class: 'card' }, title ? h('h3', {}, title) : null, ...kids);
const grid = (...kids) => h('div', { class: 'grid' }, ...kids);
const empty = (msg, action) => h('div', { class: 'empty' }, h('p', {}, msg), action || null);
const pageHead = (title, sub, ...actions) => h('div', { class: 'page-head' }, h('div', {}, h('h1', {}, title), sub ? h('p', { class: 'muted' }, sub) : null), h('div', { class: 'actions' }, ...actions));
function tabs(items, active, onPick) {
  return h('nav', { class: 'tabs' }, items.map(([k, l]) => h('button', { type: 'button', class: k === active ? 'on' : '', onclick: () => onPick(k) }, l)));
}
function debounce(fn, ms = 250) { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; }

function datalist(id, items) {
  let dl = document.getElementById(id);
  if (!dl) { dl = h('datalist', { id }); document.getElementById('lists').append(dl); }
  dl.replaceChildren(...items.map((i) => (Array.isArray(i) ? h('option', { value: i[0], label: i[1] }) : h('option', { value: i }))));
}
async function loadPartners() {
  S.partners = await api('partners.list');
  for (const k of ['fournisseur', 'client', 'transitaire']) datalist(`dl-${k}`, S.partners.filter((p) => p.kind === k).map((p) => p.nom));
}

window.addEventListener('error', (ev) => { window.bridge.log(`${ev.message} @ ${ev.filename}:${ev.lineno}`); toast("Une erreur d'affichage est survenue.", 'error'); });
window.addEventListener('unhandledrejection', (ev) => {
  const r = ev.reason;
  window.bridge.log(String(r && (r.stack || r)));
  toast(r instanceof Error && r.name === 'Error' ? r.message : 'Une erreur inattendue est survenue.', 'error');
});

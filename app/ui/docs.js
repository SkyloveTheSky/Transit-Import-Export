'use strict';
/* Aperçu, génération et impression des documents. */

async function previewPdf(title, loader, download) {
  const b64 = await loader();
  const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  const url = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
  modal(title, h('iframe', { class: 'pdf', src: url + '#navpanes=0&view=FitH', title }), [
    { label: 'Télécharger', icon: 'down', kind: 'primary', fn: async () => { savedToast(await download()); return false; } },
  ], { size: 'large', onClose: () => URL.revokeObjectURL(url) });
}

function docWarning(d, key) {
  if (key === 'annexe6' && !C.annexe6Lines(d).length) return "Aucun article coché pour l'Annexe VI.";
  if ((key === 'annexe2' || key === 'production') && !d.intrants.length) return 'Aucun intrant saisi.';
  if (key === 'annexe1' && !d.articles.length) return 'Aucun article saisi.';
  if (key.startsWith('ot_') && !d.transitaires.length) return 'Aucun transitaire choisi.';
  return '';
}

// getId : enregistre si besoin et renvoie l'identifiant du dossier.
function docsPanel(d, getId) {
  const wrapEl = h('div', {});
  const chosen = new Set(C.DOCS[d.type].filter((k) => !docWarning(d, k.key)).map((k) => k.key));
  const hist = h('div', {});
  const writable = can('write');

  async function loadHist() {
    if (!d.id) { hist.replaceChildren(empty('Aucun document généré.')); return; }
    const list = await api('docs.list', d.id);
    hist.replaceChildren(list.length ? h('table', { class: 'table' },
      h('thead', {}, h('tr', {}, ['Document', 'Numéro', 'Généré le', 'Par', ''].map((t) => h('th', {}, t)))),
      h('tbody', {}, list.map((doc) => h('tr', {}, h('td', {}, doc.label), h('td', {}, doc.numero), h('td', {}, dtm(doc.at)), h('td', {}, doc.user),
        h('td', { class: 'row-actions' },
          btn('', () => previewPdf(doc.label, () => api('docs.read', doc.id), () => api('docs.download', doc.id)), { icon: 'eye', kind: 'ghost', title: 'Voir' }),
          btn('', async () => savedToast(await api('docs.download', doc.id)), { icon: 'down', kind: 'ghost', title: 'Télécharger' })))))) : empty('Aucun document généré.'));
  }
  async function generate(keys) {
    if (!keys.length) throw new Error('Sélectionnez au moins un document.');
    const id = await getId();
    const out = await api('docs.generate', id, keys);
    toast(`${out.length} document(s) généré(s) et archivé(s).`);
    await loadHist();
  }

  const rows = C.DOCS[d.type].map((k) => {
    const copies = h('input', { type: 'number', min: 1, max: 50, value: k.copies, class: 'copies', 'aria-label': `Exemplaires ${k.label}` });
    const warn = docWarning(d, k.key);
    return h('div', { class: 'doc-row' },
      writable ? check(k.label, chosen.has(k.key), (on) => (on ? chosen.add(k.key) : chosen.delete(k.key))) : h('span', {}, k.label),
      h('span', { class: 'warn-text' }, warn),
      btn('Aperçu', async () => { const id = await getId(); await previewPdf(k.label, () => api('docs.preview', id, k.key), () => api('docs.savePreview', id, k.key)); }, { icon: 'eye' }),
      writable ? btn('Générer', () => generate([k.key]), { icon: 'file' }) : null,
      h('div', { class: 'inline' }, copies, btn('Imprimer', async () => { if (await api('docs.print', await getId(), k.key, copies.value)) toast('Document envoyé à l’imprimante.'); }, { icon: 'print' })));
  });

  wrapEl.append(
    !S.settings.nom ? h('div', { class: 'notice' }, can('admin') ? "Renseignez l'entreprise dans Paramétrage pour remplir l'en-tête des documents." : "L'administrateur doit renseigner l'entreprise dans Paramétrage.") : '',
    card('Générer les documents', h('div', { class: 'doc-list' }, rows),
      h('div', { class: 'actions end' },
        btn('Exporter en Excel', async () => savedToast(await api('export.dossierXlsx', await getId())), { icon: 'sheet' }),
        writable ? btn('Générer la sélection', () => generate([...chosen]), { icon: 'file', kind: 'primary' }) : null)),
    card('Documents archivés', hist));
  loadHist();
  return wrapEl;
}

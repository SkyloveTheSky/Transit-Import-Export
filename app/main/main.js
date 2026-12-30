'use strict';
const { app, BrowserWindow, ipcMain, dialog, shell, Menu } = require('electron');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { pathToFileURL } = require('url');

const dataDir = process.env.TRANSIT_DATA_DIR || path.join(app.getPath('appData'), 'Transit Import Export', 'donnees');
try { fs.mkdirSync(dataDir, { recursive: true }); } catch (e) { dialog.showErrorBox('Démarrage impossible', `Impossible de créer le dossier de données :\n${dataDir}`); app.exit(1); }
if (process.env.TRANSIT_DATA_DIR) app.setPath('userData', path.join(dataDir, 'profil'));
const logFile = path.join(dataDir, 'erreurs.log');
function logError(where, err) {
  try {
    if (fs.existsSync(logFile) && fs.statSync(logFile).size > 2e6) fs.renameSync(logFile, logFile + '.old');
    fs.appendFileSync(logFile, `${new Date().toISOString()} [${where}] ${(err && err.stack) || err}\n`); } catch (e) { /* ignoré */ }
}
const { describe } = require('./errors');
process.on('uncaughtException', (err) => {
  logError('main', err);
  dialog.showErrorBox('Erreur inattendue', `Le logiciel doit se fermer. Les données enregistrées sont conservées.\n\nDétail : ${logFile}`);
  app.exit(1);
});
process.on('unhandledRejection', (err) => logError('main', err));

let win, store;
const saved = new Set();

async function withPage(html, fn) {
  const tmp = path.join(os.tmpdir(), `transit_${process.pid}_${Date.now()}_${Math.random().toString(36).slice(2)}.html`);
  let w;
  try {
    fs.writeFileSync(tmp, html);
    w = new BrowserWindow({ show: false, webPreferences: { javascript: false, sandbox: true } });
    await w.loadURL(pathToFileURL(tmp).href);
    return await fn(w.webContents);
  } finally {
    if (w && !w.isDestroyed()) w.destroy();
    try { fs.rmSync(tmp, { force: true }); } catch (e) { logError('nettoyage', e); }
  }
}

const io = {
  toPdf: (html, landscape) => withPage(html, (wc) => wc.printToPDF({ pageSize: 'A4', landscape, printBackground: true, preferCSSPageSize: true })),
  print: (html, landscape, copies) => withPage(html, (wc) => new Promise((res, rej) => wc.print({ landscape, copies, printBackground: true }, (ok, why) => {
    if (ok || !why || /cancel/i.test(why)) return res(ok);
    logError('impression', why);
    const e = new Error("L'impression a échoué. Vérifiez l'imprimante puis réessayez."); e.user = true; rej(e);
  }))),
  saveFile: async (name, buffer, ext) => {
    const r = await dialog.showSaveDialog(win, { defaultPath: path.join(app.getPath('documents'), name), filters: [{ name: ext.toUpperCase(), extensions: [ext] }] });
    if (r.canceled || !r.filePath) return null;
    let file = r.filePath;
    if (path.extname(file).toLowerCase() !== '.' + ext) file += '.' + ext;
    fs.writeFileSync(file, buffer);
    saved.add(file);
    return file;
  },
  openFile: async (ext) => {
    const r = await dialog.showOpenDialog(win, { properties: ['openFile'], filters: [{ name: 'Sauvegarde', extensions: [ext] }] });
    return r.canceled ? null : r.filePaths[0];
  },
  openPath: async (p) => { const why = await shell.openPath(p); if (why) { logError('ouverture', why); const e = new Error("Impossible d'ouvrir le dossier."); e.user = true; throw e; } },
  showInFolder: (p) => { if (saved.has(p)) shell.showItemInFolder(p); },
};

function createWindow() {
  win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 1100, minHeight: 680, show: false, backgroundColor: '#f3f5f9',
    title: 'Transit — Import / Export',
    icon: path.join(__dirname, '..', 'assets', 'icon.ico'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true, plugins: true },
  });
  win.once('ready-to-show', () => { win.maximize(); win.show(); });
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  win.webContents.on('will-navigate', (ev) => ev.preventDefault());
  win.webContents.on('will-prevent-unload', (ev) => {
    const choice = dialog.showMessageBoxSync(win, { type: 'question', buttons: ['Quitter sans enregistrer', 'Annuler'], defaultId: 1, cancelId: 1, message: 'Des modifications ne sont pas enregistrées. Quitter quand même ?' });
    if (choice === 0) ev.preventDefault();
  });
  win.webContents.on('render-process-gone', (_, det) => {
    logError('renderer', det.reason);
    if (det.reason !== 'clean-exit' && !win.isDestroyed()) {
      dialog.showMessageBoxSync(win, { type: 'error', message: "L'affichage s'est arrêté de façon inattendue. Il va être rechargé." });
      win.webContents.reload();
    }
  });
  win.loadFile(path.join(__dirname, '..', 'ui', 'index.html')).catch((err) => { logError('chargement', err); dialog.showErrorBox('Démarrage impossible', "L'interface n'a pas pu être chargée."); app.quit(); });
}

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.whenReady().then(() => {
    const { Store } = require('./db');
    const { createService } = require('./service');
    store = new Store(dataDir);
    store.ensureAdmin();
    const call = createService(store, io);
    const auto = () => { try { store.autoBackup(); } catch (e) { logError('sauvegarde', e); } };
    auto();
    setInterval(auto, 4 * 3600 * 1000).unref();
    ipcMain.handle('api', async (_, method, args) => {
      try { return { ok: true, data: await call(method, args) }; } catch (err) {
        const r = describe(err);
        if (r.log) logError(method, err);
        return { ok: false, error: r.error, errors: r.errors };
      }
    });
    ipcMain.on('log', (_, msg) => logError('ui', String(msg).slice(0, 4000)));
    Menu.setApplicationMenu(Menu.buildFromTemplate([
      { label: 'Fichier', submenu: [{ role: 'quit', label: 'Quitter' }] },
      { label: 'Édition', submenu: [{ role: 'undo', label: 'Annuler' }, { role: 'redo', label: 'Rétablir' }, { type: 'separator' }, { role: 'cut', label: 'Couper' }, { role: 'copy', label: 'Copier' }, { role: 'paste', label: 'Coller' }, { role: 'selectAll', label: 'Tout sélectionner' }] },
      { label: 'Affichage', submenu: [{ role: 'zoomIn', label: 'Zoom avant' }, { role: 'zoomOut', label: 'Zoom arrière' }, { role: 'resetZoom', label: 'Taille réelle' }, { role: 'togglefullscreen', label: 'Plein écran' }] },
    ]));
    createWindow();
  }).catch((err) => { logError('démarrage', err); dialog.showErrorBox('Démarrage impossible', `${describe(err).error}\n\nDétail : ${logFile}`); app.quit(); });
  app.on('window-all-closed', () => app.quit());
  app.on('will-quit', () => {
    if (!store) return;
    try { store.autoBackup(); } catch (e) { logError('sauvegarde', e); }
    try { store.close(); } catch (e) { logError('fermeture', e); }
  });
}

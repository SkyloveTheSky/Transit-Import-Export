'use strict';
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('bridge', {
  call: (method, args) => ipcRenderer.invoke('api', method, args),
  log: (msg) => ipcRenderer.send('log', msg),
});

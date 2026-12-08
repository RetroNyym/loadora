const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('loadora', {
  getAppVersion: () => ipcRenderer.invoke('get-app-version'),
  isElectron: true
});

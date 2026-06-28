const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  getEnginePort: () => ipcRenderer.invoke('get-engine-port'),
  showSaveDialog: (options) => ipcRenderer.invoke('show-save-dialog', options),
  openFile: (filePath) => ipcRenderer.invoke('open-file', filePath),
  openFolder: (filePath) => ipcRenderer.invoke('open-folder', filePath)
});

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('psyche', {
  pick: () => ipcRenderer.invoke('pick'),
  open: (path) => ipcRenderer.invoke('open', path),
  cancel: () => ipcRenderer.send('cancel'),
  run: async (request, progress) => {
    const listener = (_, event) => progress(event);
    ipcRenderer.on('progress', listener);
    try {
      return await ipcRenderer.invoke('run', request);
    } finally {
      ipcRenderer.removeListener('progress', listener);
    }
  }
});

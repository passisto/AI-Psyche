'use strict';
const {app, BrowserWindow, dialog, ipcMain, protocol, session, shell} = require('electron');
const fs = require('node:fs/promises');
const path = require('node:path');
const {Engine} = require('./bridge.cjs');

const engine = new Engine(path.join(__dirname,'..'));
const origin = 'psyche://desktop/';
const entry = origin + 'index.html';
const web = path.join(__dirname,'web');
const mime = {'.html':'text/html; charset=utf-8','.js':'text/javascript','.wasm':'application/wasm',
  '.json':'application/json','.otf':'font/otf','.ttf':'font/ttf','.png':'image/png'};
const policy = ["default-src 'none'", "script-src 'self' 'wasm-unsafe-eval'",
  "style-src 'self' 'unsafe-inline'", "connect-src 'self'", "font-src 'self'",
  "img-src 'self' data: blob:", "worker-src 'self' blob:", "base-uri 'self'", "frame-ancestors 'none'"].join('; ');

app.enableSandbox();
for (const flag of ['disable-background-networking','disable-component-update','disable-sync','no-first-run']) {
  app.commandLine.appendSwitch(flag);
}
protocol.registerSchemesAsPrivileged([{scheme:'psyche', privileges:{
  standard:true, secure:true, supportFetchAPI:true, corsEnabled:true, codeCache:true
}}]);

async function resource(request) {
  try {
    if (!request.url.startsWith(origin)) throw Error();
    const relative = decodeURIComponent(new URL(request.url).pathname.slice(1));
    const file = path.resolve(web, relative);
    if (!file.startsWith(web + path.sep)) throw Error();
    return new Response(await fs.readFile(file), {headers:{
      'Content-Type':mime[path.extname(file)] || 'application/octet-stream',
      'Content-Security-Policy':policy, 'Cache-Control':'no-store'
    }});
  } catch {
    return new Response('', {status:404});
  }
}

async function start() {
  const local = session.fromPartition('psyche-local');
  local.protocol.handle('psyche', resource);
  local.setPermissionCheckHandler(()=>false);
  local.setPermissionRequestHandler((_,__,reply)=>reply(false));
  local.webRequest.onBeforeRequest((request,reply)=>{
    reply({cancel: ![origin,'blob:'+origin,'data:'].some(prefix=>request.url.startsWith(prefix))});
  });
  const win = new BrowserWindow({
    title:'AI Psyche', width:1240, height:856, minWidth:910, minHeight:640,
    backgroundColor:'#fafaf7', autoHideMenuBar:true,
    webPreferences:{session:local,sandbox:true,nodeIntegration:false,contextIsolation:true,
      spellcheck:false,devTools:false,preload:path.join(__dirname,'preload.cjs')}
  });
  win.setMenu(null);
  win.webContents.setWindowOpenHandler(()=>({action:'deny'}));
  win.webContents.on('will-navigate', event=>event.preventDefault());
  function trusted(event) {
    if (event.sender !== win.webContents || event.senderFrame !== win.webContents.mainFrame ||
        event.senderFrame.url !== entry) throw Error('Origine non reconnue');
  }
  ipcMain.handle('pick', async event=>{
    trusted(event);
    const selection = await dialog.showOpenDialog(win, {properties:['openFile'],
      filters:[{name:'Export ChatGPT',extensions:['zip','json']}],title:'ChatGPT · ZIP / JSON'});
    if (selection.canceled) return null;
    engine.selected = selection.filePaths[0];
    return engine.selected;
  });
  ipcMain.handle('open', async (event,file)=>{
    trusted(event);
    const normalized = path.normalize(file);
    return engine.canOpen(normalized) && await shell.openPath(normalized) === '';
  });
  ipcMain.handle('run', (event,request)=>{
    trusted(event);
    return engine.run(request,data=>{
      if (!win.isDestroyed()) win.webContents.send('progress',data);
    });
  });
  ipcMain.on('cancel', event=>{trusted(event);engine.cancel();});
  win.on('close',()=>engine.cancel());
  await win.loadURL(entry);
}
app.on('window-all-closed',()=>app.quit());
app.whenReady().then(start).catch(()=>{
  dialog.showErrorBox('AI Psyche','Démarrage impossible. Extrais complètement l’archive dans un dossier local.');
  app.quit();
});

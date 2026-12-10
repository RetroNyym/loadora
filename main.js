const { app, BrowserWindow, Menu, dialog, ipcMain, shell } = require('electron');
const path = require('node:path');
const { isFacebookDestination } = require('./src/facebook-links');

const defaultServer = 'http://127.0.0.1:8000';
let mainWindow;

function getServerUrl(value) {
  const url = new URL(value);
  const loopback = ['127.0.0.1', 'localhost', '[::1]'].includes(url.hostname);
  if ((url.protocol !== 'https:' && !(url.protocol === 'http:' && loopback)) ||
      url.username || url.password || url.pathname !== '/' || url.search || url.hash) {
    throw new Error('Sunucu adresi bir HTTPS kök adresi veya yerel HTTP adresi olmalıdır.');
  }
  return new URL('/app/', url.origin);
}

function createWindow(mode, serverUrl) {
  const oldWindow = mainWindow;
  const local = mode === 'local';
  const window = new BrowserWindow({
    width: 1440,
    height: 900,
    minWidth: 1100,
    minHeight: 700,
    title: 'LOADORA',
    show: false,
    backgroundColor: '#0a0e17',
    webPreferences: {
      ...(local && { preload: path.join(__dirname, 'preload.js') }),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true
    }
  });

  mainWindow = window;
  if (oldWindow && !oldWindow.isDestroyed()) oldWindow.destroy();
  window.on('closed', () => {
    if (mainWindow === window) mainWindow = null;
  });
  if (local) {
    window.on('page-title-updated', event => event.preventDefault());
    window.setTitle('LOADORA · Yerel çalışma alanı');
  }
  window.webContents.setWindowOpenHandler(({ url }) => {
    if (isFacebookDestination(url)) {
      shell.openExternal(url).catch(error => console.error('Could not open Facebook', error.message));
    }
    return { action: 'deny' };
  });
  window.webContents.on('will-navigate', (event, destination) => {
    if (local || destination !== serverUrl.href) event.preventDefault();
  });
  window.webContents.on('will-redirect', event => event.preventDefault());
  if (!local) {
    window.webContents.session.setPermissionRequestHandler((_contents, _permission, reply) => reply(false));
  }

  const loadPage = local ? window.loadFile('index.html') : window.loadURL(serverUrl.href);
  let timeout;
  const deadline = new Promise((_, reject) => {
    timeout = setTimeout(() => reject(new Error('Bağlantı zaman aşımına uğradı.')), 8000);
  });
  return Promise.race([loadPage, deadline]).then(() => {
    if (!window.isDestroyed() && mainWindow === window) window.show();
  }).finally(() => clearTimeout(timeout));
}

async function openShared({ quiet = false } = {}) {
  try {
    const serverUrl = getServerUrl(process.env.LOADORA_SERVER_URL || defaultServer);
    await createWindow('shared', serverUrl);
  } catch (error) {
    if (!quiet) dialog.showErrorBox('LOADORA sunucusuna bağlanılamadı', error.message);
    await openLocal();
  }
}

async function openLocal() {
  try {
    await createWindow('local');
  } catch (error) {
    dialog.showErrorBox('LOADORA açılamadı', error.message);
    app.quit();
  }
}

function startWindow() {
  return openShared({ quiet: !process.env.LOADORA_SERVER_URL });
}

app.whenReady().then(() => {
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    {
      label: 'LOADORA',
      submenu: [
        { label: 'Ortak sunucuya bağlan', click: () => openShared() },
        { label: 'Yerel çalışma alanını aç', click: () => openLocal() },
        { type: 'separator' },
        { label: 'Çıkış', role: 'quit' }
      ]
    }
  ]));
  return startWindow();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) startWindow();
});

ipcMain.handle('get-app-version', () => app.getVersion());

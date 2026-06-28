const { app, BrowserWindow, ipcMain, dialog, protocol, shell, net: electronNet } = require('electron');
const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');
const { spawn } = require('child_process');
const net = require('net');
const { createTray } = require('./tray');
const { initAutoUpdater } = require('./updater');

let mainWindow = null;
let engineProcess = null;
let enginePort = 17432;

// Register privileged scheme for app:// protocol to support Puter.js in production without file:// restrictions
protocol.registerSchemesAsPrivileged([
  {
    scheme: 'app',
    privileges: {
      standard: true,
      secure: true,
      supportFetchAPI: true,
      corsEnabled: true,
      stream: true
    }
  }
]);

function findFreePort(startPort) {
  return new Promise((resolve) => {
    const server = net.createServer();
    server.listen(startPort, '127.0.0.1', () => {
      const port = server.address().port;
      server.close(() => resolve(port));
    });
    server.on('error', () => {
      resolve(findFreePort(startPort + 1));
    });
  });
}

async function waitForEngine(port, maxMs = 30000) {
  const start = Date.now();
  const healthUrl = `http://127.0.0.1:${port}/api/health`;
  while (Date.now() - start < maxMs) {
    try {
      const res = await fetch(healthUrl);
      if (res.ok) {
        console.log(`[Electron] Engine ready on port ${port}`);
        return true;
      }
    } catch (err) {
      // Waiting for backend to bind
    }
    await new Promise(r => setTimeout(r, 300));
  }
  throw new Error(`Engine failed to start on port ${port} within ${maxMs}ms`);
}

async function spawnPythonEngine() {
  enginePort = await findFreePort(17432);
  console.log(`[Electron] Selected port ${enginePort} for Python engine.`);

  const enginePath = app.isPackaged
    ? path.join(process.resourcesPath, 'engine', 'engine.exe')
    : 'python';

  const engineArgs = app.isPackaged
    ? ['--port', enginePort.toString()]
    : [path.join(__dirname, '../python_engine/main.py'), '--port', enginePort.toString()];

  console.log(`[Electron] Spawning process: ${enginePath} ${engineArgs.join(' ')}`);
  
  if (app.isPackaged && !fs.existsSync(enginePath)) {
    throw new Error(`Python engine executable not found at: ${enginePath}`);
  }

  engineProcess = spawn(enginePath, engineArgs, {
    stdio: 'pipe',
    windowsHide: true
  });

  engineProcess.stdout.on('data', (data) => {
    console.log(`[Python Stdout]: ${data.toString().trim()}`);
  });

  engineProcess.stderr.on('data', (data) => {
    console.error(`[Python Stderr]: ${data.toString().trim()}`);
  });

  await waitForEngine(enginePort);
}

function createWindow() {
  const iconPath = path.join(__dirname, '../assets/icon.ico');
  const hasIcon = fs.existsSync(iconPath);

  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 1024,
    minHeight: 700,
    backgroundColor: '#0D1B2A',
    title: 'Nexus Dataset Reports',
    icon: hasIcon ? iconPath : undefined,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: false,
      webSecurity: false,
      allowRunningInsecureContent: true
    }
  });

  mainWindow.setMenu(null);

  const isDev = !app.isPackaged;
  if (isDev) {
    mainWindow.loadURL('http://localhost:5173');
    mainWindow.webContents.openDevTools({ mode: 'detach' });
  } else {
    mainWindow.loadURL('app://nexus/index.html');
  }

  // Create System Tray
  createTray(mainWindow);
}

ipcMain.handle('get-engine-port', () => enginePort);
ipcMain.handle('show-save-dialog', async (event, options) => {
  if (!mainWindow) return { canceled: true };
  return await dialog.showSaveDialog(mainWindow, options);
});
ipcMain.handle('open-file', async (event, filePath) => {
  if (filePath && fs.existsSync(filePath)) {
    await shell.openPath(filePath);
    return true;
  }
  return false;
});
ipcMain.handle('open-folder', async (event, filePath) => {
  if (filePath && fs.existsSync(filePath)) {
    shell.showItemInFolder(filePath);
    return true;
  }
  return false;
});

app.whenReady().then(async () => {
  try {
    // Setup app:// protocol handler
    protocol.handle('app', (request) => {
      const reqUrl = new URL(request.url);
      let relativePath = reqUrl.pathname;
      if (relativePath === '/' || !relativePath) {
        relativePath = '/index.html';
      }
      let targetPath = path.join(__dirname, '../renderer/dist', relativePath);
      if (!fs.existsSync(targetPath) || fs.statSync(targetPath).isDirectory()) {
        targetPath = path.join(__dirname, '../renderer/dist/index.html');
      }
      return electronNet.fetch(pathToFileURL(targetPath).toString());
    });

    await spawnPythonEngine();
    createWindow();
    if (app.isPackaged) {
      initAutoUpdater();
    }
  } catch (err) {
    console.error('[Electron] Startup Error:', err);
    dialog.showErrorBox('Nexus Dataset Reports Startup Error', err.message || String(err));
    app.quit();
  }
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});

app.on('before-quit', () => {
  if (engineProcess) {
    console.log('[Electron] Terminating Python engine process...');
    try {
      fetch(`http://127.0.0.1:${enginePort}/api/shutdown`, { method: 'POST' }).catch(() => {});
      engineProcess.kill();
    } catch (err) {
      // Ignore cleanup errors on exit
    }
  }
});

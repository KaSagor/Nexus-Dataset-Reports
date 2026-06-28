const { Tray, Menu, app } = require('electron');
const path = require('path');
const fs = require('fs');

let tray = null;

function createTray(mainWindow) {
  try {
    const iconPath = path.join(__dirname, '../assets/icon.ico');
    if (!fs.existsSync(iconPath)) {
      console.warn('[Tray] Icon not found at:', iconPath);
      return null;
    }
    tray = new Tray(iconPath);

    const contextMenu = Menu.buildFromTemplate([
      {
        label: 'Show Nexus Dataset Reports',
        click: () => {
          if (mainWindow) {
            if (mainWindow.isMinimized()) mainWindow.restore();
            mainWindow.show();
            mainWindow.focus();
          }
        }
      },
      {
        label: 'New Upload',
        click: () => {
          if (mainWindow) {
            mainWindow.show();
            mainWindow.webContents.send('navigate', '/upload');
          }
        }
      },
      { type: 'separator' },
      {
        label: 'Quit Nexus Dataset Reports',
        click: () => {
          app.quit();
        }
      }
    ]);

    tray.setToolTip('Nexus Dataset Reports');
    tray.setContextMenu(contextMenu);

    tray.on('double-click', () => {
      if (mainWindow) {
        mainWindow.show();
        mainWindow.focus();
      }
    });

    return tray;
  } catch (err) {
    console.error('[Tray] Failed to create tray:', err);
    return null;
  }
}

module.exports = { createTray };

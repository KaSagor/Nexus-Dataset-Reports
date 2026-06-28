const { autoUpdater } = require('electron-updater');
const { dialog } = require('electron');

function initAutoUpdater() {
  autoUpdater.autoDownload = false;

  autoUpdater.on('update-available', (info) => {
    dialog.showMessageBox({
      type: 'info',
      title: 'Nexus Dataset Reports Update Available',
      message: `A new version (v${info.version}) of Nexus Dataset Reports is available. Would you like to download it now?`,
      buttons: ['Download Update', 'Remind Me Later'],
      defaultId: 0,
      cancelId: 1
    }).then(({ response }) => {
      if (response === 0) {
        autoUpdater.downloadUpdate();
      }
    });
  });

  autoUpdater.on('update-downloaded', () => {
    dialog.showMessageBox({
      type: 'info',
      title: 'Update Ready',
      message: 'The update has been downloaded. Restart Nexus Dataset Reports now to apply updates?',
      buttons: ['Restart & Install', 'Later'],
      defaultId: 0
    }).then(({ response }) => {
      if (response === 0) {
        autoUpdater.quitAndInstall();
      }
    });
  });

  autoUpdater.on('error', (err) => {
    console.error('[AutoUpdater] Error checking updates:', err);
  });

  autoUpdater.checkForUpdatesAndNotify().catch((err) => {
    console.log('[AutoUpdater] Update check skipped or failed silently:', err.message);
  });
}

module.exports = { initAutoUpdater };

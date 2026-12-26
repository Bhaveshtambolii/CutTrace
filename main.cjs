const { app, BrowserWindow, session } = require('electron');
const path = require('node:path');

function openReview() {
  const window = new BrowserWindow({
    width: 1150, height: 910, minWidth: 520, minHeight: 580,
    webPreferences: { nodeIntegration: false, contextIsolation: true, sandbox: true }
  });
  window.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  window.webContents.on('will-navigate', event => event.preventDefault());
  window.loadFile(path.join(__dirname, 'index.html'));
}
app.whenReady().then(() => {
  session.defaultSession.setPermissionRequestHandler((_wc, _permission, done) => done(false));
  openReview();
  app.on('activate', () => { if (!BrowserWindow.getAllWindows().length) openReview(); });
});
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });

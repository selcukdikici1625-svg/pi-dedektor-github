// PI Dedektör — Windows masaüstü programı (Electron)
const { app, BrowserWindow, Menu } = require('electron');
const path = require('path');

function createWindow() {
  const win = new BrowserWindow({
    width: 1280, height: 860, minWidth: 420, backgroundColor: '#0f1418',
    title: 'PI Dedektör',
    webPreferences: { contextIsolation: true, sandbox: true }
  });
  Menu.setApplicationMenu(null);

  // Web Bluetooth: "PI-Dedektor" adlı ilk cihazı otomatik seç (15 sn içinde)
  let pending = null, timer = null;
  win.webContents.on('select-bluetooth-device', (event, devices, callback) => {
    event.preventDefault();
    if (!pending) {
      pending = callback;
      timer = setTimeout(() => { if (pending) { pending(''); pending = null; } }, 15000);
    }
    const dev = devices.find(d => (d.deviceName || '').startsWith('PI-Dedektor'));
    if (dev && pending) { clearTimeout(timer); pending(dev.deviceId); pending = null; }
  });

  win.loadFile(path.join(__dirname, 'app', 'dedektor_app.html'));
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => app.quit());

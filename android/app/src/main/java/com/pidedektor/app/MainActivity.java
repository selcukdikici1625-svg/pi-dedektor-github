package com.pidedektor.app;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.content.Context;
import android.content.pm.PackageManager;
import android.location.*;
import android.net.*;
import android.os.*;
import android.view.WindowManager;
import android.webkit.*;
import org.json.JSONObject;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * PI Dedektör — Android uygulaması.
 * Arayüz assets/dedektor_app.html dosyasıdır (Windows programı ile aynı).
 * Bu sınıf ona üç şey sağlar:
 *   1) Bluetooth LE köprüsü (Nordic UART)  -> window.onBridgeData / onBridgeStatus
 *   2) Wi-Fi: internetsiz "PI-Dedektor" ağına trafiği zorla bağlama
 *   3) Telefon GPS'i (cihazda GPS kilidi yoksa yedek) -> window.onPhoneLocation
 */
public class MainActivity extends Activity {
    static final UUID NUS = UUID.fromString("6e400001-b5a3-f393-e0a9-e50e24dcca9e");
    static final UUID NUS_RX = UUID.fromString("6e400002-b5a3-f393-e0a9-e50e24dcca9e");
    static final UUID NUS_TX = UUID.fromString("6e400003-b5a3-f393-e0a9-e50e24dcca9e");
    static final UUID CCCD = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");

    WebView web;
    final Handler ui = new Handler(Looper.getMainLooper());
    BluetoothGatt gatt;
    BluetoothGattCharacteristic rxChar;
    BluetoothLeScanner scanner;
    ScanCallback scanCb;
    final StringBuilder buf = new StringBuilder();

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        web.setWebChromeClient(new WebChromeClient());
        web.addJavascriptInterface(new Bridge(), "AndroidBridge");
        web.loadUrl("file:///android_asset/dedektor_app.html");
        // Android 15+ uygulamayı kenardan kenara çizer: durum çubuğu ve gezinme çubuğu kadar boşluk bırak
        android.widget.FrameLayout root = new android.widget.FrameLayout(this);
        root.setBackgroundColor(0xFF0F1418);
        root.addView(web);
        if (Build.VERSION.SDK_INT >= 30) {
            root.setOnApplyWindowInsetsListener((v, ins) -> {
                android.graphics.Insets i = ins.getInsets(android.view.WindowInsets.Type.systemBars()
                        | android.view.WindowInsets.Type.displayCutout());
                v.setPadding(i.left, i.top, i.right, i.bottom);
                return android.view.WindowInsets.CONSUMED;
            });
        }
        setContentView(root);
        askPermissions();
        bindWifi();
    }

    // ---------------------------------------------------------------- İzinler
    void askPermissions() {
        List<String> p = new ArrayList<>();
        p.add(Manifest.permission.ACCESS_FINE_LOCATION);
        p.add(Manifest.permission.ACCESS_COARSE_LOCATION);
        if (Build.VERSION.SDK_INT >= 31) {
            p.add(Manifest.permission.BLUETOOTH_SCAN);
            p.add(Manifest.permission.BLUETOOTH_CONNECT);
        }
        requestPermissions(p.toArray(new String[0]), 1);
    }
    boolean has(String perm) { return checkSelfPermission(perm) == PackageManager.PERMISSION_GRANTED; }

    @Override public void onRequestPermissionsResult(int c, String[] p, int[] r) { startPhoneGps(); }

    // ---------------------------------------------------------------- Wi-Fi
    // "PI-Dedektor" ağında internet olmadığı için Android trafiği mobil veriye
    // yönlendirebilir. Uygulamanın trafiğini Wi-Fi ağına bağlıyoruz.
    void bindWifi() {
        ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
        NetworkRequest req = new NetworkRequest.Builder().addTransportType(NetworkCapabilities.TRANSPORT_WIFI).build();
        cm.registerNetworkCallback(req, new ConnectivityManager.NetworkCallback() {
            @Override public void onAvailable(Network n) { cm.bindProcessToNetwork(n); }
            @Override public void onLost(Network n) { cm.bindProcessToNetwork(null); }
        });
    }

    // ---------------------------------------------------------------- Telefon GPS
    @SuppressLint("MissingPermission")
    void startPhoneGps() {
        if (!has(Manifest.permission.ACCESS_FINE_LOCATION)) return;
        LocationManager lm = (LocationManager) getSystemService(Context.LOCATION_SERVICE);
        try {
            lm.requestLocationUpdates(LocationManager.GPS_PROVIDER, 500, 0, loc ->
                js("window.onPhoneLocation&&onPhoneLocation(" + loc.getLatitude() + "," + loc.getLongitude() + "," + loc.getAccuracy() + ")"));
        } catch (Exception ignored) {}
    }

    // ---------------------------------------------------------------- JS yardımcıları
    void js(String code) { ui.post(() -> web.evaluateJavascript(code, null)); }
    void status(String t, boolean on) { js("onBridgeStatus(" + JSONObject.quote(t) + "," + on + ")"); }

    // ---------------------------------------------------------------- Bluetooth LE
    @SuppressLint("MissingPermission")
    void bleConnect() {
        if (Build.VERSION.SDK_INT >= 31 && !has(Manifest.permission.BLUETOOTH_SCAN)) { askPermissions(); status("Bluetooth izni gerekli", false); return; }
        BluetoothAdapter ad = ((BluetoothManager) getSystemService(BLUETOOTH_SERVICE)).getAdapter();
        if (ad == null || !ad.isEnabled()) { status("Bluetooth kapalı — açıp tekrar deneyin (hata)", false); return; }
        scanner = ad.getBluetoothLeScanner();
        scanCb = new ScanCallback() {
            @Override public void onScanResult(int type, ScanResult r) {
                String n = r.getDevice().getName();
                if (n == null && r.getScanRecord() != null) n = r.getScanRecord().getDeviceName();
                if (n != null && n.startsWith("PI-Dedektor")) {
                    stopScan();
                    status("Bağlanıyor…", false);
                    gatt = r.getDevice().connectGatt(MainActivity.this, false, gattCb, BluetoothDevice.TRANSPORT_LE);
                }
            }
        };
        scanner.startScan(null, new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build(), scanCb);
        ui.postDelayed(() -> { if (scanCb != null) { stopScan(); status("Cihaz bulunamadı", false); } }, 15000);
    }

    @SuppressLint("MissingPermission")
    void stopScan() { if (scanner != null && scanCb != null) { try { scanner.stopScan(scanCb); } catch (Exception ignored) {} } scanCb = null; }

    @SuppressLint("MissingPermission")
    void bleDisconnect() { stopScan(); if (gatt != null) { gatt.disconnect(); gatt.close(); gatt = null; } rxChar = null; }

    final BluetoothGattCallback gattCb = new BluetoothGattCallback() {
        @SuppressLint("MissingPermission")
        @Override public void onConnectionStateChange(BluetoothGatt g, int st, int ns) {
            if (ns == BluetoothProfile.STATE_CONNECTED) { g.requestMtu(247); }
            else if (ns == BluetoothProfile.STATE_DISCONNECTED) { status("Bağlantı kesildi", false); g.close(); if (gatt == g) gatt = null; }
        }
        @SuppressLint("MissingPermission")
        @Override public void onMtuChanged(BluetoothGatt g, int mtu, int st) { g.discoverServices(); }

        @SuppressLint("MissingPermission")
        @Override public void onServicesDiscovered(BluetoothGatt g, int st) {
            BluetoothGattService s = g.getService(NUS);
            if (s == null) { status("NUS servisi yok (hata)", false); return; }
            rxChar = s.getCharacteristic(NUS_RX);
            BluetoothGattCharacteristic tx = s.getCharacteristic(NUS_TX);
            g.setCharacteristicNotification(tx, true);
            BluetoothGattDescriptor d = tx.getDescriptor(CCCD);
            if (Build.VERSION.SDK_INT >= 33) g.writeDescriptor(d, BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE);
            else { d.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE); g.writeDescriptor(d); }
            status("Bluetooth", true);
        }
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic c, byte[] v) { onData(v); }
        @SuppressWarnings("deprecation")
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic c) {
            if (Build.VERSION.SDK_INT < 33) onData(c.getValue());
        }
    };

    void onData(byte[] v) {
        synchronized (buf) {
            buf.append(new String(v, StandardCharsets.UTF_8));
            int i;
            while ((i = buf.indexOf("\n")) >= 0) {
                String line = buf.substring(0, i);
                buf.delete(0, i + 1);
                js("onBridgeData(" + JSONObject.quote(line) + ")");
            }
            if (buf.length() > 4000) buf.setLength(0);
        }
    }

    @SuppressLint("MissingPermission")
    void bleSend(String cmd) {
        BluetoothGatt g = gatt; BluetoothGattCharacteristic c = rxChar;
        if (g == null || c == null) return;
        byte[] data = (cmd + "\n").getBytes(StandardCharsets.UTF_8);
        if (Build.VERSION.SDK_INT >= 33) g.writeCharacteristic(c, data, BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT);
        else { c.setValue(data); g.writeCharacteristic(c); }
    }

    // ---------------------------------------------------------------- JS arayüzü
    public class Bridge {
        @JavascriptInterface public void bleConnect() { ui.post(MainActivity.this::bleConnect); }
        @JavascriptInterface public void bleDisconnect() { ui.post(MainActivity.this::bleDisconnect); }
        @JavascriptInterface public void bleSend(String c) { ui.post(() -> MainActivity.this.bleSend(c)); }
    }

    @Override protected void onDestroy() { bleDisconnect(); super.onDestroy(); }
}

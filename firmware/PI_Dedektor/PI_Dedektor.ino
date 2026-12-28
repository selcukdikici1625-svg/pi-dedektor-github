/*
  PI_Dedektor.ino — ESP32 tabanlı Pulse Induction (PI) metal dedektör
  -------------------------------------------------------------------
  Kart      : ESP32 DevKit V1 (ESP32-WROOM-32)  — Arduino ESP32 çekirdeği 3.x
  ADC       : ADS1115 (16 bit, I2C 0x48)  — yoksa ESP32 dahili ADC'ye düşer
  Bağlantı  : Bluetooth LE (Nordic UART servisi) + Wi-Fi erişim noktası (http://192.168.4.1)
  GPS       : NEO-6M / NEO-M8N (UART2, 9600 baud, NMEA GGA)
  Bobin     : Bobin soketindeki kimlik direncinden otomatik tanıma (8 profil)

  Çekirdek 1 : darbe zamanlama görevi (µs hassasiyetinde, doğrudan register)
  Çekirdek 0 : ölçüm, sinyal işleme, GPS, BLE, Web sunucu

  Dış kütüphane GEREKMEZ (yalnızca ESP32 çekirdeğiyle gelenler).
*/
#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>
#include <Preferences.h>
#include "soc/gpio_reg.h"
#include "app_html.h"

// ------------------------------------------------------------------ Pinler
#define PIN_TX        25   // TC4420 girişi -> MOSFET kapısı
#define PIN_SMAIN     26   // CD4066 anahtar A: hedef örnekleme kapısı
#define PIN_SREF      27   // CD4066 anahtar B: geç (referans) örnekleme kapısı
#define PIN_COILID    34   // Bobin kimlik direnci (10k pull-up ile bölücü)
#define PIN_BAT       35   // Akü bölücü 100k / 22k
#define PIN_AIN_MAIN  36   // ADS1115 yoksa: ana entegratör çıkışı
#define PIN_AIN_REF   39   // ADS1115 yoksa: referans entegratör çıkışı
#define PIN_BUZ       18   // Buzzer / kulaklık sürücü
#define PIN_LED        2
#define PIN_BTN_ZERO  32   // Kısa bas: sıfırla, uzun bas (>1,5 s): zemin dengesi
#define PIN_BTN_MODE  33   // Hassasiyet +1 (10'dan sonra 1'e döner)
#define GPS_RX        16
#define GPS_TX        17
#define ADS_ADDR    0x48
// Hedef sinyali ters yönde görünürse (metal yaklaşınca değer düşüyorsa) -1 yapın
#define SIGNAL_POLARITY 1

// ------------------------------------------------------------------ Bobin profilleri
struct CoilProfile {
  const char* name;
  float    idOhm;     // bobin soketindeki kimlik direnci
  uint16_t pulseUs;   // TX darbe genişliği
  uint16_t periodUs;  // darbe periyodu (1e6/periyot = tekrar frekansı)
  uint16_t delayUs;   // TX kapanışından hedef örneklemeye gecikme
  uint16_t sampleUs;  // örnekleme penceresi
  uint16_t refUs;     // TX kapanışından referans örneklemeye
};
//                       ad       ID(Ω)  darbe periyot gecikme örnek ref
static const CoilProfile COILS[] = {
  {"30 cm", 1000,  80,  1000, 12, 15,  300},
  {"40 cm", 2200,  90,  1000, 14, 20,  300},
  {"50 cm", 3300, 100,  1250, 15, 20,  350},
  {"60 cm", 4700, 110,  1250, 16, 25,  350},
  {"70 cm", 6800, 120,  1667, 18, 25,  400},
  {"1 m",  10000, 150,  2500, 20, 30,  500},
  {"2,5 m",15000, 250,  5000, 30, 40,  800},
  {"5 m",  22000, 300, 10000, 40, 50, 1200},
};
static const int NCOILS = sizeof(COILS) / sizeof(COILS[0]);
static const float ID_PULLUP = 10000.0f;

// ------------------------------------------------------------------ Durum
static portMUX_TYPE pmux = portMUX_INITIALIZER_UNLOCKED;
volatile int   activeCoil = -1;     // -1: bobin yok
volatile int   coilOverride = -1;   // -1: otomatik
volatile bool  pulsing = false;
volatile uint32_t pulseCount = 0;

bool  hasADS = false;
float gbK = 0.0f;           // zemin dengesi katsayısı
float baseline = 0.0f;      // sıfır noktası
int   sens = 5;             // 1..10
float sigOut = 0.0f;        // çıkış sinyali (birim)
float mainMv = 0, refMv = 0, batV = 0;
String status = "baslatiliyor";

enum { ST_RUN, ST_ZERO, ST_GB } procState = ST_RUN;
uint32_t procUntil = 0;
double accA = 0, accB = 0, accAA = 0, accAB = 0, accBB = 0; uint32_t accN = 0;

struct { double lat = NAN, lon = NAN; float hdop = 99, alt = 0; int sats = 0; bool fix = false; } gps;

Preferences prefs;
WebServer web(80);
BLECharacteristic* bleTx = nullptr;
volatile bool bleConnected = false;
volatile bool cmdPending = false; String cmdBuf;

// ------------------------------------------------------------------ Darbe görevi (çekirdek 1)
static inline void IRAM_ATTR waitUntil(uint32_t c) { while ((int32_t)(ESP.getCycleCount() - c) < 0) {} }

void IRAM_ATTR pulseTask(void*) {
  const uint32_t cpu = ESP.getCpuFreqMHz();
  uint32_t next = ESP.getCycleCount();
  uint32_t lastYield = millis();
  for (;;) {
    int ci = activeCoil;
    if (!pulsing || ci < 0) { vTaskDelay(pdMS_TO_TICKS(10)); next = ESP.getCycleCount(); continue; }
    const CoilProfile& p = COILS[ci];
    waitUntil(next);
    uint32_t t0 = ESP.getCycleCount();

    portENTER_CRITICAL(&pmux);
    REG_WRITE(GPIO_OUT_W1TS_REG, 1UL << PIN_TX);
    waitUntil(t0 + p.pulseUs * cpu);
    REG_WRITE(GPIO_OUT_W1TC_REG, 1UL << PIN_TX);
    uint32_t toff = ESP.getCycleCount();
    waitUntil(toff + p.delayUs * cpu);
    REG_WRITE(GPIO_OUT_W1TS_REG, 1UL << PIN_SMAIN);
    waitUntil(toff + (p.delayUs + p.sampleUs) * cpu);
    REG_WRITE(GPIO_OUT_W1TC_REG, 1UL << PIN_SMAIN);
    portEXIT_CRITICAL(&pmux);

    waitUntil(toff + p.refUs * cpu);
    portENTER_CRITICAL(&pmux);
    REG_WRITE(GPIO_OUT_W1TS_REG, 1UL << PIN_SREF);
    waitUntil(toff + (p.refUs + p.sampleUs) * cpu);
    REG_WRITE(GPIO_OUT_W1TC_REG, 1UL << PIN_SREF);
    portEXIT_CRITICAL(&pmux);

    pulseCount++;
    next = t0 + p.periodUs * cpu;
    if (millis() - lastYield >= 20) {           // diğer görevlere nefes
      lastYield = millis();
      vTaskDelay(1);
      next = ESP.getCycleCount();
    }
  }
}

// ------------------------------------------------------------------ ADS1115
bool adsWrite(uint8_t reg, uint16_t v) {
  Wire.beginTransmission(ADS_ADDR); Wire.write(reg); Wire.write(v >> 8); Wire.write(v & 0xFF);
  return Wire.endTransmission() == 0;
}
int16_t adsRead(uint8_t reg) {
  Wire.beginTransmission(ADS_ADDR); Wire.write(reg); Wire.endTransmission(false);
  Wire.requestFrom((uint8_t)ADS_ADDR, (size_t)2);
  int16_t v = (Wire.read() << 8) | Wire.read();
  return v;
}
// Tek uçlu kanal oku, mV döndür (±4,096 V aralık, 860 SPS)
float adsMv(uint8_t ch) {
  uint16_t cfg = 0x8000 | ((0x4 + ch) << 12) | 0x0200 | 0x0100 | 0x00E0 | 0x0003;
  adsWrite(1, cfg);
  uint32_t t = micros();
  while (!(adsRead(1) & 0x8000)) { if (micros() - t > 3000) break; }
  return adsRead(0) * 0.125f;   // 4096 mV / 32768
}

void readChannels(float& a, float& b) {
  if (hasADS) { a = adsMv(0); b = adsMv(1); }
  else { a = analogReadMilliVolts(PIN_AIN_MAIN); b = analogReadMilliVolts(PIN_AIN_REF); }
}

// ------------------------------------------------------------------ Bobin tanıma
int detectCoil() {
  uint32_t s = 0; for (int i = 0; i < 16; i++) s += analogReadMilliVolts(PIN_COILID);
  float mv = s / 16.0f;
  if (mv > 3000) return -1;                         // soket boş / kopuk bobin
  int best = -1; float bestErr = 1e9;
  for (int i = 0; i < NCOILS; i++) {
    float ex = 3300.0f * COILS[i].idOhm / (ID_PULLUP + COILS[i].idOhm);
    float err = fabsf(mv - ex) / ex;
    if (err < bestErr) { bestErr = err; best = i; }
  }
  return bestErr < 0.12f ? best : -2;               // -2: tanınmayan direnç
}

void loadCoilSettings(int ci) {
  char key[8]; snprintf(key, sizeof key, "gb%d", ci);
  gbK = prefs.getFloat(key, 0.0f);
}

void setCoil(int ci) {
  pulsing = false; vTaskDelay(pdMS_TO_TICKS(20));
  activeCoil = ci;
  if (ci >= 0) {
    loadCoilSettings(ci);
    pulsing = true;
    vTaskDelay(pdMS_TO_TICKS(300));                 // entegratörler otursun
    procState = ST_ZERO; procUntil = millis() + 500; accA = accN = 0;
    status = String("bobin ") + COILS[ci].name;
  } else status = (ci == -2) ? "bobin taninmadi" : "bobin yok";
}

// ------------------------------------------------------------------ GPS (NMEA)
double nmeaDeg(const char* v, const char* h) {
  if (!*v) return NAN;
  double raw = atof(v); int d = (int)(raw / 100); double deg = d + (raw - d * 100) / 60.0;
  return (*h == 'S' || *h == 'W') ? -deg : deg;
}
void parseNMEA(char* line) {
  char* star = strchr(line, '*'); if (!star || line[0] != '$') return;
  uint8_t cs = 0; for (char* p = line + 1; p < star; p++) cs ^= *p;
  if ((uint8_t)strtol(star + 1, nullptr, 16) != cs) return;
  *star = 0;
  char* f[20]; int n = 0; char* p = line; f[n++] = p;
  while (*p && n < 20) { if (*p == ',') { *p = 0; f[n++] = p + 1; } p++; }
  if (strlen(f[0]) < 6) return;
  if (!strcmp(f[0] + 3, "GGA") && n >= 10) {
    int q = atoi(f[6]);
    gps.fix = q > 0; gps.sats = atoi(f[7]);
    if (q > 0) { gps.lat = nmeaDeg(f[2], f[3]); gps.lon = nmeaDeg(f[4], f[5]); gps.hdop = atof(f[8]); gps.alt = atof(f[9]); }
  }
}
void pollGPS() {
  static char buf[100]; static int len = 0;
  while (Serial2.available()) {
    char c = Serial2.read();
    if (c == '\n' || c == '\r') { if (len) { buf[len] = 0; parseNMEA(buf); len = 0; } }
    else if (len < (int)sizeof(buf) - 1) buf[len++] = c;
    else len = 0;
  }
}

// ------------------------------------------------------------------ Komutlar
void handleCommand(String c) {
  c.trim();
  if (c == "zero") { procState = ST_ZERO; procUntil = millis() + 500; accA = accN = 0; status = "sifirlaniyor"; }
  else if (c == "gb") { procState = ST_GB; procUntil = millis() + 3000; accA = accB = accAA = accAB = accBB = 0; accN = 0; status = "zemin dengesi: bobini salla"; }
  else if (c.startsWith("sens=")) { sens = constrain(c.substring(5).toInt(), 1, 10); prefs.putInt("sens", sens); }
  else if (c.startsWith("coil=")) {
    String v = c.substring(5);
    coilOverride = (v == "auto") ? -1 : constrain(v.toInt(), 0, NCOILS - 1);
    setCoil(coilOverride >= 0 ? coilOverride : detectCoil());
  }
}

// ------------------------------------------------------------------ JSON
int buildJson(char* out, size_t n) {
  int ci = activeCoil;
  char la[16] = "null", lo[16] = "null";
  if (gps.fix && !isnan(gps.lat)) { snprintf(la, sizeof la, "%.7f", gps.lat); snprintf(lo, sizeof lo, "%.7f", gps.lon); }
  return snprintf(out, n,
    "{\"t\":%lu,\"s\":%.1f,\"m\":%.1f,\"r\":%.1f,\"c\":\"%s\",\"ci\":%d,\"b\":%.2f,\"f\":%d,\"n\":%d,\"h\":%.1f,\"la\":%s,\"lo\":%s,\"k\":%.4f,\"z\":%d,\"st\":\"%s\"}\n",
    (unsigned long)millis(), sigOut, mainMv, refMv, ci >= 0 ? COILS[ci].name : "-", ci, batV,
    gps.fix ? 1 : 0, gps.sats, gps.hdop, la, lo, gbK, sens, status.c_str());
}

// ------------------------------------------------------------------ BLE (Nordic UART)
#define NUS_SVC "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"
#define NUS_RX  "6E400002-B5A3-F393-E0A9-E50E24DCCA9E"
#define NUS_TX  "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"
class SrvCb : public BLEServerCallbacks {
  void onConnect(BLEServer*) override { bleConnected = true; }
  void onDisconnect(BLEServer* s) override { bleConnected = false; s->getAdvertising()->start(); }
};
class RxCb : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* c) override {
    auto v = c->getValue(); String s = String(v.c_str());
    if (!cmdPending) { cmdBuf = s; cmdPending = true; }
  }
};
void setupBLE() {
  BLEDevice::init("PI-Dedektor");
  BLEServer* srv = BLEDevice::createServer(); srv->setCallbacks(new SrvCb());
  BLEService* svc = srv->createService(NUS_SVC);
  bleTx = svc->createCharacteristic(NUS_TX, BLECharacteristic::PROPERTY_NOTIFY);
  bleTx->addDescriptor(new BLE2902());
  BLECharacteristic* rx = svc->createCharacteristic(NUS_RX, BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
  rx->setCallbacks(new RxCb());
  svc->start();
  BLEAdvertising* adv = BLEDevice::getAdvertising(); adv->addServiceUUID(NUS_SVC); adv->setScanResponse(true); adv->start();
}
void bleSend(const char* s, int len) {
  for (int i = 0; i < len; i += 20) {               // MTU 23 ile güvenli parçalar
    int n = min(20, len - i);
    bleTx->setValue((uint8_t*)s + i, n); bleTx->notify();
    delay(3);
  }
}

// ------------------------------------------------------------------ Web
void setupWeb() {
  WiFi.mode(WIFI_AP);
  WiFi.softAP("PI-Dedektor", "12345678");
  web.on("/", []() { web.send_P(200, "text/html; charset=utf-8", APP_HTML); });
  web.on("/data", []() {
    char j[320]; buildJson(j, sizeof j);
    web.sendHeader("Access-Control-Allow-Origin", "*"); web.sendHeader("Cache-Control", "no-store");
    web.send(200, "application/json", j);
  });
  web.on("/cmd", []() {
    web.sendHeader("Access-Control-Allow-Origin", "*");
    if (web.hasArg("c")) handleCommand(web.arg("c"));
    web.send(200, "text/plain", "ok");
  });
  web.begin();
}

// ------------------------------------------------------------------ Ses
void buzzer(float s) {
  static uint32_t lastF = 0;
  uint32_t f = (s < 8) ? 0 : (uint32_t)min(1800.0f, 250 + s * 12);
  if ((f == 0) != (lastF == 0) || abs((int)f - (int)lastF) > 20) { ledcWriteTone(PIN_BUZ, f); lastF = f; }
}

// ------------------------------------------------------------------ Sinyal işleme
void processSample(float a, float b) {
  mainMv = mainMv * 0.8f + a * 0.2f; refMv = refMv * 0.8f + b * 0.2f;
  float x = a - gbK * b;
  uint32_t now = millis();
  if (procState == ST_ZERO) {
    accA += x; accN++;
    if ((int32_t)(now - procUntil) >= 0 && accN) { baseline = accA / accN; procState = ST_RUN; status = "hazir"; }
    sigOut = 0; return;
  }
  if (procState == ST_GB) {
    accA += a; accB += b; accAA += a * a; accAB += a * b; accBB += b * b; accN++;
    if ((int32_t)(now - procUntil) >= 0 && accN > 50) {
      double ma = accA / accN, mb = accB / accN;
      double cov = accAB / accN - ma * mb, vb = accBB / accN - mb * mb;
      if (vb > 1e-3) gbK = constrain((float)(cov / vb), 0.0f, 5.0f);
      if (activeCoil >= 0) { char key[8]; snprintf(key, sizeof key, "gb%d", activeCoil); prefs.putFloat(key, gbK); }
      procState = ST_ZERO; procUntil = now + 500; accA = 0; accN = 0;
    }
    sigOut = 0; return;
  }
  float d = x - baseline;
  if (fabsf(d) < 2.0f) baseline += d * 0.0005f;    // yavaş otomatik ayar (sürüklenme)
  float gain = 4.0f * powf(1.5f, sens - 5);         // mV -> birim
  float s = d * gain * SIGNAL_POLARITY;
  sigOut = sigOut * 0.7f + s * 0.3f;
}

// ------------------------------------------------------------------ Ana görev (çekirdek 0)
void mainTask(void*) {
  char json[320];
  uint32_t tJson = 0, tBle = 0, tCoil = 0, tBat = 0, btnDown = 0;
  bool btnWas = false, modeWas = false;
  for (;;) {
    if (activeCoil >= 0 && pulsing) { float a, b; readChannels(a, b); processSample(a, b); }
    else { sigOut = 0; vTaskDelay(pdMS_TO_TICKS(5)); }
    buzzer(sigOut);
    pollGPS();
    web.handleClient();
    if (cmdPending) { String c = cmdBuf; cmdPending = false; handleCommand(c); }
    uint32_t now = millis();

    // Tuşlar
    bool z = digitalRead(PIN_BTN_ZERO) == LOW;
    if (z && !btnWas) btnDown = now;
    if (!z && btnWas) handleCommand((now - btnDown > 1500) ? "gb" : "zero");
    btnWas = z;
    bool m = digitalRead(PIN_BTN_MODE) == LOW;
    if (m && !modeWas) { sens = sens % 10 + 1; prefs.putInt("sens", sens); }
    modeWas = m;

    // Bobin denetimi (otomatik)
    if (now - tCoil > 1000) {
      tCoil = now;
      if (coilOverride < 0) { int c = detectCoil(); if (c != activeCoil) setCoil(c); }
    }
    if (now - tBat > 2000) {
      tBat = now; batV = analogReadMilliVolts(PIN_BAT) * (122.0f / 22.0f) / 1000.0f;
      if (batV > 5 && batV < 10.5f) status = "aku zayif";
    }
    if (now - tBle > 100 && bleConnected) { tBle = now; int n = buildJson(json, sizeof json); bleSend(json, n); }
    if (now - tJson > 1000) { tJson = now; digitalWrite(PIN_LED, gps.fix ? !digitalRead(PIN_LED) : HIGH);
      Serial.printf("coil=%d s=%.1f main=%.1f ref=%.1f k=%.3f pps=%lu gps=%d/%d\n", activeCoil, sigOut, mainMv, refMv, gbK, (unsigned long)pulseCount, gps.fix, gps.sats); pulseCount = 0; }
    vTaskDelay(1);
  }
}

// ------------------------------------------------------------------ Kurulum
void setup() {
  Serial.begin(115200);
  pinMode(PIN_TX, OUTPUT); digitalWrite(PIN_TX, LOW);       // MOSFET KAPALI başla
  pinMode(PIN_SMAIN, OUTPUT); digitalWrite(PIN_SMAIN, LOW);
  pinMode(PIN_SREF, OUTPUT); digitalWrite(PIN_SREF, LOW);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP); pinMode(PIN_BTN_MODE, INPUT_PULLUP);
  analogSetAttenuation(ADC_11db);
  ledcAttach(PIN_BUZ, 2000, 8); ledcWriteTone(PIN_BUZ, 0);

  Wire.begin(21, 22, 400000);
  Wire.beginTransmission(ADS_ADDR); hasADS = (Wire.endTransmission() == 0);
  Serial.printf("ADS1115: %s\n", hasADS ? "var" : "YOK (dahili ADC)");

  Serial2.begin(9600, SERIAL_8N1, GPS_RX, GPS_TX);
  prefs.begin("pidet", false);
  sens = prefs.getInt("sens", 5);

  setupWeb();
  setupBLE();

  xTaskCreatePinnedToCore(pulseTask, "pulse", 4096, nullptr, configMAX_PRIORITIES - 2, nullptr, 1);
  setCoil(detectCoil());
  xTaskCreatePinnedToCore(mainTask, "main", 8192, nullptr, 3, nullptr, 0);
}

void loop() { vTaskDelay(pdMS_TO_TICKS(1000)); }

# PI Dedektör — ESP32 Pulse Induction

Tam paket: firmware, uygulamalar, devre şeması, malzeme listesi, PCB (KiCad + Gerber + CNC G-code).

```
firmware/PI_Dedektor/PI_Dedektor.ino   ESP32 ana programı
firmware/PI_Dedektor/app_html.h        cihazın içine gömülü uygulama (otomatik üretilir)
app/dedektor_app.html                  ortak arayüz (tarayıcı, Windows ve Android aynı dosyayı kullanır)
windows/                               Windows masaüstü programı (Electron kaynak)
android/                               Android uygulaması (Android Studio projesi)
.github/workflows/android.yml          GitHub'da APK'yı otomatik derler
docs/Devre_Semasi.pdf                  4 sayfalık devre şeması (PNG'leri de var)
docs/Malzeme_Listesi.csv               malzeme listesi
tools/sema.py                          şemayı yeniden üretir
tools/html2header.py                   arayüz değişince app_html.h'yi yeniden üretir
BOBIN.md                               bobin sarım ve üretim tablosu
pcb/                                   KiCad PCB, gerber/, cnc/gcode/ (bkz. pcb/README_PCB.md)
windows/dist/PI-Dedektor-Windows/      hazır Windows programı (PI Dedektor.exe)
```

## Sistem özeti

- **Darbe:** 12 V, IRF9640 P-kanal MOSFET (üst taraf, bobin GND'de), TC4429 kapı sürücüsü. Zamanlama ESP32'nin 1. çekirdeğinde µs hassasiyetinde yapılır.
- **Alıcı:** Bobin → 820 Ω sönüm → 1N4148 kırpıcı çifti → NE5534 ön yükselteç (×100) → DG442 ile iki örnekleme kapısı (hedef + geç referans) → TL072 entegratörler → ADS1115 (A0 = hedef, A1 = referans).
- **Zemin dengesi:** sinyal = hedef − k × referans. k, yazılımda bobinin zeminde sallanmasıyla otomatik hesaplanır ve bobin başına kaydedilir.
- **Bobin tanıma:** Soketteki kimlik direnci GPIO34'teki 10 kΩ pull-up ile okunur. Profil değişince darbe ayarları kendiliğinden değişir. Soket boşsa darbe durur.
- **Bağlantı:** Wi-Fi erişim noktası (`PI-Dedektor` / `12345678`, http://192.168.4.1) ve BLE Nordic UART servisi.
- **GPS:** NEO-6M/M8N modülü, GGA cümlesi. Konum cihazdan gelir; telefonun GPS'i gerekmez.

## ESP32 pin bağlantıları

| GPIO | Bağlantı |
|---|---|
| 25 | TC4429 IN (TX darbesi) |
| 26 | DG442 IN1 (hedef örnekleme) |
| 27 | DG442 IN2 (referans örnekleme) |
| 21 / 22 | ADS1115 SDA / SCL |
| 34 | Bobin kimlik direnci (+10 kΩ → 3,3 V) |
| 35 | Akü bölücü (100 kΩ üst, 22 kΩ alt) |
| 36 / 39 | (ADS1115 yoksa) entegratör çıkışları |
| 16 / 17 | GPS TX / RX |
| 18 | Buzzer (BC547 transistörle) |
| 32 | Tuş: kısa basış sıfırlar, 1,5 saniyeden uzun basış zemin dengesi yapar |
| 33 | Tuş: hassasiyet +1 |
| 2 | Durum LED'i (GPS kilitliyken yanıp söner) |

## Derleme ve yükleme (Arduino IDE)

1. Arduino IDE 2'yi kurun. *Tercihler → Ek kart yöneticisi URL'leri* alanına şunu ekleyin:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. *Kart Yöneticisi*'nden **esp32 by Espressif** paketini kurun (sürüm 3.x).
3. `firmware/PI_Dedektor/PI_Dedektor.ino` dosyasını açın. Kart olarak **ESP32 Dev Module** seçin.
   *Partition Scheme* ayarını **Huge APP (3MB No OTA)** yapın; BLE ve Wi-Fi birlikte büyük yer tutar.
4. **Yükle**'ye basın. Hazır .bin dosyası için *Sketch → Derlenmiş Binary'yi Dışa Aktar* kullanılabilir.
   ESP32 .hex değil .bin kullanır; ESP Flash Download Tool ile 0x10000 adresine yazılır.
5. Dış kütüphane gerekmez.

Uygulamada değişiklik yaparsanız `python tools/html2header.py` komutunu çalıştırıp yeniden derleyin.

## Uygulamanın kullanımı

- **Windows / laptop:** Wi-Fi'den `PI-Dedektor` ağına bağlanın ve tarayıcıda http://192.168.4.1 adresini açın. Uygulama cihazın içinden gelir; kurulum gerekmez.
- **Android, Wi-Fi ile:** Laptoptakiyle aynı adımlar.
- **Android, Bluetooth ile:** `dedektor_app.html` dosyasını telefona kopyalayın, Chrome'da açın ve **Bluetooth** düğmesine basın.
- **Simülasyon:** Donanım olmadan denemek için **Simülasyon** düğmesine basın. 12×12 m bir alanda rastgele 6 hedef gömülür ve tarama ısı haritası oluşur.
- **Dışa aktarma:** CSV ile Excel'e, KML ile Google Earth'e aktarılır. Kaydedilmiş bir CSV geri yüklenebilir.

## İlk çalıştırma güvenliği

- İlk denemede 12 V hattına 1 A sigorta ve seri 2 Ω / 10 W direnç koyun. Darbe zamanlaması osiloskopta doğrulandıktan sonra direnci kaldırın.
- MOSFET drain'inde 400 V'a varan geri tepme gerilimi oluşur. Devre çalışırken bobin uçlarına dokunmayın.
- Firmware açılışta TX pinini LOW yapar; R5 (10 kΩ) sürücü girişini ESP32 açılırken de LOW tutar.

## Windows programı

`PI-Dedektor-Windows.zip` dosyasını açın ve `PI Dedektor.exe`'yi çalıştırın (kurulum gerekmez).
Windows "bilinmeyen yayıncı" uyarısı verirse *Ek bilgi → Yine de çalıştır* seçin; program imzalı değildir.
Bluetooth düğmesi "PI-Dedektor" cihazını 15 saniye içinde kendisi bulur. Wi-Fi için önce "PI-Dedektor" ağına bağlanın.
Kaynaktan yeniden üretmek için: `cd windows && npm install && npm run paket`.

## Android uygulaması (APK)

Proje `android/` klasöründedir. İki yol:
1. **Android Studio:** `android` klasörünü açın, *Build → Build APK(s)*.
2. **Bilgisayarsız, GitHub ile:** Tüm `pi-dedektor` klasörünü yeni bir GitHub deposuna yükleyin.
   *Actions* sekmesinde "Android APK" işi kendiliğinden çalışır. Bitince *Artifacts → PI-Dedektor-APK* içinden APK'yı indirin.
APK'yı telefona kurarken "bilinmeyen kaynaklara izin ver" gerekir.
Uygulama açılışta konum ve Bluetooth izni ister (Android, Bluetooth taraması için konum izni şart koşar).
Cihazın GPS'i kilitlenmemişse telefonun GPS'i yedek olarak kullanılır (arayüzde kapatılabilir).

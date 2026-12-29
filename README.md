# PI Dedektör

**ESP32 tabanlı, açık kaynak Pulse Induction (PI) metal dedektör.**
Bluetooth ve Wi-Fi ile telefona ve bilgisayara bağlanır, GPS ile taranan alanın sinyal haritasını çıkarır.
30 cm'den 5 m'ye kadar sekiz farklı bobini otomatik tanır ve darbe ayarlarını kendisi yapar.

Bu depoda bir dedektörü sıfırdan yapmak için gereken her şey var: devre şeması, malzeme listesi,
baskı devre (fabrika için Gerber + ev tipi CNC için G-code), bobin sarım tablosu, ESP32 yazılımı,
Windows programı ve Android uygulaması.

<p align="center">
  <img src="pcb/kart_ust_yuz.png" width="720" alt="PCB üst yüz">
</p>

---

## Özellikler

| | |
|---|---|
| **Algılama** | Pulse Induction, 12 V darbe, P-kanal MOSFET sürücü, iki kanallı örnekleme (hedef + referans), 16 bit ADC |
| **Zemin dengesi** | Yazılımla otomatik: bobini zeminde 3 saniye sallamak yeterli, bobin başına hafızaya alınır |
| **Bobin tanıma** | Bobin fişindeki kimlik direncinden 8 profil: 30, 40, 50, 60, 70 cm, 1 m, 2,5 m, 5 m |
| **Bağlantı** | Bluetooth LE (Nordic UART) ve Wi-Fi erişim noktası, aynı anda |
| **GPS** | u-blox NEO-M8N alıcısı; cihazda kilit yoksa telefonun GPS'i yedek |
| **Haritalama** | Isı haritası, ızgara boyutu ayarı, CSV ve Google Earth (KML) dışa aktarma |
| **Uygulamalar** | Windows (hazır .exe), Android (APK), herhangi bir tarayıcı (http://192.168.4.1) |
| **Simülasyon** | Donanım olmadan uygulamayı deneme: rastgele gömülü hedefler, gerçekçi sinyal modeli |
| **Derinlik tahmini** | Bobin ve hedef boyutuna göre yaklaşık algılama derinliği tablosu |

<p align="center">
  <img src="docs/simulasyon.png" width="720" alt="Uygulama simülasyon modu">
</p>

---

## Neler yapabilir, neler yapamaz

Bu proje fiziğin izin verdiği kadarını vaat eder.

- PI dedektörde sinyal derinliğin kabaca 6. kuvvetiyle düşer. **1 m bobinle** bir sikke 30–40 cm'de,
  kazan büyüklüğünde bir metal yaklaşık 1,5–2 m'de algılanır. **5 m derinlik** ancak araç büyüklüğünde bir
  kütle ve 2,5–5 m'lik bobinle mümkündür.
- PI tekniği **altını** alüminyum folyo veya kurşundan güvenilir biçimde ayıramaz.
- **Boşluk, mağara, su yatağı ve toprak analizi** manyetik indüksiyonla yapılamaz; bunlar için yer radarı
  (GPR) veya elektrik özdirenç tomografisi (ERT) gerekir.

Uygulamadaki derinlik tablosu bu sınırları gösterir.

---

## Hızlı başlangıç

1. **Uygulamayı deneyin:** `app/dedektor_app.html` dosyasını tarayıcıda açın, **Simülasyon**'a basın.
2. **Parçaları toplayın:** [`docs/Malzeme_Listesi.csv`](docs/Malzeme_Listesi.csv) (65 kalem).
3. **Kartı üretin:**
   - Fabrikada: [`pcb/PI-Dedektor-Gerber.zip`](pcb/PI-Dedektor-Gerber.zip) → JLCPCB / PCBWay, 2 katman, 1,6 mm
   - CNC router ile: [`pcb/cnc/gcode/`](pcb/cnc/gcode) — adımlar [`pcb/README_PCB.md`](pcb/README_PCB.md)
4. **Bobini sarın:** [`BOBIN.md`](BOBIN.md)
5. **Yazılımı yükleyin:** Arduino IDE + esp32 3.x paketi → [`firmware/PI_Dedektor/PI_Dedektor.ino`](firmware/PI_Dedektor/PI_Dedektor.ino)
   (Partition Scheme: *Huge APP*)
6. **Bağlanın:** Wi-Fi `PI-Dedektor` (şifre `12345678`) → http://192.168.4.1, veya Bluetooth ile uygulamadan.

Ayrıntılı kurulum: [`docs/KURULUM.md`](docs/KURULUM.md)

---

## Devre şeması

Dört sayfa: güç · verici ve ön yükselteç · örnekleme ve ADC · ESP32 ve GPS.
Tamamı tek dosyada: [`docs/Devre_Semasi.pdf`](docs/Devre_Semasi.pdf)

<p align="center">
  <img src="docs/sema_2.png" width="45%" alt="Verici ve ön yükselteç">
  <img src="docs/sema_4.png" width="45%" alt="ESP32 ve GPS">
</p>

**Ana parçalar:** ESP32-DevKitC V4 (38 pin) · ADS1115 · NE5534 · TL072 · DG442 · TC4429 · IRF9640 · NEO-M8N GPS

---

## Bobinler

| Çap | Tel | Sarım | L (µH) | Kimlik direnci | Darbe / frekans |
|---|---|---|---|---|---|
| 30 cm | 0,8 mm emaye | 19 | 298 | 1 kΩ | 80 µs / 1000 Hz |
| 40 cm | 0,8 mm emaye | 16 | 306 | 2,2 kΩ | 90 µs / 1000 Hz |
| 50 cm | 0,8 mm emaye | 14 | 310 | 3,3 kΩ | 100 µs / 800 Hz |
| 60 cm | 1,0 mm emaye | 13 | 321 | 4,7 kΩ | 110 µs / 800 Hz |
| 70 cm | 1,0 mm emaye | 11 | 281 | 6,8 kΩ | 120 µs / 600 Hz |
| 1 m | 0,75 mm² çok telli | 10 | 317 | 10 kΩ | 150 µs / 400 Hz |
| 2,5 m | 1,5 mm² çok telli | 6 | 333 | 15 kΩ | 250 µs / 200 Hz |
| 5 m | 2,5 mm² çok telli | 4 | 328 | 22 kΩ | 300 µs / 100 Hz |

Gövde, ekranlama ve konnektör ayrıntıları: [`BOBIN.md`](BOBIN.md)

---

## Klasörler

```
firmware/        ESP32 yazılımı (dış kütüphane gerekmez)
app/             ortak arayüz — tarayıcı, Windows ve Android aynı dosyayı kullanır
windows/         Windows masaüstü programı (Electron)
android/         Android Studio projesi (WebView + Bluetooth LE köprüsü)
.github/         GitHub Actions: her yüklemede Android APK'yı otomatik derler
docs/            devre şeması, malzeme listesi, kurulum rehberi
pcb/             KiCad projesi, Gerber, CNC G-code, DRC raporu
tools/           şema ve gömülü arayüz üretici scriptler
BOBIN.md         bobin sarım tablosu
```

**Android APK:** Her yüklemede GitHub Actions uygulamayı derler ve
[*Releases → Android APK (son derleme)*](https://github.com/selcukdikici1625-svg/pi-dedektor-github/releases/tag/apk-latest)
bölümüne `PI-Dedektor.apk` olarak koyar. Sürümler **Selçuk DİKİCİ** kalıcı anahtarıyla imzalanır; Google Play için `PI-Dedektor.aab` de aynı yerdedir.

**Windows programı:** [*Releases → Windows programı (son derleme)*](https://github.com/selcukdikici1625-svg/pi-dedektor-github/releases/tag/windows-latest) bölümünden `PI-Dedektor-Windows.zip` indirilir, `PI Dedektor.exe` çalıştırılır.

**Google Play:** mağaza görselleri, metinleri ve yayın rehberi [`docs/play/`](docs/play) klasöründe; gizlilik politikası [`docs/GIZLILIK.md`](docs/GIZLILIK.md).

---

## Güvenlik

- Bobin hattında (COIL_HOT) darbe anında **−200 V'a varan** gerilim oluşur. Devre çalışırken bobin uçlarına dokunmayın.
- İlk denemede 12 V hattına seri 2 Ω / 10 W direnç ve 1 A sigorta koyun; zamanlama osiloskopta doğrulandıktan sonra kaldırın.
- CNC ile kazınan kartta lehim maskesi yoktur; yüksek gerilim bölgesine koruyucu vernik sürün.

## Yasal uyarı

Türkiye'de 2863 sayılı Kültür ve Tabiat Varlıklarını Koruma Kanunu'na göre yetkili idareden **izin almadan
define aramak suçtur**. Bu proje elektronik ve fizik eğitimi, kayıp eşya ve altyapı (boru, kablo) bulma gibi
amaçlar için paylaşılmıştır. Sahada kullanmadan önce gerekli izinleri alın.

---

## Durum

| Parça | Durum |
|---|---|
| Uygulama (tarayıcı / simülasyon) | Test edildi |
| Windows programı | Paketlendi, Windows'ta denenmedi |
| ESP32 yazılımı | Yazıldı, derlenmedi |
| Android uygulaması | Yazıldı, derlenmedi (GitHub Actions ile derlenir) |
| PCB | KiCad DRC: 0 aralık hatası, 0 bağlanmamış pad |
| Donanım | Henüz kurulup denenmedi |

Hata bulursanız *Issues* bölümüne yazın.

## Makale (ön baskı)

Selçuk Dikici, *Design of an Open Pulse Induction Metal Detector with Eight Inductance-Matched Coils*, 30 Aralık 2026: [PDF, İngilizce](docs/preprint-pi-detector.pdf) · DOI: [10.5281/zenodo.25772395](https://doi.org/10.5281/zenodo.25772395)

Hakem değerlendirmesinden geçmemiştir. Claude (Anthropic) desteğiyle hazırlanmıştır.

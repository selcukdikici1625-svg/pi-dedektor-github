# PI Dedektör — Baskı devre (PCB)

İki katmanlı kart, 170 × 115 mm, tüm parçalar delikli (THT), 4 × M3 montaj deliği.
Tasarım kuralı kontrolü (DRC): **0 aralık hatası, 0 bağlanmamış pad**. Kalan uyarılar yalnızca
baskı yazısı çakışmaları ve bu derleme ortamındaki kütüphane yolu uyarısı (KiCad'inizde kendiliğinden düzelir).

| Klasör / dosya | İçerik |
|---|---|
| `PI_Dedektor.kicad_pcb`, `.kicad_pro` | KiCad 7+ proje (KiCad 8/9 ile de açılır) |
| `gerber/` | Fabrika üretim dosyaları (JLCPCB / PCBWay için `PI-Dedektor-Gerber.zip`) |
| `cnc/gcode/` | CNC router dosyaları |
| `cnc/cnc_gcode.py` | Takım çapı, derinlik, hız ayarıyla G-code'u yeniden üretir |
| `build_pcb.py`, `router/` | Yerleşim ve otomatik yönlendirme scriptleri |
| `DRC_raporu.txt` | KiCad DRC çıktısı |

## Tasarım kuralları (CNC'ye uygun)
- Sinyal izi 0,6 mm, aralık 0,4 mm · Besleme izi 1,0 mm · +12 V izi 1,8 mm · GND 1,0 mm + iki yüzde dolgu
- COIL_HOT (−200 V darbe): 1,0 mm iz, **0,8 mm aralık**. CNC kartında lehim maskesi olmadığı için bu bölgeye koruyucu vernik (PCB lak) sürün.
- Via: 1,6 mm halka, 0,8 mm delik (CNC'de 0,8 mm bakır telle perçinlenir) — toplam 20 via
- TO-92 parçalar geniş bacak aralığında (2,54 mm): bacakları hafifçe açarak takın.
- ESP32 yuvası **ESP32-DevKitC V4 (38 pin, sıra aralığı 25,4 mm)** içindir. Elinizdeki kartın sıra aralığını ölçün; farklıysa söyleyin, yerleşimi değiştiririm.
- U1 (MP1584 düşürücü) kart dışında, J4 (giriş) ve J5 (çıkış) uçlarına kabloyla bağlanır.

## Fabrikada ürettirme
`PI-Dedektor-Gerber.zip` dosyasını yükleyin: 2 katman, 1,6 mm, HASL, 170×115 mm. Gerber'ler KiCad'in kendi çıktısıdır.

## CNC router ile kazıma

**Malzeme:** Çift yüzlü FR4 bakır plaket (en az 190 × 130 mm), 3 mm çelik pim ×2, düz altlık tahtası.
**Takımlar:** 20°–30° V-uç (0,1 mm uç), 0,8 / 1,0 / 1,2 / 1,5 / 2,0 / 3,2 mm matkap uçları, 2 mm düz freze.

**Sıfır noktası:** X0 Y0 = kartın sol alt köşesi, Z0 = bakır yüzeyi (her takım değişiminde Z'yi yeniden sıfırlayın, autolevel/probe varsa kullanın).

| Sıra | Dosya | Yüz | Takım |
|---|---|---|---|
| 1 | `00_hizalama_pimleri.nc` | üst | 3 mm (plaket + altlık tahtasına delinir) |
| 2 | `01_delme_1…6_*.nc` | üst | dosya adındaki matkap ucu |
| 3 | `02_ust_yuz_yalitim.nc` | üst | V-uç |
| 4 | Plaketi **sol-sağ çevirin** (dikey eksen etrafında), pimlere oturtun. X0 Y0 yine sol alt köşe. | | |
| 5 | `03_alt_yuz_yalitim.nc` | alt | V-uç |
| 6 | `04_kart_kesimi.nc` | alt | 2 mm freze (4 köprü bırakır, maket bıçağıyla kesin) |

Ayarlar `cnc_gcode.py` dosyasının başındadır (V-uç genişliği 0,2 mm, derinlik −0,08 mm, 3 geçiş,
ilerleme 250 mm/dk, devir 12000). Değiştirip `python3 cnc_gcode.py ../PI_Dedektor.kicad_pcb` ile yeniden üretin
(KiCad kurulu bilgisayarda). `onizleme_*.png` dosyaları freze yollarını gösterir.
Dolgunun boş bıraktığı bölgelerde bakır kalır; hiçbir yere bağlı değildir, sorun yaratmaz.

**Kaplamasız delik uyarısı:** CNC kartında delikler kaplamalı değildir. Üst yüzde izi olan padler üstten de lehimlenmelidir.
Liste: `cnc/ustten_lehimlenecek_padler.txt` (61 parçada 122 pad). Pratik çözüm:
- DIP entegreler için yuvarlak (makine) pinli soket, kart üstünden 1–2 mm yüksekte lehimleyin.
- ESP32/ADS/GPS yuvaları için uzun bacaklı dişi header, plastiği yukarı kaydırıp alttan ve üstten lehimleyin.
- Viaları 0,8 mm bakır telle doldurup iki yüzden lehimleyin.
Bu zahmet istemiyorsanız fabrikada (kaplamalı delik) ürettirmek en temiz yoldur.

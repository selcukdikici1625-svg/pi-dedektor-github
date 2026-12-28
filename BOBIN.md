# Bobin Üretim Tablosu

Tüm bobinler **tek sargılı (mono) daire** tipindedir. Aynı bobin hem gönderici hem alıcıdır.
Hedef indüktans 280–330 µH'dir. Bu aralık, aynı sürücü devresinin bütün bobinlerle çalışmasını sağlar.

| Çap | Tel | Sarım | L (µH) | R (Ω) | Tel boyu* | Demet çapı | Kimlik direnci | Darbe / frekans / gecikme |
|---|---|---|---|---|---|---|---|---|
| 30 cm | 0,8 mm emaye (AWG20) | 19 | 298 | 0,62 | 18 m | ≈4 mm | 1 kΩ | 80 µs / 1000 Hz / 12 µs |
| 40 cm | 0,8 mm emaye (AWG20) | 16 | 306 | 0,69 | 20 m | ≈4 mm | 2,2 kΩ | 90 µs / 1000 Hz / 14 µs |
| 50 cm | 0,8 mm emaye (AWG20) | 14 | 310 | 0,76 | 22 m | ≈3 mm | 3,3 kΩ | 100 µs / 800 Hz / 15 µs |
| 60 cm | 1,0 mm emaye (AWG18) | 13 | 321 | 0,53 | 25 m | ≈4 mm | 4,7 kΩ | 110 µs / 800 Hz / 16 µs |
| 70 cm | 1,0 mm emaye (AWG18) | 11 | 281 | 0,53 | 24 m | ≈4 mm | 6,8 kΩ | 120 µs / 600 Hz / 18 µs |
| 1 m | 0,75 mm² çok telli PVC izoleli | 10 | 317 | 0,72 | 32 m | ≈7 mm | 10 kΩ | 150 µs / 400 Hz / 20 µs |
| 2,5 m | 1,5 mm² çok telli PVC izoleli | 6 | 333 | 0,54 | 48 m | ≈8 mm | 15 kΩ | 250 µs / 200 Hz / 30 µs |
| 5 m | 2,5 mm² çok telli PVC izoleli | 4 | 328 | 0,43 | 63 m | ≈8 mm | 22 kΩ | 300 µs / 100 Hz / 40 µs |

\* Bağlantı kablosu hariçtir. Her bobin için %5 fazla tel alın.
Yuvarlama nedeniyle değerler önceki mesajdaki ilk taslaktan biraz farklıdır. Bu tablo tel kalınlığı ve izolasyon hesaba katılarak yeniden hesaplanmıştır.

## Sarım yöntemi

1. **Kalıp:** Kontrplak üzerine bobin çapında bir daire çizin ve 5 cm arayla çivi çakın. 2,5 m ve 5 m bobinlerde tel doğrudan kılıfın içine çekilir.
2. **Sarım:** Teli tablodaki sayı kadar, aynı yönde ve sıkı sarın. Demeti 10 cm'de bir kablo bağıyla toplayın.
3. **Ölçüm:** LCR metreyle indüktansı ölçün. Değer 280–330 µH dışındaysa ±1 sarım ekleyin veya çıkarın.
4. **Ekranlama (Faraday):** Demeti önce elektrik bandıyla, ardından alüminyum folyo bantla spiral şekilde sarın. Folyonun uçları **birleşmemeli**: 1 cm boşluk bırakın, yoksa kısa devre sarımı oluşur. Folyo boyunca çıplak bir drenaj teli (0,3 mm) uzatın ve tek noktadan GND'ye bağlayın.
5. **Dış kılıf:**
   - 30–70 cm: ABS veya PVC bobin gövdesi, ya da 16 mm spiral boru. Demeti epoksi veya sıcak silikonla sabitleyin; titreşim sahte sinyal üretir.
   - 1 m: 20 mm PVC elektrik borusu, 4 adet 90° dirsek ile kare form (kenar 0,9 m) veya esnek boru ile daire.
   - 2,5 m ve 5 m: 25 mm esnek PVC hortum. Sahada yere serilir; köşelere kazık konur. Kare form kullanılırsa kenar = çap × 0,89 alınır.
6. **Bağlantı kablosu:** Ekranlı 2 damarlı kablo. 30–70 cm için 2×0,75 mm², en fazla 1,5 m. 1–5 m bobinler için 2×1,5 mm², en fazla 3 m.

## Konnektör (GX16-4 havacılık soketi)

| Pin | Görev |
|---|---|
| 1 | Bobin ucu A (MOSFET drain tarafı) |
| 2 | Bobin ucu B (+12 V tarafı) |
| 3 | Kimlik direnci (diğer ucu pin 4'e) |
| 4 | GND + ekran drenaj teli |

Kimlik direnci soketin **içine**, pin 3 ile pin 4 arasına lehimlenir (%1 metal film). Cihaz bu direnci okuyarak bobini tanır ve darbe genişliğini, frekansı ve gecikmeyi kendisi ayarlar.

## Sönümleme direnci

Başlangıç değeri 820 Ω'dur (yarım watt, bobine paralel, ön yükselteç girişinde). Osiloskopla MOSFET drain'ine bakın. TX kapandıktan sonraki sinyal salınım yapmadan en hızlı şekilde sıfıra iniyorsa doğru değer bulunmuştur (kritik sönüm). 2,5 m ve 5 m bobinlerde kapasitans yüksek olduğundan değer 600–750 Ω'a düşebilir.

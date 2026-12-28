# PI Dedektör — Gizlilik Politikası

**Son güncelleme:** 28 Aralık 2026
**Geliştirici:** Selçuk DİKİCİ
**İletişim:** https://github.com/selcukdikici1625-svg/pi-dedektor-github/issues

PI Dedektör, kullanıcının kendi yaptığı PI metal dedektörüne bağlanıp sinyal ve konum verisini telefonda gösteren
açık kaynak bir uygulamadır. Uygulama **hiçbir kişisel veriyi toplamaz, saklamaz, sunucuya göndermez veya
üçüncü taraflarla paylaşmaz.** Reklam, analiz veya izleme kütüphanesi içermez.

## Kullanılan izinler ve nedenleri

| İzin | Neden | Veri nereye gider |
|---|---|---|
| **Konum (hassas)** | Taranan noktaların haritasını çıkarmak için. Ayrıca Android, Bluetooth cihaz taraması için konum izni ister. | Yalnızca telefonun belleğinde, ekrandaki haritada. Uygulama kapanınca silinir. |
| **Yakındaki cihazlar / Bluetooth** | Dedektör cihazını bulup bağlanmak için. | Yalnızca telefon ile kullanıcının dedektörü arasında. |
| **İnternet / Wi-Fi durumu** | Dedektörün kendi Wi-Fi ağına (192.168.4.1) bağlanmak için. | Yalnızca telefon ile dedektör arasında, yerel ağda. İnternete veri gönderilmez. |

## Kayıtlar
Kullanıcı isterse tarama kaydını **kendi eliyle** CSV veya KML dosyası olarak telefonuna indirebilir.
Bu dosyalar yalnızca kullanıcının cihazında oluşur; uygulama bunları hiçbir yere göndermez.

## Çocuklar
Uygulama 13 yaş altı çocuklara yönelik değildir ve onlardan bilerek veri toplamaz.

## Değişiklikler
Bu politika değişirse güncel hali bu sayfada yayımlanır.

---

# PI Detector — Privacy Policy (English)

**Last updated:** 28 December 2026 · **Developer:** Selçuk DİKİCİ ·
**Contact:** https://github.com/selcukdikici1625-svg/pi-dedektor-github/issues

PI Detector is an open-source companion app that connects to the user's own home-built pulse-induction metal
detector and shows its signal and position on the phone. The app **does not collect, store, transmit or share any
personal data.** It contains no advertising, analytics or tracking libraries.

- **Precise location:** used only on the device to draw the scan map; also required by Android for Bluetooth device scanning. Never leaves the device.
- **Nearby devices / Bluetooth:** used only to find and connect to the user's detector.
- **Internet / Wi-Fi state:** used only to reach the detector's own local Wi-Fi access point (192.168.4.1). No data is sent to the internet.
- **Exports:** CSV/KML files are created only when the user taps export, and stay on the user's device.
- The app is not directed at children under 13.

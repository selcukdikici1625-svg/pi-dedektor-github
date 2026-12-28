# Google Play'de yayımlama rehberi

Hazır olanlar: imzalı AAB (Releases → `PI-Dedektor.aab`), API 36 hedefi, uygulama simgesi, mağaza metinleri ve görselleri,
gizlilik politikası. Aşağıdaki adımlar hesap sahibi tarafından Play Console'da yapılır.

## 1. Geliştirici hesabı
1. https://play.google.com/console/signup — **Kişisel** hesap seçin.
2. 25 USD tek seferlik ücreti ödeyin, kimlik doğrulamasını tamamlayın (birkaç gün sürebilir).

## 2. Uygulamayı oluşturun
**Tüm uygulamalar → Uygulama oluştur**: ad `PI Dedektör – GPS Harita`, dil Türkçe, Uygulama, Ücretsiz.

## 3. Uygulama içeriği (Politika → Uygulama içeriği)
| Bölüm | Cevap |
|---|---|
| Gizlilik politikası | `https://github.com/selcukdikici1625-svg/pi-dedektor-github/blob/main/docs/GIZLILIK.md` |
| Uygulama erişimi | "Tüm işlevler özel erişim gerektirmeden kullanılabilir." Not: *Donanım olmadan test için ana ekrandaki Simülasyon düğmesine basın.* |
| Reklamlar | Hayır, reklam içermiyor |
| İçerik derecelendirmesi | Kategori: Yardımcı program / Araçlar. Şiddet, cinsellik, kumar, kullanıcı etkileşimi soruları: hepsi **Hayır** → 3+ |
| Hedef kitle | 18 ve üzeri |
| Veri güvenliği | "Uygulama kullanıcı verisi topluyor veya paylaşıyor mu?" → **Hayır** (konum yalnızca cihazda işlenir, gönderilmez) |
| Devlet uygulaması / Finans / Sağlık | Hayır |

## 4. Mağaza girişi
`MAGAZA_METINLERI.md` içindeki metinleri ve bu klasördeki görselleri yükleyin.

## 5. Kapalı test (yeni kişisel hesaplarda zorunlu)
Kasım 2023'ten sonra açılan kişisel hesaplar, üretime geçmeden önce **en az 12 test kullanıcısıyla 14 gün kesintisiz**
kapalı test yapmak zorundadır.
1. **Test → Kapalı test → Kanal oluştur**, test kullanıcıları için bir e-posta listesi ekleyin (12+ Gmail adresi).
2. **Yeni sürüm oluştur** → `PI-Dedektor.aab` yükleyin. Play App Signing'i kabul edin (bizim anahtar "yükleme anahtarı" olur).
3. Test bağlantısını kullanıcılara gönderin; hepsi katılıp uygulamayı Play'den kurmalı ve 14 gün boyunca katılımda kalmalı.
4. 14 gün sonunda **Üretim erişimine başvur**; sorulara test sürecini anlatarak cevap verin.

## 6. Üretim
Onaydan sonra **Üretim → Yeni sürüm** ile aynı AAB'yi yayımlayın. Her güncellemede `versionCode` artırılır
(`android/app/build.gradle`), GitHub yeni AAB'yi kendisi derler.

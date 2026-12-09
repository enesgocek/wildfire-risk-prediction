# Aylık bitki örtüsü modelinin veri seti teslimi

9 Aralık 2026. **Dört kapanış işi tamamlandı.** Açık son rapor onayıyla
birleşim yapıldı; bağımsız değer ve taşınabilir paket kontrolleri geçti.
Yeni aylık gözlenen NDMI araştırma veri seti **kullanıcının manuel model
eğitimine hazırdır**. Model henüz eğitilmedi veya puanlanmadı.

## Teslim dosyaları

Tek sürümlü kaynak kaydı `configs/monthly_ndmi_release_v1.json` içindedir;
dosya yolları ve veri/paket kabul hash'leri birlikte bulunur.

Paket kökü `outputs/reports/dataset/monthly_ndmi_training_package_v1/20261209T011203Z_9d24bdcc/`.
`package/BASLANGIC.md` başlangıç yönergesidir. Aynı paket klasörünün
`veriler/` altı gerçek CSV/Parquet'leri; kökü 40 sütunun CSV/JSON sözlüğünü
ve `VERISETI_DURUMU.json` kabul bilgisini içerir. ZIP, paket kökünde
`aylik_bitki_ortusu_egitim_verisi_v1.zip` adıyla bulunur.

| Veri | Dönem | Satır | Kullanım |
|---|---|---:|---|
| learning.csv / learning.parquet | 2018–2021 | 357.962 | Öğrenme |
| tuning.csv / tuning.parquet | 2022 | 86.655 | Ayar karşılaştırması |
| separate_assessment.csv / .parquet | 2023 | 86.498 | Ayrı sonuç değerlendirmesi |
| cohort.parquet | Bütün adaylar | 1.011.150 | Eksikler/ayrılanlar ve yardımcı maskeler dahil arşiv |

Ana grupta **531.115 satır, 28 girdi ve bir sürekli hedef** vardır. Toplam
40 sütunun diğerleri kimlik/zaman/rol/kalitedir; modele eklenmeyecek.
`columns.json` içindeki `features` tam girdi beyaz listesidir. CSV ve
Parquet aynı verinin iki formatı; satır sayıları birbirine eklenmez.

## Kapsam ve sınırlar

Hedef; takvimden seçilen 30–36 gün ileri kesimdeki son 30 günün geçerli
kara pikselleri NDMI medyanlarının alan ağırlıklı özetidir. Geçmiş 30/60
gün girdi görüntüleriyle hedef aralığı zaman bakımından kesişmez. Bu
doğrudan yangın çıkma olasılığı, ormana özel piksel maskesi veya mutlak
yakıt nemi ölçümü değildir. Karma örtü ve yaklaşık 5 km araştırma hücresi
bağlamı korunur; ev/dağ evi ölçeğinde doğruluk kanıtı değildir.

Girdiler 11 geçmiş meteoroloji, 12 arazi/örtü, dört geçmiş NDVI/NDMI ve
takvimden bilinen uç ufkudur. Gelecekteki gerçek hava ve hedefe ait
kalite/yaş/destek girdiye alınmadı. 0,80 destek/tam hava ana, 0,50/0,95
yardımcı kuraldır; evrensel doğrulanmış kalite sınırı veya kesin yüzde değil.
73.326 boş hedef sıfır yapılmadı; zaman sınırını aşan 23.112 olası
eşleşme havuzda korundu. Ana grupta 24.730 destek oranı aşım işareti var.
Ana dosyalarda girdi/hedef eksik veya sonsuz değil; tam havuzda boşlar var.

ERA5-Land yeniden analizdir; geçmiş yayımlanma/canlı girdi uyumu ayrıca
açıktır. 2023 teknik veri kontrolünde görüldü; önceden açılmamış test
olarak sunulmaz. Model/ayar seçiminde kullanılmayan ayrı değerlendirme
rolüdür; başlangıç kesimleri 29 Kasım 2023'e kadar. Eski yangın
araştırması/kapalı 2025 testi korunur. Günlük canlı hava tehlikesi
erişim/ufuk doğrulaması ayrı ürün işidir.

## Açık onay ve gerçekleşen kontrol

Kullanıcı, belirli son rapora ilişkin soruyu yanıtlayarak güncel kontrolün
uygun olması koşuluyla nihai birleştirmeyi açıkça onayladı. Rapor
`MNDMI-20261209T004857Z_b761c843`; kanonik SHA
`a01487b446c9801c7f7dfba2e81b35adaaa5e0e87bf61517df9e6f77e1f12378`.
Kaynak/parça/kod kimlikleri korumalı kapıda üretimden önce ve sonra
yeniden doğrulandı; uyuştu. Makbuzdaki UTC zaman özgün mesajın bilinmeyen
saati olarak uydurulmadı; onayın yerelde kayıt zamanı olduğu açıklandı.

Birleşim `monthly_ndmi_dataset_v1/20261209T010224Z_dab25042` altında yeni
dosyalara üretildi. İlk onay kapısı öncesi süre hariç 95,468 saniye sürdü.
Üretim manifesti, o anda bağımsız okuma bekleyen tarihsel durumuyla
korundu; elle "hazır" yapılmadı. Hazır kabulü sonraki bağımsız rapordadır.

- 350 tarih/2.889 hücrenin bütün 1.011.150 satırı okundu. **29.323.350
  girdi/hedef sayısı** kaynak parçalarla birebir karşılaştırıldı; sayısal
  fark yok. Rol, gelecek aralığı ve bütün kalite/neden alanları uyuştu.
- Üç ana Parquet, tam havuzdaki seçili satırlarla tam karşılaştırıldı.
  CSV/Parquet tamamı `round_trip` sayı okuyucusuyla incelendi; en büyük
  sayısal fark **0**. Kısa/ek kuyruk ve sıra farkı yok. Süre 25,625 saniye.
- 13 kabul edilmiş dosyanın paket kopyası doğrulandı. **19 ZIP üyesinin**
  açılmış 688.819.609 baytı hash ile karşılaştırıldı; eksik/ek/yinelenmiş
  üye yok. 40 sütunun sözlüğü ve 28 girdinin beyaz listesi uyuştu.
- Paketin salt veri ön kontrolü gerçek paketle çalıştırıldı; dosya
  kimlikleri/üç rol sayımı geçti. Model veya tahmin çalıştırılmadı.

CSV bozulma/kısa/ek/sıra/sütun sorunlarını reddeden 6; sözlüğün hedef veya
gelecek kaliteyi girdi yapmasını reddeden 4 test var. Bu oturumda 10 ilgili
test geçti; önceki 42 test yeni tek koşu gibi toplanmadı. Cache eklentisi
kapalı koşuda bir `cache_dir` uyarısı vardı. Makbuz bittiği halde kapanmayan
kendi terminali kapatıldı; kesinti çıkışı temiz Python çıkışı sayılmadı.

## Kesin kimlikler

Klasörler `outputs/reports/dataset/` altında. SHA makbuz/manifest dosyasınındır.

| Aşama | Klasör / dosya | SHA256 |
|---|---|---|
| Açık onay | `monthly_ndmi_merge_approval_v1/20261209T010055Z_e55be927/approval.json` | `651d1b820b2967ae402c3b43b365cac76eda8bf8797a817b8e8cc99d8b105caf` |
| Birleşim | `monthly_ndmi_dataset_v1/20261209T010224Z_dab25042/manifest.json` | `b5ec322666226e2bdef83c29b8e52add7f27f1f05ddfc657c1c700df0f8ba3b2` |
| Bağımsız kabul | `monthly_ndmi_dataset_audit_v1/20261209T010701Z_961785ac/readback.json` | `e84f550efd7ab260cbf2476fc6910fe1075c5bf5885cdde493c6980e41cdf23c` |
| Paket üretimi | `monthly_ndmi_training_package_v1/20261209T011203Z_9d24bdcc/readback.json` | `d97f402380caea31514936c183f3c18d5bca72cecad39d83a46d53e03569c93c` |
| Paket kabulü | `monthly_ndmi_training_package_audit_v1/20261209T011330Z_571b6ac7/readback.json` | `add7cf308fdd73defe1feed3e6f15edc059bdb655e42d7e64ed36f3f457b5652` |

ZIP **484.472.435 bayt**, SHA
`4acb8ff5cebff6523bcfe5fa9dd7e0ebb3ef8ee58322a6168e8e157d36f8fe46`.
Büyük veri/ZIP/onay makbuzları Git'e eklenmedi; kod ve araştırma kayıtları
gizlilik kontrolünden sonra sürümlenir. Sıradaki iş araştırmacının manuel
model eğitimi; asistan yönerge verir. Otomatik fit/puanlama, web veya
Power BI işi başlatılmadı. Veri hazırlığı için yeni onay/indirme beklenmiyor.

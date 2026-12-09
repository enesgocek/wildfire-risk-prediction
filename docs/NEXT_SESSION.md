# Kısa devam kaydı

Güncelleme: 9 Aralık 2026. Aylık gözlenen NDMI veri setinin dört kapanış işi
bitti; bu dosya yeni eğitim veya başka iş yetkisi değildir. AGENTS.md geçerli.

## Güncel durum — ilk manuel eğitim ve ayrı yıl değerlendirmesi tamam

Tek sürümlü yol/kabul kaydı: `configs/monthly_ndmi_release_v1.json`.

Kullanıcı son rapora bağlı nihai birleştirmeyi açıkça onayladı. Rapor
MNDMI-20261209T004857Z_b761c843; kanonik SHA
`a01487b446c9801c7f7dfba2e81b35adaaa5e0e87bf61517df9e6f77e1f12378`.
Güncel parça/kaynak/kod kimlikleri onay kapısında önce/sonra uyuştu.
Birleştirme ve bağımsız veri/ZIP denetimi tamam. Yeniden üretme veya yeni
birleştirme onayı isteme. Asistan model eğitimi/puanlama çalıştırmadı;
araştırmacının tamamladığı basit referans hesabı aşağıda kayıtlı.

Paket: `outputs/reports/dataset/monthly_ndmi_training_package_v1/20261209T011203Z_9d24bdcc/package/`.
İlk açılacak dosya BASLANGIC.md; gerçek CSV/Parquet'ler veriler/ altında.
ZIP üst klasörde `aylik_bitki_ortusu_egitim_verisi_v1.zip`.
531.115 ana kayıt: learning 357.962 (2018–2021), tuning 86.655 (2022),
separate_assessment 86.498 (2023). Tam havuz 1.011.150 satır; eksikler/
ayrılanlar korunuyor. 40 sütun; yalnız columns.json içindeki 28 features
model girdisi. Gelecek kalite, rol ve hedef metadata'sını girdiye alma.

Bağımsız kabul: `monthly_ndmi_dataset_audit_v1/20261209T010701Z_961785ac`, SHA
`e84f550efd7ab260cbf2476fc6910fe1075c5bf5885cdde493c6980e41cdf23c`.
29.323.350 girdi/hedef karşılaştırıldı; üç CSV–Parquet en çok 0 fark.
Paket kabulü: `monthly_ndmi_training_package_audit_v1/20261209T011330Z_571b6ac7`, SHA
`add7cf308fdd73defe1feed3e6f15edc059bdb655e42d7e64ed36f3f457b5652`.
19 ZIP üyesi ve gerçek ön kontrol geçti; 10 yeni ilgili test tamamlandı.

## Sonraki çalışma sınırı

İlk manuel adım dosyası `scripts/training/01_open_monthly_data.py`.
Antigravity PowerShell terminalinde proje kökünden mevcut .venv Python'u
ile çalıştırıldı: araştırmacının paylaştığı sonuç X 357.962 × 28,
y 357.962 (2018–2021). Bu yalnız veri açma, eğitim/değerlendirme değil.
Bu dosyada model/tahmin yok; 2022/2023 verileri de okunmuyor.

İkinci adımı araştırmacı çalıştırdı. Referans sonuç klasörü:
`outputs/reports/experiments/monthly_ndmi_persistence_v1/20261209T133801Z_cdc12052`.
2022'nin 86.655 satırında MAE 0,02452562039, RMSE 0,03423004449 NDMI.
Sonuç ve altı bağlı dosya/kod hash'i asistan tarafından doğrulandı;
gerçek veri tekrar puanlanmadı.

Üçüncü adımı araştırmacı çalıştırdı. Sonuç:
`monthly_ndmi_first_xgboost_v1/20261209T135053Z_e71737cd`.
2018–2021 öğrenme/2022 ayar; MAE 0,02021503899/RMSE 0,02828078861 NDMI.
Aynı 2022 satırlarında basit referansa göre hata azalması %17,57583/%17,38022.
300 ağacın sonuncusu en iyi, süre 13,716 saniye. Dosya/kod/girdi hash'leri
ve kayıt aritmetiği doğrulandı; asistan gerçek veri puanlaması yapmadı.

Dördüncü adımı araştırmacı çalıştırdı:
`monthly_ndmi_xgboost_600_v1/20261209T135651Z_c3bcaeef`.
2022 MAE 0,01957636557/RMSE 0,02743031320 NDMI; basit referansa göre
%20,17994/%19,86480 hata azalması. 600 ağaç/süre 19,628 saniye; aynı
ilk 300 eğri noktası doğrulandı. Kaynak/model/sonuç hash'leri uyuşuyor.
Önceden belirtilen kuralla düşük 2022 MAE'li bu model seçilip sabitlendi:
`configs/monthly_ndmi_frozen_selection_v1.json`. Daha fazla ayar arama.

Beşinci adımı araştırmacı çalıştırdı. Sonuç:
`monthly_ndmi_assessment_2023_v1/20261209T140716Z_0a015947`.
Sabit model 86.498 ana satırda MAE 0,02164154659/RMSE 0,03113771508 NDMI;
aynı satırlarda basit referans 0,02725793237/0,03875217171. Hata azalması
%20,60459/%19,64911. 1 Ocak–29 Kasım 2023/2.385 hücre/11 ay; Aralık yok.
11 ayın tümünde iki hata da düşük. En yüksek model MAE'si Mart'ta;
MAE katkısı Mart %6,39, Temmuz %31,19, Ağustos %33,32.
Hash'ler, JSON/CSV, ağırlıklı aritmetik ve anahtarların ay sayıları doğrulandı;
asistan yeni fit/predict veya ham tahminlerden puanlama yapmadı.
`configs/monthly_ndmi_experiment_receipt_v1.json` ve
`docs/MONTHLY_NDMI_MODEL_RESULTS_2026-12-09.md` güncel sonuç kaydıdır.
İlk eğitim ve ayrı yıl karşılaştırması tamam; yeni genel eğitim komutu verme.
2023'e göre modeli sessizce ayarlama. Sonraki bağımsız teknik öncelik aylık
modelin 28 girdisinin canlı erişim/zaman/ölçek uyumu ve ayrı günlük hava
tehlikesi katmanının sayısal erişim/ufuk doğrulaması. forecast_inputs.py
mevcut nokta/saatlik staging kontrolüdür; bu modelin hazır canlı adaptörü değil.
EFFIS önceki metadata incelemesi tek başına sayısal veri kabulü değil.
Web tasarımını bu açık konular kapanmadan kendi başına başlatma; Power BI
kullanıcıda. Mevsimsel referans/ablasyon/kalite duyarlılığı tamamlandı deme.
2023 teknik QA'da daha önce görüldü; kör/önceden hiç açılmamış test deme.
2025 kapalı. Seçim ve değerlendirme canlı yangın olasılığı doğrulaması değil.

## Ürün veri yolunda güncel devam noktası

Güncel EFFIS görüntüleyicisinin açık kodundan `/gwis/wms` + `ecmwf.query`
bulundu. Eski `/effis` örneğini tekrar tekrar sorgulama. Geçmişteki boş/
şablon yanıtlar sayısal sıfır değil. `configs/fire_weather_service_access_v1.json`
ve `docs/FIRE_WEATHER_NUMERIC_ACCESS_2026-12-09.md` güncel kanıttır.
`fire_weather_calendar_probe_v1/20261209T142505Z_e1d7cbe5`: 13 istek;
Muğla örneğinde 10–18 Aralık dokuz gün + diğer üç ilde birer 10 Aralık
sayısal yanıtı; 15 Ocak 2027 kontrolü boş. 9 test/13 geri okuma geçti.
Bu sürekli veya bütün konumlarda dokuz günlük hizmet kabulü değil.

Sonraki teknik açıklar: kaynak tahmininin başlatılma/yayımlanma zamanı,
kaynak günü/Türkiye günü, günlük tazelik/cache davranışı; ayrıca aylık
modelin güncel 28 girdi okuyucusu. Alma saati kaynak koşu saati değil.
Rutin ağ/şema kontrolleri asistanda, eğitim/puanlama kullanıcıda.
Altı resmî sınıfı koruma veya üç renge birleştirme tercihi async soruldu;
yanıt gelmeden renk/sınıf eşlemesini kullanıcı adına kesinleştirme.
Bu gösterim kararı NDMI modelini veya ağırlıklı birleşik risk puanını
onaylamaz. Günlük FWI ve aylık NDMI ayrı; web özelleştirmesi kullanıcıda.

Kullanıcı eğitimleri öğrenerek kendisi elle yürütecek; asistan yönerge
verecek. Genel devam ifadesini asistanın fit/puanlama çalıştırma izni
sayma. Eğitim ortamını ve ilk deney adımını kullanıcıyla birlikte ilerlet.
Başlangıç yönergesindeki kod yalnız veriyi açar; model çalıştırmaz.

Hedef 30–36 gün ileri kesimdeki 30 günlük gözlenen NDMI özetidir; gerçek
yangın olasılığı veya mutlak yakıt nemi değil. Retrospektif yeniden analiz/
statik yayın sınırlamaları açık; canlı girdi uyumu ayrıca doğrulanacak.
2023 teknik QA'da görüldü; önceden açılmamış test diye sunma. 2025 final
kapalı, eski yangın/PU dosyaları korunuyor. Günlük canlı hava tehlikesi,
web ve manuel Power BI işleri ayrı aşamalar; şu an başlatılmadı.

[Son teslim ve bütün kimlikler](MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md).
Önceki devam notlarının tarihsel bulguları ilgili raporlarda ve Git
geçmişinde korunur; eski yol/indirme/ön onay talimatları aktif görev değil.

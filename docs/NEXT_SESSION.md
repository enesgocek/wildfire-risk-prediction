# Kısa devam kaydı

Güncelleme: 9 Aralık 2026. Aylık gözlenen NDMI veri setinin dört kapanış işi
bitti; bu dosya yeni eğitim veya başka iş yetkisi değildir. AGENTS.md geçerli.

## Son iş bölümü değişikliği — 9 Aralık 2026

Kullanıcı eğitim/deney/puanlama yürütmesini açıkça asistana devretti.
Önceki manuel zorunluluk yeni çalışmalar için geçersiz; hash bağlı eski
kayıtlar korunur. `configs/monthly_ndmi_assistant_training_v1.json`
bu yetkiyi ve sınırlı yeni planı kaydeder: 2018–2021 öğrenme/2022 ayar,
sekiz aday + üç tanı kontrolü, toplam en fazla 15 dakika/4 CPU iş parçacığı.
2023 daha önce görülmüş benchmark; bu aramada açılmaz ve ayar hedefi olmaz.
2025 kapalı. Sonraki deney sonuçları elle yapılmış kullanıcı işi sayılmaz.
Kullanıcı kodun yapısını ve yöntemi mülakatta anlatabilecek şekilde
öğrenmek istiyor; her anlamlı sonuç sade Türkçeyle ve küçük kodla açıklanır.
Bu değişiklik Power BI/web özelleştirmesini asistana devretmedi.

Bu plan tamamlandı: `monthly_ndmi_assistant_search_v1/20261209T144120Z_435d1954`;
8 aday + 3 tanı/541,125 saniye, tümü tamam. Arama 2023/2025'i açmadı.
Seçilen değişim adayı: derinlik 8, hız 0,03, min_child_weight 20,
reg_lambda 10, 1.200 ağaç. 2022 MAE 0,01794144418/RMSE 0,02526253619.
Havasız/yalnız uydu+takvim MAE 0,01915359622/0,02218826758. İç 2021 MAE
0,01914783246; 4.452 sınır geçen satır ayrıldı. 11 model ayrı geri okundu.

Aktif araştırma adayı: `configs/monthly_ndmi_assistant_selection_v1.json`.
Seçim 2022 ile dondurulduktan sonra 2023 devamı çalıştı:
`monthly_ndmi_candidate_confirmation_v1/20261209T145343Z_c22cba47`.
MAE 0,01977837431/RMSE 0,02889216152; sabit geçmişe göre %27,44/%25,44
hata azalması; ilk 600 modeline göre MAE %8,61 daha düşük. Bu, daha önce
görülmüş benchmark'tır; yeni bağımsız kör test deme veya 2023'e bakarak
ayar taramasını sürdürme. 2025 kapalı. Eski seçim/modeli koru.
Yeni modelin ham çıktısı NDMI değişimidir; `DecodedPredictor` ile geçmiş
değer eklenir. Ürün bağlantısında bu dönüşümü atlama.
Sonuç kimlikleri `configs/monthly_ndmi_optimization_receipt_v1.json`;
okunabilir rapor `docs/MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md`.
Kullanıcı öğrenme açıklaması istedi: `docs/MODEL_TRAINING_EXPLAINED_2026-12-09.md`;
sohbette de küçük kod ve somut sayılarla öğret. Yeni model aramasını
2023'e göre açma; sıradaki ürün önceliği güncel 28 girdi uyumudur.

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
Rutin ağ/şema kontrolleri asistanda. 9 Aralık sonraki açık devirle yeni
eğitim/deney/puanlama da asistanda; yukarıdaki yeni yürütme planını kullan.
Altı resmî sınıfı koruma veya üç renge birleştirme tercihi async soruldu;
yanıt gelmeden renk/sınıf eşlemesini kullanıcı adına kesinleştirme.
Bu gösterim kararı NDMI modelini veya ağırlıklı birleşik risk puanını
onaylamaz. Günlük FWI ve aylık NDMI ayrı; web özelleştirmesi kullanıcıda.

İlk beş adımın manuel geçmişi korunur; sonraki eğitimleri kullanıcı adına
elle yapılmış iş diye kaydetme. 9 Aralık açık devir yeni yerel eğitimleri
asistana yetkilendiriyor. Küçük kod ve sade açıklamalarla öğrenme amacı
korunur; Power BI ve web özelleştirmesi hâlâ kullanıcıdadır.

Hedef 30–36 gün ileri kesimdeki 30 günlük gözlenen NDMI özetidir; gerçek
yangın olasılığı veya mutlak yakıt nemi değil. Retrospektif yeniden analiz/
statik yayın sınırlamaları açık; canlı girdi uyumu ayrıca doğrulanacak.
2023 teknik QA'da görüldü; önceden açılmamış test diye sunma. 2025 final
kapalı, eski yangın/PU dosyaları korunuyor. Günlük canlı hava tehlikesi,
web ve manuel Power BI işleri ayrı aşamalar; şu an başlatılmadı.

[Son teslim ve bütün kimlikler](MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md).
Önceki devam notlarının tarihsel bulguları ilgili raporlarda ve Git
geçmişinde korunur; eski yol/indirme/ön onay talimatları aktif görev değil.

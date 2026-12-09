# Kısa devam kaydı

Güncelleme: 9 Aralık 2026. Aylık gözlenen NDMI veri setinin dört kapanış işi
bitti; bu dosya yeni eğitim veya başka iş yetkisi değildir. AGENTS.md geçerli.

## Son teknik iş — modelin kullanım girdileri

**En son web önizlemesi:** `web/forest-planner` ilk yerel ürün ekranıdır.
Kullanıcı açık topoğrafik atlası seçti. Çalıştırma komutu
`.\.venv\Scripts\python.exe scripts/web/serve_forest_planner.py`.
Kaynak durumu gri, örnek senaryoda altı temsili sınıf ve boş gün görünür.
Sağlayıcı zamanı, genellenmiş aylık kaynak ve yayın kapısı açık.
Tasarım ve test kaydı `docs/FOREST_ATLAS_WEB_2026-12-09.md`.

**Önce son kullanıcı ürününü esas al:** web, geçmiş veri tarayıcısı
olmayacak. Geçmiş analiz Power BI'da; ürün seçilen yerde gelecek günlerin
yangına elverişli koşullarını sade şekilde anlatacak. Önceki harita ana
ekran tercihi korunur; akış/özellikler 3. aşamada kullanıcıyla kesinleşir.
`docs/CONSUMER_PRODUCT_PLAN_2026-12-09.md` ve
`configs/forest_planner_product_v1.json` yeni kapsam kaydıdır.

`forest_planner.py` çevrimdışı konum/gün çekirdeği hazır: 2.889 gerçek
temsil noktası/yedi kullanım senaryosu, 24 yeni planlayıcı testi ve
kaynak/okuma kontrolleriyle 55 test geçti. Kanıt:
`forest_planner_audit_v1/20261209T165622Z_c17b17ad`.
Komşu konuma/şehre veri taşıma, belirsiz haftayı düşük ilan etme ve
araştırma puanını kullanıcı cevabına koyma yok. Bu canlı HTTP servisi
veya kaynağın üretime kabulü değildir; web henüz başlamadı.

1. aşamadaki yeni kaynak denemesi:
`fire_weather_time_formats_v1/20261209T165349Z_3cd8611e`.
GML'de üretim saati yok. WMTS büyük gövdesi boyutta durdu; son okumada
506 bayt aşım oldu, kaynak kodu snapshot ile korundu. Yeni okuyucu
başlık/kalan bayt kontrolüyle düzeltildi ve üç test geçti. Aynı iki
isteği yenileme; kısmi WMTS'yi kabul edilmiş metadata sayma.
`configs/forest_planner_readiness_v1.json` tüm sonuçları bağlar.
Üretim saati/gün eşleştirmesi için farklı doğrulanabilir resmî kanıt
yolu gerek; HTTP Date veya tarayıcı takviminden çıkarma. Tek Muğla
aylık deney yetkisi bütün alanlara genişletilmedi. 1. aşama açık;
2. aşama çevrimdışı mantık tamam/canlı adaptör açık; 3. aşama bekler.

**Son tamamlanan:** iki CDS ZIP'i yerelde doğrulandı; dosya başına altı
değişken × 336 saat, toplam 4.032 ham değer/22 özet. İkinci istek/indirme
artık beklenmiyor. Yeni `era5_land_arco_point.py` ve sekiz test eklendi;
91 ilgili test geçti. İsteğe bağlı kurulum `uv sync --extra current-inputs`;
kilitte h5py dışında mevcut paket sürümü değişmedi.

Muğla C546/R883'te altı Landsat sahnesi/30–60 gün özeti hazır; alan desteği
1,0. 28 aday girdide eksik yok. Dört 2022 anahtarında yerel uydu yöntemi
farkının sabit tahmine etkisi 0,00002945–0,00064654 NDMI; genel kaynak
eşdeğerliği kabul edilmedi. Eski kaynak kapısı iki yöntem farkını reddeder.

Araştırmacının iki yeni A kararı AGENTS'tadır: son hazır referans/gerçek
dönemi göster; yalnız hazırlanan Muğla hücresinde yöntem farkı belirtilen
tek deneysel çıktı incele. Deney yapıldı, yeniden çalıştırma gerekmiyor:
`monthly_ndmi_current_diagnostic_v1/20261209T162005Z_38217a72`.
Referans 29 Kasım; hedef 29 Kasım–29 Aralık 2026; geçmiş 0,22425389,
deneysel gelecek dönem 0,24157285 NDMI. Bu yangın/nem yüzdesi veya
9 Aralık'tan başlayan 30 günlük tahmin değildir. Genel/üretim kabulü yok.

Güncel iz kaydı `configs/monthly_ndmi_current_source_receipt_v1.json`;
tek deneme planı `configs/monthly_ndmi_current_diagnostic_v1.json`.
Sıradaki bağımsız iş günlük FWI kaynağının zaman/gün metadata'sını
netleştirmek; kaynak reddini sessizce kaldırma veya tek konum kararını
bütün konumlara genişletme. Veri seti/model hazır durumu korunur, yeniden
birleştirme/eğitim açma. 2025 kapalı; web/Power BI iş bölümü aynı.

Bu sonraki metadata kontrolü de tamamlandı: iki ilan edilmiş XML'de
dateStamp boş, 2018–2099 genel dönem ve üretim/geçerli saat bilgisi yok.
`configs/fire_weather_time_metadata_receipt_v1.json` sonucu kaydeder.
Aynı iki isteği yeniden yapma; HTTP Date'ten run saati çıkarma. Günlük
gösterimde kaynak günü/alma saati ve bilinmeyen zaman alanları ayrılacak.
Bu kontrolde sınıf/renk tercihi henüz bekleniyordu. Kaynak zamanının
bulunamamış olması veri setini yeniden hazırlama gerekçesi değildir.
İki ek gecikme/sona erme testiyle son odaklı grupta 26 test geçti.

**Daha sonra gösterim kararı geldi ve uygulandı:** altı kaynak sınıfı
korunacak; üç renge indirgenmeyecek. `fire_danger_presentation.py`
veri yok/güncellik doğrulanmadı durumlarını gri bırakır. 19 yeni test,
eski okuyucuyla 28 test geçti. `fire_danger_calendar_preview_v1/20261209T163044Z_d0688cdc`
13 eski yanıtı çevrimdışı işledi; 12 sayısal/belirsiz ve bir boş, hepsi
gri. Bu gerçek kaynak zamanını çözmedi veya yayına kabul etmedi.
`configs/fire_danger_presentation_v1.json` güncel karar kaydıdır.
Yeni web/palet özelleştirmesi yapılmadı. Kullanıcıdan rutin test isteme.

### Aşağıdaki aynı gün önceki notlar tarihsel; yeniden yürütülmeyecek

Son devam: kullanıcı CDS'ye giriş yaptı; asistan iki küçük isteği
formdan gönderdi. Tarihsel ZIP 86.749 bayt/dört NetCDF; altı ham
değişkenin 336'şar tam UTC saati/koordinatı/birimi yerelde kontrol
edildi. 11 eski özetle en büyük sıcaklık farkı 0,00001564 °C; genel
kaynak kabulü yapılmadı. h5py==3.15.1 ek okuyucu olarak kuruldu,
model paketleri değiştirilmedi. İkinci küçük istek son olarak Accepted.
Kullanıcı Escape ile tarayıcı denetimini durdurdu; başka UI işlemi
yapılmadı. İkinci dosya henüz doğrulanmadı. Sonuç klasörü:
`outputs/reports/dataset/era5_land_source_pilot_v1/20261209T155027Z_e50f7d14`.
43 ilgili test geçti. Eğitim veri seti ve seçilmiş model korunur.

Aşağıdaki gönderilmemiş/giriş bekleniyor notu önceki hazırlıktır;
güncel küçük JSON kaydı son durumu içerir.

`configs/monthly_ndmi_inference_readiness_v1.json` güncel küçük kayıttır.
`monthly_ndmi_inference.py` iç hazırlanmış girdi paketi için 28 sütun,
birim, zaman, alan, 0,80 geçmiş uydu desteği ve aylık takvim kontrolüdür;
keyfî dış iddiayı kaynak doğrulaması sayma. 16 davranış testi geçti.
`monthly_ndmi_inference_replay_v1/20261209T153106Z_0e05606a`: üç ilde
altı 2022 anahtarı, 168 girdi ve altı sabit-model tahmininde fark 0.
İzmir referansının iki günü ana satırlarda olmadığı için atlandı.
Hedef/gelecek kalite sütunları ile 2023/2025 açılmadı; yeni eğitim yok.

Güncel kaynak provasında açık ERA5-Land aynası rüzgâr/yağışı tamamen,
son günü kısmen boş döndürdü. Yerine başka model veya sıfır koyma.
Landsat aynasında son edinim 16 Kasım 2026; bu bütün kataloglara ilişkin
yokluk kanıtı değil. Resmî USGS denemesi ilk 200-dışı yanıtta durdu;
yeniden deneme/kimlik zorlaması veya Requester Pays indirmesi açma.

CDS hesabıyla giriş sorusu kullanıcıya iletildi. İki küçük resmî kaynak
isteğinin somut planı `configs/era5_land_source_pilot_v1.json`, yönergesi
`docs/ERA5_LAND_SMALL_DOWNLOAD_2026-12-09.md`. Henüz gönderilmedi.
İlk bölüm 18–31 Mayıs 2022, ikinci 15–28 Kasım 2026; 37,1/28,3 tek
yerel piksel, altı değişken, 336'şar saat. API anahtarını sohbetten isteme.
Dosyalar `data/raw/external/era5_land_current_pilot_v1` altına gelecek.
Önce koordinat/birim/tamlık ve eski kaynakla uyum kontrolü; ARCO yağışı
zaten saatlik artış, ikinci fark alma. CDS güncellik gecikmesi var;
eski kesimden hesaplanan hedef penceresini tamamen gelecek ay deme.
Rapor: `docs/MONTHLY_NDMI_INPUT_READINESS_2026-12-09.md`.
Eğitim veri seti hazır; mevcut iş canlı kullanım girdileri, yeni kapanış
döngüsü değil. Kullanıcı hesabı beklenirken bağımsız teknik işler sürer.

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

İkinci CDS istek kimliği: 8a1afff5-024d-4a34-a686-de5b7331562e.
Bu turdaki kullanıcı Escape durdurması sonrası CUA çağrılmadı; sonraki
oturumda mevcut isteği incele. Giriş sorusunu tekrar sorma.

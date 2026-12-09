# Kısa devam kaydı

Güncelleme: 9 Aralık 2026. Bu dosya durum/kontrol sırasıdır;
yeni yetki, otomatik görev veya bilimsel kabul makbuzu değildir.
AGENTS.md, STATUS ve araştırma sözleşmeleri geçerli.

## İlk yapılacak iş

**En güncel: kalite kararı alındı, ilk iki kapanış işi tamamlandı.**
0,80 ana/tam hava, 0,50 ve 0,95 yardımcı. Beş parça güncel kontrolü
`monthly_ndmi_final_review_v1/MNDMI-20261209T004857Z_b761c843` altında.
Kanonik review SHA `a01487b446c9801c7f7dfba2e81b35adaaa5e0e87bf61517df9e6f77e1f12378`.
İncelenen dosyalar/kod hash bağlı; değiştirme. 42 test ve gerçek
raporla onaysız birleştirmeyi reddetme kontrolü geçti. Henüz gerçek
onay makbuzu/birleşik veri klasörü yok; kullanıcı bu rapora bağlı açık
kararı vermeden `merge_monthly_ndmi_dataset.py` üretim çalıştırma.
Onay gelince kaynağın bu rapor kimliğiyle açık kullanıcı mesajı olduğunu
doğrula ve UTC onay makbuzu kaydet; sonra bütün güncel kimlikleri
`monthly_ndmi_final_merge_gate.require_final_merge_approval` ile kontrol
eden birleştiriciyi kullan. Eski yangın kapısı değiştirilmedi. Birleşim
sonrası bağımsız CSV/Parquet/girdi/hedef/rol okuması ve manuel eğitim
paketi olmadan hazır deme. Eğitim/puanlama kullanıcıda.
[Somut onay kapsamı](MONTHLY_NDMI_FINAL_REVIEW_2026-12-09.md).

**En güncel: aylık indeks için ayrı parçalar üretildi ve denetlendi.**
`monthly_ndmi_components_v1/20261209T001622Z_2e716caf`:
1.011.150'şer geçmiş uydu/hedef aday satırı, 937.824 gözlenen/73.326 eksik
hedef. `monthly_ndmi_environment_v1/20261209T002123Z_bc6d1294`:
1.011.150 geçmiş hava/2.889 statik satır. İki ayrı audit tamam;
son audit SHA `a36f16bab1e3a96ed1c06c1b14c14319881aa760bb3e71f2cf25493da03cb5df`.
Yeniden üretme; kod/config dosyaları hash bağlı. Tüm parçalarda
eligible_for_training=false, henüz birleştirilmiş X–y yok.
**Araştırmacı yeni aylık model için 2018–2021 öğrenme/2022 ayar/2023 ayrı
değerlendirme önerisini seçti.** `monthly_ndmi_split_direction_v1.json`
karar kaydı var; mevcut hash bağlı parçalar henüz değiştirilmedi.
Sıradaki iş seçilen yıl/kalite protokolünü hazırlamak ve sınamak; sonra
son parça denetimi, rapora bağlı onay, birleşim/bağımsız okuma/eğitim
paketi. [Kapanış planı](MONTHLY_NDMI_CLOSURE_PLAN_2026-12-09.md).
2024 tam uydu hazırlığı bu yolun ön koşulu değil; eski yangın ayrımı aynı.
16 hedef/zaman testi geçti. Kalite profili/son kontrol raporu ve nihai
birleştirme onayı ayrıca gerekir. Eski final_merge_gate yalnız eski
train_2018_2023 sözleşmesini kabul ediyor; yeni role eski anlam verme.
[Ayrı parçalar ve yöntem seçimi](MONTHLY_NDMI_COMPONENTS_2026-12-09.md).

**Güncel yol işi tamamlandı; eski ohsome indirmelerini tekrar açma.**
Geofabrik 2018 ve 2022 ham dosyaları tam alındı ve sıkıştırma kontrolünden
geçti. Aynı 2.889 hücrede iki aday tablo/5.778 satır ve bağımsız 25'er
hücre denetimi tamam. Toplu makbuz
`public_road_source_recovery_v1/20261208T233411Z_c87aa7a4/readback.json`, SHA
`b5ef0d0a198b4281fe9c1923e393b73e957dd303603411a9a9dee3f3b023ef19`.
Güncel havuz `configs/multifactor_feature_registry_v2.json`; kaynakların
gerçek kesim saatleri eski API planından farklı, yayımlanma/operasyonel
erişilebilirlik bilinmiyor. İleri tarihli haritayı geriye atama; günlük
birleştirme veya yeni etiket kabulü yapma.

**Bitki örtüsü tam kaynak kontrolü de tamamlandı; tekrar çalıştırma.**
Makbuz `full_vegetation_source_audit_v1/20261208T235815Z_3fe7713f`, SHA
`12555904b2b00f92de4b6640eee8cd1016404b8b95f12301b387a18cdc6e349c`.
355 tarih/32.660 ham parça/2.058.290 satır, 350 gelecek takvim ve ayrı
21 çift sayımı denetlendi. 882.139 pozitif destekli hücre eşleşmesi son
eğitim sayısı değildir. 25 yıl-sınırı eşleşmesi ve oran aşımı raporda;
kapsamda en büyük destek/AOI oranı 1,021187. Değer kırpma/eleme yok.
Araştırmacı 9 Aralık A ile mevcut seri üzerinden yaklaşık aylık bitki
örtüsü hedefi hazırlığını seçti. Sıradaki iş yeni zaman/hedef sözleşmesi
ve ayrı girdi/hedef aday parçaları; eğitim/puanlama kullanıcıda. Canlı
hava tehlikesi sayısal erişimi ayrıca açık. 2025 final kapalı; nihai merge
rapora bağlı onay gerektirir. 7/14-gün kaydırılmış eski özetleri kullanma.
[Tam kaynak ve karar kaydı](VEGETATION_SOURCE_AUDIT_2026-12-09.md).
[Tam yol kaydı](ROAD_ARCHIVE_RECOVERY_2026-12-09.md).

**Son durum:** `road_regional_diagnostic_v2/20261208T202843Z_d5733cd4`
durdu: 1/8 başarılı. Antalya/2017 16.220.623 bayt, 54.299 kayıt; ayrı
`regional_road_audit_v1/20261208T203315Z_5bf4511c` alan/tarih/kimlik kontrolü
geçti. Makbuz SHA `cf81486ffe862f3f0dd727fd44f18c9a58bf68bfcade1832b56e0c2e14e4325d`.
İzmir/2017 11.955.561 bayt, invalid_or_missing_parquet_footer; .partial
karantinada, kaynak kabulü değil. İnceleme makbuz SHA
`7d0e0a1eda64c26c1fefe8ddd11a67e46be73b268c172d92051b9a0a1288e563`.
Son state SHA `8e543d44be3d88e7c7e1fa505568e2991e6bf0816394bfa29b35aec59d5453e1`.

Kullanıcıya `scripts/quality/continue_road_tiles.py --prompt-key` verildi;
henüz yeni dosya var sayma. 7 kalan kutu × 4 tam bölme = 28 sorgu;
Antalya/2017 hash ile tekrar kullanılacak. Contract SHA
`1d563bd9ddbe804617da86f464d66d2107d6e2bfcee25fba68a127ce8a59c50b`.
Önceki 36.826.766 bayt dahil 512 MiB; yeni 500.044.146 bayt/28 deneme,
eskiyle 31 istek, yeni 1800s pencere (+20s kapanış). Başarılı parçalar
korunur, ilk hatada durur. Şahsi anahtar saklanmadı. Yeni sonuç klasörü
`road_tiled_download_v1`; yeni kod hash bağlıdır. Tamamlanınca Antalya tam
dosyası + 28 parça birlikte QA edilecek; aynı OSM nesne/sürüm parçaları
geometrik union olmadan toplanmayacak. Önceki eksik dosyayı kabul etme.

**En güncel işlem:** ilk bölgesel koşu
`road_regional_download_v1/20261208T202111Z_84fdfc1b` 0/8 ile durdu;
44,063s / 8.650.582 bayt, ValueError, reading_response. Kesin dal eski
kayıttan belirlenemiyor; gövde eski sürücüce kaldırılmış. Bütçe/süre
sınırına ulaşılmadı; anahtar veya kota nedeni diye sunma. Kaynak SHA
`3e40fd0fe52dee48a6a04d2f3c1496942c927ba763386059f6e3b58900d01818`.
Ayrı inceleme `road_regional_failure_review_v1/20261208T202910Z_d60c3899`,
makbuz SHA `f7d31525ed826196c590f47f891d70cda0554b3c7b2aa2ded53dfa1deb070095`.

Kullanıcı `scripts/quality/continue_road_regional_diagnostic.py --prompt-key`
çalıştırıyor. Yeni sonuç `road_regional_diagnostic_v2/20261208T202843Z_d5733cd4`;
state/attempts durumunu izle; completed_count koşu bitmeden güncellenmeyebilir.
Yeni contract SHA `7397b0a625d02b915602d444700af17fd96a6c324bae4b1747478289b67c33b3`.
Eski tüketim dahil 512 MiB (yeni 528.220.330 bayt), yeni en fazla 8 istek,
eskiyle 9; yeni 900s pencere. İlk hata ayrıntılı sabit nedenle durur.
Karantina .partial dosyası varsa kabul edilmiş Parquet sayma; sırf hata
metni okumak için katkıcı alanlarını/ham gövdeyi yazdırma. Tamamlanırsa
ilk sonraki iş alan/tarih/kimlik/sürüm ve örtüşen il parçalarının QA'sı.
Yeni helper/sürücü hash ile bağlı; mevcut kodu değiştirmeden yeni sürüm.

**Güncel:** son küçük geometri `ohsome_geometry_finish_v1/20261208T195042Z_ed0a98da`
tamamlandı. Bağımsız `ohsome_geometry_audit_v1/20261208T200342Z_95492732`:
29 kayıt, 8.056,579 m jeodezik / 8.057 servis; 0,421 m fark, alan/tarih
ve kimlik kontrolleri geçti. Audit makbuz SHA
`c581a8beaa9a96231b9329918b7f4387026d8cae6ccb7a6b5bb09d996a08f1b0`.
Aşağıdaki eksik geometri kayıtları önceki durumdur, yeniden indirme görevi değil.

Toplu plan `road_regional_plan_v1/20261208T201502Z_3a152e52/plan.json`, SHA
`f48b3236245381dcc5f09c202be4ea28b63f0dad83367bde2acb66e90f2be149`.
Araştırmacıya `scripts/quality/run_road_regional_transfer.py --plan ... --prompt-key`
komutu verildi. 4 il × 2017-12-31/2022-01-01 = 8 Parquet; 8 deneme,
64 MiB/dosya, 512 MiB toplam gövde, 900 saniye pencere + en fazla 20
saniye kendi çocuk işlemini kapatma. En az 5 saniye aralıklı; ilk hatada
durur, otomatik tekrar yok. Tamamlanan cache hash ile korunur. Gizli
anahtarı asistan almaz veya saklamaz. Gerçek bölgesel sonuç henüz yok.

Sonuç gelince yalnız gerekli OSM kimlik/sürüm/zaman/highway/WKB alanlarını
oku; contributor ad/kimliklerini yazdırma. Parquet/plan/hash/tarih/kapsam
ve gerçek yol geometrisini kontrol et. İl kutuları örtüştüğü için aynı
OSM nesne+sürümünün kesilmiş parçalarını geometrik union ile birleştir;
yalnız kimliğe göre parça düşürme veya uzunluğu iki kere toplama. Sonra
2.889 hücreye ayrı aday katman üretimi hazırlanabilir; bu final günlük
birleştirme değildir. İki kesitin yıllara atanması henüz kabul edilmedi;
2022 haritasını 2018 girdisi yapma. Yeni eğitim/puanlama kullanıcıdadır.

**En son:** `ohsome_controls_download_v1/20261208T184350Z_d3782b99`
12 başarılı JSON/13 deneme ile `stopped_network_or_response_check` durumunda.
`Guvenli hata sinifi: []` tam aktarım değildir. Dört il kontrol hücreleri
iki tarihte pozitif; eşdeğer Polygon/BBOX raw 318715. Birim bağımsız
doğrulanmadı; küçük alan raw 8057, ham çizgi dosyası yok. 12 parça/tarih/
hash/clip kontrolü `ohsome_controls_review_v1/20261208T193429Z_0a7f134d`.
Kaynak state SHA `02208918d1b004e94b045d73f0b5b556b1da483082e9cd69b304c5829761cd15`.

Son parça için `scripts/quality/finish_ohsome_geometry.py --prompt-key`
hazır: tek yeni istek/1.500.000 bayt, 270s soket/330s ilerleme kontrolü;
başarılı 12 parça tekrar istenmez, eski checkpoint değişmez. Beş yeni test
ve gerçek kaynakla --plan-only geçti. Kullanıcı komut için yönlendirildi.
`ohsome_geometry_finish_v1` altında yeni sonucu önce durum/hash ile incele;
Parquet gelince yalnız gerekli geom/edit-time/tag alanlarıyla yerel
jeodezik uzunluğu hesapla, contributor adlarını içerik taramasında yazdırma.
API raw 8057 ile ölçüyü ve clipping/zamanı karşılaştırmadan birim kabulü
yapma; geometrik/sınıflama doğruluğu ve fiziksel yol yokluğu genellenmez.

**Son yol durumu:** İlk yanıt `ohsome_road_probe_v1/20261208T175844Z_239c17bb`
yerel olarak doğrulandı; 2017-12-31, C550/R879, raw değer 0. Sıfır fiziksel
yol yokluğu veya birim doğrulaması değildir. Ayrı review makbuz SHA
`3d23490487eb6855d67ec332241a7ba0e632502ced7f7996500a8c0faa138dc9`.
13 kontrol planı `ohsome_controls_plan_v1/20261208T181243Z_9d1b634b/plan.json`,
SHA `c3719504f51f7f16c863f2697dabd4a56a6890a72c3dd36e5fe61a82532aa7f1`.
Kontroller şehir oranı yerine şehir alanıyla seçildi; eski plan kullanılmaz.
25 yeni test geçti; eski 28 test bu devamda yeniden koşulmuş sayılmaz.

Gerçek `ohsome_controls_download_v1/20261208T181813Z_e72d37aa` ilk istekte
403 ile durdu: 0 tamamlanan parça/1 deneme. State SHA
`b3224e4853e2cf1de1852f86bd0cf410bc410d5b78ddff55d7524c1ca31c3071`.
Aynı komutu otomatik tekrarlama, hata gövdesi/anahtar isteme. Kullanıcının
görüntüleri ORS Directions/Matrix/Geocoding vb. kotalarıdır; ohsome
erişimi veya kalan kotası değildir. 403'ün nedeni doğrulanmadı; önce
kişisel panelde ohsome hizmet/planı güvenli biçimde ayırt edilmeli.
Son görüntü ohsome sekmesini gösterdi: Stats 249/250, Extraction 250/250.
Görüntüdeki anahtarın kotası bitmemiş; 403 nedeni veya terminalde girilen
anahtarın aynı olduğu henüz doğrulanmadı. Yükseltme istenmedi. Yeni
`run_ohsome_road_controls_diagnostic.py` eski plan/çalıştırıcıya dokunmadan
hata işareti ve sayısal kota başlıklarını ayrı yan kayıt olarak yazar;
hata gövdesini/anahtarı saklamaz. 32 ilgili test ve --plan-only geçti.
Kullanıcı teşhisli komut için yönlendirildi; sonucu bekleniyor. Otomatik
tekrar yapma; yeni klasörde önce state ve güvenli teşhis yan kaydını oku.
Anahtar asistan tarafından saklanmıyor. Yeni veri/model/etiket/merge yok.
Hesapsız Geofabrik Türkiye arşivinde 2017 PBF ~155 MB, 2018 ~202 MB
katalogda var; byte/zaman/format kabulü yapılmadı, dosya indirilmedi.

**Son kapsam açıklığı:** Kullanıcı yalnız hava ürünü istemiyor. Önceki
ürün yönüne `configs/multifactor_feature_registry_v1.json` eklendi;
meteoroloji, bitki, arazi, insan/yerleşim/yol ve doğal tutuşma bağlamını
rol ve zaman bulunurluğuyla araştır. Orman/çalı–yerleşim/tarım temasları
yerel rasterden ayrı aday tablo olarak hazırlanır; nihai günlük tabloya
onaysız eklenmez. CGLS 2017-conso v3.0.1 yayımlanma tarihi 2020-09-08:
2018–2019 prospektif girdi diye kabul etme. Ohsome v1 30 Kasım 2026'da
kapandı, v2 kişisel ücretsiz anahtar istiyor; eski anonim örneklerle
yeniden deneme yapma. GRIP büyük dosyaları kendiliğinden indirme.
GHSL eski 2014 gözlem/2016 sürümü ve yol kaynakları önce küçük alan,
tarih ve lisans bakımından incelenir. MTG yıldırım 2024 öncesini doldurmaz.
Gelecek uydu indeksi hedefinin zaman/örneklem incelemesi ve sayısal hava
tehlikesi erişimi açık. Daha çok özellik bağımsız etiket kanıtı değildir.

Yeni yerel ölçüm hazır: `landcover_contacts_v1/20261208T172630Z_abd6264f`;
2.899/2.889 hücre, dört aday, 25 hücrede 50 poligon denetimi geçti.
Makbuz SHA `6da1f4c0b53dbc58b8789b8bb927ed590d522945ae635c7d91115099d3392c0f`.
Gelecek hedef incelemesi `future_vegetation_inventory_v1/20261208T173053Z_712d008a`:
355 manifest, 24 tablo/139.152 hücre–pencere kontrolü; 7-gün ilerideki
30/60-gün özetleri girdilerle 23/53 gün örtüşür. Hazır özetleri kaydırarak
etiket üretme; kısa hedef için yeni indirgeme gerekir. Bu hedef seçilmedi.
Makbuz SHA `f367aaaeec66ed22776369fb30b28c2c7ae4c205ee56136199907773444c71ff`.

Araştırmacı ücretsiz HeiGIT hesabı açmayı seçti. Resmî kayıt adresi
`https://account.heigit.org/`; kişisel hesabı kendisi açar. Anahtarı sohbete,
komut satırı argümanına veya Git'e alma; yerel gizli giriş kullanılacak.
Bu karar bütün yol verisini edinme, yeni model veya final merge kabulü değil.
Yerel komut hazır: `scripts/quality/run_ohsome_road_probe.py --prompt-key`;
yalnız araştırmacı çalıştırır. Gizli terminal girişinden anahtar, tek
2017-12-31 tarihi/tek Muğla hücresi, clip=true, bir istek/512 KiB sınırı,
yönlendirme/tekrar yok. On protokol testi ve anahtarsız çevrimdışı plan
geçti; gerçek ohsome yanıtı henüz yok. API anahtarı değerini isteme.
GRIP region5 servisine iki küçük metadata sorgusu Muğla kutusunda sıfır
kayıt verdi; bu servis/kutu sonucunun kapsam nedeni doğrulanmadı,
sıfır fiziksel yol diye kullanma.

**Son seçim, aşağıdaki ürün önerisi aşamasının yerini aldı:** Kullanıcı
Orman Koşulları ve Yangına Elverişlilik Asistanı'nı açıkça seçti.
`configs/forest_conditions_product_direction_v1.json` güncel yön.
Gelecek güne ait hava tehlikesi + ayrı uydu bağlamı/güncellik gösterilecek;
yüzde tutuşma olasılığı veya doğrulanmamış ortak puan değil. Önceki Y/L
boşluklarını yeni hava tehlikesi modülünün zorunlu kabul kapısı yapma;
eski bilimsel sonuçları yeni ürünün başarımı diye de kullanma. Sayısal
tahmin erişimi ve uygun tarih/zaman desteği, ardından mevcut uydu serisiyle
örtüşmeyen gelecek NDMI hedefi veri uygunluğu sıradaki işlerdir. AI ufku ve
yöntemi henüz kabul edilmedi; yeni model/eğitim kullanıcı tarafından manuel.

WMS metadata kontrolü `fire_weather_service_metadata_v1/20261208T164946Z_586f5178`:
HTTP 200; 91.363 bayt/tek istek. `mf010.fwi`, `mf010.ffmc` katmanları
`queryable=0` ilan ediyor; GetFeatureInfo sayısal erişimi varsayma.
2018–2099 metadata tarih aralığı gerçek veri/tahmin ufku kanıtı değil.
ECMWF bu filtreli listede bulunmadı; tüm başka uçların yokluğu çıkarılamaz.
Yeni sayısal değer/raster indirilmedi; 2025 bilimsel değerleri açılmadı.
Bu aynı metadata kontrolünü tekrarlama. Ayrıntı son devam raporunda.

**Son açıklama önceki iletişim yorumunu daraltıyor:** Kullanıcı üniversite
üzerinden resmî yazı/öğrenci işleri yolunu istemiyor, bireysel taleplere açık.
Gönderimleri kendisi yapar; asistan alıcı doğrulaması/taslak hazırlığı sağlar.
Alternatif ürün değerlendirmesi istendi, seçim henüz yok. Öneriler:
asıl gerçek yangın hedefini korumak; yangına elverişli hava + ayrı bitki nem
indeksi tahmini; yangın sonrası uydu yeşillenmesi öngörüsü. Ürün/etiket/ufuk
değişikliğini kendiliğinden uygulama. Özellikle bir nem/yeşillik indeksi
tahminini gerçek yangın veya ekosistem iyileşmesi başarımı diye sunma.
[Karşılaştırma](PROJECT_CONTINUATION_2026-12-08.md#ürün-seçenekleri-ve-yazışma-tercihinin-açıklığı).

**Önceki yorum — bireysel iletişim kapsamı son açıklamayla düzeltildi:**
Kullanıcı üniversite yazısı ve bireysel OGM başvurusu olmadan açık verilerle
ilerlemeyi seçti. Yeni gönderim/alıcı arama veya telefon görevi çıkarma.
Hedef hâlâ gerçek yeni orman/çalı yangını; gözlenebilir uydu hedefi seçilmiş
sayılmaz. Mevcut koşullu PU araştırması ve veri hazırlığına devam edilir;
bağımsız gerçek hedef değerlendirmesi eksikliği gizlenmez. Kurum talebini
tekrar tekrar aynı CİMER yanıtına dayanarak ilerleme kapısı yapma. Yöntem
değişikliği, eğitim ve nihai etiketli merge için mevcut sınırlar geçerli.

Eksik girdi listesi güncel v2:
`missing_input_queue_v2/20261208T161224Z_fe126378`; 2.724 eksik anahtar,
28 hava hücresi ve 140 bitki hücre–ay/pencere planlama bölmesi.
Makbuz SHA `330045f15ce36e9a6966bdee9a6675a4c02749aa43db710cd51ddf0dcbc03a3d`,
ayrı audit SHA `0541ff5234c5c61820059009d93961e9f14cd808f1936a7ee5e369c95c381bd7`.
V1 null snapshot'ları yıllar arasında birleştirdiği için kaynak penceresi
olarak kullanma. V2'de de kaynak kimliği bilinmiyor; aylar yalnız planlama
bölmeleri. Kaynak kapsamı/yerel girdi uygunluğu bundan sonra incelenecek;
eksikleri onarılmış veya bulut nedeni doğrulanmış sayma. 1.374 eksik hava
satırında kayıtlı geçerli alan 0; başka gün/komşu değerle doldurma.

**Son tercih:** Kullanıcı, üniversiteden resmî yazı çıkarmadan öğrenci
olduğunu belirten bireysel OGM e-postasını denemeyi önerdi. Gerçek hedef
korunuyor; bu mesaj vekil hedefe geçiş veya bütün kurumsal/yazar iletişimleri
için yetki değildir. Taslak sohbette hazır; gönderilmiş sayma. Merkezdeki
daire için uygun e-posta doğrulanmadı. Resmî birim telefonundan
(0312 296 41 19) akademik veri talebi adresi öğrenilecek; ihale ilanlarındaki
kişisel kurum adresleri veri talebi muhatabı olarak kabul edilmedi.
Yeni yanıt/alıcının doğrulanması gelince talebi somutlaştır. Üniversite
resmî yazısı yeniden istenebilir; veri paylaşımı/süre garantisi yok.

**8 Aralık veri devamı tamamlanan iş ve karar noktası:** Tek 2024 hava
tahmini örneği ve çevrimdışı kaynak-değer/zaman denetimi hazır; tekrar
indirme. Güncel denetim `forecast_staging_audit_v2/20261208T152859Z_cc8732c9`,
SHA `d4c2858020a1290ebd055a18de2463aabdc091de0b21520cbd2fbb088c79bd41`.
125 değer/25 saat/24 yağış aralığı ve on test; operasyonel girdi kabulü yok.
Altı kaynak kaydı `research/prospective_source_review_2026-12-08.json`.
Yeni Mersin makalesi mevcut WF arşivinin semantiğini açıklamaz; kamuya açık
olay dosyası edinilmedi. GDEX eski tahmin arşivi metadata yönüdür, indirme
değil. Yeni hedef/edinim kararı için [somut seçenekler](PROJECT_CONTINUATION_2026-12-08.md#insan-kararı-gereken-nokta)
sunuldu; kullanıcının yanıtını oku. Genel devamı yeni yazışma, gerçek Y/L
atanması, vekil hedefe geçiş veya nihai merge kabulü yapma. Aynı küçük hava/
NDVI örneklerini çoğaltarak hedef açığının kapandığını varsayma.

**Son kullanıcı düzeltmesi: veri hazır değil; web geliştirmesini sürdürme.**
Ürün, konum seçip gelecek günlerin orman yangını riskini öğrenmek içindir.
Geçmiş veri incelemesi Power BI'da kullanıcı tarafından yapılacak. İlk harita
sitesi yardımcı prototip olarak korunur; ana ürün veya veri tamamlanma kanıtı
sayılmaz. Önceki paralel web/BI hızlandırma önceliği güncel değildir.

Veri kontrolü `forecast_dataset_readiness_v1/20261208T150314Z_5e457d38`:
44.082 satır/822 hücre, 41.358 tam/2.724 eksik; kabul edilmiş Y/L satırı 0,
bilinmeyen gözlem 44.082, negatif izni 0, operational_eligible satırı 0.
Bu sonuç PU öğrenmenin her biçimini dışlamaz; mevcut PU/gerçek yangın
aktarımı henüz kabul edilmiş değildir. 2018–2022 kaynak koşullu tabloyu
2018–2023 nihai eğitim paneli veya canlı ürün veri seti diye sunma.

Sıradaki veri işleri:
1. Açık kaynaklarla kabul edilebilir olay/pozitif-belirsiz protokolü ve
   bağımsız değerlendirme dayanağı için somut yöntem seçeneklerini hazırla.
   Küçük NDVI kesitlerini veya aynı puanlama deneyini tekrar çoğaltma.
2. `configs/prospective_product_data_requirements_v1.json` doğrultusunda
   güncel/geçmiş operasyonel hava kaynaklarının değişken, yayımlanma ve
   tahmin süresi uyumunu incele. ERA5-Land eğitimde yararlı geçmiş yeniden
   analizdir; tek başına yarının canlı hava tahmini değildir.
3. 24 saat hedefini temel al; daha sonraki günler ve yerel takvim sınırları
   için ayrıca zaman/protokol önerisi hazırla. 5 km hücreden ev ölçeğinde
   yüzde doğruluk veya günler arası aktarım uydurma.

Veri tamamlanmadan kullanıcıya eğitime başlama yönergesi verme. Eğitim/
değerlendirme kullanıcı tarafından uygulanacak. Yeni etiket, eğitim,
tahmin, ücretli kaynak, dış yazışma, 2025 erişimi veya final merge yok.
İlk web sitesinin kodu ve bütün eski kayıtlar korunur; yeniden açılması
ve özelleştirmesi şu an öncelik değildir.
[Son ürün/veri açıklığı](PROJECT_CONTINUATION_2026-12-08.md#ürün-amacına-dönüş-ve-veri-hazırlığının-gerçek-durumu).

### Önceki iş bölümü ve teslim kayıtları — aşağıdaki web önceliği tarihsel

**8 Aralık web ve Power BI görev paylaşımı:** Web sitesini asistan kodlar
ve teknik olarak kontrol eder; görünüm, içerik, özellik ve işleyiş kararları
kullanıcıya aittir. Somut seçeneklerle bu kararları al; kullanıcı adına son
ürün tercihleri belirleme. Power BI raporunu kullanıcı kendi uygular;
asistan veri dosyaları, adım adım yönerge ve sonuç açıklaması sağlar.
Kullanıcı yerine Power BI raporu oluşturma/düzenleme/yenileme/kaydetme.
Ortak veri hazırlığı ve teknik denetim devam edebilir. Bu iş bölümü önceki
genel web/BI otomasyon planının güncel açıklamasıdır.

**8 Aralık yeni çalışma düzeni: eğitim kullanıcı tarafından yürütülecek.**
İlerleme öğrenci dilinde; ne yapıldı, neden yapıldı ve ne kaldı açıklanacak.
Veri seti hazır olduğunda eğitimden önce durup açıkça bildir. Eğitim ve
model değerlendirme/puanlama adımlarını kullanıcı çalıştıracak; asistan
sıralı yönerge, beklenen çıktı ve sonuç açıklaması verecek. Genel devam
mesajı otomatik fit/deney/değerlendirme çalıştırma izni değildir. Önceki
modeller korunur; kullanıcının kendi eğitimi gibi sunulmaz. Veri ve uygulama
hazırlığını ilerlet; kullanıcıya rutin teknik kontrol görevi verme.

**Öncelik: bütünleşik teslim; web ve Power BI ortak veri katmanı hazır.**
`configs/graduation_delivery_plan_2026_12_08.json`: araştırma verisi,
eğitim/değerlendirme, web, native Power BI dosyası, rapor/demo zorunlu teslimler.
12/18/24/29 Aralık hedefleri, 30–31 Aralık düzeltme payı. Bunlar kesin bitiş
veya bilimsel kabul taahhüdü değildir. Mevcut dokuz model zaten eğitilmiş;
eğitimi sıfırdan bekleyen iş gibi sunma. Nihai model/gerçek hedef kabulü ayrı.

`analytics_delivery_v1/20261208T140328Z_36e3fae7`: ortak web/BI JSON tabloları.
Ayrı audit `analytics_delivery_audit_v1/20261208T140435Z_f3c57f61`: 1.190.214
özellik ve 80.604 mevcut puan/null kaydı kaynağıyla tam eşleşti. DimCellDay
46.220 anahtarlık sunum birleşimidir; 44.082 eğitim tablosunun büyüdüğü iddia
edilmez. Skor takvimlerindeki 2.138 dış anahtar veri tablosuna zorla bağlanmadı.

Sıradaki bağımsız işler: mevcut haritalı prototipi web teslimine taşımak ve
Power BI kaynak/ilişki/ölçü düzenini bu aynı sürümden hazırlamak. Yerel PBIX
native açılış/yenileme denetimi yapılmadan Power BI tamamlanmış sayılmaz.
Standart dosya yolu, uninstall kayıtları ve kullanıcı Store sorgusunda Power BI
kurulumu bulunmadı; başka konumlar dışlanmadı. Kurulum gereken noktada somut
müdahale hazırlanacak. Rutin teknik kontroller kullanıcıya aktarılmayacak.
Opsiyonel Temmuz 2024 önerisi karar bekliyor; web/BI işleri bu yanıt yüzünden
bekletilmeyecek. Yeni bilimsel deney/puan, 2025 veya nihai merge yetkisi yok.
[Plan ve kapsam](PROJECT_CONTINUATION_2026-12-08.md#bütünleşik-bitirme-teslimi-ve-hızlandırma).

### Tamamlanan son uydu işi — yeniden çalıştırma

**Son nokta: dört hücrede 2024 tek kesim tanısı da tamamlandı.**
`four_cell_2024_continuation_v1/20261208T131957Z_cdf30f9c`: 33 eşleşme,
sekiz 30/60 günlük özet, bütün pencerelerde bileşik destek %100. Ayrı audit
`four_cell_2024_audit_v1/20261208T132035Z_5cd61f9b`; zincir/ağ sınırlaması
`four_cell_2024_chain_audit_v1/20261208T132255Z_48546c52`. 31 ilgili test geçti.
İlk 30 dizi korundu, bağlantı hatasından kalan üçü aynı mutlak 900 saniyelik
pencerede tamamlandı. 241,422606 saniye; toplam 39.916.925 bayt/768 istek.
İlk dört katalog isteğinin ayrıntılı günlüğü alt süreççe üzerine yazılmış;
1.552.982 bayt sayaç farkıyla dahil, tam tekil istek denetimi yapılmış sayılmaz.
Bu 2024 sayacı, önceki 2022 provası tüketiminden ayrı bilimsel kapsamdır.
Eski–yerel Mersin 2022 farkı ve gerçek yangın hedefi kabulü kapanmadı.

`configs/four_cell_july_2024_research_proposal_v1.json` hazır:
aynı dört hücrede 1/8/15/22/29 Temmuz 2024 kesimleri, 30/60 gün;
8 günlük güncellik, en fazla 124 günlük anahtar/dokuz sabit modelde 1.116 puan.
Yeni edinim penceresi 900 saniye, önceki 2024 tüketimi dahil 256 MiB/2.048 istek;
en fazla 80 tekil sahne, başarılı diziler tekrar indirilmeyecek. Yeni öğrenme yok.
Bu yeni haftalık kapsam ve model puanı için kullanıcıya somut karar soruldu;
yanıt gelmeden yürütme. Önceki 'devam' yalnız tek kesim tanısı içindi.
[Sonuç ve öneri](PROJECT_CONTINUATION_2026-12-08.md#2024-dört-hücre-tanısı-tamamlandı).

Birleşik Parquet'ten dokuz mevcut modelin eski 2022 puanları ve arayüz
verisi tam eşleşti: `assembled_model_replay_v1/20261207T234722Z_9c88b801`,
SHA `81b55ac1…6f13`; 43.569 sonlu puan, 1.732 özgün puansız kayıt.
Bu kontrolü gerekçesiz tekrarlama; yeni öğrenme veya gerçek yangın
değerlendirmesi değildir. Veri/model/rapor teslimleri değişmedi.

**Son gönderim kopyası 8 Aralık akademik dil sürümüdür.**
`thesis_academic_language_v1/20261207T223819Z_f63a0eb0` dizininde
`Bitirme_Projesi_Dil_Kontrolu_2026-12-08.docx/pdf` bulunur. 27 sayfa;
ÖZET Türkçe/8, ABSTRACT İngilizce/9. Sohbet/süreç notları çıkarıldı,
kullanım ve katkı geçmişi ayrı proje kaydında korunur. Tablo değerleri
ve bilimsel kabul sınırları değişmedi; e-posta ve yeni deney yoktur.
[Kontrol ve dosyalar](THESIS_LANGUAGE_REVIEW_2026-12-08.md).

**Son okul gönderim dosyası v2'dir; v1'deki açık danışman alanı artık
güncel durum değildir.**
`thesis_template_review_v2/20261207T195104Z_66bac77a`: 28 sayfa Word/PDF;
şablonun son kontrolü ve araştırmacının sağladığı kapak bilgileri tamam.
1–3 metinleri hazır, 4–5 mevcut sonuçlarla taslak. E-posta gönderilmedi;
bilimsel hedef kabulü veya yeni üretim yetkisi sayılmaz.
[Son karşılaştırma ve bölüm durumu](THESIS_PROGRESS_TEMPLATE_2026-12-07.md).

**Okul şablonundaki mevcut ilerleme taslağı tamamlandı; rapor için
veri/model işlerini tekrar başlatma.**
[Kapsam ve yerel dosyalar](THESIS_PROGRESS_TEMPLATE_2026-12-07.md).
`thesis_template_review_v1/20261207T181334Z_bfa5aa3d` içinde 28 sayfalık
Word/PDF, kaynak sözleşmesi ve ayrı denetimler var. Danışman alanı
bilerek doldurulabilir; resmî teslim tarihi/onay uydurulmadı. E-posta
gönderilmedi. Yeni bilimsel karar veya nihai merge onayı sayılmaz.
Sonraki proje devamı açık bilimsel kapsam/2024 girdi sorununun somut
çözüm yönüne dönmeli; bu metin sınırsız indirme/eğitim yetkisi değildir.

**Tek çalışma paketi kapandı; veri/model/prototip bağlamasını tekrar yapma.**
`working_research_release_v1/20261207T173736Z_3223ddc8/package/index.html`
ana giriş; aynı dizinin üstündeki ZIP 42.116.126 bayt/518 dosya.
499 eski dosya, yeni birleşik tablo ve tam inceleme ekranı byte korunur.
Ayrı kaynak/manifest/CRC/dizin/çıkarılmış 518 dosya/altı bağlantı denetimi:
`working_research_release_audit_v1/20261207T173918Z_1d23c151`.
Paket SHA `7497b3f1…e284a`; tam kimlikler
[son kapanış raporunda](WORKING_RESEARCH_RELEASE_2026-12-07.md).
Önceki aşağıdaki teknik “sonraki bağlama işi” bu devamın sonunda bitti.
Yeni fit/tahmin/etiket veya nihai 0/1 kabulü yok. Bundan sonraki iş,
mevcut deneysel kapsamın rapor/demo teslim düzeni ve iddia–kanıt kapanışı;
yeni yöntem/okul biçimi kararı gerekirse somut gerekçeyle araştırmacıya sor.

**7 Aralık birleşik araştırma tablosu hazır; aynı birleştirmeyi tekrar üretme.**
[Sonuç ve açılış](RESEARCH_DATA_ASSEMBLY_2026-12-07.md). Çalışma kökü
`research_assembly_review_v1/20261207T171802Z_ddc70e99`, `BASLA.html`;
44.082 satır/106 sütun, 27 özellik, 9 ayrı S önerisi. SHA `0e4cb3c9…bf723b`.
Ayrı audit `research_assembly_audit_v1/20261207T172107Z_2925af0f`,
SHA `8a61125b…1341e`. CSV/Parquet ve bütün kaynak sütunları eşleşti;
gerçek tarayıcı renderi yapılmış sayılmaz, kullanıcı rutin test kapısı yok.
Güncel 26 ilgili test geçti. Deneysel S/U yönünü yeniden seçtirme.

3.670 bağlı dosya/8.053.045.148 bayt/60 ay son hash denetimi:
`research_input_chain_refresh_v1/20261207T171557Z_aa0007c6`, SHA
`dbffeb16…1411c`. Ham üretimin veya tam 2018–2023 panelinin kabulü değil.
Dokuz sabit modelin kimliği/15 alan sırası ile tablo teknik devri
`research_model_handoff_v1/20261207T172704Z_effec3df` içinde; 34.365 satır
sonlu 15 alan/tam-alan meteoroloji kuralını geçiyor. Yeni fit/tahmin yok.
Bu sayıları yeni model başarımı veya gerçek yangın sayısı diye kullanma.

Özellik/dosya hazırlığı tekrar keşfedilmeyecek; sonraki iş mevcut araştırma
verisi/model/prototip/raporun aynı teslim sürümüne bağlanmasıdır. Önceki
teknik/prototip A yönü zaten seçildi. Ana gerçek yangın hedefine olay,
PU aktarımı ve değerlendirme kanıtı açık. Kullanıcı nihai 0/1 birleşim
isterse mevcut raporun kapısını atlama: gözlem unknown/hedef boş ve
tam 2018–2023 son parça kabulü yok. Genel hızlandırma mesajını rapora
bağlı final approval yapma; gerçek onay makbuzu oluşturulmadı.

Dört il/2022 Landsat önerisi 7 Aralık devamıyla yürütüldü, aynı seçimi
tekrar sorma. Koşu `landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00`:
125,654 saniye/21.960.582 HTTP gövde baytı/467 istek. Antalya/İzmir dört
özet ayrı doğrulandı; Mersin `LC08_L2SP_176034_20220609_02_T1` NIR yanıtı
HTML, tam raster değil. Muğla'ya geçilmedi; dört il tamamlandı deme.
Yeni sonuçlar araştırma tablosuna eklenmedi. Tekrar başlatıp bütçeyi
sıfırlama veya eksik sahneyi atıp tam özellik sayma. Tüm 2024 üretimi
veya eşdeğerlik kabulü yok; bu yan iş mevcut kohortu birleştirmeyi durdurmadı.

Tahmini 1 Ocak'a 7 Aralık itibarıyla 25 takvim günü var. Yeni araştırma
denemeleri ancak hangi açık soruyu kapatacağı belli ise açılır; aynı
ölçüleri yükseltmek için çoğaltılmaz. 2025 kapalı, ücretli bulut/iletişim yok.

### 25 Kasım devam kaydı — tarihsel

**Tek hücrelik yerel Landsat A provası tamamlandı; tekrar çalıştırma.**
[Sonuç](LOCAL_LANDSAT_COMPATIBILITY_RESULTS_2026-11-25.md): 7 sahne/4 özet,
738,802 saniye/13.028.791 yanıt gövdesi baytı/204 istek; önceki denemeler
ve teknik onarım özgün bütçenin içinde. Ayrı audit ve çevrimdışı alan
duyarlılığı tamam. 40 güncel ilgili test geçti. Eski üreticiler ve
başarılı yeni üretici kodu hash ile sabit; biçim için değiştirme.
2024 tam üretim ve yöntem eşdeğerliği kabulü yok; yeni model çalışmadı.

**Sonraki gerçek kapsam kararı dört ilde 2022 uyumluluk örneklemidir.**
`landsat_spatial_compatibility_preparation_v1/20261125T093449Z_263452e2/proposal.json`
SHA `7d191d1c49ae6c6b353fe2819cda40963591ee42f3107ea40269896b7dc363a7`;
`execute_authorized=false`. Mevcut sohbetten bu yeni seçimi kontrol et.
Öneri: Antalya C594/R879, İzmir C526/R902, Mersin C652/R878, Muğla
C550/R879; 1 Temmuz 2022/30–60 gün, en fazla 900 saniye/256 MiB/2.048
HTTP/40 tekil sahne. Yalnız eski iki penceresi sonlu, AOI kesri ≥0,9
havuzun il bazında üst ortanca kimlikleri; yangın/örtü temsiliyeti yok.
Yeni izin yalnız bu kapsamı açabilir; bütün 2024 üretimi, eşdeğerlik
eşiği/özellik kabulü, yeni fit/tahmin/etiket veya merge yetkisi olmaz.
2023/2024/2025 yeni bilimsel gövdesi açılmaz. Süresi bitmiş tek hücre
yürütme kararını yeniden kullanma veya eski bütçeyi sıfırlama.

Son başarılı klasör `local_landsat_compatibility_v1/20261125T092425Z_afc36fb5`,
audit `local_landsat_compatibility_audit_v1/20261125T092809Z_3454247d`,
çevrimdışı inceleme `local_landsat_diagnostic_review_v1/20261125T093305Z_71e6f651`.
Tam makbuz hash'leri raporda. Başarısız/yarıda kesilen denemeler korundu;
sonuç diye raporlanmaz. Teknik/prototip geçişini veya tek hücre A seçimini
tekrar sorma. Ana hedefin üç bilimsel koşulu açık kalır.

### Önceki tek hücre karar hazırlığı — tarihsel

**2024 ilk uygulanabilirlik A yönü yürütüldü; aynı kararı tekrar sorma.**
Araştırmacının somut A sonrası devam talimatı, ayrı execution kaydında
bağlandı; tarihsel öneri değiştirilmedi. [Sonuç](2024_FEASIBILITY_RESULTS_2026-11-25.md):
2.960 tespit/320 kaynak günü/505 hücre, 366 günlük meteoroloji geri
okuması/1.061.034 satır; 1.797 tespit tam alan meteoroloji destekli.
32 ilgili test ve ayrı hash/sayım denetimi geçti. Ana 15 alan için 2024
NDVI/NDMI kontrol edilen depolarda ve küçük pilot takvimlerinde yok.
2023'ü sınırsız taşıma veya eksik dört alanı doldurma; yeni fit/tahmin
yetkisi çıkarma. 2024 meteorolojisinin eski kontrollerde okunduğu biliniyor;
bu yılı küresel ilk okuma veya kör final diye sunma. 2025 kapalıdır.

Yeni bilimsel edinim/yöntem yönü seçimini mevcut sohbetten kontrol et:
`configs/local_landsat_compatibility_pilot_proposal_v1.json` henüz
`execute_authorized=false`. Önerilen A: aynı 15 alanı koruyarak C517/R913
hücresinde 2022/2024 Temmuz 1, 30/60 günlük geçmiş için yerel Landsat
uyumluluk provası; en fazla 128 MiB/900 saniye/20 sahne, GCP/ücretli
abonelik yok. Raster erişimi ve sayısal eşdeğerlik henüz doğrulanmadı.
STAC koleksiyon metadata'sı webden okundu; alan/tarih sorgusu web
aracınca açılamadı, sağlayıcıda veri yok denmez. B ayrı meteoroloji
yardımcı sınama yönüdür; ana XGBoost'un aynı yöntem sınaması sayılmaz.
Yeni kaynak ve hesap kapsamı seçilmeden veri indirme başlatma. Tarihsel
öneriyi sessizce değiştirmek yerine yürütme kararını ayrı bağla.

Güncel ilk iş `2024_replication_feasibility_v1/20261125T001419Z_2e1802f8`,
audit `2024_replication_feasibility_audit_v1/20261125T001641Z_f8eab957`.
Eski ara/başarısız denemeler korundu; otoritatif makbuzlar bunlardır.
Son parent kapanmış child.log hash'ini ayrı doğruladı. Araştırma teknik
geçişi zaten tamam; bu iş üç açık bilimsel koşulu kapatmadı.

### Önceki geçiş ve 2024 karar hazırlığı — tarihsel

**Aşama kararı ve yeni yıl erişim seçimini mevcut sohbetten kontrol et.**
[Güncel geçiş dosyası](STAGE_TRANSITION_REVIEW_2026-11-25.md), mevcut
23 Kasım A yönünü tekrar sormadan teknik araştırma geçişini tamamlandı,
ana yangın hedefine bilimsel kabulü açık olarak ayırdı. Yeni öneri
`configs/2024_source_replication_feasibility_proposal_v1.json`;
`execute_authorized=false`, 2024 bilimsel değerleri henüz açılmadı.
Somut A yalnız en fazla 900 saniyelik yerel 2024 katalog/özellik
uygulanabilirliği incelemesi içindir; yeni fit/tahmin/indirme veya
nihai birleştirme değil. Onay gelirse bilimsel alanlardan önce yıl
metadata kapısını uygula; 2023/2025 değerlerini açma. Sonraki olası
sabit-model yöntemi dokuz ayar/15 alan/2018–2021 fit olarak öneride
korunuyor, ilk işin izni bunu yürütme izni sayılmıyor. Eksik girdide
somut edinim ve hesap kapsamı hazırlanır. A seçimini teknik/prototip
yönü için yeniden isteme veya eski 2022 sonuçlarını tekrar üretme.
Hazırlık `stage_transition_review_v1/20261124T235727Z_04796a5a`;
sekiz makbuz/dokuz model kimliği ve yalnız metadata kontrolü geçti.

### Önceki 32 kayıt inceleme kapanışı

**Araştırmacı yeni A yönünü açıkça seçti ve 32 kayıt incelemesi tamamlandı.**
[Sonuç ve aşama durumu](MESOGEOS_CANDIDATE_REVIEW_2026-11-25.md): 11 ana
harita orman/çalılık merkezi; iki saat/dokuz ayarda 576 koşullu satır,
beşinde tüm ayarlarda öneri ve aynı hedef günü. Bunlar kabul edilmiş
S veya gerçek yangın değil. 30 ilgili test ve ayrı piksel/saat/mesafe
denetimi geçti. Çalışma `mesogeos_candidate_context_v1/20261124T234645Z_8d88cfe5`,
audit `mesogeos_candidate_context_audit_v1/20261124T234801Z_9b662cb9`.
Mevcut S/U/model ve kapalı yıllar korunuyor. Aynı A'yı tekrar sorma,
aynı kaynağı indirme veya eski modelleri yeniden kurma. Ek az sayıdaki
öneri ana hedef/P-U/değerlendirme dayanağını kapatmadı. 26–29 Kasım
karar incelemesinde bu açıkları açıkça esas al; takvim nedeniyle kabul
etme. Tahmini 1 Ocak'a 25 Kasım itibarıyla 37 gün var. Teknik araştırma
teslim temeli mevcut, doğrulanmış risk sistemi garantisi yok.

### Önceki yardımcı kaynak ve yöntem kararı kaydı

**Mesogeos A yardımcı kaynak pilotu tamamlandı; yeniden indirme.**
[Sonuç raporu](MESOGEOS_REFERENCE_RESULTS_2026-11-25.md): 92 kaynak kaydı,
30 içeride/62 dışarıda nokta, ham hücre/gün aramasında 60 eski S/5 U/27
takvimde olmayan anahtar. 53 ilgili test ve ayrı ham/geometri denetimi
geçti. İlk HTTP durması ve normal tarayıcı devamı ayrı makbuzlarda;
akış logunun kapanış hash'i ayrı korunur. Ham tarihe eksi bir gün
uygulanmadı; saat/hedef/olay/örtü kabulü yok. Mevcut S/U değişmedi.

Sonraki gerçek yöntem kararı: farklı 32 durum için hata içerebilen
S önerisi hazırlığına yönelmek mi, 92 kaydı yalnız yardımcı kanıt olarak
tutmak mı? Mevcut sohbetten bu yeni tercihi kontrol et; önceki A yalnız
yardımcı kaynak incelemesiydi. Yeni Y/L, eğitim veya nihai merge açılmaz.
Geometri `mesogeos_reference_geometry_review_v1/20261124T232735Z_136d2a12`,
audit `mesogeos_reference_pilot_audit_v1/20261124T233152Z_7d080df8`,
son özet `mesogeos_reference_context_summary_v1/20261124T233320Z_8e214f1b`.

### Önceki karar öncesi hazırlık — tarihsel kayıt

[Mesogeos yardımcı kaynak önerisi](MESOGEOS_REFERENCE_PROPOSAL_2026-11-25.md)
hazır; araştırmacının A/B seçimini mevcut sohbetten kontrol et. Genel
devam talimatı öncesindeki hazırlık bu yeni kaynağın benimsenmesi değildir.
Öneri 53 MB ilk tablo, gerekirse toplam 159.822.559 bayt; 900 saniye ve
yalnız 2018–2022 yardımcı bağlam incelemesi. 34 alan/EPSG:5643/eksi bir
gün hazır örnek ekseni metadata/koddan doğrulandı. Ham olay satırı yok;
UTC, nokta/alan ve kapsam doğruluğu kabul edilmedi. Yeni kaynak yokluğu
negatif değildir; eğitim/Y/L/2023–2025/final merge açılmaz.
Hazırlık `mesogeos_reference_preparation_v1/20261124T224948Z_e1def508`,
ayrı audit `mesogeos_reference_preparation_audit_v1/20261124T225146Z_5ae84eea`.
43 ilgili test geçti; aynı üstveri paketlerini yeniden üretme. A seçilirse
önerideki yıl/alan/tarih/CRS ve durma kurallarıyla somut edinim/inceleme
yürütmesini hazırla; `execute_authorized=false` olan tarihsel öneriyi
sessizce düzenleme. UTC run kimliği 24, yerel çalışma tarihi 25 Kasım.

### Önceki tamamlanmış teslimler — koru, yeniden üretme

Mevcut sonuçları yeniden üretmeden [11 sayfalık araştırma raporunu](THESIS_RESEARCH_REPORT_2026-11-24.md)
esas al. 44.082 özellik/üyelik, 675 ölçü aritmetiği, 18 aralık ve sekiz
tablonun 126 hücresi kontrol edildi; bütün sayfalar görsel incelendi.
Güncel PDF `thesis_research_report_v1/20261124T192159Z_4f479211` altındadır.
Okulun biçim/kapak bilgileri henüz uyarlanmadı. Birlikte gelen Word
render bileşeni olmadığından doğrulanmamış DOCX teslim etme. Rapor yeni
bilimsel kabul, öğrenme, sonraki yılları açma veya etiketli merge izni değil.
Hedef aktarımı ve gözlem açığı sürer; tekrar küçük paket/aynı deney
üretmek bu açığı kapatmaz. Yeni bilimsel adım somut gerekçe ve kapsamla
hazırlanmalı; önceki bağımsız teknik işler tamamlanmıştır.

Güncel tek giriş [taşınabilir araştırma paketi](PORTABLE_RESEARCH_RELEASE_2026-11-24.md):
`portable_research_release_v1/20261124T190220Z_58fe285c/package/index.html`.
499 dosya/24.032.305 bayt ZIP; ayrı veri/model parçaları ve v3 UI
korundu, üç kanıt bağlantısı içeri alındı. 39 Python ve farklı
klasöre çıkarılmış içerikte 14 DOM testi geçti; 20 HTML/üç dinamik
kanıt hedefi yerelde çözüldü. Bilimsel hesaplar yeniden çalışmadı.
Eski klasörleri silme veya aynı paketi yeniden üretme; güncel
girişte satır sayıları/kullanım açıklanıyor. Gerçek tarayıcı görsel
render iddia etme veya kullanıcıya rutin test kapısı koyma.
Paketin teknik teslimi ana yangın hedefini, yeni eğitim/yıl/renk
ve nihai etiketli birleştirmeyi kabul etmiş sayılmaz.

Güncel inceleme ekranı [coğrafi araştırma prototipi v3](GEOGRAPHIC_RESEARCH_PROTOTYPE_2026-11-24.md):
`historical_research_prototype_v3/20261124T173653Z_3a064f3e/inceleme.html`.
244 hücre haritası, yaklaşma/klavye seçimi, 12 örnek ve mevcut sonuç
özeti hazır. 30 Python/14 DOM testi, 89.527 köşelik ayrı geometri
ve değişmez bilimsel byte denetimi geçti. Aynı UI'ı veya bilimsel
hesapları yeniden üretme; önceki v2 atıfları tarihsel bağlamdır.
Görsel tarayıcı doğrulaması yapılmış sayılmaz; bu sınır kullanıcıya
rutin test kapısı olmaz. Kaynak skorunu risk sınıfına çevirme veya
yeni model/yıl/etiket açma. Mevcut prototip/teslimi açık bilimsel
sınırlarıyla ilerlet; gerçek yöntem tercihi gerekirse somut seçenekle sor.

Araştırmacı “önerinden devam” ile [kaynak-örtüşmesi önerisinin](SOURCE_DISJOINT_EVALUATION_PROPOSAL_2026-11-24.md)
A yönünü seçti; sınama **tamamlandı**. Aynı kararı tekrar sorma.
[Güncel sonuç](SOURCE_DISJOINT_EVALUATION_RESULTS_2026-11-24.md):
405 ölçü/47.889 model-grup çift kaydı, 135 eski sonuç/270 fark ayrı
eşleşti; yerel MLflow 405 değer tam geri okundu. 34 ilgili test geçti.
Çalışma `source_disjoint_frozen_assessment_v1/20261124T031245Z_91cd329d`;
audit `source_disjoint_frozen_assessment_audit_v1/20261124T031414Z_9c5bc04c`;
kapanış `source_disjoint_assessment_closure_v1/20261124T031637Z_136916ba`.

Genel ayrım altı ortak kayda dayanmıyor görünürken yakın gün zayıflığı
korundu; gerçek yangın aktarımı doğrulanmadı. Çıkarılan kaynaklar U
yapılmadı. Aynı sınamayı/fitleri yeniden çalıştırma veya daha iyi çıkan
alt kesit arama. Sonuç/tartışma ve iddia haritası güncellendi. Sıradaki
bağımsız iş mevcut araştırma teslimini bu sınırlarla tamamlamak ve
somut ana-hedef kanıt ihtiyacını açık tutmaktır. Yeni model/yıl/renk
ve nihai birleştirme bu A kapsamından açılmaz.

24 Kasım sonraki devamda [kaynak-gün örnek incelemesi](FROZEN_CASE_REVIEW_2026-11-24.md)
ve [sonuç/tartışma metni](research/RESULTS_DISCUSSION_DRAFT_2026-11-24.md)
tamamlandı. 251 envanter, 12 açıklayıcı örnek, 3.132 karşılaştırma,
180 özellik bağlamı ve 360 günlük sıra ayrı doğrulandı. 108 eski ölçü
iki takvim/genel/yakın-gün şeklinde çizildi; sayıları kaynak makbuzuyla
eşleşti. Bu devamda 31 ilgili test geçti. Aynı incelemeyi yeniden
üretme; ilk paket ve yeni ek raporlar ayrı değişmez sürümlerdir.

[Bitirme iskeleti ve on iddianın kaynak eşlemesi](research/THESIS_CLAIM_MAP_2026-11-24.md)
de hazırlandı. Sıradaki bilimsel hazırlık: açık aktarım ihtiyacını
mevcut kanıt, örneklem/yıl, varsayım, karşılaştırma ve durma koşulu
belirli somut deney önerisine dönüştürmek. Yeni model, yıl erişimi,
risk rengi veya etiket kabulü
bu hazırlıktan çıkmaz. Örneklerin alt/üst sırası gerçek yanlış
negatif/pozitif olarak sunulmaz; yöntem kararı gerekirse kullanıcıya sorulur.

24 Kasım devamında üç iş kapandı: sabit skor destek/yoğunlaşma tanısı,
veri/model kartları ve 198 dosyalık tek yerel araştırma teslimi.
[Güncel sonuç ve makbuzlar](LOCAL_RESEARCH_RELEASE_2026-11-24.md).
Son teslim `local_research_release_v2/20261124T023339Z_6f277b31`,
ayrı audit `local_research_release_audit_v1/20261124T023357Z_4c357a37`.
34 ilgili test geçti. Aynı destek hesabını, paket kopyasını veya model
fitini yeniden başlatma. Mevcut iki 2022 takvimindeki aktarım ve hata
örneklerinin bilimsel tartışması sıradadır; yeni eğitim/yıl/renk için
bu teknik kapanışı yetki sayma. Aşağıdaki prototip kontrolleri tamamlanmış
bağlamdır; araştırmacıdan rutin teknik onay beklenmez.

Öncelik: [otomatik teknik kontrolü tamamlanmış yerel prototipten](RESEARCH_PROTOTYPE_2026-11-23.md)
devam et. Kullanıcıya rutin kart/sayım/filtre/satır/grafik testi
yaptırma; eski kullanıcı ekran testi talebi geri çekildi. Kullanıcı
23 Kasım'da bu görevlerin asistanın işi olduğunu netleştirdi;
bu açıklık AGENTS.md içinde kayıtlı. Görsel render yapılmış
sayılmayacak; bu sınır rutin teknik işi kullanıcıya aktaran kapı değildir.

Güncel arayüz:
`historical_research_prototype_v2/20261123T195053Z_aa61b349/inceleme.html`.
Dokuz çevrimdışı gerçek DOM etkileşim testi; kartlar, 2.038
Mersin il filtresi, ayrı 2.383 Mersin takvimi, sayfalama,
satır/klavye seçimi, SVG grafik, 27 özellik ve kalite davranışı
geçti. Puan kartı açık adlandırıldı; aktif il ek filtresi gösteriliyor,
inceleme grubu değişince il/hücre ek filtreleri temizleniyor.
Veri payload'ı ve hesap çekirdeği v1 ile byte olarak aynı.
Makbuz SHA `1afe43954ce0ccbe139df71e414fda7b0d0faf9dbfc332ae66fbc0beea80caa1`.

Araştırmacı **A: koşullu araştırma prototipine geç** yönünü açıkça
seçti; bu yönü veya eski ekran onayını tekrar sorma. Aynı açık A
yeni eğitim, kapalı yıl veya gerçek risk kabulü değil. Teknik
deneysel veri teslimi hazır; ana yöntemin üç bilimsel koşulu açık.
65 tekil ilgili Python ve yedi gerçek Node testi geçti; payload'da
241.812 skor ve aynı sayıda özellik değeri ayrı doğrulandı.
Mantık makbuzu `historical_research_prototype_logic_v1/20261123T145137Z_c68e784a/readback.json`,
SHA `790b254519e8eaf6c5e6c50b89d088cb99f51055d4114db5bb6adde05faafc6a`.

23 Kasım özerk devam tercihi yeniden teyit edildi: insan girdisi
gerekmeyen yetkili işler ardışık yürütülür; her küçük işte genel
devam yanıtı beklenmez. Bu devamda kaynak/skor dışa aktarımı,
üç eski meteoroloji profili ve ana tam-alan kuralıyla dokuz sabit
model ayrı tamamlandı. [Kapsam/kalite raporu](DATASET_SUPPORT_AND_WEATHER_REVIEW_2026-11-23.md)
esas alınır; aynı işleri tekrar etme. Eski geniş-alan modelleri
tam-alanla eğitilmiş gibi sunma. Daha yüksek skor için kalite
kuralını gevşetme veya yeni model/parametre araması ekleme.

Yeni çalışma kullanıcıdan teknik test yanıtı beklemeden mevcut
prototip ve sonuçlardan devam etmeli. Ana Y/L, 2023–2025 ve nihai etiketli birleştirme kapıları
bu yön seçiminden açılmaz. Gerekli yeni bilimsel karar somut
bulgu ve seçenekle sorulur; rutin iş için yeniden onay istenmez.

0. Açık A ile deneysel paket ve kullanıcı ekran kontrolü tamam:
   [kullanım/denetim/kapanış kaydı](EXPERIMENTAL_SU_PACKAGE_2026-11-23.md).
   Paket dizini `experimental_SU_inspection_v2/20261123T102954Z_6d6e52c1`:
   44.082 satır, yıl 2022 filtresi 6.573, ayrıca S grubu 242 (ayar: tümü).
   Araştırmacı doğru v2 sayfasındaki kontrolleri doğruladı; tekrar
   aynı ekran onayını isteme. Tarayıcı aracının file protokol reddini
   alternatif yüzey/dolaylı yürütmeyle aşma.
   Bu ekran yanıtı bilimsel/etiket/final merge onayı değildir.
   Dosyaları yeniden üretme; gerekirse yeni düzeltme sürümü kullan.
1. Mevcut tarih ile [kesinti paylı planı](DELIVERY_PLAN_REVIEW_2026-11-22.md)
   karşılaştır. 26–29 Kasım karar hedefi geçmişse yeni küçük model
   eklemekten önce karar/gecikme incelemesini sun. Mevcut
   [birinci aşama karar dosyası](STAGE_ONE_DECISION_PACKET_2026-11-22.md)
   hazır; bunu yeniden sıfırdan üretme. Üç bilimsel kapı açık.
2. NetCDF ve GRIB teslimi/kontrolü tamam; yeniden indirme veya aynı
   kalite koşularını tekrarlama. [23 Kasım zaman ve eşitlik incelemesi](FWI_LOCAL_TIME_REVIEW_2026-11-23.md)
   güncel kayıttır. Genel GDAL geçerli zaman 0 ve ilk 00–21 enumerasyonu
   bilimsel zaman kanıtı değildir. Artım düzeltme makbuzu esas alınır.
3. Araştırmacının sonraki devam talimatıyla önerilen sınırlı FWI
   kıyası tamamlandı. [Sonuç ve bağımsız kontrol](FWI_REFERENCE_RESULTS_2026-11-23.md):
   203 sonlu anahtar, 196 çift, FWI 0,637755; dokuz eski skor
   0,612245–0,642857. Gerçek yangın veya operasyonel kabul değil.
   Aynı işi yeniden çalıştırma veya yeni veri isteme.
4. [Sonraki kapsam dosyasında](STAGE_ONE_NEXT_SCOPE_2026-11-23.md)
   açık A seçimiyle deneysel S/U hazırlığı tamamlandı. Ana hedef
   araştırma sorusu olarak korundu; gerçek yangın veri kabulü veya
   final merge olmadı. Üç bilimsel boşluk ve yeni eğitim/deney
   kapsamı ayrı değerlendirilir; yeni yetki çıkarma.
5. Sonucu tarihli rapor, STATUS ve o günün Diary kaydına bağla.
   Yeni bilimsel yön veya insan değerlendirmesi gerekiyorsa somut
   bulgu ve gerekçeli seçenek sun. Nihai birleştirme kapısını koru.

Referans incelemesinin bitmesi, ana yöntemin bilimsel geçişi değildir;
[plan incelemesindeki üç açık kapı](DELIVERY_PLAN_REVIEW_2026-11-22.md#birinci-aşamanın-üç-geçiş-koşulu)
esas alınır. Giriş/parola/anahtar dosyalarını tarama veya yazdırma.

## Tekrar yapılmayacak tamamlanmış işler

- Deneysel paket: 44.082 anahtar/27 özellik ve dokuz mevcut öneri.
  Paket SHA `86270dea5d9d12a1764ead780dcfa79166bed60a0977bf712e3df497d84bc366`;
  ayrı veri/arşiv audit SHA `85fb7ac20f5d3e0564fe2ec66a5e4801f469d5c860cd5933b6a17e5be6c74356`.
  Tam dizinler raporda. Kullanıcı ekran kontrolü alındı; kapanış SHA
  `8dbadb81ebfd4537f620d8a571a46523c5e593cbd49ac6d68ec5665379978d06`.
- FWI 203 satır / 196 çift kıyası, ayrı örnek/çift/50 özet/70 hücre
  denetimi ve yerel MLflow kapanışı tamam. Sonuç makbuzu
  `fwi_reference_comparison_run_v1/20261123T101431Z_805e6449/readback.json`,
  SHA `5e5a7bd7a920b15d1288c7969b9841c62ac9948af5e74255c901ff6eb5a4d40c`.
  Audit ve kapanış hash'leri raporda; yerel run
  `08392c8a196648e29a09574452ccb21d`. Bir nominal gün kaydırması
  yalnız bu karşılaştırma için kullanıldı; operasyonel model girdisi değil.
- GRIB/NetCDF 1 Haziran: 873 sonlu değer ve 156 eksik maske birebir.
  Güncel zaman yorumu `fwi_increment_interpretation_v1/20261123T002508Z_5c7204e9/readback.json`,
  SHA `befa8ecc8e7da5dbc580aa379530ba3ea0426879f2b5411c74a525b86e236ea3`.
  İlk saat enumerasyonu kabul edilmedi; yayımlanma saati bilinmiyor.
  Karşılaştırma planı `fwi_reference_comparison_plan_v1/20261123T002128Z_66578e13/readback.json`,
  SHA `d8326d3bd0b54a5b95cdf66e5309b6e6138e7b49f6a06574ba8c37f26b67bdbf`.
- Haziran 2022 NetCDF: 30 bant/49 × 21, 26.190 sonlu ve 4.680 eksik
  nokta-gün; negatif/maskelenmemiş NaN/sonsuz 0. Özgün dosya SHA-256
  `e6b57e8ecbd5836f141eb6d0cbd17dc283d6569bb194c5496861d4ba8e5f5a8e`.
  `fwi_received_quality_v1/20261122T165059Z_42a37e1b/readback.json`
  SHA-256 `a66cdd0f6cdcdd74e1d195a6285eb73d003f775a2e59c6de7667a93ac476bc13`.
  Başlık makbuzu ve 36 testin kapsamı raporda. Nominal zaman kabulü açık;
  gerçek GRIB kontrolü veya FWI model karşılaştırması henüz yapılmadı.
- 44.082 anahtarlık kaynak koşullu X/QA incelemesi tamam.
  `source_calendar_feature_review_v1/20261121T164603Z_741c2896/readback.json`
  SHA-256: `b718ed5d7ff492ddaf6d5217e7f88b3f62a6024a9d2138f4225154b3e3576040`.
- Dokuz gün-farkı doğrusal model ve ayrı denetimleri tamam.
  `temporal_pairwise_run_v1/20261121T174415Z_5a77b21e/readback.json`
  SHA-256: `b8e847f8d510721ce84b788161ae40ac5f3bfa098154b0e56a013fc380f83d82`.
- Ayrı Mersin takvimindeki 2.383 X ve dokuz sabit-model sınaması tamam.
  `cross_source_fixed_model_run_v1/20261121T181438Z_bc972c9e/readback.json`
  SHA-256: `a4fb83beea02226eca149c5ca8a0383326a1db0143b2ca395adbc50a1e6ab6f9`.
- Ayrıntılı sonuç/denetim/MLflow kimlikleri ilgili raporlarda;
  yukarıdaki üç temel makbuz 22 Kasım'da yeniden hash ile eşleşti.
- Günlük ve farklı-kaynak sıralama zayıflığı açık. Yeni denemeler,
  yalnız yüksek bir sayı aramak amacıyla otomatik çoğaltılmaz.
- 22 Kasım metadata envanteri: hazır özellik aday dizinindeki 2.191
  gün/4.382 dosya yerinde ve kayıtlı boyutta. 2024/2025 bu dizinde
  yok; bütün disk/sağlayıcı envanteri veya içerik hash kontrolü değil.
  `delivery_readiness_metadata_v1/20261122T111335Z_6aba3549/readback.json`
  SHA-256: `ee92667192b0ec173b2f7f20f601f636f2d54b485e82d9a3b050dddc5ba5d919`.

Yollar `outputs/reports/dataset/` altındadır. Girdi/kod değişikliği
görülürse eski tamamlanmayı yeni sürüme taşımadan önce farkı incele.
Makbuzlar ve eski sonuç CSV/JSON'ları elle düzeltilmez.

## Sabit sınırlar

Ana hedef dört ilde 5 km hücre için sonraki 24 saatlik yeni orman/
çalılık yangını ilk tespit riski. `daily_observation_status=unknown`,
`negative_label_permitted=false`; gerçek Y ve kabul edilmiş L açık.
2023/2024/2025 bilimsel değerlerini açmaya yeni izin bu dosyadan
doğmaz. Yeni fit, üretim ayarı/risk rengi, ücretli bulut veya yeni
yazışma başlatma. Son parça raporuna bağlı nihai birleştirme onayı yok.

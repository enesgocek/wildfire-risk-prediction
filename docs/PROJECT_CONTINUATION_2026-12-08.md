# Veri–model devamı ve uydu erişimi — 8 Aralık 2026

## Amaç ve aşamadaki yeri

Raporun dil/şablon işi tamamlandıktan sonra mevcut araştırma planına dönüldü.
44.082 satırlık deneysel çalışma tablosu yeniden birleştirilmedi. Aynı dokuz
modelin birleşik veriden mevcut 2022 sonuçlarını üretmesi sınandı; ayrı yıl
değerlendirmesine hazırlık için yarım kalan dört hücrelik Landsat provası sürdürüldü.
Yeni model, yeni hedef etiketi veya nihai etiketli birleştirme yapılmadı.

19 Kasım'daki dört aşama **nihai etiketli veri setinin** yoludur. 23 Kasım'da
seçilen deneysel S/U ve araştırma prototipi yönü bununla eş tutulmaz:

| Çalışma | Güncel durum |
|---|---|
| Deneysel S/U çalışma tablosu ve model girdileri | 44.082 satır/27 özellik hazır; bugünkü uçtan uca sonuç tekrar üretimi de geçti |
| Kaydedilmiş modeller ve geçmiş sonuç arayüzü | Hazır; bugünkü kontrol dört ildeki 2022 kayıtlarını kapsadı |
| Ana yangın hedefi, PU aktarımı ve gerçek yangın değerlendirmesi | Açık bilimsel koşullar; yeni kontrol bunları doğrulamadı |
| Aynı yöntemle ayrı 2024 değerlendirmesi | Bitki örtüsü girdisi ve yöntem karşılığı tamam değil |
| Nihai etiketli birleştirme | Son parça kabulü/rapora bağlı onay yok; kapı korunuyor |

## Birleşik tablodan kayıtlı sonuçların tekrar üretimi

Önceki model devri dosya ve 15 alan sırasını doğrulamıştı; model çalıştırmamıştı.
Bu kontrolde birleşik Parquet tablosu gerçek girdi olarak kullanıldı. Dokuz
kayıtlı XGBoost modelinin dosya kimlikleri, sıralı 15 alanı ve 2022 sonuçları
doğrulandı. Yalnız önceden puanlanmış anahtarlarda çıkarım tekrarlandı;
2018–2021 yeniden öğrenilmedi, yeni gün/hücreye puan üretilmedi.

Her ayarda dört il takvimindeki 6.573 anahtar, konum ve zamanla eşleştirildi:

- 4.841 kayıtta puan sonlu; dokuz ayarda **43.569 sonlu puan** eski sonuç
  CSV'leri ve taşınabilir paketteki arayüz verisiyle tam eşit.
- 1.732 kayıt puansız kaldı; dokuz ayarda 15.588 eksik puan konumu korundu.
- Puan kaydı karşılaştırmaları toplamı 59.157; bunlar 59.157 ayrı olay değildir.
- En büyük sayısal fark 0; farklı sıra, eksik/tekrarlı anahtar, değişmiş hedef,
  negatif izin ve değişmiş uygunluk maskesi kontrolleri uygulanmıştır.

XGBoost 3.4.1 kullanıldı; çıkarımda iki CPU iş parçacığı seçildi. Kayıtlı model
ağaçları değiştirilmedi veya yeniden kaydedilmedi. Satır puanları yeniden dışa
aktarılmadı; yalnız karşılaştırma özeti üretildi. İşlem yaklaşık 2,016 saniye.
Bu sonuç veri/model bağlantısının teknik doğruluğudur, gerçek yangın başarımı
değildir. Ayrı 2.383 satırlık Mersin takvimi bu yeni kontrolde yeniden hesaplanmadı.
Arayüzün JSON verisi doğrulandı; gerçek tarayıcı renderi yapılmış sayılmaz.

## Dört hücrelik uydu devamı ve durma nedeni

Araştırmacı, süresi kapanmış önceki denemenin kalan kısmı için açık A ile
**yeni 774 saniyelik pencereyi** onayladı. Önceki tüketim dahil toplam 256 MiB
yanıt gövdesi ve 2.048 HTTP denemesi sınırları korundu. Eski 900 saniyelik
duvar saati penceresinin kesintisiz sürdüğü iddia edilmedi.

Aynı 2022 kataloğunda 33 hücre–sahne eşleşmesi var; 19 kayıtlı dizi korunmuştu,
14 eşleşme eksikti. Yeni katalog veya 2023–2025 değeri okunmadı. Başarılı diziler
byte olarak kopyalandı; bunlar yeniden indirme/bağımsız yeni gözlem değildir.

Yeni aktarım kontrolü; metin içerik türünü, TIFF/BigTIFF imzasını, Content-Range
aralığını, gövde uzunluğunu ve varsa nesne kimliğinin tutarlılığını denetler.
Hata sonrasında yeni uzak istek yapmaz. Önceki hash ile bağlı aktarım ve
bilimsel hesap kodları değiştirilmedi; yeni koruma ayrı modüldedir.

Mersin'de aynı NIR bandı yine 12.351 baytlık TIFF olmayan içerik döndürdü.
Gövdenin SHA-256'sı önceki HTML ile birebir aynı:
`027719e50e187d5dbb1ef9db65a0ebee0c75cfedde9bef95d3d39cc8b7c8e598`.
Yeni koruma `raster_tiff_signature_missing` ile durdu. Reddedilen yeni gövde
önbelleğe veya ham dosyaya yazılmadı; yalnız boyut/hash ve güvenli hata kodu
kaydedildi. Yanıtın servis, ayna veya aktarım yolundaki kesin kökeni kanıtlanmadı.

| Ölçü | Devam denemesi |
|---|---:|
| Yeni süre | 3,360763 saniye |
| Yeni HTTP denemesi | 8 |
| Yeni yanıt gövdesi | 561.252 bayt |
| Önceki tüketim dahil HTTP | 475 |
| Önceki tüketim dahil yanıt gövdesi | 22.521.834 bayt |
| Yeni tamamlanan sahne dizisi | 0 |
| Korunan sahne dizisi / pencere özeti | 19 / 4 |

Antalya/İzmir'in dört özeti aynen korundu; Mersin tamamlanmadı, Muğla'ya
geçilmedi. Eksik sahne çıkarılıp pencere tam gösterilmedi. Ayrı denetleyici
eski/yeni dosya kimliklerini, kapanmış günlüğü, sekiz isteğin eksiksiz sayaç
toplamını, 19 dizi eşitliğini ve dört eski özetin değişmediğini doğruladı.
Kota sayaçları sıfırlanmadı; aynı hataya otomatik yeniden deneme yapılmayacak.

## Somut alternatif: aynı ürünün tek bandı ve metadata

USGS, EarthExplorer'da Collection 2 Level-2 ürünlerinden tekil bant indirmeyi
destekliyor. Tam sahne paketini almak zorunlu değil. Kullanıcı hesabı ve giriş
gerekiyor. [Resmî tekil bant açıklaması](https://www.usgs.gov/faqs/how-do-i-search-and-download-landsat-collection-2-data-products),
[indirme rehberi](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/LS_C2_Help_052023.pdf).

Araştırmacı hesabı olmadığını bildirdi ve kayıt yönlendirmesi istedi.
[ERS kayıt sayfası](https://ers.cr.usgs.gov/register/) ve
[resmî hesap rehberi](https://www.usgs.gov/centers/eros/science/eros-registration-system-ers)
kontrol edildi. Kullanıcı hesabı oluşturulmadı, parola/token alınmadı.
EarthExplorer ana sayfasında veri kullanılabilirliğini etkileyen teknik sorun
duyurusu görülüyor; alternatif indirme başarısı garanti edilmiyor.
[Portal](https://earthexplorer.usgs.gov/). Kaynaklara erişim: 8 Aralık 2026.

Hedef ürün:
`LC08_L2SP_176034_20220609_20220616_02_T1`.

- Yakın kızılötesi yüzey yansıması: `LC08_L2SP_176034_20220609_20220616_02_T1_SR_B5.TIF`.
- Aynı ürüne ait MTL metadata (`_MTL.txt`, varsa JSON/XML karşılığı).
- Görüntü önizlemesi, Level-1 bant veya başka işleme tarihli ürün eş sayılmaz.
  Eski ürün portalda yoksa tarih farkı sessizce kabul edilmeyecek.
- Dosya boyutu portaldan görülecek; henüz doğrulanmış indirme büyüklüğü yok.

Hazır yerel teslim klasörü:
`data/raw/external/landsat_manual_recovery_v1/LC08_L2SP_176034_20220609_20220616_02_T1/`.

Gelen dosyada ürün kimliği/işleme seviyesi, tarih, bandın rolü, raster başlığı,
CRS/grid, boyut ve hücre kapsaması denetlenecek. Yalnız dosya adının doğru olması
kabul sayılmaz; aynı ürün kimliği de ayna dosyasının byte eşitliğini kanıtlamaz.
Tek bant edinimi bütün dört-il provası veya tüm 2024 özellik üretimi değildir.

## Doğrulama ve makbuzlar

Aktarım imzası/aralık/gövde/nesne değişimi/sonraki isteğin durması için 18 yeni,
mevcut aktarım/katalog için 8 test: 26 test geçti. Birleşik veri anahtarı ve
eski sonuç desteği için 7 test geçti. Bu iki ayrı test grubunun toplamı 33;
önceki tarihli testler güncel sayıya eklenmedi. Yeni kodlarda Ruff geçti.

Klasör kökü `outputs/reports/dataset/`; kimlikler ilgili `readback.json`:

| Çıktı | Klasör | SHA-256 |
|---|---|---|
| Uydu devamı | `landsat_spatial_continuation_v1/20261207T234343Z_fa71c39d` | `125fc488e5210dcd1805abbae814533cb7f4bf2d74e89087b67bc67ee2827b2f` |
| Ayrı uydu denetimi | `landsat_continuation_audit_v1/20261207T234801Z_47ad230a` | `c8c075eb741917a8f736373a128242743f298f82dbe3156a05af6b2d36173040` |
| Birleşik veri/model/arayüz puan eşitliği | `assembled_model_replay_v1/20261207T234722Z_9c88b801` | `81b55ac1cc1041737396998184e9822172d5d0e941f239275341e8f5ded36f13` |

UTC klasör adı 7 Aralık, Türkiye yerel çalışma tarihi 8 Aralık'tır.
Mevcut Word/PDF, çalışma paketi, modeller ve ham bilimsel girdiler değiştirilmedi.
Bir sonraki gerçek müdahale kişisel ERS kaydıdır. Sonrasında yalnız aynı eksik
ürün ve koşullu yerel uyumluluk işi ele alınacak; geniş 2024 üretimi, yeniden
eğitim ve gerçek yangın kabulü otomatik başlamaz.

## Manuel bant edinimi sonrası yerel kontrol

8 Aralık 2026 sonraki çalışma: araştırmacı hesabını oluşturup giriş yaptı ve
istenen ürünü indirdiğini bildirdi. Yerel dosya denetimi bu bildirimin ardından
gerçekleştirildi; hesap işlemleri asistan tarafından yapılmış sayılmaz.

- Ürün: `LC08_L2SP_176034_20220609_20220616_02_T1`, SR_B5, 99.739.999 bayt.
- Bant SHA-256: `2cdf16dad7c28e8964840245ef9001e9e315992ead47370be5052afe1e8b55b0`.
- MTL SHA-256: `91365e77e095f9c57c2b77ee162a237cc775bdcf8c1a03b0254c5404642e0b56`.
- GTiff, tek uint16 bant, 7.801 × 7.671 piksel, EPSG:32636, 30 m.
- 930 blok/59.841.471 piksel tamamen okundu; 40.528.061 sıfır olmayan DN
  gözlendi. Bu sayı bulut/kalite kabulü veya kullanılabilir bitki örtüsü sayısı değildir.
- MTL'nin Level-2 ölçeği 0,0000275 ve -0,2; Level-1 alanlarından ayrı okundu.
  Köşe piksel merkezleri, eski kırmızı bant başlığının CRS/dönüşüm/boyutu
  ve Mersin C652/R878 örnek hücresinin raster sınırları içinde olması kontrol edildi.
- Aynı SHA ile proje klasörüne kopyalandı; İndirilenler'deki asıl dosya korundu.
  Eski TIFF olmayan ayna yanıtı silinmedi/değiştirilmedi; ayna dosyasıyla
  tüm-bant byte eşitliği iddia edilmedi.

Üretici: `scripts/quality/inspect_manual_landsat_recovery.py`.
Makbuz: `outputs/reports/dataset/manual_landsat_band_review_v1/20261208T121711Z_7b483653/readback.json`.
Makbuz SHA-256: `ee90ba1b5a81c7dcfdce00bb9c573bc73c04a8966fe7ca373cf0c40cc1f687f5`.
İlk kayıt yazımı dosya-boyutu alanındaki kod hatasında durdu; boş
`20261208T121431Z_62104cca` klasörü başarı makbuzu değildir. Hata düzeltildikten
sonra bütün kontrol yeni kimlikle tamamlandı; mevcut kopyanın SHA eşitliği de denetlendi.

Bu yerel işlem sıfır ağ isteği kullandı. Tarayıcıdan edinilen dosya büyüklüğü,
otomatik aktarım günlüğünün ölçülmüş ağ tüketimi değildir. Önceki otomatik
sayaç 22.521.834 bayt/475 istekte korunur. Kalan 14 hücre–sahne eşleşmesi
henüz tamamlanmadı; bu bant tek başına NDVI/NDMI veya kalite kabulü sağlamaz.
Sonraki hazırlık aynı sahnenin NIR girdisini yerelden sağlayan ayrı devam
üreticisidir; diğer bantlar için kapanmış aktarım penceresi sıfırlanmayacaktır.
Yeni eğitim, 2024 toplu üretimi, gerçek yangın etiketi veya nihai merge yoktur.

## Dört il karşılaştırmasının tamamlanması

8 Aralık devam talimatıyla aynı 2022 örnekleminde eksik 14 eşleşme tamamlandı.
Yeni sürüm, yalnız doğrulanmış sahnenin NIR adresini yerel SR_B5 dosyasına
bağladı. Kırmızı/SWIR ve aynı sahnenin iki QA bandı eski formülle kullanıldı.
Sıfır/başka sahne bandıyla boşluk doldurulmadı. Önceki hash-bağlı kod değişmedi.

İlk yerel yürütme anonim erişim belirtecine bağlantı kuramadan durdu: sıfır yeni
bayt, bir istek; son sayaç 476. Bu uzak veri erişim reddi olarak teşhis edilmedi.
Ağ erişimi sağlanan ikinci sürüm bu tüketimi ve süreyi devraldı; ilk klasör
tekrar kullanılmadı. İkinci koşu 54,677414 saniyede tamamlandı: 17.457.583 yeni
bayt/331 istek; tüm otomatik denemeler toplamı 39.979.417 bayt/807 istek ve
186,16535 aktif saniye. Tarayıcı indirmesinin 99.739.999 baytı ayrıca kayıtlıdır;
bu büyüklük ölçülmüş HTTP aktarım günlüğü gibi toplamlaştırılmadı.

| İl / hücre | Tamamlanan eşleşme | 30 gün NDVI / NDMI farkı | 60 gün NDVI / NDMI farkı |
|---|---:|---:|---:|
| Antalya C594/R879 | 4 | 0,0000501 / 0,0000426 | 0,0000660 / 0,0000431 |
| İzmir C526/R902 | 12 | 0,0000113 / 0,0000295 | 0,0000197 / 0,0000272 |
| Mersin C652/R878 | 7 | 0,0000012 / 0,0000111 | 0,0015661 / 0,0020289 |
| Muğla C550/R879 | 10 | 0,0000091 / 0,0000387 | 0,0000137 / 0,0000233 |

Farklar yerel eksi eski yöntemdir; indeks birimindedir, başarı oranı değildir.
Her ilde yalnız bir hücre ve 1 Temmuz 2022 kesimi vardır; coğrafi/genel zaman
geçerliliği iddia edilmez. Ayrı denetim bütün yeni dosya/hash ve ağ günlüğünü,
19 eski dizinin byte eşitliğini, dört eski özet eşitliğini ve sekiz pencerenin
medyan/alan ağırlığı hesaplarını doğruladı. Yeni yerel bant yerleştirmesi ve
QA reddi dahil 28 güncel ilgili test geçti; eski model testleri tekrar eklenmedi.

Çevrimdışı ek tanıda, tam alan ağırlıklarını 255 basamakta yuvarlama/aşağı
kesme hipotezleri sınandı. Mersin 60 günlük NDMI'da yerel değere etkileri
-0,0000000052 ve +0,0000008608; eski değere 0,0020289 farkı kapatmıyor.
Bu iki hipotez Earth Engine'in gerçek uygulaması olarak sunulmadı. Farkın
kaynağı hâlâ açık; sayısal tolerans sonuca bakılarak kabul eşiği yapılmadı.

| Makbuz | Klasör / SHA-256 |
|---|---|
| Tamamlanan devam | `landsat_manual_continuation_v2/20261208T122339Z_46c06292`, `37919e565b2ab0fc93d9130d65f552aa59bbf5a0b4a1d012a76e2bc2151fcafa` |
| Bağımsız hesap/dosya denetimi | `manual_landsat_continuation_audit_v1/20261208T122521Z_75f3b8ee`, `b7319ac9a1ab9b6f914db5f8853b946457db9b339911dac623f1c1ae667a4a83` |
| Ağırlık duyarlılığı | `four_cell_weight_review_v1/20261208T122641Z_bc9bfe18`, `80aca1c3ab926dd90f8e8dbc6699ef96445600cc18861172477e6be1bcf501c4` |

Klasör kökü `outputs/reports/dataset/`. Yeni üreticiler
`continue_landsat_with_manual_band.py`, `continue_landsat_with_manual_band_v2.py`,
`audit_manual_landsat_continuation.py`, `review_four_cell_landsat_weights.py`.

### Sonraki kapsam kararı ve teslim

Deneysel 44.082 satırlık araştırma veri/model paketi hazırdır; tekrar kurulması
gerekmiyor. Bugünkü iş onun dışındaki ayrı yıl girdisi için yerel üretim
olasılığını ilerletti. Gerçek olay/PU aktarımı ve bağımsız yangın değerlendirmesi
sadece bu teknik tamamlanmayla çözülmez. 2025 kapalıdır.

Somut öneri `configs/landsat_four_cell_2024_diagnostic_proposal_v1.json`:
aynı dört hücre/1 Temmuz 2024/30–60 gün; en fazla 900 saniye, 256 MiB,
2.048 istek ve 40 tekil sahne. Eski eğitim yöntemiyle otomatik birleştirmek
yerine ayrı yerel yöntem tanısı olarak tutulacak. Ücret/bulut hizmeti,
model eğitimi/puanı, tüm 2024 üretimi veya etiket kabulü içermez.
Öneri SHA `93553a9b4c518e8f34ef3b352f68bbfa5ffab83c8ab5a107490e38b2129be72a`;
yeni yıl/örnek kapsamı olduğundan henüz yürütülmedi. Alternatif, mevcut
2018–2022 araştırma teslimini esas alıp ayrı yıl genişlemesini ertelemektir.
1 Ocak tahminine kalan 24 gün kesintisiz araç/üyelik erişimi veya bilimsel
başarı garantisi değildir; aynı kaynak/özellik engeli tekrar tekrar gizlenmeyecek.

## 2024 dört hücre tanısı tamamlandı

8 Aralık'ta somut dört hücre/2024 önerisi ardından verilen devam talimatı,
sınırlı tanının yürütme yönü olarak kaydedildi; kullanıcı açık A harfi yazmış
sayılmadı. Tarihsel öneri değiştirilmedi; yürütme kaydı yeni çıktıdadır.

Aynı dört hücrede 1 Temmuz 2024 öncesindeki 30 ve 60 gün için yalnız Landsat 8,
Collection 2 Level-2/Tier 1 ve beş bant kullanıldı. Katalog tamlığı, geçmiş
pencere ve 40 tekil sahne sınırı korundu. 2022'deki aynı alan ağırlıkları/kare
başlangıçları byte olarak kopyalandı. Eski bilimsel kod değiştirilmedi.

İlk koşu Muğla'nın son üç eşleşmesinden önce `remote_connection_failure` ile
durdu; HTML/erişim engeli kaydı yok. Tamamlanmış 30 dizi korundu. Ayrı devam
üreticisi aynı mutlak başlangıç zamanını ve 36.058.996 bayt/697 istek sayacını
taşıdı; sıfırlama veya yeni 15 dakika açılmadı. Eksik üç eşleşme tamamlandı.
Son toplam 241,422606 saniye, 39.916.925 gövde baytı/768 istek; 900 saniye,
256 MiB/2.048 istek sınırları içinde kaldı. Başarılı koşuda kullanıcıdan
manuel indirme/giriş istenmedi; ücretli bulut kullanılmadı.

| İl / hücre | Sahne eşleşmesi | 30 gün NDVI / NDMI | 60 gün NDVI / NDMI |
|---|---:|---:|---:|
| Antalya C594/R879 | 3 | 0,237906 / -0,015791 | 0,239859 / -0,011339 |
| İzmir C526/R902 | 10 | 0,531417 / 0,146657 | 0,537770 / 0,154757 |
| Mersin C652/R878 | 8 | 0,253208 / -0,057000 | 0,257014 / -0,053944 |
| Muğla C550/R879 | 12 | 0,568341 / 0,137127 | 0,578022 / 0,149903 |

Toplam 33 hücre–sahne eşleşmesi/seki̇z pencere. İndeksler boyutsuzdur; yangın
olasılığı veya başarı ölçüsü değildir. Her pencerenin medyan bileşiğinde
alan desteği %100; bu bütün tekil sahnelerin bulutsuz olması, bütün yıl veya
ilden temsil edici sonuç ya da bağımsız yangın kanıtı değildir. Bağımsız
okuyucu aynı dosyalardan sekiz medyan/alan özetini yeniden hesapladı; zaman,
indeks aralığı, destek, hash ve kapanmış log kontrolü geçti. 31 güncel ilgili
test; bunların üçü kesim anındaki/gelecekteki sahnenin dışlanması, sıfır destek
halinde eksik değerin korunması ve sahnesiz pencerenin reddini kapsıyor.

### Ağ günlüğü sınırlaması

Ek zincir denetimi, ilk dört katalog sorgusunun ayrıntılı istek kayıtlarının
raster alt sürecinin günlüğü tarafından üzerine yazıldığını buldu. Sayısal
sayaçlar taşınmış; bu dört sorguya ait 1.552.982 bayt toplamda yer alıyor ve
kalan 5–768 numaralı kayıtlar kesintisiz. Ancak ilk dört yanıtın ayrıntısı
saklanmadığından bütün tekil ağ isteklerinin eksiksiz denetlendiği iddia
edilmez. Devamda 30 dosyanın byte eşitliği ve başlangıç saati doğrulandı.
Sonraki üreticide katalog/ağ günlüğü ayrı korunmalı; bu bulgu yeni indirme
başlatmak veya eski makbuzu elle değiştirmek için gerekçe değildir.

### Makbuzlar ve teslim etkisi

Klasörler `outputs/reports/dataset/` altındadır.

| İş | Klasör | SHA-256 |
|---|---|---|
| Kısmi ilk koşu | `four_cell_2024_diagnostic_v1/20261208T131616Z_2cc8ad64` | `4dda66e382dea36a2bdf9d5c67ccd200b8f8f7ff035875432581c80f1a4cc7e9` |
| Tam devam | `four_cell_2024_continuation_v1/20261208T131957Z_cdf30f9c` | `6638a457939c18dea3f25b9308a01f343ef20a164fbc542c65ebba556d75302b` |
| Bağımsız özet denetimi | `four_cell_2024_audit_v1/20261208T132035Z_5cd61f9b` | `33eabec076aa53573b06e88fdbc161d8bdbe48a4cff8dd963608d45e9ccdb3a7` |
| Zincir/günlük sınırlaması | `four_cell_2024_chain_audit_v1/20261208T132255Z_48546c52` | `07e7632ebef3f7ef82b432006758bfc596492227119d6d50fd2b62dd94353c7e` |

Yerel yol artık dört hücrede iki ayrı yıl için çalıştırıldı. 2022 Mersin'deki
eski–yerel fark açıklanmadı; otomatik özellik kabulü veya eski eğitim yöntemiyle
sayısal eşdeğerlik iddiası yok. 44.082 satırlık önceki paket değiştirilmedi;
yeni model puanı, eğitim, 2025 erişimi, yeni etiket veya final merge yapılmadı.

Sıradaki somut araştırma önerisi
`configs/four_cell_july_2024_research_proposal_v1.json`:
1/8/15/22/29 Temmuz 2024 kesimleriyle aynı dört hücrede aylık günlük inceleme,
mevcut 8 günlük taşıma kuralı, en fazla 124 anahtar ve dokuz mevcut modelde
en fazla 1.116 sonlu puan. Eksik/meteoroloji kalitesini geçemeyen satırlar
korunacak ve puansız kalacak. Yeni öğrenme yapılmayacak. Yeni edinim penceresi
900 saniye; önceki 2024 tüketimi dahil 256 MiB/2.048 istek, en fazla 80 tekil
sahne; tamamlanmış diziler korunacak. Yerel puanlama en fazla 900 saniye.
Bu, yöntem farkını açık tutan ayrı araştırma deneyidir; gerçek yangın AP'si,
yüzde risk, bütün yıl doğrulaması veya nihai veri kabulü olmayacak.
Öneri SHA `15557b7aa7983b2d554f3a8fb2a4b073e14c9a3c486a4ed66ac06a2e2e059a92`.
Yeni haftalık kapsam/model puanı kararı kullanıcıya sunuldu; henüz yürütülmedi.

## Bütünleşik bitirme teslimi ve hızlandırma

8 Aralık araştırmacı, veri hazırlığı sonrasında eğitim/değerlendirme, web sitesi
ve Power BI dosyasının da teslim kapsamında olduğunu açıkça teyit etti.
Önceki yol haritasındaki Power BI'ın yalnız seçenek olması güncel talebi
karşılamıyor. Yeni plan `configs/graduation_delivery_plan_2026_12_08.json`;
önceki tarihli planlar sonuçlandırılmış veya başarılmış gibi değiştirilmedi.

Mevcut durum: araştırma tablosu, dokuz eğitilmiş koşullu XGBoost, kayıtlı
2022 sonuçları, haritalı HTML prototipi ve 27 sayfalık rapor taslağı mevcut.
Nihai bilimsel veri/model kabulü, tamamlanmış web uygulaması ve native Power BI
raporu aynı şey değildir. Özellikle web ve BI son veri genişlemesini bekleyip
kalan günlere sıkıştırılmayacak. Eğitim süreci yeniden başlaması gereken
boş bir aşama gibi sunulmayacak; eski eğitimlerin protokol/sınırları korunacak.

| Plan hedefi | Somut çıktı |
|---|---|
| 12 Aralık | Araştırma teslim kapsamı, veri/model sürümleri ve ortak uygulama veri sözleşmesi net; opsiyonel dallar kritik yolu bloke etmiyor |
| 18 Aralık | Web uçtan uca kullanılabilir; Power BI ilk native dosyası açılıp veri yenilemesi doğrulanmış; raporlanacak deney kapsamı açık |
| 24 Aralık | Veri/model/web/BI aynı kaynak sürümüne bağlı; gerekli işlev ve aktarım kontrolleri tamam |
| 29 Aralık | Raporun güncel sonuçları, demo ve taşınabilir teslim adayı hazır |
| 30–31 Aralık | Düzeltme ve paketleme payı; planlı yeni araştırma dalı yok |

1 Ocak hâlâ yaklaşık tarihtir. Hedefler aktif oturumlara ve erişime bağlı;
günlük üyelik/kota erişimi veya kullanıcıdan sürekli prompt varsayılmaz.
Kritik bilimsel kanıt eksikliği takvim baskısıyla kabul edilmiş sayılmaz.
12 Aralık sonrası yeni araştırma dalı için teslimi engelleyen gerekçe ve
hangi düşük öncelikli işi ikame ettiği açıklanacak; kalite kuralı düşürülmeyecek.

### Bu oturumun somut uygulama işi

`configs/analytics_delivery_contract_v1.json` ile tek ortak sunum kaynağı
hazırlandı. `scripts/quality/build_analytics_delivery.py` mevcut hash-bağlı
çalışma paketinden aşağıdaki JSON tablolarını üretti:

| Tablo | Satır | Anlamı |
|---|---:|---|
| FactDataset | 44.082 | Mevcut 27 özellik ve eksiklik/gözlem kalite bilgisi |
| DimCellDay | 46.220 | Veri ve skor takvimlerinin ortak anahtar boyutu; yeni eğitim örneği değil |
| FactScore | 80.604 | İki ayrı takvim × dokuz ayarda mevcut ana model puan kayıtları; null dahil |
| DimScenario | 9 | Korunan gruplama ayarları |
| DimCohort | 2 | Dört il ve ayrı Mersin takvimi |

FactScore'da 60.930 sonlu, 19.674 puansız kayıt var. Bunlar yeni tahmin veya
bağımsız yangın sayısı değildir. Kaynak takvimlerinin ortak anahtarları
çift sayılmıyor; araştırma tablosu dışında kalan 2.138 skor takvim anahtarı
ayrı varlık bilgisiyle korunuyor. Bu nedenle 46.220, 44.082'nin genişletilmiş
bilimsel eğitim tablosu olarak sunulmaz. İlişkiler boyuttan olguya tek–çok;
puan tablosuna doğrudan bağlayıp veri satırı sayısını dokuzla çoğaltmak yasak.
Gerçek Y/accepted L oluşturulmadı; bilinmeyen gözlem ve negatif yasağı korunur.

Ayrı okuyucu, kaydedilen JSON'dan 1.190.214 özellik değerini kaynak Parquet'le
ve 80.604 ana puan/null kaydını özgün arayüz JSON'uyla birebir karşılaştırdı;
anahtar, boyut üyeliği, kalite bayrakları ve satır tekilliği geçti. Yeni bilimsel
üretim, model çağrısı veya eğitim yapılmadı. Ortak sunum katmanı tamamlandı;
web ve Power BI son dosyaları bu oturumda tamamlandı diye raporlanmıyor.

Çıktı: `outputs/reports/dataset/analytics_delivery_v1/20261208T140328Z_36e3fae7`.
Makbuz SHA `e7f1b95586313990ba2c023ea439393dda974260b154b0c3a809ee09244c0bfb`.
Ayrı audit: `analytics_delivery_audit_v1/20261208T140435Z_f3c57f61`;
üretici `scripts/quality/audit_analytics_delivery.py`.

### Web ve Power BI kabulü

Web: il/tarih/ayar filtresi, coğrafi hücre, puan/özellik ayrıntısı,
eksik/hesaplanamayan durum, sürüm/kapsam açıklığı, yerel açılış ve gerçek
browser kontrolleri. Kayıtlı araştırma puanı canlı yangın tahmini diye sunulmaz.
Sunucu/hosting, veri toplama veya ücretli yayın bu planla başlatılmadı.

Power BI: native dosya, ilişkiler, kapsam/kalite, tarih/il ve mevcut modellerin
araştırma sonuçları, taşınabilir kaynak yolu ve Desktop'ta açılış/yenileme.
CSV/JSON aktarımının hazır olması Power BI dosyasının tamamlanması değildir.
Power BI Desktop standart dosya yolu ve uninstall kayıtlarında bulunmadı;
ilk Store sorgusu izinle durdu, yetkili tekrarı boş döndü. Bu, alternatif
kurulum yerlerinin yokluk kanıtı değildir. Native üretim/doğrulama sırasında
kurulum gerekiyorsa somut müdahale hazırlanacak.

Microsoft'un resmî belgesi PBIP metin tabanlı proje düzenini ve Desktop'ta
PBIX/PBIP açma–kaydetme yolunu açıklıyor; native dosya son kontrolü teslim
ölçütü olarak tutuldu. Erişim: 8 Aralık 2026.
[Microsoft Learn](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview).

### Korunan sınırlar

Ana bilimsel hedef, kaynak/PU aktarımı ve bağımsız değerlendirme açıkları,
kapalı 2025 ve rapora bağlı nihai etiketli birleştirme onayı korunur.
Yeni genel hızlandırma talimatı, bekleyen Temmuz 2024 deneyindeki haftalık
kapsam/model puanına açık yanıt sayılmadı; bu seçenek ana web/BI hattını
bekleten ilerleme kapısı yapılmayacak. İnsana rutin sayım/ekran testi verilmez;
alan yorumu, bilimsel karar ve gerçek kişisel erişim adımları ayrıca sorulur.

## Harita ana ekranının ilk çalışan sürümü

8 Aralık devamında kullanıcı ana ekran tercihini **harita** olarak seçti.
Görsel düzenin diğer tercihleri kesinleştirilmedi. İlk teknik sürüm mevcut
ortak sunum katmanına bağlandı; eski HTML prototipi/inceleme paketleri ve
bilimsel dosyalar değiştirilmedi. Çalışma yereldir; dış yayın/hosting açılmadı.

### Ne yapıldı ve nasıl kullanılır

- İl, tarih, kayıt grubu ve inceleme ayarı seçimi.
- Haritada filtreye uyan 5 km hücreler; tıklayınca ilgili bölgenin kayıtları.
- Gün seçildiğinde sıcaklık, yağış, örtü ve bitki indeksleri dahil 27 alan.
- 50 satırlık sayfalama, tüm alana dönme ve seçili bölgeyi büyütme.
- Boş puanlar “Hesaplanmadı”; eksik bilgiler korunuyor. Mavi şekiller konum
  gösteriyor, risk sınıfı oluşturmuyor. Gruplama ayarı üretim modeli seçmiyor.
- Ekran adları sade Türkçe. Alan/hacim kesirleri yalnız gösterimde yüzdeye
  çevriliyor; kaynak/API değerleri korunuyor. Eşleşmemiş il alanı silinmedi,
  teknik kod yerine “İl bilgisi eşleşmemiş” etiketiyle gösterildi.

Başlatıcı `scripts/web/start_research_site.cmd`; depo kökünden eşdeğer komut:

```powershell
.\.venv\Scripts\python.exe scripts/web/serve_research_site.py --port 8765
```

Adres `http://127.0.0.1:8765`. Yalnız yerel bilgisayara bağlanır; ortam/ham veri
klasörlerini listelemez, yalnız tanımlı kaynak ve sayfa yollarını sunar.
Eğitim/tahmin endpoint'i veya model yüklemesi yok. Yeni kütüphane kurulmadı.
Oturum sonu test sunucusu durduruldu ve geçici kontrol sekmesi kapatıldı;
adres açık bir arka plan hizmeti olarak bırakılmadı.

### Kontrol sonuçları

12 test: kayıt gruplarının ayrı sayılması, sıfır puan/null farkı, il/tarih/hücre
filtresi ve sayfa sınırı, bozuk tarihin reddi, aktarımda olmayan ayrıntının
uydurulmaması, hash'i değişmiş kaynağın reddi ve yalnız tanımlı HTTP yolları.
İlk kısıtlı ortamda loopback bağlantısı WinError 10013 nedeniyle engellendi;
yetkili tekrar bütün 12 testi geçirdi. Bu geçici ortam engeli ürün hatası
veya sağlayıcı erişim reddi olarak sunulmadı. Python Ruff ve JS sözdizimi geçti.

Gerçek HTTP yanıtları dokuz ayar/iki takvimde toplam 18 sayım için kaynakla
karşılaştırıldı. Varsayılan dört il: 6.573 kayıt, 4.841 sonlu puan ve haritada
185 hücre. Mersin: 2.038 kayıt/1.576 sonlu puan; 1 Temmuz 2022 filtresi yedi
kayıt. C634/R862 hücresinin 1 Temmuz ayrıntısı kaynak JSON'la tam eşleşti.

Asistan gerçek tarayıcıda görünümü ve il/tarih seçimini, harita tıklamasını,
27 alanın açılmasını, 51–100 sayfasına geçişi, ayrı Mersin takvimini ve
filtre temizlemeyi gördü. Kontrol anında tarayıcı hata kaydı boştu. 390 px
incelemesinde belge yatay taşmıyor; viewport başlangıç durumuna geri alındı.
Bu tarayıcı kontrolü kullanıcı/uzman yangın doğrulaması değildir.

Makbuz `outputs/reports/dataset/web_map_first_v1/20261208T142739Z_f4fcbd26/readback.json`,
SHA `fdac0ee550904cf35fd19965c6738f30f54829c32f0eb4723fd64393c4b1ec48`.
Önizleme `web_map_first_v1/20261208_review/harita_onizleme.jpg` (56.487 bayt).
Yeni kaynaklar: `src/wildfire_risk_prediction/presentation_api.py`,
`web_assets/index.html`, `web_assets/app.js`, `web_assets/style.css`,
`scripts/web/serve_research_site.py`, `scripts/quality/review_research_site.py`.
Eski hash-bağlı harita geometrisi ve map çizicisi doğrulanarak yeniden kullanıldı.

İlk çalışan uygulama veri bağlantısını tamamlıyor. Tasarım/özelleştirme ve
kullanıcı akışı tercihleri araştırmacıda; uygulama henüz nihai web teslimi,
canlı tahmin veya doğrulanmış yangın riski ürünü sayılmaz. Eğitim ve Power BI
manuel kullanıcı iş bölümünde kaldı. Temmuz 2024 yeni deney önerisi çalıştırılmadı.

## Ürün amacına dönüş ve veri hazırlığının gerçek durumu

8 Aralık son kullanıcı açıklaması: amaç, konum ve gidilecek günler için
gelecek orman yangını riskini gösteren bir ürün. Önceki web işi geçmiş veri
inceleme ekranına yönelmişti; bu, istenen ürüne hazır olunduğu anlamına
gelmiyor. Web geliştirmesi durduruldu; mevcut kod silinmeden yardımcı
prototip olarak korundu. Geçmiş veri panosu kullanıcı tarafından Power BI'da
hazırlanacak. Önceki paralel web/BI takvimi bu yeni önceliğin yerine geçmez.

### Mevcut veri üzerine yeniden okuma

`scripts/quality/review_forecast_dataset_readiness.py`, birleşik tablonun
ve beş parça raporunun SHA kimliklerini kontrol edip mevcut 2018–2022
Parquet'ini okudu. 2025, yeni model, tahmin veya nihai merge açılmadı.
Önceki 8 GB kaynakların tamamı yeniden taranmış gibi raporlanmaz; bu
mevcut tablo ve bağlı parça raporlarının ürün amacıyla hazırlık kontrolüdür.

| Kontrol | Sonuç |
|---|---:|
| Araştırma satırı / hücre | 44.082 / 822 |
| 27 özelliği tam / en az biri eksik satır | 41.358 / 2.724 |
| Gerçek hedef alanı dolu satır | 0 |
| Kabul edilmiş L alanı dolu satır | 0 |
| Günlük gözlem durumu bilinmiyor | 44.082 |
| Negatif etiket izni olan satır | 0 |
| Canlı kullanım izni olan satır | 0 |
| Hava ve iki bitki penceresinde kayıtlı yayımlanma zamanı | Her birinde 0 |

Son satır, bu verilerin tarihte hiç yayımlanmadığı anlamına gelmez;
mevcut tabloda tahmin anında erişilebilirlik kanıtının kayıtlı olmadığını
gösterir. Boş Y/L, bütün PU yöntemlerinin imkânsızlığını kanıtlamaz;
mevcut kaynak seçimi/gürültü/bağımsız değerlendirme koşulları hâlâ açık.
Hücre–aylar kaynak/aday bağlamıyla seçildiği için genel yangın sıklığı ve
kalibre yüzde bu sayılardan doğrudan çıkarılamaz. Önceki dokuz sıralama
modeli gerçek 24 saatlik yangın olasılığı modeli olarak kabul edilmedi.

Makbuz `outputs/reports/dataset/forecast_dataset_readiness_v1/20261208T150314Z_5e457d38/readback.json`.
Üretici ve bütün okunan kaynak kimlikleri bu dosyada. Yeni doğrulanmış
etiketli veya canlı ürün için %100 hazır veri seti yoktur.

### İstenen ürünün veri gereksinimleri

`configs/prospective_product_data_requirements_v1.json` bir gereksinim
hazırlığıdır, kabul edilmiş yöntem veya veri edinme yetkisi değildir:

- **Gerçek hedef ve örnek seçimi:** yeni başlangıç/devam eden yangın ayrımı,
  yerel orman/çalı bağlamı, zaman/konum hatası, gözlenmeyen günlerin durumu,
  gerekçeli PU varsayımları ve bağımsız değerlendirme kapsamı.
- **Tahmin anında mevcut girdiler:** meteoroloji sağlayıcısı/modeli, tahminin
  üretildiği saat, erişim saati, geçerli olduğu gün ve tahmin ufku. Sonradan
  gerçekleşmiş hava bilgisini daha önce biliniyormuş gibi kullanmama.
  Mevcut 11 hava alanı, 14 günlük yağış ve toprak suyu için uyum ayrıca gerekir.
- **Zaman ve konum:** önce mevcut 24 saatlik hedef; sonraki günlerin her biri
  ayrı ufukta sınanacak. Türkiye yerel gün başlangıcı mevcut 00:00 UTC
  hücre–gün sözleşmesiyle sessizce eş tutulmayacak. Seçilen konum 5 km hücreye
  bağlanır; bir dağ evinin metre ölçeğinde olasılığı elde edilmiş sayılmaz.
- **Değerlendirme:** il/yıl/mevsim, özellikle kış, farklı yerlerde aktarım,
  eksik durumda sonuç vermeme ve uygun yangın-hava referansı. Yüzde varsa
  gerçek sıklıkla uyumunun gösterilmesi gerekir. Risk rengi tek başına
  hedef veya değerlendirme açığını çözmez.

Ürün yönü teknik açıdan uygulanabilir; mevcut verinin bugünkü bilimsel
kanıtı bu sonuca henüz yeterli değildir. Kullanıcının ana amacını hava
tehlike indeksine çevirmek veya başka etiket hedefi seçmek otomatik yapılmaz.
Yeni bilimsel seçenekler gerekçe/yarar/sınırla sunulacak. Üniversite/kurum
ile yeni yazışma istememe tercihi korunur; açık kaynaklara devam edilir.

### Resmî kaynakların desteklediği ayrım

ECMWF ERA5-Land, geçmişi yeniden analiz eder ve güncellemeleri yaklaşık
beş gün geriden gelir; tek başına bugün/yarın için canlı veri akışı değildir.
[ECMWF](https://www.ecmwf.int/en/era5-land).
NASA, uydu geçiş aralarında biten veya bulut/duman/ağaç altında kalan
bazı yangınların tespit edilemeyebileceğini açıklar; tespit yokluğu
negatif yangın etiketi yapılmaz.
[NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/alerts/notes.php).
EFFIS sayısal hava tahminleriyle gelecek günler için yangın tehlike
indeksleri üretir. Bu, günlük konumsal tahmin fikrinin yapılabilirliğine
örnektir; bizim modelimizin doğruluğu veya gerçek tutuşma olasılığı değildir.
[EFFIS](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast).
Erişim: 8 Aralık 2026. Benzer ürünün varlığı nedeniyle günlük harita tek
başına literatürde yenilik iddiası yapılmaz; katkı karşılaştırma ve ölçüm ister.

Sonraki öncelik hedef/gözlem-PU ve canlı girdi uygunluğu; daha fazla web
özelleştirmesi veya küçük aynı-yıl indeks denemesi değildir. Eğitim ve
Power BI kullanıcı tarafından yönergelerle uygulanacak. Mevcut dosyalar,
model geçmişi, kapalı 2025 ve rapora bağlı final merge kapısı korunur.

## Açık kaynak taraması ve gerçek tahmin verisinin ilk hazırlığı

8 Aralık devamında bağımsız veri hazırlığı sürdürüldü. Yeni model, puan,
etiket veya web çalıştırılmadı. Altı kaynak kaydı ve özellik uyum matrisi
[kaynak incelemesinde](research/prospective_source_review_2026-12-08.json).
Bu tarama bütün dünyadaki açık kaynakların tükendiği iddiası değildir.

### Yapılan veri işi

Mevcut Muğla araştırma hücresi C550/R879 için 1 Temmuz 2024 00 UTC
başlangıçlı ECMWF IFS tahmininin beş saatlik değişkeni alındı: sıcaklık,
çiy noktası, rüzgâr, yağış ve üst toprak nemi. Kişisel konum kullanılmadı.
İlk 24 zaman adımı son yağış aralığını kapsamıyordu; 25 sınırla 24 tam
aralık hazırlandı. Başlangıçtaki boş yağış değeri, pencere öncesine ait
olduğu için korunarak hesap dışında kaldı; eksik değer sıfır yapılmadı.
Bu tek örnekte gelecek 24 saat toplamı 0 mm. Genel yangın veya hava sonucu
değil, yalnız bu hücre/nümerik tahmin örneğinin değeridir.

Ham yanıttaki 125 değer ve 25 zaman ayrı okuyucuyla hazırlanan kayıtlarla
birebir eşleşti; 24 yağış aralığı ayrıca kontrol edildi. On davranış testi
ve Ruff kontrolü geçti. Yanlış birim, eksik/tekrarlı saat, saat dilimi
çatışması, sonsuz değer ve erişim zamanının sonradan olması kontrolleri var.
Bir tarih yazmak, gerçek yayımlanma kanıtı sayılmıyor. İlk hazırlayıcıdaki
bu metadata açıklığı yeni çevrimdışı sürümde düzeltildi; eski çıktılar ve
bilimsel değerler değişmedi. Gerçek yayımlanma zamanı hâlâ bilinmiyor.

| Yerel kayıt | Kimlik / kapsam |
|---|---|
| İlk kaynak örneği | `prospective_sources_probe_v1/20261208T151721Z_0a6c3579`; iki başarılı istek / 5.781 gövde baytı |
| 25 adımlı ham yanıt | `forecast_staging_sample_v1/20261208T152052Z_70775c9d`; 1.558 bayt, SHA `4eefb1f5266229e4380925ad18f72655021c2508dc87cc3b58e136372afa21c4` |
| Çevrimdışı hazırlık ve ayrı denetim | `forecast_staging_audit_v2/20261208T152859Z_cc8732c9`; makbuz SHA `d4c2858020a1290ebd055a18de2463aabdc091de0b21520cbd2fbb088c79bd41` |

Yollar `outputs/reports/dataset/` altındadır. İlk 25 adım denemesi ağ
yanıtından sonra Windows metin kodlaması nedeniyle birim kontrolünde durdu;
gövdesi saklanmadı. Düzeltmeden sonra tekrar alındı. Bilinen toplam dört
istek var; kayıp ara gövde nedeniyle eksiksiz toplam bayt defteri iddiası
yok. Son çevrimdışı denetim yeni ağ isteği yapmadı.

### Bu örnek neden eski tabloya hemen eklenmedi?

Sağlayıcı bir nokta/grid değeri veriyor; eski meteoroloji 5 km hücrenin
alan ortalamasıdır. Yeni 24 saat yağışı geleceğe, eski 24/72/168/336 saat
yağışları geçmişe bakar. Bunlar aynı sütuna yazılamaz. Model/alan/zaman
uyumu ve önceki 14 günlük yağış kaynağı hâlâ tanımlanmalıdır. Bitki örtüsü
bu hava yanıtında yok; görüntünün çekilme/yayımlanma zamanı ayrı kalır.
Yeni örnekte canlı model girdisi olarak kabul edilen satır sayısı sıfırdır.

Open-Meteo tek koşu ECMWF arşivi Mart 2024'ten başlıyor; 2018–2023
eğitimini bu hizmet tek başına kapsamaz.
[Tek koşu belgesi](https://open-meteo.com/en/docs/single-runs-api),
[yağışın önceki saat tanımı](https://open-meteo.com/en/docs).
GDEX GFS arşivinin belgeleri 2015'ten başlayan, üç saatlik adımlı ve
0,25 derece gridli tahminler ile 2018–2023 yıl gruplarını gösteriyor.
Bu daha eski yıllar için aday edinim yoludur; örnek dosya erişimi, derinlik,
değişken kapsamı ve alan uyumu henüz yerelde doğrulanmadı.
[GDEX arşivi](https://gdex.ucar.edu/datasets/d084001/).
TIGGE de tarihsel alternatif; resmî FAQ 48 saat erişim gecikmesi ve eski
yüzey kontrol verilerinde eksik tarihler bildiriyor. Bu nedenle başlangıç
saati erişim saati yapılmaz; canlı kullanım daha eski koşu/uygun ufuk ister.
[TIGGE FAQ](https://confluence.ecmwf.int/spaces/TIGGE/pages/40797492/FAQ).

### Yangın hedefinde elde edilen ve elde edilemeyen kanıt

5 Aralık tarihli yeni Mersin çalışması, kurum kayıtlarında başlangıç
tarihi/saati ve 2016'dan itibaren koordinat bulunduğunu anlatıyor. Fakat
incelenen yayınevi sayfasında indirilebilir olay tablosu/DOI bulunmadı;
yeniden kullanım kurum koşullarına bağlı. Planlanan anonim koordinatlar
0,1 dereceye yuvarlanıyor. Çalışmanın sonucu, yangın çıktıktan sonraki
nihai büyüklük; bizim ertesi gün yeni yangın hedefimiz değil.
[Yayınevi metni](https://www.mdpi.com/2073-4433/17/12/1205).
Bu arşiv mevcut yerel Mersin/WF kaynağından farklıdır; alan açıklamaları
yerel kayda aktarılamaz. Yeni kurumsal/yazar yazışması açılmadı.

Küresel tutuşma nedeni çalışmasının açık Zenodo kaydında 9.315 baytlık
yazılım ZIP'i listeleniyor. Metadata alındı; olay verisi edinilmiş sayılmadı,
ZIP indirilmedi/çalıştırılmadı.
[Makale](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2026GL124075),
[kod kaydı](https://doi.org/10.5281/zenodo.21400143).
Mersin'de ertesi gün yüksek FWI sınıfını öğrenen ayrı çalışma da gerçek
yeni yangın başlangıcı etiketi sağlamaz; o hedefe geçmek yöntem değişikliği
olur. Literatürdeki yüksek AP bizim yangın başarımımız olarak aktarılamaz.
[FWI çalışması](https://www.nature.com/articles/s41598-026-68923-7).

Bu devamda kabul edilen yeni Y/L veya bağımsız olay kaydı sıfırdır.
Mevcut 44.082 satırın 41.358 tam özellikli olması korunuyor; veri seti
gerçek yangın ürünü için bitmiş ilan edilmedi.

### İnsan kararı gereken nokta

Bir sonraki büyük veri üretimini seçmeden önce hedef/edinim yönü
netleşmelidir. Bu, rutin sayım veya kullanıcıya yazılım testi yaptırma
değildir; aşağıdaki yollar aynı bilimsel hedef değildir:

1. **Gerçek yeni orman yangını hedefini korumak:** konum, başlangıç günü/
   saati, koordinat rolü ve hata sınırı, kayıt birimi ve kapsanan dönem/alan
   açıklamaları olan referans kayıt edinimi yolunu yeniden açmak. Kurumsal
   talep veya yazar açıklaması yanıt/kapsam garantisi vermez; kamuya açık
   yeni bir uygun kaynak da bu ihtiyacı karşılayabilir. Yazışma tercihinin
   değiştirilmesi araştırmacı kararıdır; şu an gönderim yetkisi yoktur.
2. **Yalnız mevcut açık verilerle gözlenebilir vekil hedefe geçmek:** ertesi
   gün katalogda yeni bir orman/çalı uydu adayı bulunmasını tahmin etmek.
   Katalogda kayıt olmaması, yalnız bu kayıt hedefinin yokluğudur; gerçek
   yangın yokluğu yapılmaz. Sensör/gözlem ve devam eden yangın belirsizliği
   korunur. Bu, gerçek tutuşma olasılığına eşit değildir; başlık, değerlendirme
   ve ürün açıklaması buna göre sınırlandırılmalıdır. Henüz seçilmedi.

Ana ürün amacını korumak açısından ilk yol önerilir; süre ve veri garantisi
yoktur. İkinci yol bitirme için daha sınırlı bir araştırma sunabilir, fakat
asistan hedefi kendiliğinden değiştirmez. Mevcut PU araştırması bir ara
seçenek olarak korunur; gerçek yangına aktarımı doğrulanmış sayılmaz.
Araştırmacının yeni yön kararı gelmeden etiket üretimi veya nihai etiketli
birleştirme yapılmayacak. Hedef kararı, ayrıca gereken son parça kontrolü
ve rapora bağlı nihai merge onayının yerine geçmez.

## Yeni yazışma olmadan devam ve eksik girdi iş listesi

8 Aralık son kullanıcı tercihiyle üniversite üzerinden resmî yazı ve
bireysel OGM e-posta yolu şimdilik kapalı. Taslak gönderilmedi; telefonla
alıcı öğrenme önerisi etkin görev değil. Açık/yerel kaynaklarla veri
hazırlığı ve önceki koşullu PU araştırması sürdürülecek. Bu tercih gerçek
24 saatlik yangın hedefini uydu kaydı hedefiyle değiştirmiyor; bağımsız
değerlendirme ve PU varsayımlarını doğrulamıyor. Kurum talebi bu yolda
zorunlu bir ilerleme kapısı yapılmayacak; bilimsel sınırlar korunacak.

### Bu devamda yapılan somut veri hazırlığı

Mevcut 44.082 satırlık Parquet'in ve hava/bitki parça raporlarının hash'leri
kontrol edildi. Aynı 2018–2022 kohortunun eksik satırları, hangi kaynak
bağlamında araştırılacağını gösteren ayrı CSV listelerine çıkarıldı.
Eksik değer tamamlanmadı, ana veri değiştirilmedi veya yeni veri indirilmedi.

| Birim | Sayı ve anlam |
|---|---|
| En az bir özelliği eksik hücre–gün | 2.724 |
| Havası eksik hücre–gün | 1.374; 28 farklı hücre |
| Bitki örtüsü eksik hücre–gün | 1.380 |
| İki grupta ortak hücre–gün | 30 |
| 30 günlük bitki penceresi planlama grubu | 128 hücre–ay; 1.380 gün–pencere kaydı |
| 60 günlük bitki penceresi planlama grubu | 12 hücre–ay; 121 gün–pencere kaydı |

140 bitki grubu gerçek görüntü veya bağımsız yangın sayısı değildir.
Eksik bitki kayıtlarında snapshot kimliği/tarihi de boş olduğu için
kaynak penceresi uydurulmadı. Aynı hücrenin farklı yıllardaki eksikleri
tek kaynak gibi birleştirilmedi; hücre–ay yalnız iş planlama bölmesidir.
İlk v1'de boş snapshot kimliklerinin yıllar arasında ortak grupta toplanması
görüldü; kaynak penceresi yorumu için kullanılmadı. Ayrı v2 bu durumu
düzeltti. V1 çıktı/kod tarihsel tutulur; güncel liste ve denetim v2'dir.

Havası eksik 1.374 satırın kayıtlı geçerli alan payı sıfırdır. Bu sonuç
tek başına fiziksel nedeni veya dosya aktarım hatasını açıklamaz; hava
değerlerini sıfırla doldurmak için gerekçe değildir. Ayrıca hava vektörü
dolu 7.256 satır mevcut tam-alan ana meteoroloji kuralını geçmiyor.
Değişkenlerin dolu olmasıyla kaynak kapsamının yeterliliği ayrı tutuldu;
alan eşiği değiştirilmedi. 41.358 tam özellikli satır sayısı da değişmedi.

Yeni üretici `scripts/quality/prepare_missing_input_queue_v2.py`;
ayrı denetçi `scripts/quality/audit_missing_input_queue.py`, CSV'leri
standart okuyucuyla ve kaynak satırlarını ayrı sayaçlarla karşılaştırdı.
2.724 anahtar/eksiklik bayrağı ve bütün hücre–ay pencere sayıları eşleşti.
Ruff kontrolleri geçti; model/test yılı/etiket işlemi yapılmadı.

Güncel dizin `outputs/reports/dataset/missing_input_queue_v2/20261208T161224Z_fe126378`:

- `readback.json` SHA `330045f15ce36e9a6966bdee9a6675a4c02749aa43db710cd51ddf0dcbc03a3d`.
- `independent_audit.json` SHA `0541ff5234c5c61820059009d93961e9f14cd808f1936a7ee5e369c95c381bd7`.
- `missing_research_days.csv`, `weather_cells.csv`, `vegetation_windows.csv`.

Bu iş binlerce günlük satırı aynı kaynak bağlamında izlemeyi kolaylaştırır;
2.724 eksik satırın onarıldığı veya 168 adım kaldığı anlamına gelmez.
Sonraki veri işi bu listelerde kaynak kapsamı ve mevcut yerel girdi
uygunluğunu incelemektir; bulut/eksik görüntü nedeni varsayılmayacak,
başka günün değeri kopyalanmayacak. Yeni geniş indirme veya eski modelleri
tekrar çalıştırma bu kayıtla açılmaz. Asıl hedef/gözlem-PU aktarımı ve
tahmin anında erişilebilirlik ayrı bilimsel açıklar olarak kalır.

## Ürün seçenekleri ve yazışma tercihinin açıklığı

8 Aralık sonraki açıklamada kullanıcı bireysel veri taleplerine açık olduğunu,
yalnız üniversite/öğrenci işleri üzerinden resmî yazı yolunu istemediğini
belirtti. Önceki bütün bireysel iletişimi kapatan yorum bu açıklamayla
düzeltildi. Gönderimleri araştırmacı yapar. Alternatif ürün fikirlerinin
değerlendirilmesi istendi; henüz hedef/ürün değişikliği seçilmedi.

| Yön | Ölçülecek hedef / ürün çıktısı | Veri ve mevcut çalışmaya etkisi |
|---|---|---|
| Mevcut amacı koruma | Yeni yangının 24 saatlik riski | Bireysel veri edinimi yardımcı olabilir; mevcut gerçek hedef değerlendirmesi ve gürültü/örnek seçimi açıkları korunur |
| Yakın ürün alternatifi: orman koşulları ve yangına elverişlilik | Hava tahminine dayalı yangın tehlikesi; ayrıca gelecekteki uydu bitki nem indeksi için ölçülebilir regresyon önerisi | Mevcut hava/arazi/NDVI/NDMI altyapısı yararlı; gelecek, mevcut girdiyle örtüşmeyen NDMI hedefi ve tahmin anı veri sözleşmesi yeniden hazırlanmalı |
| Ayrı ürün: yangın sonrası yeşillenme izlemesi/öngörüsü | Haritalanmış yanık alanlarda sonraki dönem uydu yeşillik indeksinin değişimi | Kesin tutuşma saati ve yangınsız gün etiketi ana hedef olmaz; yanık alan, zaman serisi ve uygun örnek sayısı ayrıca kontrol edilir; yeni hedef tablosu gerekir |

İkinci yön mevcut konum/gün kartı fikrine yakın öneridir; uygulanabilirliği
ve teslim süresi henüz kanıtlanmadı. Uydu NDMI değeri ölçülmüş mutlak yakıt
nemi yüzdesi veya gerçek yangın olasılığı değildir. Gelecek indeksin tahmini
ayrı bir yapay zekâ hedefi olabilir; mevcut 30/60 günlük pencereyle hedefte
aynı görüntülerin paylaşılması önlenecek. Uydu tahmini iyileşirse bu yalnız
ilgili indeks için ölçüldüğü karşılaştırmaya atfedilecek, yangın başarımı
olarak raporlanmayacak. Sadece FWI formülünü taklit eden modelin yüksek
başarısı da gerçek yangın başarımı sayılmaz. Üçüncü yönde yeşillenme, ağaçların
ve bütün ekosistemin eski hâline döndüğünün doğrudan kanıtı değildir.

[EFFIS'in resmî açıklaması](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
nümerik hava tahminlerinden FWI ve 1–9 günlük tehlike haritaları ürettiğini
gösteriyor. Günlük renkli harita bu nedenle tek başına yenilik iddiası değil.
Önerilen katkı: yer/zaman karşılaştırması, ayrı uydu/hava göstergeleri,
güncellik/kapsamın gösterilmesi ve indeks tahmininin kalıcılık/mevsimsel
referansa karşı ölçülmesi. Bu bileşimin literatürde ilk olduğu gösterilmedi.

[USGS NDMI](https://www.usgs.gov/landsat-missions/normalized-difference-moisture-index)
bitki su içeriğiyle ilişkili spektral indeks tanımını ve veri ürününü
açıklıyor. Bu, bütün orman türlerinde saha yakıt nemi kalibrasyonu sağlamaz.
[USGS NBR](https://www.usgs.gov/landsat-missions/landsat-normalized-burn-ratio)
yanık alan ve yanma şiddetini incelemede kullanılan indeksi tanımlıyor.
[EFFIS yanık alan açıklaması](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/rapid-damage-assessment)
alanların uyduyla haritalandığını ve başlangıç/güncelleme tarihlerinin gerçek
tutuşma/sönme tarihi olmayabileceğini belirtiyor. Bu sınırlama yeni üründe
de açıklanmalı; Türkiye'deki uygun örneklerin yerel kabulü henüz yapılmadı.

Ürün seçimi olursa önce küçük ama somut veri uygunluğu incelemesi hazırlanır;
mevcut 44.082 satır yalnız hedef sütunu değiştirilerek yeni veri seti yapılmaz.
Yeni hedef örneklemesi, zaman/split ve değerlendirme sözleşmesi gerekir.
Şu anda başlık, hedef, veri, model veya web değiştirilmedi. Eğitim uygulaması
ve Power BI araştırmacıda, web özelleştirmesi araştırmacının kararında kalır.

## Seçilen ürün ve yeni veri hazırlığı

8 Aralık son yön seçimi: **Orman Koşulları ve Yangına Elverişlilik Asistanı**.
Kullanıcı konum ve takvim günü için hava ve diğer bağlamla koşulların
yangına elverişli olup olmadığını görmek istiyor. Gelecekteki günlerin
değerlendirmesi hava tahminine dayanır; bu nedenle öngörü içerir. Gerçek
tutuşma olasılığı ile hava koşullarının oluşturduğu tehlike aynı çıktı
değildir. Önceki yangın/PU araştırması korunur, yeni ürünün doğrulanmış
modeli diye sunulmaz. Eski başlık/Word/PDF dosyaları bu seçimle değiştirilmedi.

Yeni `configs/forest_conditions_product_direction_v1.json`, seçilen yönü
dört il ve mevcut coğrafi altyapıyla tanımlıyor. Üç ayrı veri katmanı var:

1. Sağlayıcının belgelenmiş tahmininden yangın hava tehlikesi indeksi/sınıfı.
   Sıfırdan FWI hesaplanırsa nem durumu/tarih devri ayrıca doğrulanmalı;
   her günü yeni başlangıç değerleriyle hesaplama yapılmayacak.
2. Son kullanılabilir uydu görüntüsünün NDMI/NDVI, örtü bağlamı ve yaşı.
   Uydu ölçümü günlük yenilenmiş veya mutlak yakıt nemi yüzdesi sayılmaz.
3. Kaynak, zaman, geçerli gün, tahmin ufku, alan desteği ve eksiklik bilgisi.
   Eksik veri düşük/yeşil sınıf yapılmaz; doğrulanmamış ortak ağırlıklarla
   hava ve uydu bilgisi tek sayıya çevrilmez.

Ayrı AI araştırma modülü için gelecekteki uydu nem indeksini tahmin etme
yönü hazırlanacak. Kesin ufuk/etiket penceresi ve model henüz kabul edilmedi.
Girdilerle aynı görüntüleri paylaşmayan hedef, örnek sayısı, zaman/coğrafya
ayrımı ve son geçerli değer/mevsimsel referans karşılaştırması gerekir.
Mevcut 44.082 kaynak-koşullu satırın hedef sütununu değiştirmek yeterli
değil; temsil edici yeni hedef tablosu ve protokol hazırlanmalı.

### İlk açık hava tehlikesi kaynağı kontrolü

[EFFIS indirme belgesi](https://forest-fire.emergency.copernicus.eu/downloads-instructions)
resmî WMS adresini gösteriyor. Bu adrese tek GetCapabilities metadata
isteği gönderildi: HTTP 200, 91.363 bayt, yaklaşık 0,86 saniye. Nokta
değeri, raster, model veya 2025 final bilimsel verisi istenmedi. Kimlik
bilgisi veya ücretli kaynak kullanılmadı. Üretici
`scripts/quality/probe_fire_weather_capabilities.py`; Ruff kontrolleri geçti.

Sonuç `outputs/reports/dataset/fire_weather_service_metadata_v1/20261208T164946Z_586f5178`:

- `readback.json` SHA `5a628064a87a1173628e847f490855f18c8269b19987d15a95c65bc97724b531`.
- `capabilities.xml` SHA `7937d847aed5b487c8371125d04f05cec9fe2b2a7ec6088468573d2f6e0817d0`.
- Ayrı XML okuma yorumu `interpretation.json` SHA
  `ab28bf743ab58840cb8449b89a9496659b55e7792126e61f2be6a4e36aa15c3d`.

Filtreli listede `mf010.fwi` ve `mf010.ffmc` var. İki katman da
`queryable=0` ilan ediyor; genel belgedeki nokta sorgusu açıklamasından bu
katmanlarda sayısal GetFeatureInfo erişimi çıkarılmadı. XML'in varsayılan
günü 10 Aralık 2026, ilan edilen zaman aralığı 2018–2099. Bu geniş metadata
aralığı gerçek veri bulunurluğu veya yıllar sonrasına tahmin kanıtı değil;
varsayılan gün de tahminin yayımlanma saati değildir. ECMWF FWI bu filtreli
listede yok; başka uçlarda bulunmadığı sonucuna varılmadı.

Bu kontrol bağlantı ve katman metadata'sı düzeyindedir; sayısal tahmin
erişimi, birimler ve gerçek tarih ufku henüz kabul edilmedi. Sonraki veri
işi bu sayısal yolun doğrulanması ve mevcut uydu serisinin yeni hedef için
uygunluğudur. Gerçek erişilebilir günler belirlenmeden uzun takvim veya
kesin 7/9 günlük ürün taahhüdü verilmeyecek. OGM olay kayıtları hava
tehlikesi katmanının zorunlu girdisi yapılmayacak; ürün veri kabulü,
manuel eğitim ve son birleştirme denetimleri atlanmayacak. Web geliştirmesi
veri/method hazırlığından önce yeniden başlatılmadı.

## Çok etkenli elverişlilik için veri altyapısı

Araştırmacı ürünün yalnız hava koşullarıyla sınırlanmasını istemediğini;
mevcut veri üzerinde gerekli diğer etkenlerin araştırılmasını ve uygun
eklemelerin hazırlanmasını açıklaştırdı. Bu kapsam AGENTS, PROJECT,
araştırma planı ve `configs/multifactor_feature_registry_v1.json` içine
işlendi. Seçilen ürün korunur. Tutuşma, yakıt/kuruma, yayılma, insan
erişimi/maruziyet ve gözlem kalitesi aynı şey sayılmaz. Daha çok değişken,
etiket kanıtı veya daha iyi model başarısı değildir; hedefe uygunluk ve
sonraki kullanıcı kontrollü eğitimde karşılaştırmalı katkı gerekir.

Mevcut 27 özellik (11 meteoroloji, 12 örtü/arazi, 4 uydu bitki indeksi)
korundu. Yeni kayıt havuzu ayrıca bağıl nem/VPD, kurak dönem, yol/yerleşim,
doğal–yapay/tarım teması, yıldırım ve gecikmeli geçmiş tespit bağlamını
kaynak, dönem, fiziksel rol ve kabul engeliyle tanımlar. Her adayın
modele alınması kararlaştırılmış değildir. İnsan etkisini bir nem indeksi
hedefine gerekçesiz ekleyip sonra yangın başarısı diye sunma yapılmaz.

### Kaynak araştırmasının yönteme etkisi

| Kaynak | Doğrulanan konu ve veri kararına etkisi |
|---|---|
| [Ganteaume ve diğerleri, 2013](https://link.springer.com/article/10.1007/s00267-012-9961-z) | Yayınevi özeti incelendi; tam metin okunmuş sayılmadı. Hava/yakıt/arazi yanında insan erişimi ve yerleşim temasını araştırmak için dayanak var; yerel nedensellik veya bu projede doğrulanmış ağırlık yok. |
| [FAO-56, Bölüm 3](https://www.fao.org/4/x0490e/x0490e07.htm) | Sıcaklık/çiğ noktasından nem ve buhar basıncı açığı için standart ilişkiler var. Günlük ortalamadan yapılan doğrusal olmayan dönüşüm, saatlik dönüşümlerin ortalaması sayılmaz; birim/zaman sözleşmesi gerekir. Bu oturumda yeni RH/VPD sütunu üretilmedi. |
| [Ohsome geçiş belgesi](https://docs.ohsome.org/ohsome-api/stable/migration_guide.html) | V1 30 Kasım 2026'da kapandı; V2 ücretsiz kişisel API anahtarı gerektiriyor. Eski anonim örneklere istek gönderilmedi. Harita düzenleme tarihi yolun yapılma tarihi değildir. |
| [PBL GRIP4](https://dataportaal.pbl.nl/GRIP4/) ve [World Bank kataloğu](https://energydata.info/en/dataset/grip-global-roads-inventory-project-2018) | Harmanlanmış yol verisi adaydır; değişik kaynak yılları var. PBL CC0, katalog CC-BY-4.0 gösteriyor; kullanılan dağıtım ve atıf koşulları açıklanmalı. Büyük kıta ZIP dosyaları indirilmedi. |
| [Eski GHSL ürün kaydı](https://data.jrc.ec.europa.eu/dataset/jrc-ghsl-ghs_built_ldsmt_globe_r2015b) ve [2019 ürün kılavuzu](https://human-settlement.emergency.copernicus.eu/documents/GHSL_Data_Package_2019.pdf) | 2014 gözlemi içeren eski ürün/2016 paket yayımı tarihsel yerleşim adayı. Yeni sürümün eski referans yılı, o sürümün geçmişte mevcut olduğunu göstermez. Bu oturumda GHSL rasteri alınmadı; nüfus/ziyaretçi verisi sayılmaz. |
| [EUMETSAT, 9 Temmuz 2024](https://www.eumetsat.int/image-week-lightning-imagers-data-debut-time-storm-season) | MTG Lightning Imager dağıtımının başlangıcı, 2018–2023 eğitim dönemini kapsamıyor. Eski haberin ön işletim açıklaması güncel 2026 durumuna genellenmedi. CAPE/yıldırım tespiti/tutuşma farklı gözlemlerdir; geçmiş kapsam olmadan boş günlere sıfır yazılmaz. |
| [CGLS 2017-conso v3.0.1 veri yayımı](https://zenodo.org/records/3518036) | Referans yılı 2017, belgelenen yayımlanma 8 Eylül 2020. Mevcut yerel kaynak Earth Engine C3/2017 dışa aktarımıdır. Bu sürümden ölçülen değerler 2018–2019'da yayımlanmış girdi diye kabul edilmez; geriye dönük bağlam olarak ayrılır. |

### Yeni yerel örtü teması ölçüleri

Üretici `scripts/quality/prepare_landcover_contacts.py`, yeni ortak modül
`landcover_interfaces.py` ve ayrı `audit_landcover_contacts.py` hazırlandı.
Ham raster, AOI geometrileri, eski örtü tablosu ve su kapsamı hash ile
doğrulandı. Önceki üreticiler ve 44.082 satırlık günlük tablo değiştirilmedi.
İki komşuluk için uzunluk ve alan başına uzunluk olmak üzere dört aday
sütun üretildi: orman/çalı–yapay yüzey ve orman/çalı–tarım.

Hesap 100 harita-metresi kaynak rasterinde dört komşu pikselin ortak
kenarlarını kullanır; çapraz temas sayılmaz. AOI içinde kırpılır, yalnız
AOI sınırıyla çakışan çizgi dışlanır. Gerekli bir piksellik çevre okunur;
dar kaynak dışa aktarımında çevre kırpılır, AOI'nin gerçekten kaynak
dışında kalan kısmı ayrıca kontrol edilir. Web Mercator uzunluğu zemin
metresi sayılmaz; çizgi sıklaştırılıp WGS84 üzerinde jeodezik ölçülür.
Yoğunluk paydası EPSG:6933 AOI alanıdır. Pozitif alanda bilinmeyen/nodata
veya kaynak dışı destek varsa aday değerler boş kalır. Bilinen haritada
sıfır temas, sahada kesin temas yokluğu değildir. Bu ölçü doğrulanmış WUI,
insan hareketliliği veya gerçek tutuşma etiketi değildir; 100 m harita
adımı, 100 m konum/sınıflama doğruluğu iddiası sağlamaz.

Başarılı sürüm:
`outputs/reports/dataset/landcover_contacts_v1/20261208T172630Z_abd6264f`.

- 2.899 AOI hücresi ölçüldü; mevcut su kapsamındaki 2.889 hücre korundu,
  kapsam dışı 10 hücre yeniden kabul edilmedi.
- Yerel haritada 2.889 hücrenin 1.628'inde yapay yüzey, 2.321'inde tarım
  ile orman/çalı ortak kenarı var. Bunlar yangın/vaka sayısı değildir.
- Bu ölçümde yerel nodata veya AOI dışında kalan kaynak alanı nedeniyle
  eksik destekli hücre sıfır; sınıflandırma doğruluğu ayrıca doğrulanmadı.
- Ayrı geri okumada bütün anahtar, kapsam, şema ve dört sütunun yoğunluk
  hesapları denetlendi. 25 hücrede iki temas, piksellerin sınıfa göre alan
  birleştirme/sınır kesişimi yöntemiyle yeniden hesaplandı: 50 karşılaştırma,
  en büyük mutlak fark yaklaşık `3,47e-11 km`. Bu yalnız hesap uyuşmasıdır.
- Makbuz SHA `6da1f4c0b53dbc58b8789b8bb927ed590d522945ae635c7d91115099d3392c0f`;
  bağımsız audit SHA `fb257e786d0e6579c756d1a7b77f249ca51a28cafaa8b4eb6390e5d856555b42`.
  CSV SHA `744f0708cc3cfdff1d99f162d120ecacf5a16ce1983eadec22efc96cfdb49001`.

İlk denemeler dar kaynak çevresi koşulu ve CSV'deki tümü sıfır ondalık
sütunun tam sayı okunması nedeniyle kabul edilmeden durdu. Koşul destek
denetimiyle, CSV ise açık sayısal şemayla düzeltildi; kesilen/başarısız
denemeler kabul makbuzu sayılmadı ve eski çıktılar elle değiştirilmedi.
Yeni adayların tarihsel yayımlanma uygunluğu kabul edilmedi; mevcut günlük
tabloya veya nihai eğitim paketine birleştirme yapılmadı.

### Gelecek bitki indeksi hedefi için mevcut kayıtların uygunluğu

`inventory_future_vegetation.py` yalnız 2018–2023 yollarını seçerek 355
snapshot manifestini taradı; 2025 final bilimsel değerleri açılmadı.
Yıllık sayılar 2018/2019/2021/2022/2023 için 59, 2020 için 60. Kaynak
pencereleri 30 ve 60 gün. Her yılın dört çeyreğinden ilk snapshot olmak
üzere 24 tablonun byte/hash ve anahtar/zaman desteği kontrol edildi;
139.152 hücre–pencere satırı. Bütün 355 tablonun bilimsel değerleri bu
oturumda doğrulanmış sayılmadı. 30 günlük örneklerde 69.576 satırın
64.647'sinde; 60 günlük örneklerde 67.981'inde sonlu NDMI ve pozitif
kapsam var. Pozitif kapsam yeterli kalite veya kabul edilmiş etiket değildir.
Tarihsel gerçek yayımlanma zamanı bütün bu örneklerde bilinmiyor.

Çıktı `future_vegetation_inventory_v1/20261208T173053Z_712d008a`.
Makbuz SHA `f367aaaeec66ed22776369fb30b28c2c7ae4c205ee56136199907773444c71ff`.
`audit_future_vegetation_inventory.py` bütün listelenen girdi/artifact
hash'lerini, yıl sayaçlarını ve 10 zaman senaryosunu ayrı okuyarak
denetledi; gün kümelerinin kesişimiyle pencere hesabını tekrar kontrol etti.

Mevcut son-60-gün girdisiyle, bir hafta sonraki 30-gün özetini hedef
yapmak 23 günlük; 60-gün özetini hedef yapmak 53 günlük zaman örtüşmesi
oluşturur. İki hafta ileride aynı sayılar 16 ve 46 gün. Bu nedenle hazır
özetler bir hafta kaydırılarak bağımsız gelecek etiketi diye kullanılamaz.
Bir aylık ileride 30-gün penceresi zaman bakımından ayrılabilir; her tam
gelecek cutoff'ın bulunması ayrıca gerekir. Kısa 7/14-gün hedefi için yeni
kısa pencere gözlemi/indirgemesi gerekir; iki medyan özeti çıkarılarak
hesaplanamaz. Kaynak görüntü/piksel kimliği ve QA'nın kabulü yine ayrıca
gerekir; yalnız zaman penceresinin ayrılması bütün kanıt koşulu değildir.

Bu bir hedef seçimi veya yeni etiket üretimi değil, uygunluk incelemesidir.
Yeni nem indeksi görevi seçilirse de yangın oluşumu başarımı sayılmayacak.
Yeni iki ortak modülün 18 davranış testi geçti: arazi temasında 9,
hedef penceresinde 9. Üretici/auditor lint ve format denetimleri ayrıca
yapılır. Mevcut deneyler yeniden çalıştırılmadı; model eğitimi/değerlendirme
araştırmacıda ve rapora bağlı nihai birleştirme onayı halen gereklidir.

### Yol kaynağı denemesi ve araştırmacının hesap adımı

World Bank kataloğunun işaret ettiği GRIP region5 ArcGIS servisinde,
Muğla çevresindeki `[28.3,37.1,28.5,37.3]` kutusu için bir sayım ve en
fazla 10 öznitelik sorgusu yapıldı. İki JSON toplam 142 bayt, sıfır kayıt.
Bu belirli servis/kutu sonucu fiziksel yol yokluğu veya bütün Türkiye'nin
verisiz olduğu anlamına gelmez. Geometri veya kıta ZIP'i alınmadı.
Servis şemasındaki yol-yılı alanının yapım/yayım anlamı da doğrulanmadı.
Web aracı sorgu URL'lerini açamadığı, ilk yerel ağ denemesi DNS sınırında
durduğu için aynı iki küçük sorgu ağ erişimiyle çalıştırıldı; bu engeller
uzak servisin arızası diye raporlanmadı. Sonuç
`grip_road_metadata_v1/20261208T173807Z_9b65d58b`, makbuz SHA
`db4baad7b1467aec52f2627993958d3d79999cd41223be2de6d2d30a6865aba1`.
İki yanıtın bayt ve hash kayıtları ayrıca okundu.

Araştırmacı tarihsel OSM yolu için ücretsiz HeiGIT hesabı açmayı seçti.
[Resmî kayıt bağlantısı](https://account.heigit.org/signup),
[resmî API ana sayfasından](https://api.heigit.org/) doğrulandı; hesap
ücretsiz Standard anahtarla geliyor. Kayıt formunun JavaScript içeriği
metin aracından okunamadı; görülmemiş alan/düğme adları kesinmiş gibi
verilmedi. Hesap sayfasının kendisi kayıt/anahtar edinilmiş kanıtı değil.
Güncel durum sayfasında hesap bileşeni çalışır görünüyor; Kasım'daki eski
hesap arızası düzeltilmiş. Genel API sağlık başlığından bütün alt servisler
kapalı veya açık sonucu çıkarılmadı.

`scripts/quality/run_ohsome_road_probe.py` hazır: tek Muğla hücresi,
`2017-12-31T00:00:00Z`, `highway=* and geometry:line`, `clip=true`.
Bu geniş etiket yollar/patikalar içerebilir; motorlu trafik ölçüsü değildir.
Tek istek, en fazla 512 KiB yanıt, 20 saniye soket zaman aşımı, otomatik
tekrar ve yönlendirme yok. Anahtar yalnız gizli terminal girişinden alınıp
Authorization başlığına konur; URL/argüman/dosya/Git'e yazılmaz. Yanıt
anahtarı geri içerirse kaydedilmez. Yanıt tarihi, tek değer ve sonlu/negatif
olmayan sayı kontrol edilir; birim/kapsam kabulü sonraki incelemededir.

Çevrimdışı `--plan-only` planı doğrulandı; anahtar veya gerçek ohsome
isteği kullanılmadı. Plan üretici SHA
`577de61f9e46cf11b25fd5ef2a4e294a55f4e45e6f0a747c12404957404a2e0b`.
On ek protokol testi geçti: örnek sıfır, geçersiz değer/tarih/yanıt,
anahtarın yanıta yansıması, yönlendirme engeli ve görünür girdi olasılığına karşı gerçek etkileşimli terminal koşulu. Bu oturumdaki yeni test
toplamı 18 + 10 = 28; gerçek anahtarla erişim testi henüz yapılmadı.

Araştırmacı hesabı açınca aşağıdaki komutu kendi PowerShell'inde çalıştırır;
bu kişisel erişim adımıdır, rutin tablo denetimi araştırmacıya devredilmez:

```powershell
Set-Location 'C:\PROJELERIM\wildfire-risk-prediction'
& '.\.venv\Scripts\python.exe' 'scripts/quality/run_ohsome_road_probe.py' --prompt-key
```

Anahtar sohbetten paylaşılmaz; yalnız genel sonuç ve sonuç klasörü
iletilir. Bu ilk sorgu yeni etiket, geniş veri üretimi, ücretli hizmet,
model eğitimi veya nihai birleştirme kabulü değildir. Sonraki bağımsız
veri işleri sayısal hava tehlikesi erişimi, kısa ufuklu yeni uydu hedefi
için gerçek kaynak desteği ve tarihsel insan/örtü bağlamının bulunurluğudur.

## Tarihsel yol yanıtının incelenmesi ve 403 erişim engeli

Araştırmacı ilk sorguyu çalıştırıp
`ohsome_road_probe_v1/20261208T175844Z_239c17bb` klasörünü bildirdi.
`review_ohsome_road_probe.py` bu yerel makbuzun üretici/hash, yanıt baytı,
sürüm, koordinat, tarih, filtre ve clip koşullarını ayrı kontrol etti.
Bu, kullanıcı tarafından çalıştırılan komutun yerel kaydıdır; asistanın
kişisel anahtarla yaptığı yeni uzak sorgu gibi raporlanmadı.

- Yanıt 175 bayt, API 2.1.3; `2017-12-31T00:00:00Z` için değer sıfır.
- `C550/R879` sorgu geometrisi özgün AOI ile aynı, alan yaklaşık 25 km².
  2017 haritasında orman oranı %99,50, çalı %0,35; yapay yüzey/tarım/su sıfır.
  Bunlar örtü haritası sınıflarıdır, saha doğrulaması değildir.
- Sıfır, o sorgudaki haritalanmış uzunluktur; fiziksel yol yokluğu kanıtı
  veya ölçü birimini doğrulayan pozitif örnek değildir. Yanıtın kendisinde
  ayrı birim alanı yok; eski API belgesi yeni sürümün birim kabulü yapılmadı.
- Özgün makbuz SHA `72e6666e17964f9c2c5d24d07073f51f2e5b27f8588a952d918cacff020186ad`;
  yanıt SHA `837752ccd0340b49c63f54a3be28601368ca4b579225eeebee2c857e02d37761`.
- Ayrı inceleme `ohsome_probe_review_v1/20261208T180615Z_b0fd98cd`,
  makbuz SHA `3d23490487eb6855d67ec332241a7ba0e632502ced7f7996500a8c0faa138dc9`.

### Hazırlanan kontrol ve veri edinimi planı

Dört il için kontrol alanları yol yanıtlarına bakılmadan mevcut haritada
yerleşim alanı en büyük hücrelerden seçildi. İlk yalnız-oran seçimi,
Mersin'de yaklaşık 0,0018 km²'lik bir kıyı parçasını %100 yapay yüzeyle
öne çıkardı; bu nedenle kontrol seçimi oran × AOI alanı üzerinden
düzeltildi. Bu yalnız tanısal örneklem seçimi; 2.889 hücrenin araştırma
kapsamından çıkarılması veya etiket kararı değildir. İlk plan indirme
yapılmadan ayrı superseded kaydıyla bırakıldı; eski plan elle değiştirilmedi.

Güncel plan `ohsome_controls_plan_v1/20261208T181243Z_9d1b634b/plan.json`,
SHA `c3719504f51f7f16c863f2697dabd4a56a6890a72c3dd36e5fe61a82532aa7f1`.
Kontroller Antalya C592/R879, İzmir C523/R909, Mersin C668/R877 ve Muğla
C565/R867; haritalanmış yapay yüzey alanları sırasıyla yaklaşık 22,93,
21,86, 20,39 ve 14,03 km². Bu alanlar yol varlığına bağımsız kanıt değildir.
İki tarih 2017 sonu ve 2022 başı. İlk başarılı orman yanıtı yeniden
istenmez. Ek C593/R879 dikdörtgen alanında eşdeğer Polygon/BBOX; küçük
bir alt alanda istatistik ile ham çizgi/jeodezik uzunluk karşılaştırması
hazırlandı. Yeni toplam 13 istek, cevap üst sınırlarının toplamı
1.893.216 bayt ve genel 2 MiB sınırı var. Bu istekler henüz kabul edilmiş
yol özellikleri oluşturmaz.

Yeni yardımcı/çalıştırıcıda zaman/alan/host/byte sınırları, anahtarın gizli
girişi, JSON'a kaçışlı yansımasının engeli, yönlendirmeme, kota hatasında
durma ve hash doğrulanan başarılı parçalarla açık devam yolu hazırlandı.
25 yeni test geçti: 22 protokol ve üç sahte bağlantılı çalıştırıcı testi.
Sahte HTTP 403 testinde tekrar ve hata gövdesi/anahtar kaydı yapılmadı;
bu bir gerçek servis başarı testi değildir. Çevrimdışı gerçek planın
kaynak ve kod hash doğrulaması geçti; yeni anahtar asistan tarafından alınmadı.

### Gerçek kontrol çalıştırması: ilk istekte durdu

Araştırmacının bildirdiği
`ohsome_controls_download_v1/20261208T181813Z_e72d37aa/state.json`
yerel olarak okundu. Durum **stopped_HTTP_403**, bir yeni istek denemesi,
sıfır tamamlanan parça; klasörde yalnız state var. Dosya SHA
`b3224e4853e2cf1de1852f86bd0cf410bc410d5b78ddff55d7524c1ca31c3071`.
Plan kimliği eşleşiyor. 13 yanıt, Parquet çizgileri, metrik birim veya
dört il kapsamı alınmış/doğrulanmış sayılmadı; otomatik tekrar yapılmadı.

[Güncel ohsome SSS](https://docs.ohsome.org/ohsome-api/v2/faq.html)
günlük kota bittiğinde açıklayıcı mesajla 403, dakika sınırında 429
verilebildiğini belirtiyor. Bu çalıştırıcı hata gövdesini kaydetmedi;
dolayısıyla yalnız durum koduyla kota, anahtar kapsamı veya başka erişim
nedenlerinden biri kesinleştirilmedi. Araştırmacının ekran görüntülerinde
Directions/Matrix/Isochrones/Elevation/Geocoding gibi openrouteservice
kotaları var; ohsome kotası görünmüyor. Dolu rota kotası, ohsome erişimi
veya doğru hizmet anahtarının kanıtı yapılmadı. Önceki Standard anahtar
yönlendirmesinde iki hizmetin ayrımı yeterince açık değildi; düzeltildi.
Anahtar istenmeden ohsome hizmet/planının anlaşılması ve doğrulama gelene
kadar aynı indirme komutunun tekrarlanmaması gerektiği bildirildi.

[Geofabrik Türkiye açık arşivi](https://download.geofabrik.de/europe/turkey/index.html)
hesapsız bir başka tarihsel kaynak adayı olarak incelendi: sayfada
2017-01-01 PBF yaklaşık 155 MB, 2018-01-01 yaklaşık 202 MB listeleniyor.
Bu yalnız katalog bulunurluğu; dosya başlığı, bütünlük, tam zaman kapsamı
ve yerel işlenebilirlik kabulü değil. Bu büyük dosyalar indirilmedi ve
13 istek/2 MiB sınırının içinde alınmış gibi sunulmadı. Güncel yol haritası
geçmişe taşınmayacak, eksik kaynak otomatik sıfır doldurulmayacak.

Eski kaynaklar/27 alan ve dört yeni örtü teması adayı korunuyor. Bu
oturumda yeni yol sütunu, yangın etiketi, model, 2025 final bilimsel değer
erişimi veya nihai birleştirme yapılmadı. Kişisel anahtar hâlâ kullanıcıda;
hesap erişim sorunu diğer bağımsız veri işlerinin genel kabul kapısı değildir.

### Son panel açıklığı ve güvenli hata teşhisi

Araştırmacının sonraki görüntüsünde aynı hesap panelindeki **ohsome**
sekmesi görüldü: Stats 249/250, Extraction 250/250, dakikada 15.
Bu kullanıcı görüntüsü, gösterilen anahtarın günlük kotasının bitmediğini
gösteriyor; terminalde girilen anahtarın aynı olduğu veya 403 nedeninin
kesinleştiği sonucunu sağlamıyor. Önceki görüntü ORS sekmesiydi; yalnız o
görüntüden yanlış/eksik ohsome anahtarı sonucu da çıkarılmadı. Ücretli
yükseltme veya yeni anahtar oluşturma/silme istenmedi.

İlk hata gövdesi saklanmadığı için geçmiş 403'ün açıklaması geri üretilemez.
Bu eksikliği gidermek üzere `run_ohsome_road_controls_diagnostic.py`
hazırlandı: hash ile bağlı özgün çalıştırıcı ve istek planı değiştirilmeden
HTTP hata yoluna denetim eklenir. Yeni sürücü açıkça ayrı dosya ve SHA ile
kaydedilir; üretim state'iyle bağlanan yeni bir yan kayıt oluşturur.
Yalnız en fazla 4 KiB hata önekinden sabit izin listesindeki kategori
işaretleri, varsa sayısal sağlayıcı hata kodu ve sayısal kota başlıkları
tutulur. Hata metni, Authorization ve anahtar yazılmaz. İşaretler nedeni
tek başına kesinleştiren bağımsız kanıt sayılmaz; bilinmeyen hata bilinmeyen
kalır. Otomatik tekrar/yönlendirme ve planın 13 istek/2 MiB sınırı korunur.

Yeni güvenli hata yardımcı testleriyle 31 ilgili test ve ayrıca sürücünün
HTTP 403 yolunda tek çağrı/anahtar saklamayan yan kayıt denetimi geçti;
güncel ilgili sayı 32. Eski 28 test yeniden koşulmuş sayılmadı. Yeni
sürücüyle gerçek planın anahtarsız `--plan-only` denetimi geçti. Araştırmacıya
paneldeki kopyalama düğmesinden alınan anahtarla yeni teşhisli komutu bir
kez çalıştırması istendi; bu kişisel giriş adımı asistan tarafından
saklanmış anahtar olduğu varsayımıyla otomatikleştirilmedi. Bu kayıt
itibarıyla yeni denemenin başarılı yanıtları henüz alınmış sayılmıyor.

## Yol kontrollerinde 12 istatistik alındı, tek çizgi dosyası kaldı

Araştırmacının yeni çıktısı
`ohsome_controls_download_v1/20261208T184350Z_d3782b99` incelendi.
State **stopped_network_or_response_check**, 13 deneme ve 12 başarılı
JSON var; toplam 2.151 bayt. Yeni koşuda erişim sağlandı; önceki 403'ün
kesin nedeni geriye dönük belirlenmiş sayılmadı. Boş HTTP hata listesi,
aktarımı tamamlandı veya hiç hata olmadı yapmaz: son durma HTTP dışı/
yanıt denetimi kategorisinde. Orijinal state değiştirilmedi.

`review_ohsome_controls_partial.py` bütün 12 parçanın bayt/hash, tek tarih,
API 2.1.3, filtre/clip, kaynak planı ve yan kayıt/state bağlantısını ayrı
kontrol etti. Tek eksik kimlik `unit_sample_geometry`; mevcut başarılı
istatistikler ve ilk orman yanıtı tekrar istenmedi. Ayrı inceleme
`ohsome_controls_review_v1/20261208T193429Z_0a7f134d` içinde; makbuz SHA
`906ee3e377e6ade832b6c7f47af9d595b177a918405b8e6062dfd1308ce006d6`.
Kaynak state SHA `02208918d1b004e94b045d73f0b5b556b1da483082e9cd69b304c5829761cd15`.

| Seçilmiş kontrol hücresi | 2017-12-31 ham uzunluk | 2022-01-01 ham uzunluk |
|---|---:|---:|
| Antalya C592/R879 | 575.253 | 604.135 |
| İzmir C523/R909 | 757.001 | 794.239 |
| Mersin C668/R877 | 504.232 | 511.054 |
| Muğla C565/R867 | 54.979 | 69.743 |

Bunlar birer kontrol hücresidir, il/şehir toplamı değildir. Birim henüz
bağımsız kabul edilmediği için ham sayılar kilometre diye etiketlenmedi.
Değişim yeni haritalama/geometri ve etiket değişikliği de içerebilir;
yeni fiziksel yol yapımı sayılmadı. Orman hücresinin iki tarihteki değeri
sıfır; saha yol yokluğu veya düşük yangın riski olarak kullanılmadı.

Ek C593/R879 kontrolünde Polygon ve BBOX tam aynı alanı kapsıyor; iki
ham sonuç da **318.715**. Küçük alt alanın istatistiği **8.057**; bağımsız
jeodezik karşılaştırma için ham çizgi dosyası henüz yok. Son istatistik
başlığında Stats kotası 237; diğer uçların kotası diye genellenmedi.

Son istatistikten durmaya yaklaşık **30,64 saniye** geçmiş. Bu, 30 saniye
istemci soket sınırıyla uyumlu; genel hata kaydı tam istisna türünü
tutmadığından kesin zaman aşımı teşhisi değildir.
[Resmî API belgesi](https://docs.ohsome.org/ohsome-api/v2/reference/api.html)
çıkarım uçlarının sunucu sınırını 240 saniye olarak belirtiyor. Yalnız
kalan dosya için farklı ve açık süre planı hazırlandı.

`finish_ohsome_geometry.py`: tek yeni POST, aynı 2017 tarihi/küçük AOI/
filtre/clip, en fazla 1.500.000 bayt; başarılı 12 yanıtla birlikte 2 MiB
sınırı korunur. Soket bekleme 270 saniye, ilerleyen okuma için 330 saniye
kontrolü var; otomatik tekrar yok. Kaynak planı ve 12 başarılı dosya hash
ile doğrulanır, orijinal checkpoint değiştirilmez. Yeni koşu ayrı klasöre
yazar; aynı kaynağa ait başarılı son dosya varsa hash denetiminden sonra
yeniden istemez. Hata olursa ham metin yerine güvenli kategori, istisna
türü, çalışma evresi, süre ve okunan bayt sayısı tutulur.

Beş yeni davranış testi geçti: yalnız tek eksiğe izin, değişmiş cache'de
durma, farklı alan/bütçe reddi, tek aktarımda kaynak checkpoint'ini koruma
ve ikinci çalıştırmada anahtar istemeden cache kullanma. Gerçek kaynakla
`--plan-only` geçti; uzun-beklemeli yeni istek henüz yapılmış sayılmıyor.
Kişisel anahtarı yalnız araştırmacı terminale gireceği için somut komut
paylaşıldı. Başarılı 12 kayıt korunuyor; yol sütunu, eğitim, yangın etiketi,
2025 final değeri veya nihai birleştirme yok.

## Ham yol geometrisi doğrulandı ve bölgesel edinim hazırlandı

Araştırmacının `ohsome_geometry_finish_v1/20261208T195042Z_ed0a98da`
koşusu **one_geometry_received_not_feature_acceptance**: tek istek,
11.132 bayt, 15,58 saniye. Parquet SHA
`332d96e99b74e9b224bf2daec8f0e851a9d3f118fe5a7dbbe0bd7c89e1ab25b0`.
Eski 12 JSON ve checkpoint hash'leri değişmemiştir. Bağımsız
`audit_ohsome_geometry.py` yalnız gerekli kimlik/zaman/tag/geometri
alanlarını okudu; contributor kullanıcı adları/kimlikleri yüklenmedi.

| Küçük alan, 2017-12-31 00:00 UTC | Yerel bulgu |
|---|---:|
| Çizgi kayıt sayısı | 29 |
| WGS84 jeodezik uzunluk | 8.056,579435 m |
| Aynı sorgunun servis değeri | 8.057 |
| Mutlak fark | 0,420565 m |
| EPSG:3857 düzlemsel uzunluk | 10.089,714672 harita metresi |
| Yinelenen OSM nesne kaydı | 0 |

Servis sonucu bu örnekte en yakın tam **yer metresi** ile uyuşuyor;
Mercator harita metresi kullanılmadı. 29 kayıt 29 bağımsız fiziksel yol
sayılmaz. Hepsi talep alanında (sayısal tolerans 1e-9 derece), edit ve
valid-to aralığı istenen tarihi kapsıyor. Highway etiketleri 21 residential,
3 unclassified, 3 service, 2 secondary; 23 kayıt kesilmiş. Eşleşme gerçek
harita doğruluğu/tamlığı veya orman hücresinde yol yokluğu kanıtı değildir.
[Kaynak veri modeli](https://docs.ohsome.org/ohsome-api/v2/reference/data_model.html)
geometrinin WKB ve koordinat kutusunun WGS84 tanımını açıklar.

Ayrı audit `ohsome_geometry_audit_v1/20261208T200342Z_95492732` makbuz SHA
`c581a8beaa9a96231b9329918b7f4387026d8cae6ccb7a6b5bb09d996a08f1b0`.
Bu, önceki kısmi durumun üzerine yeni sonuçtur; eski makbuzlar değiştirilmedi.

Veri hazırlığını binlerce tek hücre isteğine bölmemek için dört ilin
kutularını iki tarih için alan **sekiz dosyalık** plan hazırlandı:
`road_regional_plan_v1/20261208T201502Z_3a152e52/plan.json`, SHA
`f48b3236245381dcc5f09c202be4ea28b63f0dad83367bde2acb66e90f2be149`.
Kaynak boundary/AOI/su kapsamı ve kod hash'leri plana bağlı. Kutuların
birleşimi 2.899 AOI parçasını kapsıyor; 2.889 hücre su kuralıyla korunuyor.
2025 boundary sürümü mevcut çalışma alanı metadata'sıdır; 2025 final
testinin bilimsel değerleri açılmadı. Tarihler 2017-12-31 ve 2022-01-01;
bu iki kesit 2018–2023'ün her yılı için doğrulanmış yol haritası değildir.

`run_road_regional_transfer.py`: en fazla sekiz toplam deneme, 64 MiB/dosya,
512 MiB toplam gövde bütçesi, bir çalıştırmada 900 saniyelik pencere.
İstek başlangıçları en az 5 saniye aralıklı. Her aktarım yalnız kendi
çocuk işleminde yürür; 300 saniye/kalana göre kesilir. Süre dolunca
kapatma için en fazla 20 saniye ek pay var. HTTP/yönlendirme/format/boyut
hatasında ilk kez durur; otomatik tekrar veya ücretli yükseltme yok.
Kesilmiş aktarım maliyeti konservatif sayılır; kesilen ana işlem denemesi
başlamadan kaydedilir. Başarılı dosya hash'i değişirse devam reddedilir.
Anahtar yalnız gizli giriş ve işlem belleğinde; hata metni/anahtar yazılmaz.
Ham kaynağın katkıcı metadata'sı bulunabilir; model özelliği/sohbet/Git
içeriği yapılmayacak. Parquet imzalarının geçmesi tam coğrafi kabul değildir.
[Resmî çıkarım ucu](https://docs.ohsome.org/ohsome-api/v2/reference/api.html)
ve [alan tanımı](https://docs.ohsome.org/ohsome-api/v2/reference/aoi.html)
esas alındı.

26 ilgili çevrimdışı test (6 uzunluk/geometri, 20 aktarım/protokol) geçti;
lint/format ve gerçek yerel girdilerle `--plan-only` geçti. Testlerde ağ
yanıtları/çocuk süreçleri taklit edildi; gerçek bölgesel servis başarımı
ölçülmüş sayılmadı. İlk test koşusunun cache kapanışı beklendiği için son
26-test koşusu cache eklentisi kapalı tamamlandı; bu nedenle yalnız
`cache_dir` yapılandırma uyarısı oluştu, 26 test çıkış kodu sıfırdır.

Kişisel anahtar için somut komut araştırmacıya verildi; bu kayıt anında
sekiz bölgesel kaynak **henüz indirilmiş değildir**. Dosyalar geldikten
sonra tarih/geometri/kapsam incelenecek. Kutuların örtüşmesindeki aynı
OSM nesne+sürümü geometrik olarak birleştirilip hücrelere yerelde kesilecek;
aynı çizgi iki kez sayılmayacak, farklı kesilmiş parçalar düşürülmeyecek.
Snapshot–hedef yılı ataması ayrıca gerekçelendirilecek. Yol aday katmanı
hazırlığı nihai günlük veri seti, gerçek yangın etiketi veya yeni eğitim
anlamına gelmez. Eski 44.082 satırlık paket değişmedi; nihai merge onayı yok.

## İlk bölgesel dosyanın durması ve teşhisli devam

Gerçek kullanıcı koşusu `road_regional_download_v1/20261208T202111Z_84fdfc1b`
ilk Antalya/2017-12-31 isteğinde durdu: 0/8 kaynak, 44,063 saniye,
8.650.582 alınan gövde baytı, `network_or_response_failure`, ValueError,
`reading_response`. Bu miktar 64 MiB'den, süre 300 saniyeden küçük;
bu iki sınırın tetiklenmesi açıklama değildir. İlk sürücü yerel ValueError
dallarını aynı sınıfta tutup .partial gövdeyi kaldırdığı için, tam olarak
başarısız olan kontrol geriye dönük kanıtlanamıyor. Anahtar/kota/sunucu
hatası veya eksik footer kesin nedeni diye sunulmadı. Başarılı veri yokluğu
yol yokluğu anlamına gelmez. Eski dosya/durum değiştirilmedi; SHA
`3e40fd0fe52dee48a6a04d2f3c1496942c927ba763386059f6e3b58900d01818`.

Ayrı readback `road_regional_failure_review_v1/20261208T202910Z_d60c3899`,
makbuz SHA `f7d31525ed826196c590f47f891d70cda0554b3c7b2aa2ded53dfa1deb070095`.
Yeni `road_region_diagnostics.py` uzak hata metni yerine sabit yerel
nedenler tutar: header/footer, Content-Length, boyut, metadata ve gerekli
şema ayrıdır. Kimlik bilgisi yansıması veya yanlış başlık gövdesi tutulmaz;
anahtar yansımayan eksik Parquet .partial karantinada kalabilir. Karantina
dosyası kabul edilmiş kaynak değildir; ham katkıcı alanları okunup
yazdırılmaz. Tam dosyada footer ve Parquet metadata kapatma/okuma denetimi
geçmeden başarılı artifact oluşmaz. Bu kontrol coğrafi/zamansal kabul değil.

`continue_road_regional_diagnostic.py` hash bağlı eski çalıştırıcıya ayrı
işçi ekler; eski kod veya planın baytları değiştirilmez. İlk 8.650.582 bayt
512 MiB toplamdan düşülür: yeni gövde bütçesi 528.220.330 bayt. En fazla
sekiz yeni deneme, eskiyle toplam dokuz; otomatik yeniden deneme yok.
Yeni süre penceresi 900s, kendi işlemini kapatma için 20s ek pay; 5s aralık
ve 64 MiB tek dosya üst sınırı korunur. Önce bir dosya geçerse aynı komut
kalan yediye devam eder; ilk hatada durur. Kişisel anahtar yeniden yalnız
araştırmacının gizli terminal girişindedir; kaydedilmedi.

11 yeni test ile önceki aktarımın 20 testi, toplam 31 geçti. Yeni testler
gerçek sentetik Parquet, büyük eksik footer, farklı güvenli nedenler,
parçalar arasına bölünmüş anahtarın reddi, gerekli şema ve spawn için
işçi serileştirmesini kontrol eder. Windows dosya tutamacı yeniden
adlandırmadan önce kapatıldı; bu geliştirme sırasında yakalanan durum
önceki gerçek hatanın nedeni sayılmadı. Cache kapalı son koşu çıkış kodu
sıfır; tek cache_dir yapılandırma uyarısı öncekiyle aynı. Lint ve anahtarsız
gerçek kaynak/plan kontrolü geçti. Testler gerçek uzak servis başarımı değil.

Araştırmacı yeni komutu çalıştırdığını bildirdi; gerçek yeni klasör
`road_regional_diagnostic_v2/20261208T202843Z_d5733cd4` ilk istekte çalışıyor.
Contract SHA `7397b0a625d02b915602d444700af17fd96a6c324bae4b1747478289b67c33b3`.
Bu kayıt anında yeni toplu kaynaklar kabul edilmiş sayılmıyor. Sonraki
işlem gerçek neden kodunu/geometriyi incelemek; yeni eğitim, etiket veya
nihai günlük veri birleştirmesi yapılmadı.

## Antalyanın kabul edilen kaynak kontrolü ve İzmirin eksik dosya sonu

Teşhisli koşu son state SHA
`8e543d44be3d88e7c7e1fa505568e2991e6bf0816394bfa29b35aec59d5453e1`:
ilk Antalya/2017 tamamlandı, İzmir/2017 dosya sonu kontrolünde durdu.
Antalya 16.220.623 bayt, 188,532s, 54.299 çizgi kaydı/6 row group;
artifact SHA `0f028098982453276d967f29856b049b412ecb69aba95ca68b639a689b280efa`.
Bu kayıt sayısı bağımsız fiziksel yol sayısı değildir. Kutu il sınırı
olmadığından kutu uzunluğu Antalya il toplamı diye raporlanmayacak.

`audit_received_regional_roads.py` tek atomik state snapshot'ından yalnız
tamamlanmış dosyayı okudu: bütün geometriler geçerli çizgi, istenen kutu
içinde, bütün edit/valid-to aralıkları 2017-12-31 00:00 UTC'yi kapsıyor,
nesne/sürüm anahtarları dolu, dosya içinde yinelenen OSM nesnesi yok,
highway tag'i var. Katkıcı alanları/yer adları okunup raporlanmadı.
Ayrı audit `regional_road_audit_v1/20261208T203315Z_5bf4511c`, makbuz SHA
`cf81486ffe862f3f0dd727fd44f18c9a58bf68bfcade1832b56e0c2e14e4325d`.
Bu tek kaynak denetimi tüm yol katmanının veya nihai tablonun kabulü değil.

İzmir 40,391s/11.955.561 bayt; header doğru, footer yanlış/yok, Content-Length
bildirilmemiş. Sebep kodu **invalid_or_missing_parquet_footer**; bu yerel
dosya bütünlük başarısızlığıdır, kesin ağ/sunucu kök nedeni değildir.
Gövde `.partial` karantinada tutuldu. `inspect_road_quarantine.py` son
1 MiB içinde geçerli footer+metadata ile tamamlanmış prefix aradı, bulamadı;
son 8 KiB'de yalnız sabit hata/timeout/HTML işaretleri kontrol edildi,
hiçbiri yok. Ham içerik veya katkıcı kişisel alanları yazdırılmadı;
dosya onarılmış/kabul edilmiş sayılmadı. İnceleme
`road_quarantine_review_v1/20261208T203451Z_6181674f`, makbuz SHA
`7d0e0a1eda64c26c1fefe8ddd11a67e46be73b268c172d92051b9a0a1288e563`.

Büyük yanıtların kesilmesini azaltmak için ayrı `continue_road_tiles.py`
hazırlandı: başarılı Antalya/2017 dosyasını hash ile korur; kalan yedi
kutuyu dörder eş parçaya ayırır. Her dörtlünün birleşimi eski kutuya tam
eşit; tarih, highway filtresi ve clip değişmez. Toplam 28 yeni sorgu,
16 MiB/parça, yeni 1800s pencere ve 5s istek aralığı. Önceki üç denemede
36.826.766 bayt alındı; toplam 512 MiB'den düşüldü, yeni üst bütçe
500.044.146 bayt. En fazla 28 yeni deneme/eskiyle 31 istek; ilk hatada
durma ve başarılı cache hash kontrolü korunur. Bu kaynak kapsamı değişikliği
veya sessiz otomatik tekrar değildir; yeni somut komut ve sınırlar kullanıcıya
bildirildi, gizli anahtarla çalıştırma hâlâ kullanıcıdadır.

Contract SHA `1d563bd9ddbe804617da86f464d66d2107d6e2bfcee25fba68a127ce8a59c50b`.
Dört yeni bölme/kapsam/başarılı kaynak/bütçe testi + 31 önceki ilgili test,
toplam 35 geçti; lint, format ve gerçek girdilerle çevrimdışı plan geçti.
Yeni küçük parçalı gerçek edinim henüz başarılı sayılmıyor. Bu yaklaşım
kesilme olasılığını azaltmayı hedefler; uzak kaynağın tamamlanma garantisi
değildir. Tam kaynaklar geldikten sonra örtüşen parçalar nesne/sürüm bazında
union ile birleştirilecek. Yeni etiket/eğitim/final merge veya 2025 final
bilimsel değeri açılması yok; küçük dosya sayısı bilimsel örnek sayısı değil.

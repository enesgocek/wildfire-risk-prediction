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

# 8 Aralık 2026 referansı için aylık bitki nemi incelemesi

## Muğla tahmini ve İzmir uydu denetimi

23 Kasım Landsat 8 sahnesinin beş TIFF’i ve MTL dosyası USGS
kataloğundaki SHA-512 değerleriyle eşleşti. Dosya kimliği ve zaman
kontrolünde 2 Aralık tarihli resmî katalog kaydı kullanıldı.
Bantların indirildiği saat ayrı tutuldu. Beş bant, mevcut kalite
maskesi ve alan hesabı kullanılarak her iki hücreye işlendi.

| Hücre | 30 günlük geçerli alan | 60 günlük geçerli alan | 8 Aralık sonucu |
|---|---:|---:|---|
| Muğla C546/R883 | %84,97 | %100 | **0,21868541 NDMI** |
| İzmir C526/R902 | %0 | %100 | Uydu kapsamı yetersiz |

23 Kasım sahnesi iki hücrede de geçerli piksel sağlamadı. Muğla’nın
30 günlük penceresine 16 Kasım görüntüsü katkı verdi. Önceki 30
gün özeti 0,22476241 NDMI. 28 girdi ve 0,21868541 tahmini ayrı
çalıştırmada birebir tekrar üretildi. Hesaplama 13 Aralık 15.47
Türkiye saatinde yapıldı. Hedef 9 Aralık 2026–7 Ocak 2027 UTC.
1 Aralık kaydından 8 Aralık kaydına geçiş yalnız bu örnek hücrede yapıldı.

Düzeltilmiş `Izmir_08.zip` iki gerekli pikselde altı değişken ve
336 saati sağladı. 14 Kasım’a ait iki açık ayna sahnesi de ayrı
denetlendi. İkisinin birleşik geçerli alanı %78,64 ile %80 eşiğinin
altında. Ayna kayıtları referans sonrasına ait olduğundan yalnız
kalite incelemesinde kullanıldı. Atlas, İzmir’in 1 Aralık tahminini
ve o hesabın tarihlerini gösterir.

| Yerel kayıt | SHA-256 |
|---|---|
| `outputs/reports/dataset/atlas_ndmi_dec08_v1/20261213T124707Z_7fb12b6b/satellite.json` | `037165463cf13ce3e8f82786978e1e9bec180adf0ed3d76da310130905708405` |
| `outputs/reports/dataset/atlas_ndmi_dec08_v1/20261213T124718Z_0249e279/readback.json` | `ae1981aaea80a811853fb086d1b55ea53b833562add483c0e6f1c2304d6b9f29` |
| `outputs/reports/dataset/atlas_monthly_cells_v1/20261213T124823Z_661614ab/replay.json` | `6fbe2b044a2a3f9868c7db81c29c1808896bd34dc0e62698e89f5bc49a809562` |

14 Kasım kalite kaydı
`outputs/reports/dataset/atlas_ndmi_dec08_v1/20261213T124844Z_37d8baa9/izmir_late_mirror_quality.json`.
SHA-256 `f76556eebd95f0abcc7e29e1c30817469866ae2fe45c648aa3c70c47ed68a6d9`.
Aktarım 1.899.646 bayt ve 51 istekle tamamlandı.
[Landsat hazırlama komutu](../scripts/quality/prepare_atlas_dec08_usgs.py).

## Antalya ve Mersin sonuçları

Araştırmacının indirdiği NetCDF paketleri 13 Aralık’ta denetlendi.
Antalya’da bir, Mersin’de iki ERA5-Land pikselinde altı değişkenin
336’şar saati tam. Son saat 7 Aralık 23.00 UTC. İki hücrenin
28’er girdisi arşivden tekrar hesaplandığında ilk sonuçla birebir eşleşti.

| Örnek hücre | Geçmiş 30 gün NDMI | 8 Aralık referansından tahmin | Son Landsat görüntüsü |
|---|---:|---:|---|
| Antalya C594/R879 | 0,02670648 | 0,04475666 | 9 Kasım |
| Mersin C652/R878 | 0,00035312 | 0,01553391 | 11 Kasım |

Hesaplama 13 Aralık 14.28 Türkiye saatinde yapıldı. Hedef dönem
9 Aralık 2026–7 Ocak 2027 UTC. 8 Ocak 00.00 UTC bitişe dahil
değildir. Dönem gerçekleşmeleri pencere kapandıktan ve yeterli uydu
gözlemi erişilebilir olduktan sonra değerlendirilebilir. Atlas’taki
kartlar il başına birer 5 km genişliğinde örnek hücreye aittir.

| Yerel kayıt | SHA-256 |
|---|---|
| `outputs/reports/dataset/atlas_ndmi_dec08_v1/20261213T112758Z_bf3cfede/readback.json` | `099bbcb30786cb6a093db7fcb58222e30a3178d5e0ac04375ffce1783188ad44` |
| `outputs/reports/dataset/atlas_monthly_cells_v1/20261213T112848Z_b2dad228/replay.json` | `6288ce7b740d75b262e82a6a4042c374370b35632533b8ab79e2a3fa5148736d` |

## İlk inceleme ve girdi hazırlığı

### İzmir ve Muğla için yeniden erişim kontrolü

USGS’nin iki yerel katalog kaydında
`LC08_L2SP_180034_20261123_20261202_02_T1_SR` her iki çalışma
hücresini bütünüyle kapsıyor. Katalogda oluşturma ve güncelleme
zamanı 2 Aralık 15.40 UTC. İki kayıttaki altı dosya için
SHA-512 sağlama değerleri aynı. Tarih ve dosya kimliği bu bilgilerle
denetlenecek. İndirilen bantların içeriği henüz doğrulanmadı.
Planetary Computer ürün sorgusu HTTP 404, çevre araması boş sonuç
verdi. USGS dosya isteği EROS oturumuna yönlendirildi. Anonim AWS
isteği HTTP 403 döndürdü.

[EarthExplorer](https://earthexplorer.usgs.gov/) içinde
**Landsat 8-9 OLI/TIRS C2 L2** veri setindeki **Landsat Product
Identifier L2** alanına `LC08_L2SP_180034_20261123_20261202_02_T1`
girilir. İki hücre için ortak altı dosya yeterlidir.
`SR_B4.TIF`, `SR_B5.TIF`, `SR_B6.TIF`, `QA_PIXEL.TIF`,
`QA_RADSAT.TIF` ve `MTL.txt` dosyaları özgün adlarıyla alınır.

İki hücre için 24 Kasım–7 Aralık dönemini kapsayan hava paketi
yerel kontrolde bulunmadı. Aşağıdaki sınırlar aynı altı değişken,
**Area selection** ve **NetCDF** ile ayrı ayrı kullanılır.

| ZIP | North | South | West | East | Gerekli pikseller (K, D) |
|---|---:|---:|---:|---:|---|
| `Izmir_08.zip` | 38.2 | 37.9 | 27.2 | 27.4 | (38.0, 27.3), (38.1, 27.3) |
| `Mugla_08.zip` | 37.2 | 37.0 | 28.2 | 28.4 | (37.1, 28.3) |

İndirilen `Mugla_08.zip` gerekli pikselde altı değişken ve 336
saati sağladı. `Izmir_08.zip` gereken iki pikseli içeriyor ancak
`swvl1` (hacimsel toprak suyu) yerine `stl1` (toprak sıcaklığı)
içerdiği için kabul edilmedi. İzmir isteğinde **Volumetric soil
water level 1** seçilmeli. Sahnenin `MTL.txt` dosyası USGS’nin
SHA-512 değeriyle eşleşti. Üç yansıma bandı ve iki kalite bandı
yerel aramada bulunamadı.

### Önceki uydu ve hava kayıtları

13 Aralık’ta dört ilin birer kontrol hücresi incelendi. Referans
8 Aralık 00.00 UTC, modelin hedef dönemi 9 Aralık 2026 00.00 UTC
ile 8 Ocak 2027 00.00 UTC arasıdır. Bitiş hariçtir. Tahmin üretilirse
gerçek hesaplama zamanı ayrıca kaydedilecek. Hedef dönemi başlamış
olduğundan sonuç, hesaplama gününden sonraki 30 günü temsil etmez.

## Uydu girdileri

| Hücre | 30 gün alan desteği | 60 gün alan desteği | Sonuç |
|---|---:|---:|---|
| Antalya C594/R879 | %99,80 | %99,96 | Hava verisi bekleniyor |
| Mersin C652/R878 | %85,32 | %100 | Hava verisi bekleniyor |
| İzmir C526/R902 | Uygun sahne kalmadı | Hesaplanmadı | Eksik katalog eşleşmesi |
| Muğla C546/R883 | %84,97 | %100 | Eksik katalog eşleşmesi, yalnız alan incelemesi |

[USGS](https://landsatlook.usgs.gov/) kaydındaki
`LC08_L2SP_180034_20261123_20261202_02_T1` ürünü İzmir ve Muğla
hücreleriyle kesişiyor. 2 Aralık’ta işlenen bu ürünün karşılığı
[Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2)
aramalarında görünmedi. Tekil katalog sorgusu da HTTP 404 döndürdü.
USGS bant isteği oturum açma yönlendirmesi döndürdü. Katalog zamanı
tek başına beş dosyanın istenen sürümüne erişim kanıtı sayılmadı.

İki hücrede de eksik sahne olmadan kalan alan ayrıca hesaplandı.
İzmir’deki 14 Kasım çekimleri aynanın kataloğuna 11 Aralık’ta
eklendi. 7 Kasım çekimi 30 günlük pencerenin dışında kaldı.
Muğla’daki tek uygun yakın tarihli görüntü %80 eşiğini geçse de
eksik ürünün etkisi bilinmiyor. Ayrı inceleme kaydı tahmin
komutunda reddedilir. Her iki hücrede 1 Aralık kaydı korunur.

## Antalya ve Mersin için istekler

[CDS ERA5-Land saatlik seri](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-timeseries?tab=download)
formu ve [değişken kısıtları](https://object-store.os-api.cci2.ecmwf.int:443/cci2-prod-catalogue/resources/reanalysis-era5-land-timeseries/constraints_98837f14590d954e31dc248def1de7c76a7e2ffb80773e16e690c07dfd14b805.json)
13 Aralık’ta altı değişken için 7 Aralık’ı son gün olarak gösterdi.
Dosya içeriği henüz doğrulanmadı. Her iki istekte de **Area selection**,
**NetCDF** ve **2026-11-24 – 2026-12-07** seçilir. Altı değişken
2m temperature, 2m dewpoint temperature, 10m u component of wind,
10m v component of wind, volumetric soil water level 1 ve total precipitation.

| ZIP | North | West | South | East | Kullanılacak pikseller (K, D) |
|---|---:|---:|---:|---:|---|
| Antalya_08.zip | 37.0 | 30.7 | 36.8 | 30.9 | (36.9, 30.8) |
| Mersin_08.zip | 37.0 | 33.7 | 36.7 | 33.9 | (36.8, 33.8), (36.9, 33.8) |

Her piksel ve değişkende son saat 7 Aralık 23.00 UTC olmak üzere
336 saat aranır. Sadece eğitimdeki alanla kesişen pikseller
kullanılır. 1 Aralık’a ait Antalya, Mersin ve İzmir paketleriyle
eski tahminler aynen üretildi. Üç paket de 8 Aralık kontrolünde
eksik saat nedeniyle reddedildi.

## Tekrar üretim

[Denetim betiği](../scripts/quality/verify_atlas_ndmi_december_provinces.py)
varsayılan olarak 1 Aralık’ı korur. `--day 8 --satellite` dört
hücreyi inceler. `--day 8 --coverage-only` yalnız İzmir ve Muğla’da
eksik sahne olmadan kalan desteği ölçer. İlk denetimde 5.988.022,
ek incelemede 4.296.454 bayt raster verisi okundu.

Yerel kayıtlar `outputs/reports/dataset/atlas_ndmi_dec08_v1/` altında tutulur.

| Kayıt | SHA-256 |
|---|---|
| `20261213T095654Z_c8e58179/satellite.json` | `79f0679b4aa2861b81157d5f8ecaee82550055c60711f9b153c185bb69a5365b` |
| `20261213T095842Z_5c4dfb81/coverage.json` | `5d2a8567a1df32d02efe0308562f971b90741d7873b807b5cb26092883062a4c` |

İki ZIP geldikten sonra depodaki PowerShell komutu aşağıdadır.

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.quality.verify_atlas_ndmi_december_provinces --day 8 --satellite-receipt 'outputs/reports/dataset/atlas_ndmi_dec08_v1/20261213T095654Z_c8e58179/satellite.json' --weather-antalya "$HOME/Downloads/Antalya_08.zip" --weather-mersin "$HOME/Downloads/Mersin_08.zip"
```

Model öncesinde yerel kesitlerden iki pencere yeniden hesaplanır.
1 ve 8 Aralık’taki beş hazır hücre–tarih kaydında sonuçlar korundu.
Özet değeri bellekte değiştirilen beş kopya reddedildi. İlgili
143 test ve Ruff denetimi geçti. Bu işlemler tahmin hatasını ölçmez.
Gerçekleşen bitki nemi karşılaştırması için hedef pencerenin kapanması
ve yeterli uydu gözleminin erişilebilir olması gerekir.

# Antalya, İzmir ve Mersin aylık bitki nemi denetimi

## Referans ve veri zamanı

1 Aralık 2026 00.00 UTC referansı, önceki Muğla denetiminden üç
sabit kontrol hücresine genişletildi. Modelin hedef penceresi
2 Aralık 2026 00.00 UTC–1 Ocak 2027 00.00 UTC (bitiş hariç).
Gerçek tahmin zamanı her hücrede ayrı kaydedildi. Bitki örtüsü ve
arazi dosyaları ile seçili XGBoost’un dosya kimliği doğrulandı.

ERA5-Land girdileri için eğitimdeki alan ağırlıkları kullanıldı.
Antalya’da bir, İzmir ve Mersin’de ikişer doğal kaynak pikseli
gerekli. Sıcaklık, nem, rüzgâr ve yağış özetleri önce her pikselde
hesaplanıp sonra hücreyle kesişen alana göre birleştirildi. Hava
okuyucusu 17–30 Kasım arasındaki 336 saat ile gerekli koordinatları
kesin olarak eşler. CDS alan dosyası daha geniş bir zaman aralığı
döndürebildiği için özete yalnız bu 336 saat girer. Talep edilen
sınırın üzerindeki bazı koordinatlar ilk paketlerde bulunmayınca
alanı bir piksel genişleten düzeltilmiş istekler gönderildi.
[Copernicus ERA5-Land veri rehberi](https://confluence.ecmwf.int/spaces/CKB/pages/536218894/ERA5-Land%2Bhourly%2BAnalysis%2BReady%2BCloud%2BOptimised%2BARCO%2Bdata%2Bon%2Bsingle%2Blevels%2Bfrom%2B1950%2Bto%2Bpresent%2BProduct%2BUser%2BGuide%2BPUG).

## Uydu pencereleri

USGS işleme tarihi ile Planetary Computer katalog ve dosya
başlıkları karşılaştırıldı. 15 Landsat 8 sahnesinin 75 bandı ve
kalite maskesi 1 Aralık öncesine tarihlenebildi. Okuyucu yaklaşık
14,6 MB raster kesiti aldı. Sonradan işlenen altı USGS ürünü ve
arşiv zamanına göre uygun olmayan üç ayna sahnesi pencere
hesaplarına alınmadı. Her hücrede %80 alan desteği sınırı uygulandı.
[USGS LandsatLook](https://landsatlook.usgs.gov/).

| İl ve hücre | 30 gün alan desteği | 60 gün alan desteği | Tahmin durumu |
|---|---:|---:|---|
| Antalya C594/R879 | %99,80 | %99,99 | **0,06104574 NDMI** |
| İzmir C526/R902 | %100 | %100 | **0,23654316 NDMI** |
| Mersin C652/R878 | %85,32 | %100 | **0,01244564 NDMI** |

## Mersin tahmininin tekrar üretimi

İki ERA5-Land pikselinin kesişim ağırlıkları %13,35 ve %86,65.
İki pikselde de altı değişkenin 336’şar saati eksiksiz. Son saat
30 Kasım 23.00 UTC. Geçmiş 30 günün gözlenen özeti 0,00035312
NDMI. 10 Aralık 13.57 Türkiye saatinde o anda hazır 28 girdiyle
üretilen tahmin 0,01244564 NDMI. Ayrı hesap aynı değer ve model
kimliğini doğruladı. Hedef dönemin gerçekleşen NDMI’si pencerenin
tamamlanmasından sonra değerlendirilebilir.

## Antalya ve İzmir tahminleri

Araştırmacı, ilk denetimde bekleyen iki CDS paketini yerelde
işletti. 10 Aralık 14.12 Türkiye saatinde kayıtlı model Antalya
için 0,06104574, İzmir için 0,23654316 NDMI üretti. Antalya’nın
bir, İzmir’in iki kaynak pikselinde altı değişkenin 336’şar saati
geçerliydi. İki tahminde de hava ve uydu girdileri hesaplamadan
önce doğrulanmıştı. Kayıtlı 28 girdiyle yapılan bağımsız tekrar
hesabı iki değeri ve model dosyası kimliğini doğruladı.

## Denetim kayıtları

- Uydu kanıtı `outputs/reports/dataset/atlas_ndmi_december_provinces_v1/20261210T104459Z_edb1f8e5/satellite.json`.
  SHA-256 `18ee57ec46833da2c7d0f2109776e418b3d14616582fbb4504fde3ecece16146`.
- İlk tahmin kaydı `outputs/reports/dataset/atlas_ndmi_december_provinces_v1/20261210T105701Z_45fc88b6/readback.json`.
  SHA-256 `ea4f8023575539eb4ec89b3c7bbafe7da8dbb8d106749adb8fb0ddfbb58cbf27`.
- Antalya ve İzmir tahmin kaydı `outputs/reports/dataset/atlas_ndmi_december_provinces_v1/20261210T111246Z_0875e354/readback.json`.
  SHA-256 `178e87815315196d51ad6dfe36f730ee93b76b7fd077bee2586b54469be0be1d`.
- [Denetim komutu](../scripts/quality/verify_atlas_ndmi_december_provinces.py) ile
  uydu ve hava kontrolleri yeniden üretilebilir. 64 ilgili test geçti.

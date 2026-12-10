# Muğla aylık bitki nemi tahmini — 1 Aralık referansı

## En güncel hazır referans

Model takvimindeki 1 ve 8 Aralık 2026 kesimleri incelendi. CDS formu
10 Aralık kontrolünde 4 Aralık’ı son tarih olarak gösterdi. 8 Aralık
kesimi 7 Aralık 23.00 UTC’ye kadar hava verisi gerektirdiği için bu
kesim beklemede kaldı. 1 Aralık kesimi için CDS’nin 17–30 Kasım
paketi indirildi ve okundu. [Copernicus saatlik veri rehberi](https://confluence.ecmwf.int/spaces/CKB/pages/536218894/ERA5-Land%2Bhourly%2BAnalysis%2BReady%2BCloud%2BOptimised%2BARCO%2Bdata%2Bon%2Bsingle%2Blevels%2Bfrom%2B1950%2Bto%2Bpresent%2BProduct%2BUser%2BGuide%2BPUG).

## Girdilerin erişim zamanı ve kalitesi

- Muğla C546/R883, önceki deneyde doğrulanan 37,1° K ve 28,3° D
  ERA5-Land pikselinde kaldı. Dört NetCDF dosyasında altı değişkenin
  her biri için 336 saat, birim ve koordinat doğrulandı. Önceki
  indirmeyle ortak 288 saatte altı değişkenin değerleri birebir
  eşleşti. Paketin son saati 30 Kasım 23.00 UTC.
- Landsat 8 için USGS ve Planetary Computer katalogları karşılaştırıldı.
  USGS’de görünen 23 Kasım çekimi 2 Aralık’ta işlendiği için
  referanstan önce uydu girdisi olarak kullanılamazdı. Kalan altı
  sahnenin 30 dosya başlığı önceki denetimle eşleşti. Kullanılan
  en geç katalog veya depolama zamanı 28 Kasım 09.10 UTC.
  30 günlük pencerenin alan desteği %99,98, 60 gününki %100.
  [USGS LandsatLook](https://landsatlook.usgs.gov/).
- Hava paketi, uydu ve arazi/örtü denetimleri tamamlandıktan sonra
  28 girdiyle kayıtlı XGBoost çalıştırıldı. Girdilerin elde olduğu
  son doğrulama anı 10 Aralık 10.38.27 UTC. Model dosyasının
  SHA-256 değeri önceki denetimle aynı.

## Hesaplanan tahmin

| Ölçü | Sonuç |
|---|---|
| Girdi referansı | 1 Aralık 2026 00.00 UTC |
| Gerçek üretim zamanı | 10 Aralık 2026 13.38.28 Türkiye saati |
| Modelin hedeflediği 30 günlük pencere | 2 Aralık 2026–1 Ocak 2027 (bitiş hariç) |
| Hesaplama anında hedef pencerenin kalan kısmı | 21,56 gün |
| Geçmiş 30 günün uydu NDMI özeti | 0,23097273 |
| Kayıtlı modelin tahmini | 0,25497501 NDMI |

Sabit modelin ham çıktısı 0,02400228 NDMI değişimiydi. Geçmiş
NDMI’ye eklenince yukarıdaki değer elde edildi. Aynı 28 girdiden
ayrı bir hesap değeri tekrar üretti. Bu denetim tek Muğla hücresinde
girdilerin zamanında hazır olduğunu ve tahminin tekrar üretildiğini
gösterir. Gerçekleşen NDMI ile doğruluk ölçümü için 1 Ocak’ta biten
uydu penceresinin tamamlanması gerekir. GFS deneyleri araştırma
kaydı olarak tutulur.

## Yerel kayıt

- [Tekrar üretim komutu](../scripts/quality/verify_mugla_ndmi_december_reference.py)
  ile `--weather-zip` seçeneği kullanılır.
- Sonuç klasörü
  `outputs/reports/dataset/mugla_ndmi_december_reference_v1/20261210T103823Z_7b898617`.
  `readback.json` SHA-256
  `63f65c8777663c806fabbefeb01894a883bad247c0379e0ea2973dd4f63ec24a`.
- 63 ilgili test ve Ruff kontrolleri geçti.

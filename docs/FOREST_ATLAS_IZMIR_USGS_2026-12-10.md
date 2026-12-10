# İzmir uydu sahnelerinin USGS üzerinden tamamlanması

29 Kasım 2022 bitki nemi yöntemi incelemesindeki aynı İzmir hücresi
kullanılıyor. USGS açık katalog sorgusunda iki sahne kimliği,
ilk edinim saati ve ayak izi doğrulandı. İki ayak izi de çalışma
hücresinin tamamını kapsıyor. Bu oran bulut ve maske sonrası
geçerli piksel payı değildir.

| WRS yolu/satırı | Landsat Product Identifier L2 |
|---|---|
| 181/033 | `LC08_L2SP_181033_20221103_20221114_02_T1` |
| 181/034 | `LC08_L2SP_181034_20221103_20221114_02_T1` |

Katalogdaki edinim günleri 3 Kasım 2022. `20221114` ürünün
işleme tarihidir. Katalog öğesi sonunda görülen `_SR` arama
alanındaki Level-2 ürün kimliğine eklenmez.
[Satır 033 USGS kaydı](https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l2-sr/items/LC08_L2SP_181033_20221103_20221114_02_T1_SR)
[Satır 034 USGS kaydı](https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l2-sr/items/LC08_L2SP_181034_20221103_20221114_02_T1_SR)

USGS'nin B5 ve MTL dosyaları anonim isteği EROS hesap girişine
yönlendiriyor. Her iki ürünün Planetary Computer kataloğundaki
doğrudan kimlik sorguları 404 döndü. EarthExplorer'ın ücretsiz
indirmesi bu iki ürün için tercih edildi.
[EarthExplorer indirme rehberi](https://www.usgs.gov/faqs/how-do-i-search-and-download-landsat-collection-2-data-products)

## EarthExplorer indirme seçimleri

1. Mevcut USGS hesabıyla [EarthExplorer'a](https://earthexplorer.usgs.gov/) giriş yap.
2. **Data Sets** altında **Landsat 8-9 OLI/TIRS C2 L2** seç.
   **Additional Criteria → Landsat Product Identifier L2** alanına
   tablodaki ürünlerden birini tam olarak gir. **Results**'taki ürün
   kimliğini kontrol et. İkinci ürün için aynı işlemi tekrarla.
3. Her sonuçta **Download Options → Level-2 Surface Reflectance Bands
   → Select Files** yoluna gir. **Deselect All** sonrasında şu altı
   dosyayı seç. **Download All Selected Now** indirmeyi başlatır.

| Dosya sonu | Kullanım |
|---|---|
| `SR_B4.TIF` | Kırmızı bant, NDVI |
| `SR_B5.TIF` | Yakın kızılötesi, NDVI ve NDMI |
| `SR_B6.TIF` | Kısa dalga kızılötesi, NDMI |
| `QA_PIXEL.TIF` | Bulut, gölge ve diğer piksel kalite işaretleri |
| `QA_RADSAT.TIF` | Doymuş ve örtülmüş piksel kontrolü |
| `MTL.txt` | Ürün kimliği, yansıma ölçeği ve raster geometrisi |

Toplam 12 dosya. Birden fazla indirme başlamazsa seçili dosyaları
tek tek indir. Dosyalar İndirilenler'de kalabilir. Proje içinde
`data/raw/external/landsat_izmir_nov2022/` da kabul edilir.

## Yerel kontrol ve model karşılaştırması

Dokuz yerel sahne dizisinden önceki 30/60 günlük özetler yeniden
hesaplandı ve kayıtlı sonuçlarla eşleşti. Tüm dosyalar geldiğinde
`scripts.quality.audit_izmir_usgs_landsat` iki USGS ürününün MTL,
TIFF, projeksiyon, 30 m bant ızgarası ve dosya kimliklerini kontrol
eder. Kalite maskesinden geçen hücre pikselleri önceki yerel
yöntemle hesaplanır. Ayna verisi, tek tek yeni sahneli iki durum
ve iki yeni sahneli durum karşılaştırılır. 0,80 alan desteği
kuralını geçen iki pencere, diğer girdiler sabitken kayıtlı
XGBoost modeline verilir. Amaç, 0,021001 NDMI çıktı farkına
eksik sahnelerin katkısını ölçmek. Bu aşamada 2025 final verisi
kullanılmaz ve modelin genel canlı kullanımına karar verilmez.

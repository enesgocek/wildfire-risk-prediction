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

Portalda iki ürün için toplam 12 dosya tamamlandı. Toplu seçimden
sonra eksik kalan dosyalar **Product Options** listesinden tekil
düğmelerle aktarıldı. Proje kopyaları
`data/raw/external/landsat_izmir_nov2022/` altında tutuluyor.
12 kopyanın SHA-256 özeti ölçüm kaydıyla eşleşti ve 10 TIFF'in
tüm raster blokları başarıyla okundu.

## Yerel kontrol ve model karşılaştırması

Dokuz yerel sahne dizisinden önceki 30 ve 60 günlük özetler yeniden
hesaplandı ve kayıtlı sonuçlarla eşleşti. USGS dosyalarında üstveri,
bant kimliği, projeksiyon, 30 m piksel ızgarası ve yansıma ölçeği
kontrol edildi. Kalite maskesinden geçen hücre pikselleri aynı yerel
yöntemle yeniden hesaplandı. Dört seçenekte de iki zaman penceresinin
alan desteği `1,00` oldu ve `0,80` kuralını geçti. Alan desteği her
penceredeki birleşik geçerli gözlemler üzerinden hesaplanır.

29 Kasım 2022 referansıyla `E6933_5K_V1_C526_R902` hücresi için
kayıtlı XGBoost modelinin yalnız uydu girdileri değiştirildi.
Arşiv girdileriyle hesaplanan referans tahmin `0,130237` NDMI.

| Uydu girdileri | 30 / 60 günlük sahne sayısı | Model tahmini (NDMI) | Arşiv girdisine göre fark (NDMI) |
|---|---:|---:|---:|
| Yalnız ayna | 3 / 9 | 0,151238 | +0,021001 |
| Ayna ve 181/033 | 4 / 10 | 0,140412 | +0,010175 |
| Ayna ve 181/034 | 4 / 10 | 0,141170 | +0,010933 |
| Ayna ve iki USGS sahnesi | 5 / 11 | 0,130263 | +0,000026 |

İki ürün aynı gün 24 saniye arayla kaydedilen komşu sahnelerdir.
Birlikte eklendiklerinde bu örnekte önceki kaynak farkının
yaklaşık %99,9'u ortadan kalktı. Ölçüm, sabit modelin aynı hücre
ve tarihte kaynak seçimine duyarlılığını gösterir. Canlı kaynakların
eşdeğerliği için başka hücre ve tarihler gerekir.

Yerel ölçüm kaydı
`outputs/reports/dataset/atlas_izmir_usgs_adjustment_v1/20261210T004850Z_68ebaa12/readback.json`.
SHA-256 `619d16c19b85db2a5b170aef7b3d831671aec9fd2965483be0e4e4448d8590e6`.

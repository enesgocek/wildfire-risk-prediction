# Aylık bitki nemi tahmini için erişim zamanı kontrolü

## 2022 tarihsel örnekleri

Altı hücre ve üç referans gününün 17 karşılaştırılabilir kaydı yeniden
incelendi. Planetary Computer'daki 58 ayrı Landsat 8 sahnesinin her
birinde üç yansıma bandı ve iki kalite maskesi için depolama başlığı
okundu. Toplam **290/290 dosya** geçerli yanıt verdi. Kullanılan zaman
işareti, katalog kaydının oluşturulma veya güncellenme zamanı ile beş
dosyanın depoya eklenme ve son değişiklik saatlerinin en geç olanıdır.
Bu, kontrol edilen sürümün depolama geçmişine dair kanıttır. İlk kamuya
açılma saatine ait tarihsel erişim günlüğü elde edilemedi.
[Azure depolama başlıkları](https://learn.microsoft.com/en-us/rest/api/storageservices/get-blob-properties)
[Tarihsel Planetary Computer koleksiyon duyurusu](https://github.com/microsoft/PlanetaryComputer/discussions/62).

Referans saatinden önceye tarihlenebilen ve yerel kesiti doğrulanan
sahnelerle 30 ve 60 günlük pencereler yeniden hesaplandı. **16/17**
eşleşme mevcut %80 alan desteği sınırını geçti. Mersin C652/R878 için
1 Temmuz 2022'de 30 günlük geçerli alan %3,47 kaldı. Aynada görünmeyen
dört USGS ürünü, eski erişim zamanı doğrulanamadığı için bu hesapta
kullanılmadı. 2022 kaydı olan 17 eşleşmenin tamamında hava girdilerinin
kesim saatinde erişilebilirliği karşılanmadı. Kesimden hemen önceki
ERA5-Land saatlik değerleri yaklaşık beş gün gecikmeli yayımlanır.
Bu nedenle 17 kayıtta tahmin çağrısı yapılmadı; uydu desteği ayrı ölçüldü.
[Copernicus saatlik ERA5-Land veri rehberi](https://confluence.ecmwf.int/pages/viewpage.action?pageId=737567206).

## 10 Aralık 2026 Muğla yeniden hesaplaması

Önceden seçilen Muğla C546/R883 hücresi için altı sahnenin gerekli
30 dosyasındaki depolama ve katalog zamanları kontrol edildi. En yeni
sahne 16 Kasım 08.40 UTC'de çekilmişti. Beş dosya ve katalog kaydının
en geç zaman işareti **28 Kasım 09.10 UTC**. Altı sahnede de bu işaret
29 Kasım 00.00 UTC referansından önceydi. 30 ve 60 günlük pencereler
aynı hesapla %100 destek verdi.

Yerel kayıtlar, uydu kesitlerinin ve 28 girdinin en geç 9 Aralık
16.13.59 UTC'de, CDS hava paketinin en geç 9 Aralık 16.04.19 UTC'de
okunup doğrulandığını gösteriyor. Hava paketindeki son gözlem
28 Kasım 23.00 UTC. Sabit arazi/örtü, hava ZIP'i, uydu kesitleri
ve takvimden 28 girdi yeniden hesaplandı. Önceki girdi tablosuyla
en büyük mutlak fark sıfır. Yalnız hesaplama anından önce yerelde
doğrulanmış girdiler modele verildi.

| Zaman veya ölçü | Sonuç |
|---|---|
| Girdi pencerelerinin referansı | 29 Kasım 2026 00.00 UTC |
| Yeniden hesaplama anı | 10 Aralık 2026 02.22 UTC, Türkiye saatiyle 05.22 |
| Modelin hedeflediği özet dönemi | 29 Kasım–29 Aralık 2026 |
| Hesaplama anında hedef dönemden kalan süre | 18,90 gün |
| Geçmiş 30 günlük NDMI | 0,22425389 |
| Kayıtlı modelin dönem tahmini | 0,24157285 NDMI |
| Önceki tek hücreli deneyle tahmin farkı | 0,00000000 NDMI |

Bu sonuç aynı girdiler ve modelle yapılan tek hücreli deneyin yeniden
üretimini gösteriyor. Hedef dönem hesaplama anında başlamıştı. O
dönemin gerçekleşen NDMI gözlemiyle doğruluk karşılaştırması ve genel
kaynak uyumu açık.

## Yerel kayıtlar

- 2022 uydu zamanları ve destek değerleri
  `outputs/reports/dataset/atlas_ndmi_availability_v1/20261210T021908Z_7697865f/readback.json`.
  SHA-256 `b22c5b07c9c4ea9f8e99bb93c05c4de3fe64f6992f9ffb3be70bdb58afb43abe`.
- Muğla zamanları ve yeniden hesaplanan tahmin
  `outputs/reports/dataset/mugla_ndmi_available_recheck_v1/20261210T022200Z_5bd792af/readback.json`.
  SHA-256 `1e548517d9f32f3367a9413422e210297337fbded5c058d4caa36fd11db303e9`.

Her klasördeki `asset_heads.json` dosyası, imzasız dosya yollarını,
depolama zamanlarını ve dosya kimliklerini saklar. Bu kontrollerde
geçici erişim imzası dosyaya yazılmadı. 56 ilgili test ve Ruff geçti.

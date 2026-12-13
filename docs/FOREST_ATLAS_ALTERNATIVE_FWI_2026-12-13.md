# Atlas için alternatif günlük FWI kaynakları

13 Aralık 2026 akşamı yapılan erişim ve kapsama denetimi.

## NOAA/CPC GEFS

[NOAA/CPC FWI panosu](https://ftp.cpc.ncep.noaa.gov/CPC/ID/FWI/)
GEFS 00 UTC koşusuna dayalı 16 günlük sayısal FWI dosyası sunuyor.
Katalogda 8 Ekim–12 Aralık arasında 66 ardışık tarih listelendi.
12 Aralık dosyası, yerel kontrolde listelenen en yeni koşuydu.

| Zaman bilgisi | 12 Aralık koşusunda görülen |
|---|---|
| Model başlangıcı | 12 Aralık 00.00 UTC, Türkiye saatiyle 03.00 |
| NetCDF üretimi | 13 Aralık 04.30 UTC, Türkiye saatiyle 07.30 |
| Sunucudaki dosya değişikliği | 13 Aralık 04.30.43 UTC |
| Denetlenen geçerli tarihler | 13–19 Aralık, yedi gün |

Dosyanın takvim ekseni ile koşu ve tahmin günü bağımsız olarak
karşılaştırıldı. Tarihler eşleşti. Takvim ekseni günlük etiketleri
belirtiyor. Bu alan, FWI hesabının gün içindeki hava girdilerini tam
olarak hangi saatte örneklediğini belgelemiyor. Dosya üretim saati
başlangıçtan yaklaşık 28,5 saat sonraya denk geldi. Önceki iki dosyanın
sunucu değişiklik saatlerinde de benzer aralık görüldü. Bu gözlem,
sağlayıcının sürekli yayın veya güncellik taahhüdü sayılmaz.

| Temsil noktası | 13–19 Aralık kapsaması | En yakın NOAA merkezi (K, D) |
|---|---|---|
| Antalya | 7/7 | 37,0° · 30,5° |
| İzmir | 7/7 | 38,5° · 27,0° |
| Mersin | 7/7 | 37,0° · 34,5° |
| Muğla | 7/7 | 37,0° · 28,5° |

Atlas’taki 2.889 çalışma hücresinin temsil noktası, bu koşuda her
gün en yakın NOAA merkezinde bir FWI değeri buldu. 2.889 nokta
yalnız 64 farklı NOAA merkezine eşleniyor. NOAA’nın 0,5° aralığı
bölgede yaklaşık 44 × 56 km. Kapsama, yerel doğruluk ölçümü değildir.
Yoğunluk ucu, sıcak sezon ve mevsimler arası sınıf uyumu sınanmadı.

Atlas entegrasyonu için kullanılabilecek yol, her yeni NetCDF’yi bir
kez alıp nokta sorgularını yerel kopyadan karşılamaktır. Bu dosya
81.157.428 bayt tuttu. Küçük HTTP parça istekleri ve tam dosya,
dört noktadaki 28 değerin tamamında aynı sonucu verdi. NOAA’nın
adı, koşusu ve bölgesel çözünürlüğü
ekranda kendi başına gösterilmeli. Mevcut Atlas bağdaştırıcısı,
EFFIS/GWIS kaynağını ve eşiklerini açıkça kullanıyor. NOAA ürününü
aynı veri hattına doğrudan takmak yanlış kaynak ve çözünürlük bilgisi
verir. NOAA, tarihli bölgesel FWI karşılaştırması için uygundur.
Yerel günlük tehlike renkleri için sıcak sezon karşılaştırması,
sınıf eşiklerinin sınanması ve güncelleme kuralı gerekir.
[NOAA/NWS kullanım açıklaması](https://www.weather.gov/index.php/disclaimer).

Yerel sonuç
`outputs/reports/dataset/atlas_noaa_fwi_audit_v1/20261213T192525Z/report.json`.
Rapor SHA-256 değeri
`73512c07a8eed64fbb794293b6d7a9c78795ed23f99e3782ac5f3d71072225ba`.
Veri ve katalog SHA-256 değerleri rapor içinde. Denetim
`python -m scripts.quality.audit_atlas_noaa_fwi outputs/cache/atlas_noaa_fwi/catalog_20261213.json`
ile tekrarlanabilir. Bu komut yerel dosyaları okur ve yeni rapor üretir.

## EUMETSAT LSA SAF

Operasyonel FRMv2 ürününde ham FWI bileşeni, 24–120 saatlik öngörüler
ve sağlayıcının belirttiği 3 km nominal ızgara var. 13 Aralık sabahı
güncellenen katalogda 14–18 Aralık 12.00 UTC kayıtları görüldü. Açık
arşivde listelenen HDF5 dosyası kimlik doğrulaması istedi. Data Store
ürün indirme bağlantısı bu denemede 404 döndü. Ham değerler ve model
başlangıç bilgisi dört ilde henüz karşılaştırılamadı.
[FRMv2 ürün sayfası](https://lsa-saf.eumetsat.int/en/data/products/fire-products/)
· [EUMETSAT FWI uygulama kılavuzu](https://fire.trainhub.eumetsat.int/docs/figure234_LSA_SAF_FRMv2.html).

FRMv3’ün açık WMS kataloğu 11–22 Aralık 12.00 UTC tarihlerini ve
yalnızca `Risk` katmanını verdi. Belgede bu katman, aktif yangınların
belirli ışınım gücü eşiklerini aşmasıyla ilişkilendiriliyor. Ham FWI
katmanı olarak kullanılamaz. Ayrı NetCDF dosyası kimlik doğrulaması
istedi. [FRMv3 harita servisi](https://lsa-saf.eumetsat.int/en/data/map-service/).

NASA GFWED’nin daha önceki yerel denetiminde Mersin temsil noktasında
değer bulunmamıştı. NOAA bu tek haftalık denetimde dört ilin hepsini
kapsadı. Günlük Atlas tehlike kartına yeni kaynak bağlanmadı.
[Önceki NASA denetimi](FOREST_ATLAS_LANDSCAPE_AND_FWI_2026-12-10.md#nasanın-tarihli-fwi-kaynağı).

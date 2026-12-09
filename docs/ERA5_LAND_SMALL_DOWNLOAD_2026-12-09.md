# Güncel hava girdisi için küçük resmî kaynak kontrolü

Durum: 9 Aralık 2026, istek hazırlanmıştır; henüz gönderilmemiştir.
Bu işlem eğitim veri setini değiştirmez ve model eğitmez. Açık ayna
servisindeki boş rüzgâr/yağış nedeniyle aynı ERA5-Land kaynağına gidilir.

## Girişten sonra yapılacak seçimler

[Resmî CDS indirme sayfasını](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-timeseries?tab=download)
açıp kişisel hesabınla giriş yap. Hesap, e-posta doğrulaması ve kullanım
koşulları sana aittir; parola veya API anahtarını sohbete gönderme.
Önce yalnız girişin çalıştığını belirtmen yeterlidir.

Sayfadaki küçük isteğin seçimleri:

| Alan | Seçim |
|---|---|
| Variable | 2m temperature; 2m dewpoint temperature; 10m u component of wind; 10m v component of wind; volumetric soil water level 1; total precipitation |
| Location | Latitude **37.1**, longitude **28.3** |
| Date / başlangıç–bitiş | İlk kontrol **18–31 Mayıs 2022**, bütün saatler |
| Data format | **NetCDF** |

Toplam altı değişken ve 14 günlük 336 saat istenir. Rüzgâr hızı hazır
sütun olarak seçilmez; iki bileşenden eski yöntemle hesaplanır. Alan
seçmek gerekirse aynı tek yerel pikselin merkezini esas alan konum
kullanılır; ülke/dünya kapsamı seçilmez. Form etiketleri farklıysa
tahmin ederek geniş istek gönderilmez.

İlk parça geldikten sonra aynı seçimlerle ikinci küçük tarih aralığı
**15–28 Kasım 2026** olacaktır. İki istek için hazırlanan açık plan
`configs/era5_land_source_pilot_v1.json` içindedir. API parametrelerinin
tamamı çalıştırılarak doğrulanmış değildir; bu metin form yoludur.

İndirilen ZIP/NetCDF'yi açmadan ve dosya adını değiştirmeden
`data/raw/external/era5_land_current_pilot_v1/` klasörüne koy. Birden
fazla dosya veya ZIP içinde değişken grupları gelebilir. İki küçük
isteğin toplamı beklenmedik şekilde 10 MiB'ı aşarsa geniş indirmeye
devam edilmez; seçim kontrol edilir. Başarılı olduğu varsayılmaz.

## Sonraki teknik kontrolün amacı

Önce 2022 verisi eski yerel kaynakla karşılaştırılacak; sıcaklık,
yağış ve rüzgârın birim/zaman anlamı korunacak. Sonra yakın tarihli
parçada tamlık ve güncellik ölçülecek. Bu özel Muğla hücresi bir tek
yerel ERA5-Land pikseliyle eşleşir; diğer hücrelerde alan ağırlıkları
gerektiğinden nokta indirmesi genel üretim yolu sayılmaz.

ARCO ürünü yağışı saatlik artışa önceden dönüştürür. Aynı fark alma
işlemi ikinci kez uygulanmayacak. Sıcaklık Kelvin'den Celsius'a,
yağış metreden milimetreye çevrilecek; rüzgâr her saat için iki
bileşenden hesaplanacak. Bunlar dosyanın gerçek metadata'sıyla da
kontrol edilecek. [Güncel resmî ürün rehberi](https://confluence.ecmwf.int/spaces/CKB/pages/536218894/ERA5-Land%2Bhourly%2BAnalysis%2BReady%2BCloud%2BOptimised%2BARCO%2Bdata%2Bon%2Bsingle%2Blevels%2Bfrom%2B1950%2Bto%2Bpresent%2BProduct%2BUser%2BGuide%2BPUG).

ERA5-Land yaklaşık beş gün geciken yeniden analizdir; bugünün hava
tahmini değildir. Kasım parçası yalnız erişim/uyum tanısıdır. Onunla
bugün başlayan tamamen gelecek bir aylık tahmin yapılmış sayılmayacak.
Günlük ileri hava tehlikesi ayrı EFFIS katmanında kalır.


Son devam: kullanıcı CDS'ye giriş yaptı; asistan iki küçük isteği
formdan gönderdi. Tarihsel ZIP 86.749 bayt/dört NetCDF; altı ham
değişkenin 336'şar tam UTC saati/koordinatı/birimi yerelde kontrol
edildi. 11 eski özetle en büyük sıcaklık farkı 0,00001564 °C; genel
kaynak kabulü yapılmadı. h5py==3.15.1 ek okuyucu olarak kuruldu,
model paketleri değiştirilmedi. İkinci küçük istek son olarak Accepted.
Kullanıcı Escape ile tarayıcı denetimini durdurdu; başka UI işlemi
yapılmadı. İkinci dosya henüz doğrulanmadı. Sonuç klasörü:
`outputs/reports/dataset/era5_land_source_pilot_v1/20261209T155027Z_e50f7d14`.
43 ilgili test geçti. Eğitim veri seti ve seçilmiş model korunur.

Yeni kopya istek gönderilmez; sıradaki iş mevcut isteği kontrol etmektir.

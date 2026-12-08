# Tarihli yol arşivlerinin hazırlanması — 9 Aralık 2026

Yol uzunluğu ve yoğunluğu için iki ayrı tarihli **mekânsal aday tablo**
tamamlandı. Her tablo Antalya, Muğla, İzmir ve Mersin'deki su kuralını
geçen aynı 2.889 hücreyi içeriyor. Günlük eğitim tablosuna bağlama,
yangın etiketi, model eğitimi veya nihai birleştirme yapılmadı.

## Yinelenen aktarım hatası

Küçük parçalı gerçek ohsome koşusu
`road_tiled_download_v1/20261208T223007Z_e3b10662`: ilk İzmir/2017 T0
isteğinde **0/28**, 7.117.263 bayt ve 19,813 saniye; dosya başlangıcı var,
Parquet sonu yok. Süre ve 16 MiB dosya sınırı tetiklenmedi. Alanı dörde
bölmek bu denemede sorunu çözmedi; aynı yol üzerinden yeni istek açılmadı.
Eksik `.partial` dosyası korunuyor ve kaynak olarak kabul edilmedi.

[Sağlayıcının açık kaynak kodunda](https://github.com/GIScience/ohsome-api/blob/4c1d04370340b028046acd03b15e942893929f7c/src/ohsome_api/service/extraction/streaming.py)
footer normal akış sonunda üretiliyor; hata durumunda kalan baytların
atılabildiği [sink tanımında](https://github.com/GIScience/ohsome-api/blob/4c1d04370340b028046acd03b15e942893929f7c/src/ohsome_api/parquet.py)
belirtiliyor. Bu, eksik yanıtı reddetme gerekçesini destekler; canlı
sunucudaki kesin hata nedeni veya aynı sürümün dağıtıldığı kanıtı değildir.
Kaynak dosyaları `ohsome_public_implementation_v1/20261208T223758Z_d31f285c`
içinde hash'leriyle saklandı. Commit kimliği 4c1d04370340b028046acd03b15e942893929f7c
limit kesintisi sonrası açık GitHub metadata'sından tekrar doğrulandı.

## Anahtarsız tarihli kaynak

[Geofabrik Türkiye arşivinden](https://download.geofabrik.de/europe/turkey/index.html)
iki sabit PBF dosyası alındı. Güncel harita geçmiş yılların haritası sayılmadı.
Gerçek referans saati dosya adından değil, OSMHeader içinden okundu:

| Kaynak | Gerçek referans zamanı UTC | Dosya baytı | Kontrol edilen sıkıştırılmış blok |
|---|---|---:|---:|
| turkey-180101.osm.pbf | 2018-01-01 21:43:02 | 212.164.905 | 4.050 |
| turkey-220101.osm.pbf | 2022-01-01 21:21:26 | 391.645.041 | 8.283 |

HTTP Range başlangıç/son/boyut ve sabit ETag doğrulandı. Kopan aktarım
doğrulanmış aynı dosyanın yazılmış son baytından sürdürülebilir. HTTP veya
kimlik/aralık hatasında durulur; taşımada en fazla üç ardışık başarısızlık
ve toplam istek/süre sınırı vardır. Anahtar veya ücretli hizmet kullanılmadı.

İlk kamu arşivi önceki 43.944.029 bayt dahil 512 MiB planına sığdı.
İkinci arşiv için önceki bütün tüketimi sayan **ayrı 768 MiB** planı çalışma
öncesinde bildirildi; 64 × 8 MiB istek rezervi + önceki tüketim + 1 MiB
metadata rezervi bu sınırın altında. İki dosya 603.809.946 bayt; önceki
API gövdeleriyle 647.753.975 bayt. Bunlar uygulama gövde sayımlarıdır,
tam ağ/HTTP başlık trafiği ölçümü değildir. İndirme süreleri sırasıyla
69,063 ve 157,125 saniye. GCP işi veya ödeme başlatılmadı.

PBF blok sınırları ve **12.333 sıkıştırılmış bloğun tamamı** ayrıca
çözülerek zlib bütünlüğü/beklenen açılmış boyutları denetlendi. Yerel
SHA256 dosya kimliğidir; ETag/boyut bağımsız yayınevi checksum'u gibi
sunulmadı. Bu inceleme fiziksel yol ağının tamlığını ölçmez.

## Hücre düzeyinde işlem ve ayrı kontrol

Mevcut GDAL OSM okuyucusuyla yalnız `osm_id`, `highway` ve çizgi geometrisi
analiz alanına alındı. Nokta katmanında erken alan filtresi kullanmadan
ülke içindeki yollar kuruldu, sonra çalışma alanına kesildi.
[GDAL'ın katman tanımı](https://gdal.org/en/stable/drivers/vector/osm.html)
uyarınca bu kaynak **alan olmayan highway way** bağlamıdır; eski ohsome
ilişki/geometri semantiğiyle tamamen aynı olduğu iddia edilmez.

İlk yavaş yerel hazırlık, tamamlanmış özellik makbuzu oluşmadan durduruldu;
kod kopyaları ve kesinti kaydı
`public_road_context_v1/20261208T225004Z_c979acc3` içinde korundu. Hazırlıklı
sınır ve mekânsal indeks kullanılarak içeride kalan geometriler değiştirilmeden
korundu; yalnız sınırı aşanlar kesildi. Küçük örneklerde doğrudan kesimle
geometri eşitliği ve çizgi içeren GeometryCollection'ın korunması sınandı.
Başarılı hazırlıklar 2018 için 45,735s, 2022 için 246,688s sürdü. Tamamlanan
makbuzları yazdıktan sonra kapanmayan yerel terminal oturumları kapatıldı;
çıktılar ayrı üreticilerle yeniden okunup doğrulandı. Kesilen ilk deneme
başarılı sonuç veya ölçülmüş hızlanma oranı diye sunulmadı.

| Ölçü | 2018 referansı | 2022 referansı |
|---|---:|---:|
| Çalışma alanında haritalanmış way kaydı | 138.661 | 218.183 |
| Hücre satırı | 2.889 | 2.889 |
| Haritalanmış çizgi bulunan hücre | 2.593 | 2.658 |
| Haritalanmış çizgi bulunmayan hücre | 296 | 231 |
| Ayrı uzunluk kontrolü yapılan hücre | 25 | 25 |
| Parser uyarısı | 0 | 0 |

Uzunluk WGS84 jeodezik metre hesabından km'ye çevrildi; yoğunluğun
paydası hücrenin gerçek AOI parçasının jeodezik km² alanıdır. Tüm 5.778
hücre–tarih satırının anahtar/alan/oran kontrolleri geçti. İki tarihte
25'er hücrede, indeksli arama yerine tüm yollarla ayrı kesişim ve
`Geod.inv` parça toplamıyla uzunluk tekrar hesaplandı. Bu amaçlı 50
hücre–tarih kontrolü mühendislik denetimidir; saha veya tahmin başarımı
doğrulaması değildir. Hücre sınırındaki yollar komşu hücrelere katkı
verebilir; hücre toplamları bölgesel yol toplamı diye toplanmaz.

55 ilgili davranış testi geçti; pytest cache eklentisi kapalı koşuda
yalnız `cache_dir` yapılandırma uyarısı vardı. Yeni kaynak üreticileri
ayrıca gerçek dosyalar üzerinde çalıştı. Hash bağlı toparlama üreticisindeki
iki uzun yol/hash satırı için E501 hariç lint uygulanır; bilimsel çıktı
hash'ini biçim düzenlemesiyle değiştirmemek için dosya korunmuştur.

## Güncel teslim ve açık kalan kapsam

Toplu kayıt:
`public_road_source_recovery_v1/20261208T233411Z_c87aa7a4/readback.json`, SHA256
`b5ef0d0a198b4281fe9c1923e393b73e957dd303603411a9a9dee3f3b023ef19`.
Güncel aday havuzu `configs/multifactor_feature_registry_v2.json` içindedir;
hash bağlı v1 kayıt değişmedi.

Hazır iki ölçü `mapped_highway_length_km` ve
`mapped_highway_density_km_per_km2`; way sayısı kalite/bağlam alanıdır.
Yola uzaklık bu çalışmada üretilmedi. Sıfır, yalnız bu haritada kesişen
çizgi yokluğudur; fiziksel yol yokluğu veya düşük yangın tehlikesi değildir.
İki harita arasındaki artış yeni haritalama/etiket düzeltmesi içerebilir;
yeni yol yapımı veya artan yangın riski diye yorumlanmaz.

Bu kesimler eski **2017-12-31 00:00 ve 2022-01-01 00:00 UTC** sorgularının
tam karşılığı değildir. Kaynak referans saati, yayımlanma ve operasyonel
erişilebilirlik ayrıdır. `source_available_time_utc` bilinmiyor; 2022
haritası 2018 girdisine geri taşınmayacak. Günlük yıl ataması henüz
yapılmadı ve iki kesit yıllık güncel ağ iddiası oluşturmaz.

Eski 44.082 satırlık araştırma dosyasının ve ürün yönü sözleşmesinin
hash'leri korundu. Yol katmanının bu teknik hazırlığı bütün eğitim veri
setinin veya yangın hedefinin hazır olduğu anlamına gelmez. Yeni etiket,
eğitim, puanlama, web geliştirmesi, 2025 final değer erişimi ya da nihai
birleştirme yapılmadı; bu kayıt final merge onayı değildir.

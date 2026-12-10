# 2022 aylık tahmin girdileri için zamanında yayımlanan hava kaynakları

1 Temmuz, 22 Kasım ve 29 Kasım 2022 saat 00.00 UTC kesimleri,
aynı 17 hücre–tarih kaydında incelendi. Kayıtlı modelin hava girdileri,
ERA5-Land'in hücre alanına göre ağırlıklandırılmış saatlik değerlerinden
üretilen 11 özettir. Bunlar arasında 0–7 cm hacimsel toprak nemi,
son 24 saatin sıcaklık ve rüzgâr özetleri ve son 14 güne kadar yağış
toplamları bulunur. En son saat kesimden bir saat öncedir.
[ERA5-Land veri tanımı](https://confluence.ecmwf.int/pages/viewpage.action?pageId=394988096).

## NOAA GFS

NOAA'nın açık arşivinde üç kesimden önceki 18.00 UTC koşusunun
beşinci saat dosyası bulundu. Her dosya 23.00 UTC için geçerli.
Dosya ve değişken dizininin arşiv zamanları kesimden önceye ait.
Dosyaların yalnız ilk 16 baytı ve küçük değişken dizinleri okundu.
[NOAA GFS açık arşivi](https://registry.opendata.aws/noaa-gfs-bdp-pds/).

| Kesim (UTC) | Koşu başlangıcı (UTC) | GRIB2 arşiv zamanı (UTC) |
|---|---|---|
| 1 Temmuz 00.00 | 30 Haziran 18.00 | 30 Haziran 21.36.26 |
| 22 Kasım 00.00 | 21 Kasım 18.00 | 21 Kasım 21.35.47 |
| 29 Kasım 00.00 | 28 Kasım 18.00 | 28 Kasım 21.35.20 |

Üç 2022 dizininde de en üst toprak nemi katmanı **0–10 cm**.
Mevcut modelin **0–7 cm** alanına aynı değer doğrudan konamaz. Tek
bir 0–10 cm katman ortalaması üst 7 cm'nin nemini belirlemeye yetmez.
GFS'nin 0,25° ızgarası ve operasyonel tahminleri de modelin ERA5-Land
girdi yönteminden farklıdır. NSF NCAR aynasında saat 21.00'a karşılık
gelen üç saatlik adım bulundu. Bu aynanın yayımlanmış üç saatlik
örnekleme aralığında 23.00 dosyası bulunmadı.
[NOAA değişken ve katman dizini](https://www.nco.ncep.noaa.gov/pmb/products/gfs/gfs.t00z.pgrb2.0p25.f003.shtml)
[NSF NCAR GFS arşiv tanımı](https://gdex.ucar.edu/datasets/d084001/).

## Open-Meteo üzerinden ECMWF IFS

`ecmwf_ifs` seçimiyle her kesimden önceki 336 saat alındı. 17
eşleşmede sıcaklık, çiy noktası, rüzgâr, yağış ve **0–7 cm** toprak
nemi tam geldi. Üç yanıtta geçerlilik saatleri vardı. Her saatin
geldiği özgün koşuyu veya o koşunun yayınlandığı saati belirleyen
alan yoktu. Open-Meteo'nun bu tarihsel serisi günlük IFS koşularından
birleştirilir. ECMWF'nin ücretsiz operasyonel akışı en son koşuları
tutar ve 2022 koşularına erişimi bu akış üzerinden doğrulamadık.
[Open-Meteo tarihsel IFS açıklaması](https://open-meteo.com/en/docs/historical-weather-api#data_sources)
[ECMWF açık akışının saklama süresi](https://www.ecmwf.int/en/forecasts/datasets/open-data).

İstenen nokta her proje hücresinin içinden seçildi. API'nin döndürdüğü
IFS noktasının 11 hava özeti, aynı hücre ve kesimin kayıtlı ERA5-Land
alan ortalamasıyla karşılaştırıldı. Farklar kaynak ve mekânsal
örneklemenin ortak etkisini gösterebilir.

| Hava girdisi | 17 eşleşmede en büyük mutlak fark |
|---|---:|
| Son 24 saat ortalama sıcaklık | 1,51 °C |
| Son 24 saat en yüksek saatlik rüzgâr | 3,96 m/s |
| Son 24 saat ortalama 0–7 cm toprak nemi | 0,124 m³/m³ |
| Son 14 gün toplam yağış | 68,30 mm |

Son 14 günlük en büyük yağış farkı 22 Kasım Muğla örneğinde görüldü.
IFS noktasında 97,90 mm, modelin arşiv hücresinde 29,60 mm hesaplandı.
Bu karşılaştırma girdilerle sınırlıdır. Kesimden önce elde edilebildiği
ve mevcut modelin yöntemine uyduğu birlikte doğrulanmış kaynak
bulunamadığı için 17 eşleşmede model çağrısı yapılmadı.

`scripts.quality.audit_2022_ndmi_weather_sources` ile üretilen kayıt,
`outputs/reports/dataset/ndmi_2022_weather_source_audit_v1/20261210T022946Z_74f747a9/readback.json`.
SHA-256 `643c2bd7bf13dc0c5fef5dd36d92334e2553d2de9f09602bc28865d30c4b5ef8`.
32 ilgili test ve Ruff geçti.

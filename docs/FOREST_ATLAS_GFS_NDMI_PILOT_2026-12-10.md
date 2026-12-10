# GFS ile yaklaşık 30 günlük bitki nemi tahmini

## Araştırma sorusu ve veri

NOAA GFS’nin üst 10 cm için yayımladığı toprak nemi, yağış sonrası
yüzeydeki su durumunu temsil eder. Uydudan hesaplanan NDMI bitki
örtüsündeki suyla ilişkili bir indekstir. Bitkinin daha derindeki
köklerden su alabilmesi, yüzey neminin neden deneyle sınanması
gerektiğini gösterir. GFS’nin `0–10 cm` katmanı için ayrı bir
XGBoost modeli eğitildi. Seçili ERA5-Land modelinin `0–7 cm` girdisi
ve model dosyası korundu. [NOAA arşivi](https://registry.opendata.aws/noaa-gfs-bdp-pds/),
[Noah katman tanımı](https://www.emc.ncep.noaa.gov/mmb/gcp/noahlsm/Noah_LSM_USERGUIDE_2.7.1.htm).

- Her referans için önceki günün 00 UTC GFS koşusunun 24 saat ileri
  tahmini kullanıldı. Dosya başlıkları, koşu ve geçerlilik saati,
  değişkenler ve birimler kontrol edildi. Yağış, üst üste binmeyen
  24 saatlik birikimlerden hesaplandı. 135 günün tamamı için kaynak
  kaydı oluştu. Toplam 390 istek yaklaşık 145 MB veri aktardı.
- GFS’nin 0,25° pikselleri çalışma hücreleriyle örtüşen alanlarına
  göre ortalandı. Tam kara desteği olmayan girdiler dışarıda kaldı.
  Hücrelere değer bağlamak GFS’nin doğal çözünürlüğünü artırmaz.
- Girdiler sıcaklık, çiy noktası, rüzgâr, toprak nemi, 24 saatlik ve
  7 günlük yağış, arazi/örtü ve takvim bilgisiydi. Arazi/örtü
  kaynakları kesimlerden önce yayımlanmıştı. Geçmiş Landsat NDMI
  yalnız ayrı bir karşılaştırmada, gelecek Landsat NDMI ise hedef
  olarak kullanıldı. [Copernicus 2017 örtüsü](https://zenodo.org/records/3518036),
  [NASA SRTM](https://doi.org/10.5067/MEaSUREs/SRTM/SRTMGL1.003).

## Eğitim ve 2022 sınaması

2021’deki 17 tarihten 2.189 hücreye ait 29.385 kayıt kullanıldı.
Üç model aynı kayıtlarla ve aynı ayarlarla (300 ağaç, en çok 4
derinlik) kuruldu. GFS girdilerinin tamamını kullanan modelin
yanında yalnız toprak nemi çıkarılan bir model ve mevsim ile
arazi/örtüyü kullanan bir model eğitildi. 2022 panelinin hedefleri
eğitim tamamlandıktan sonra okundu. 2025 final verisi kapalı kaldı.

2022 panelindeki altı hücre ve üç tarihten gelen 17 kaydın
tamamında tahmin üretildi. GFS girdilerine ait en geç arşiv
depolama zamanı her tarih için kesimden önceydi.

| Tahmin kesimi (UTC) | Kullanılan en geç GFS arşiv zamanı (UTC) | GFS ve toprak nemi MAE | Mevsim ve arazi/örtü MAE |
|---|---|---:|---:|
| 1 Temmuz 2022 00.00 | 30 Haziran 2022 03.40.46 | 0,03137 | 0,03091 |
| 22 Kasım 2022 00.00 | 21 Kasım 2022 03.41.08 | 0,03378 | 0,04335 |
| 29 Kasım 2022 00.00 | 28 Kasım 2022 03.39.23 | 0,06575 | 0,05919 |

| Model | Kayıt | MAE | RMSE |
|---|---:|---:|---:|
| GFS ve 0–10 cm toprak nemi | 17 | 0,04421 | 0,05243 |
| GFS, toprak nemi çıkarılmış | 17 | 0,04804 | 0,05582 |
| Mevsim ve arazi/örtü | 17 | 0,04455 | 0,05194 |

MAE ortalama mutlak hatadır. RMSE büyük hatalara daha duyarlıdır.
İkisi de NDMI indeks birimindedir. Bu panelde toprak nemi eklemek,
diğer GFS girdileri aynıyken MAE’yi %7,97 düşürdü. Mevsim ve
arazi/örtü kontrolüne göre MAE farkı 0,00034 NDMI kaldı ve RMSE
arttı. Zamanında Landsat desteği olan ortak 16 kayıtta GFS modelinin
MAE’si 0,04382, geçmiş NDMI’yi taşıyan basit referansınki 0,05428
oldu. Landsat desteğinin yetersiz kaldığı tek Mersin kaydında GFS
modeli hava, takvim ve arazi/örtüyle tahmin üretebildi.

Panel yalnız üç tahmin kesimi içerir. Kasım hedef pencereleri
kısmen çakışır. Farkın tarihler boyunca tutarlı olduğu gösterilmedi.
Arşivdeki yeniden analiz girdileriyle çalışan mevcut model için aynı
kesimlerde uygun geçmiş karşılaştırma kurulamadı. GFS modeli ayrı
araştırma çıktısı olarak saklandı. Ürüne geçiş için daha geniş ve
önceden belirlenmiş bir tarih ve konum sınaması gerekir.

## Tekrar üretim ve kayıtlar

- [GFS hava arşivi okuyucusu](../scripts/quality/prepare_gfs_monthly_ndmi_weather.py)
  ile `--group all` seçimi, [eğitim ve sınama](../scripts/quality/train_gfs_monthly_ndmi_pilot.py)
  ile üç model ve 17 tahmin üretilir.
- Hava kaydı `outputs/reports/dataset/gfs_ndmi_weather_v1/20261210T023732Z_a9da8046/readback.json`.
  SHA-256 `76898310982acf4c7f2223e7cd63527b08816474fbfb41ce1e122ca4f3d9dc73`.
- Model, tahmin CSV’si ve kaynak/model kimlikleri
  `outputs/reports/experiments/gfs_monthly_ndmi_pilot_v1/20261210T023948Z_be1c5a44`
  klasöründe. Deney kaydının SHA-256 değeri
  `611c24378d81aeccaf2733b22bfdd719bc18f7ac1209c5a7c0a0336aeff2e4fb`.

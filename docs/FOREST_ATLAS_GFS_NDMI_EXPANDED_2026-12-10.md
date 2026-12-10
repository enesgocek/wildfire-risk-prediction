# Toprak nemi katkısının genişletilmiş 2022 sınaması

## Örneklem ve tahmin zamanı

2021’de eğitilen üç XGBoost modeli kayıtlı dosyalarından açıldı.
22 tarih sonuçlara bakılmadan seçildi. Ocak–Kasım aylarının 8. ve
22. günleri kullanıldı. Önceki küçük sınamadaki 22 Kasım yerine
15 Kasım alındı. Böylece önceden sınanan üç kesim dışarıda kaldı.
Seçili tarihlerde, sabitlenmiş aylık veri setinin 2022 bölümündeki
bütün kabul edilmiş hücre–gün kayıtları aday alındı.

Model girdileri önceki günün 00 UTC NOAA GFS koşusu, önceden
yayımlanmış arazi ve örtü bilgileri ile takvimden oluştu. Tahmin
üretildikten sonra sonraki pencerenin Landsat NDMI hedefi açıldı.
154 GFS günü için dosya ve dizin kimlikleri, GRIB saatleri ve
arşiv depolama zamanları doğrulandı. 440 istek yaklaşık 163 MB
aktardı. 22 tahmin kesiminde tüm GFS girdileri kesimden en az
20 saat 12 dakika önce arşivdeydi. [NOAA açık arşivi](https://registry.opendata.aws/noaa-gfs-bdp-pds/).

34.507 aday kaydın 31.382’sinde tam GFS kara desteği bulundu.
Ortak karşılaştırma 2.186 hücreyi kapsadı. Geriye kalan 3.125
kayıt eksik destek durumuyla tahmin dosyasında tutuldu. Bütün
modellerin hatası aynı 31.382 kayıt üzerinde hesaplandı.

## Sonuç

| Sabit model | MAE | RMSE |
|---|---:|---:|
| GFS ve 0–10 cm toprak nemi | 0,040218 | 0,055054 |
| GFS, toprak nemi çıkarılmış | 0,039560 | 0,053754 |
| Mevsim, arazi ve örtü | 0,038310 | 0,052312 |

MAE ortalama mutlak hata, RMSE büyük hatalara daha duyarlı
bir ölçüdür. Birim NDMI indeksidir. Toprak nemli sürümün MAE’si
toprak nemi çıkarılan sürüme göre 0,000658 (%1,66) daha yüksekti.
Her tarihe aynı ağırlık verildiğinde de yön korundu (0,045574
ve 0,043962). Mevsim, arazi ve örtü modeli 22 tarihin 21’inde
toprak nemli GFS modelinden daha düşük MAE verdi.

| İl | Karşılaştırılan kayıt | Toprak nemi eklenince MAE değişimi |
|---|---:|---:|
| Antalya | 10.200 | +0,000742 |
| Mersin | 9.611 | +0,001519 |
| Muğla | 5.292 | +0,000780 |
| İzmir | 6.279 | −0,000898 |

Toprak nemli model 22 tarihin 11’inde daha düşük hata verdi.
Modelin eğitim takvimi nisan–kasım aralığındaydı. Ocak–mart
kesimlerinde MAE 0,067335 ve 0,061129 oldu (toprak nemli ve
nemsiz). Nisan–kasım kesimlerinde 0,036797 ve 0,036839 oldu.
Eğitim takvimine denk gelen aylarda ortalama katkı 0,000042
NDMI düzeyinde kaldı. Bu iki dönem karşılaştırması betimseldir.

Toprak neminin genellenebilir bir faydası bu sınamada görülmedi.
Mevcut ERA5-Land modeli ve üç deney modelinin dosyaları korundu.
Aynı hücre birden çok tarihte sayılabilir, yakın tarihlerin hedef
pencereleri kısmen örtüşür ve GFS’nin 0,25° pikselleri birden çok
proje hücresini besler. Bu yüzden 31.382 kayda birbirinden bağımsız
örnek muamelesi yapılmaz. Sonuçlar bu model ailesine, 2022
tarihlerine ve uydu hedefi ile GFS desteği uygun hücrelere aittir.

## Kayıt ve tekrar üretim

- [Sabit modelleri çalıştıran komut](../scripts/quality/evaluate_gfs_monthly_ndmi_expanded.py)
  varsayılan olarak önbellekten okur. `--fetch-weather` açık arşivden
  eksikleri tamamlar. Genel hata ile tarih, ay, il, tarih–il ve hücre
  tabloları her çalışmada yeni klasöre yazılır.
- Sonuç klasörü
  `outputs/reports/experiments/gfs_monthly_ndmi_expanded_v1/20261210T024842Z_0fd951ee`.
  `readback.json` SHA-256
  `69400b386d5d0bebbf4a1ed1d885a092841adbe4db6d89f9e187359b0d75b492`.
- Önceki 17 kayıt ve model eğitimi
  [ayrı deneyde](FOREST_ATLAS_GFS_NDMI_PILOT_2026-12-10.md) izlenebilir.

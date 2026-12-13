# Aylık NDMI veri ve tahmin sayımı

14 Aralık 2026 tarihinde [9 Aralık tesliminin](MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md)
ve [kayıtlı model sonuçlarının](MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md)
salt okunur kontrolü yapıldı. Model yeniden eğitilmedi.

## Veri kapsamı

Paketin `veriler/cohort.parquet` tablosunda 2.889 hücre ve 350 kesim
1.011.150 satır oluşturuyor. Hücre ve kesim zamanı birlikte ele
alındığında yinelenen anahtar yok. Ana maskeyi geçen satırlar 2.389
farklı hücre ve 342 kesim içeriyor. Yıl, girdi kesiminin UTC yılıdır.

| Rol | Kesim yılı | Satır |
|---|---|---:|
| Öğrenme | 2018 | 85.585 |
| Öğrenme | 2019 | 88.152 |
| Öğrenme | 2020 | 95.256 |
| Öğrenme | 2021 | 88.969 |
| Ayar | 2022 | 86.655 |
| Ayrı değerlendirme | 2023 | 86.498 |
| Toplam | 2018–2023 | **531.115** |

Üç ana Parquet dosyasında 40’ar sütun var. Boş değer sayısı sıfır.
28 model girdisi, bir hedef ve 11 yardımcı alan bulunuyor. Arşivde
ana kuralın dışında kalan 480.035 kayıt saklıdır.

## 2023 sonuçları

`monthly_ndmi_candidate_confirmation_v1/20261209T145343Z_c22cba47/predictions.parquet`
dosyasında her satır için gözlenen NDMI ile iki tahminin mutlak
farkları ayrı hesaplandı. Ölçüm birimi NDMI’dır.

| Yöntem | Daha yakın olduğu satır | MAE | RMSE |
|---|---:|---:|---:|
| XGBoost değişim modeli | 57.664 | 0,019778 | 0,028892 |
| Önceki 30 günü sabit tutma | 28.834 | 0,027258 | 0,038752 |

Eşit hata yok. Satır başına daha yakın sonuç sayısı ile ortalama
mutlak hatadaki göreli azalma ayrı ölçülerdir. Yuvarlanmamış
ortalamalarla `1 - MAE_model / MAE_referans` yaklaşık %27,44 verir.
Bu sonuç Ocak–Kasım 2023’teki 2.385 hücrenin uygun kesimleriyle
sınırlıdır. Aynı hücre tekrar edebilir ve komşu tarihlerin hedef
aralıkları kesişebilir. Ölçü yeni yangınların tahmin başarısını göstermez.

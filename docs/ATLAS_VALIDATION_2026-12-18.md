# Orman Atlası | Bölge sınaması ve sunum kontrolü

18 Aralık 2026 · Antalya, İzmir, Mersin ve Muğla

**Araştırma sonucu.** XGBoost, 5 km hücrelerde gelecek 30 günlük
bitki nemi indeksini (NDMI) tahmin ediyor. Atlas günlük meteorolojik
yangın tehlikesi endekslerini (FWI) ayrıca gösteriyor. Bu çalışmadan
“yarın yangın çıkma olasılığı” sonucu çıkarılamaz.

Danışmanla görüşmek üzere başlık önerisi **Uydu ve Meteoroloji Verileriyle
Aylık Bitki Nemi Tahmini ve Günlük Yangın Tehlikesinin Haritalanması**.
Kayıtlı başlık ve 24 saatlik olay araştırmasının tarihçesi korunuyor.

## Bir ilin verisini eğitimden çıkarınca ne oldu?

[Seçilmiş modelin](MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md) 28 girdisi
ve 1.200 ağaç ayarı sabit tutuldu. Her turda bir ille kesişen tüm hücreler
2018–2021 eğitiminden çıkarıldı. Sınır hücreleri değerlendirmede en geniş
alan payına sahip ile bir kez atandı. Dört geçici model NDMI değişimini
öğrendi. Tahmin edilen değişime önceki 30 günlük indeks eklendi.
Atlas'ın kayıtlı modeli değiştirilmedi.

Ocak–Kasım 2023'teki 54 tarihte, son 30 günlük değeri sabit tutan yönteme
göre ortalama mutlak hata (MAE) karşılaştırıldı. Tablodaki hatalar NDMI
biriminde. Son satır tüm kayıtların birlikte hesaplanan sonucudur.

| Eğitim dışında kalan il | Kayıt | Sabit değer MAE | İl dışarıda MAE | Hata azalması |
|---|---:|---:|---:|---:|
| Antalya | 27.048 | 0,024993 | 0,021373 | %14,48 |
| İzmir | 19.153 | 0,034253 | 0,031434 | %8,23 |
| Mersin | 21.654 | 0,023751 | 0,020598 | %13,27 |
| Muğla | 18.643 | 0,027430 | 0,021133 | %22,96 |
| Toplam | 86.498 | 0,027258 | 0,023355 | **%14,32** |

- Dört ille eğitilen asıl modelin hatası 0,019778 ve kazanımı %27,44.
  İncelenen 2.385 hücrenin 2.383'ü eğitimde de vardı. İl dışarıda
  bırakıldığında 54 tarihin 47'sinde, asıl modelde 53'ünde hata düştü.
  İl dışlama deneyinde Ocak kazanımı %4,18, Haziran kazanımı %22,41.
- Tek ilde kalan 85.015 kayıtta dışlama kazanımı %14,09. En az yarısı
  orman olan 51.703 kayıtta %14,68, orman ve çalılık toplamı en az yarı
  olan 63.474 kayıtta %13,28. Bu alt gruplar örtüşebilir. Hücrede tarım
  ve yerleşim pikselleri de hedefe girebilir. Bu kontrol, yalnız orman
  piksellerinden hedef üretme sorununu çözmez.
- Model ayarları 2022'de dört il kullanılarak seçilmişti. 2023 daha önce
  görüldü. Bu nedenle sonuç keşifseldir. Komşu iller arasında tampon
  mesafe uygulanmadı. 2025 finali açılmadı.

### Zaman içinde sonucun değişkenliği

Yakın tarihlerdeki 30 günlük hedefler örtüşüyor. Bu nedenle her tarih için
iki yöntemin mutlak hataları aynı hücreler üzerinde toplandı. Ardışık 5
veya 10 tarihi birlikte çekerek 54 tarih tamamlandı. Her tekrarda toplam
hata oranı yeniden hesaplandı. 10.000 tekrarın ortadaki %95'i aşağıda
gösteriliyor (tohum 42, başlangıçlar eşit olasılıklı, son blok kırpılır).

| Blok | Asıl modelin hata azalması | İl dışarıda hata azalması |
|---|---:|---:|
| 5 tarih | %22,11–34,71 | %10,90–18,60 |
| 10 tarih | %20,70–36,85 | %10,83–19,20 |

Aralıklar yalnız bu yıl içindeki tarih seçimine duyarlılığı gösterir.
Farklı yıllar veya yeni bölgeler için güvence vermez.

## Düşük nem ve uydu tespitleri birlikte mi görülüyor?

Hücrenin geçmiş 30 günlük **gözlenen** NDMI değeri, aynı hücre ve takvim
ayının 2018–2021 ortancasıyla karşılaştırıldı. En az üç geçerli özet arandı.
531.115 kesimden 525.536'sı bu koşulu sağladı. Her özet, kesim gününden
başlayarak sonraki planlı kesime kadar, ayı aşmadan en fazla yedi güne
uygulandı. Aynı UTC gününde aynı hücrede birden fazla FIRMS uydu tespiti
tek işaret sayıldı. 2018–2023 boyunca 3.221.364 hücre-gün incelendi,
8.516 işaretli hücre-günün 4.871'i eşleşti. Örneklem, gelecek uydu
gözlemi de yeterli olan aylık araştırma kayıtlarıyla sınırlı.

Aşağıdaki karşılaştırma ortanca hesabından sonraki döneme ait. Birim,
1.000 uygun hücre-gün başına en az bir işaret görülen gün sayısı.

| 2022–2023 grubu | Ortancanın altında | Ortancada veya üstünde |
|---|---:|---:|
| Orman ve çalılık ≥ %50 | 0,513 (230 / 448.069) | 0,452 (146 / 323.330) |
| Diğer | 4,018 (441 / 109.744) | 2,193 (349 / 159.110) |

Orman ve çalılık ağırlıklı grupta 2022'de 0,526 ile 0,454, 2023'te
0,493 ile 0,450 gözlendi. Tüm hücreler birlikte hesaplandığında fark
2022'de tersine döndü. Arazi bileşimi ve gözlem koşulları önemlidir.

Yalnız **2–30 Haziran 2022** için önceki günün CEMS tarihsel FWI değeri
en yakın 0,25° kaynak noktasından alındı. [21,3 sınırı](../configs/fire_danger_presentation_v1.json)
yardımcı karşılaştırma için kullanıldı. 59.727 hücre-günün 79'unda
işaret vardı. Aşağıdaki sayılar yine 1.000 hücre-gün başına hesaplandı.

| NDMI | FWI < 21,3 | FWI ≥ 21,3 |
|---|---:|---:|
| Ortancada veya üstünde | 0,874 (7 / 8.008) | 1,527 (9 / 5.894) |
| Ortancanın altında | 1,108 (27 / 24.365) | 1,678 (36 / 21.460) |

Bu kısa dönemden nedensellik veya tahmin başarısı çıkarılamaz. FIRMS
işareti bağımsız orman yangını sayılmaz. İşaretsiz günlerde gözlem
yeterliliği bilinmiyor. Negatif etiket üretilmedi. Geriye dönük FWI
verisinin o gün erişilebilir olduğu varsayılmadı.

## Atlas ve savunma

2.889 hücrenin her birinden bir iç nokta sorgulandı. Dört örnek hücrenin
28'er girdisi ve tahminleri birebir yeniden üretildi. Mevcut yöntem
gecikmeli ERA5-Land kullanıyor. [GFS deneyi](FOREST_ATLAS_GFS_NDMI_EXPANDED_2026-12-10.md)
canlı hava girdisine geçiş için yeterli kanıt sağlamadı.
[EFFIS](ATLAS_EFFIS_2026-12-18.md) tarihli sayı olarak, NOAA ayrı bir
bölgesel gösterge olarak kalıyor.

18 Aralık sürümündeki örnekler aşağıdadır. Güncel kayıtlar
[22 Aralık hesaplarında](#22-aralık-hava-girdileri-ve-tahminler) yer alır.

| Örnek hücre | Referans | Tahmin | Canlı gösterimin sonu (hariç) |
|---|---|---:|---|
| İzmir C526/R902 | 1 Aralık | 0,23654316 | 1 Ocak 2027 00.00 UTC |
| Antalya C594/R879 | 8 Aralık | 0,04475666 | 8 Ocak 2027 00.00 UTC |
| Mersin C652/R878 | 8 Aralık | 0,01553391 | 8 Ocak 2027 00.00 UTC |
| Muğla C546/R883 | 8 Aralık | 0,21868541 | 8 Ocak 2027 00.00 UTC |

Yeni kayıt gelmezse canlı ekranda sırasıyla 4, 3 ve 0 örnek kalacağı
saat sınırlarında kontrol edildi. [Tek dosyalık sunum](../README.md#çevrimdışı-sunum)
15 Ocak 2027 tarihi ve bağlantı kesintisi taklit edilerek 390 ve 1.440
piksel genişlikte Chrome'da denendi. Dört arşiv kaydı açıldı. Hava ve
tehlike takvimi temsilidir.

### 15 Aralık güncellemesi

İlk denetimde Antalya hazırdı. İzmir ve Muğla'nın ortak Landsat
ürünü ile Mersin'in iki ürünü, araştırmacının indirdiği dosyalarla
tamamlandı. Üç ürüne ait 18 dosya USGS SHA-512 değerleriyle
eşleşti ve `data/raw/external/landsat_dec15_2026/` altında saklandı.
Dört örnek hücrenin kesitleri yeniden okunarak özetler doğrulandı.

| Örnek hücre | 30 günlük geçerli alan | 60 günlük geçerli alan |
|---|---:|---:|
| Antalya C594/R879 | %99,73 | %99,96 |
| İzmir C526/R902 | %99,81 | %100 |
| Mersin C652/R878 | %99,80 | %100 |
| Muğla C546/R883 | %84,97 | %100 |

Mersin'in 60 günlük ham oranı %99,9964'tür. Dört hücre de her iki
pencerede %80 kalite eşiğini geçti. Tablodaki oranlar uydu
özetinin geçerli alanını ölçer. Tahmin için meteoroloji girdisi
ayrıca tamamlanmalıdır.

18 Aralık kontrolünde [ERA5-Land saatlik seri formu](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-timeseries?tab=download)
için altı değişkenin son seçilebilir günü 12 Aralık'tı. 15 Aralık
referansı için 1 Aralık 00.00–14 Aralık 23.00 UTC arasında 336 saat
gerekir. Formda 1–14 Aralık tarih aralığı, **Area selection** ve
**NetCDF** seçilir. Saatlik seri ürünü yağışı saatlik artış olarak
sağlar. [ECMWF saatlik seri rehberi](https://confluence.ecmwf.int/pages/viewpage.action?pageId=576394633)

Altı alan 2m temperature, 2m dewpoint temperature, 10m u component
of wind, 10m v component of wind, Volumetric soil water level 1
ve Total precipitation. Her kutu için ayrı istek gönderilir.

| ZIP | North | South | West | East |
|---|---:|---:|---:|---:|
| `Antalya_15.zip` | 37.0 | 36.8 | 30.7 | 30.9 |
| `Izmir_15.zip` | 38.2 | 37.9 | 27.2 | 27.4 |
| `Mersin_15.zip` | 37.0 | 36.7 | 33.7 | 33.9 |
| `Mugla_15.zip` | 37.2 | 37.0 | 28.2 | 28.4 |

Hedef 16 Aralık–14 Ocak dahil UTC. Referans kesimi 15 Aralık
00.00 UTC, hesap zamanı ise veri erişilebilir olduktan sonraki
gerçek saattir.

### 22 Aralık hava girdileri ve tahminler

Dört ZIP'in hangi ile ait olduğu içindeki koordinatlarla belirlendi.
Altı kaynak pikselin her birinde, altı değişken için 1 Aralık
00.00–14 Aralık 23.00 UTC arasında 336 saat doğrulandı. USGS
kesitlerinden üretilen uydu özetleriyle birleştirilen girdiler,
kayıtlı XGBoost modeliyle 22 Aralık 13.31 TSİ'de hesaplandı.

| Örnek hücre | Son katkı veren Landsat görüntüsü | Tahmin (NDMI) |
|---|---|---:|
| Antalya C594/R879 | 25 Kasım 2026 | 0,08426 |
| İzmir C526/R902 | 9 Aralık 2026 | 0,26328 |
| Mersin C652/R878 | 27 Kasım 2026 | −0,04663 |
| Muğla C546/R883 | 9 Aralık 2026 | 0,23126 |

Dört hücrenin 28'er girdisi ve sonuçları birebir yeniden üretildi.
Atlas kartlarında 15 Aralık referansı, 16 Aralık–14 Ocak hedefi
ve 22 Aralık hesap tarihi yer alır. Canlı gösterim 15 Ocak 2027
00.00 UTC'de sona erer. Aylık değerler deneysel NDMI tahminidir.

### Yerel tekrar

Araştırma dosyaları ve doğrulanmış kaynaklar yerelde gereklidir.
İlk komut dört geçici model eğitir. Sonraki iki komut modeli değiştirmez.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m scripts.training.validate_monthly_regions --run
& $py -m scripts.quality.describe_ndmi_detections --run
& $py -m scripts.quality.check_atlas_monthly_cells
```

İl sınaması sonuçlarını yeniden eğitim yapmadan dışa aktarmak için
çalıştırma klasörü kullanılır. Bu işlem yerel bir CSV üretir.

```powershell
& $py -m scripts.training.validate_monthly_regions --export outputs/reports/experiments/monthly_regions_v1/20261218T100100Z_ffbcec76
```

18 Aralık'ta üretilen `outputs/presentation/NDMI-2023-98e76912fa86.csv`
86.498 satır ve 11 sütun içeriyor. İl, hücre, UTC referans tarihi ve tek
il içinde kalma bilgisine gözlenen indeks, üç tahmin ve üç mutlak hata
eşlik ediyor. UTF-8 dosyada sütun ayracı noktalı virgül, ondalık ayracı
virgül. Geri okunan tüm değerler kaynak tabloyla karşılaştırıldı.
Bir grubun MAE değeri ilgili mutlak hata sütununun ortalamasıdır.
İyileşme, 100 × (1 − model MAE / önceki 30 gün MAE) ile hesaplanır.

Aşağıdaki adımlar sırasıyla uydu dosyaları hazır olduğunda, hava
paketi tamamlandığında ve aday hesaplandıktan sonra uygulanır.
`$uydu` ilk adımın satellite.json dosyası, `$sonuc` ikinci adımın
readback.json dosyasıdır. Antalya örneğine diğer uygun illerin
`--weather-izmir`, `--weather-mugla` ve `--weather-mersin` seçenekleri
eklenebilir. Son adım yalnız yerel aday üretir. Atlas verisini yayımlamaz.

```powershell
& $py -m scripts.quality.verify_atlas_ndmi_december_provinces --day 15 --satellite --landsat-dir "$HOME/Downloads"
& $py -m scripts.quality.verify_atlas_ndmi_december_provinces --day 15 --satellite-receipt $uydu --weather-antalya "$HOME/Downloads/Antalya_15.zip"
& $py -m scripts.quality.check_atlas_monthly_cells --refresh $sonuc $uydu
```

Yerel kanıt klasörleri `outputs/reports/` altındadır.

| İşlem | Kayıt |
|---|---|
| Bölge sınaması | `experiments/monthly_regions_v1/20261218T100100Z_ffbcec76` |
| Uydu işaretleri | `experiments/ndmi_detection_context_v1/20261218T140134Z_3ae39e2f` |
| 15 Aralık ilk uydu kontrolü | `dataset/atlas_ndmi_dec15_v1/20261218T100142Z_c23a2cfa` |
| 15 Aralık dört il uydu kontrolü | `dataset/atlas_ndmi_dec15_v1/20261218T144022Z_dbae1dad` |
| 15 Aralık hava paketleri ve tahminler | `dataset/atlas_ndmi_dec15_v1/20261222T103136Z_22c44dec` |
| Dört tahminin tekrar hesabı | `dataset/atlas_monthly_cells_v1/20261222T103156Z_78a351ac` |
| Atlas tekrar hesabı | `dataset/atlas_monthly_cells_v1/20261218T140345Z_d981f37d` |

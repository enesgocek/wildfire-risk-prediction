# Orman Atlası · EFFIS günlük endeksi

## Takvimde kullanım

Güncel görünümde **EFFIS FWI** seçildiğinde Atlas, konum ve gün için
Yangın Hava Endeksi değerini sorgular. Endeksin birimi yüzde değildir.
NOAA/CPC GEFS bölgesel göstergesi ve aylık NDMI modeli ayrı kalır.
Örnek senaryo ile çevrimdışı sunum EFFIS'e istek göndermez.

## Tarihlerin anlamı

14 Aralık 2026 tarihli EFFIS teknik yanıtı 18 Aralık'ta incelendi.
Kişisel yazışmanın kendisi depoda yer almıyor.

- WMS sorgusundaki `TIME` UTC takvim günüdür. Atlas seçilen günün
  tarihini doğrudan gönderir. Günlük endeks yerel öğle koşulları ve
  günlük yağışa dayanır. Türkiye'de 00.00–24.00 arası birikim gibi
  yorumlanmaz.
- ECMWF modelinin olağan başlangıcı 00 UTC (03.00 TSİ). EFFIS işleme
  sonrasında sabahları günde bir kez yayımlar. Yanıtın HTTP tarihi ve
  Atlas'ın erişim saati, modelin başlangıcını veya yayın anını kanıtlamaz.
- Geçmiş tarih sorguları o günün birinci gün tahminini verir. Bugün alınan
  yedi günlük diziyi ileride aynı tarihlerle sorgulamak, orijinal tahmin
  dizisini geri getirmez. Bunlar gerçekleşmiş yangın gözlemleri değildir.
- Yanıtta on güne kadar erişimden söz ediliyor. [Teknik açıklama](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
  ECMWF için 1–9 gün belirtiyor. Ürün yedi günlük takvimi korur.
  WMTS tarih listesi tek başına sayısal veri bulunduğunu kanıtlamaz.

## Ölçüm

18 Aralık 2026'da dört örnek noktada 18–24 Aralık UTC günleri sorgulandı.
WMS 1.1.1 `ecmwf.query` tablosunun FWI alanı, aynı merkezli 5 × 5
`ecmwf.fwi` GeoTIFF'in ortasındaki pikselle karşılaştırıldı.
E-postadaki örnek katman kuraklık koduna (DC) aitti. Atlas doğrudan
FWI alanını kullanır. Eşleşme için mutlak ve bağıl tolerans 0,000001.

| Örnek alan | Boylam | Enlem | Eşleşen gün | 18 Aralık FWI |
| --- | ---: | ---: | ---: | ---: |
| Antalya | 30,60 | 37,05 | 7/7 | 2,13 |
| İzmir | 27,10 | 38,35 | 7/7 | 0,90 |
| Mersin | 34,50 | 36,90 | 7/7 | 0,23 |
| Muğla | 28,30 | 37,10 | 7/7 | 2,30 |

En büyük mutlak fark 0,000000049 FWI'nin altındaydı. İki okuma aynı
kaynaktan gelir. Sonuç yalnızca bu noktalar ve tarihler için okuma
tutarlılığını gösterir. İl ortalaması veya tahmin isabeti ölçülmedi.

Ek sınır denemesinde Antalya örneğinde 26 Aralık iki yoldan okunabildi.
27 Aralık katalogda listelendiği halde nokta boştu ve GeoTIFF merkezi
sıfırdı. 28 Aralık'ta da boş nokta ve sıfır piksel görüldü. Bu nedenle
harita sıfırı eksik noktayı doldurmaz. Tam nokta tablosundaki gerçek sıfır
korunur. 0 ile 0,01 arasındaki pozitif değerler “<0,01” olarak gösterilir.

Günlük erişim, renkli sınıfa geçiş için gereken kaynak güncelliği
denetimini değiştirmez. Erişim saati TSİ olarak yazılır. İstek hatasında
eski konumun değeri kullanılmaz. On beş dakikalık yerel önbellek yalnızca
tekrar eden sorguları azaltır.

## Tekrar kontrolü

Aşağıdaki komut çalıştırıldığı gün başlayan yeni bir hafta için
bir katalog ve en fazla 56 WMS sorgusu yapar.

```bash
uv run --no-sync python -m scripts.quality.audit_effis_dated_fwi --run
```

Yerel kayıt `outputs/reports/dataset/effis_dated_fwi_v1/20261218T093127Z_c4892f2a/readback.json`.
SHA-256 `739d93cd5844a68fdd442f662d6486555059410a003b2d8da645ec9173ca4d3d`.
Chrome'da dört konumun yedişer değeri ve kaynak bağlantısı kontrol edildi.
320, 390, 768, 1.110 ve 1.440 piksel genişlikte sayfa yatay taşmadı.

Kaynak [Avrupa Birliği · Copernicus EFFIS / ECMWF](https://forest-fire.emergency.copernicus.eu/applications/data-and-services).
Nokta seçimi ve gösterim için yuvarlama uygulanmıştır.
[EFFIS kullanım koşulları](https://forest-fire.emergency.copernicus.eu/about-effis/data-license)
ve [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## 26 Aralık canlı güncellik denetimi

Atlas'ın güncel bağdaştırıcısı 26 Aralık 2026–1 Ocak 2027 için dört
model örnek konumunda çalıştırıldı. Muğla, Antalya, İzmir ve Mersin'de
yedişer geçerli nokta değeri alındı. 28 değerin tamamında kaynak
çalıştırması ve yayın saati eksikti. Takvimde doğrulanmış sınıf sayısı sıfır.

- GWIS WMS yetenek belgesinde tek zaman boyutu bulunuyor. EFFIS WMTS
  kataloğu da yalnız tarih boyutunu yayımlıyor. Kataloğun son tarihi
  4 Ocak 2027 idi. Bu tarihte Muğla nokta ve harita okumaları eşleşti.
  Katalog tarihi ve aynı sayının iki biçimde okunması, koşu kimliği
  veya yayın saatini sağlamıyor.
- Dört noktadaki WMS HTML yanıtlarında ve dört GeoTIFF başlığında
  çalıştırma ya da yayın zamanı bulunamadı. Muğla GML yanıtı da bu
  alanları taşımadı. HTTP `Date` yanıt tarihini gösteriyordu.
  Saat, sürüm veya veri üretimini belirten bir başlık görülmedi.
- ECMWF, canlı GEFF ürününün dağıtımını EFFIS ve GWIS'e bağlıyor.
  MARS yedek arşivi 30 günden eski ürünler için ve yeniden analiz
  geçmiş döneme ait. [ECMWF CEMS-Fire veri erişimi](https://confluence.ecmwf.int/spaces/CEMS/pages/382667784/CEMS-Fire%2BData%2Baccess).

Canlı sınıf için EFFIS'in her günlük FWI değerine bağlanabilen
ECMWF koşu kimliği ve UTC başlangıcı, yayın zamanı ya da belgelenmiş
sürüm geçerliliği ve endeksin geçerli günü gerekiyor. Doğrulamaya
uygun bir kaynak, bu alanları rasterla birlikte ya da rasterı
benzersiz tanımlayan bir manifestte sağlayabilir. Günlük yayın
programı, HTTP saati ve istek saati tek başına bu alanları doldurmaz.

İki denetimin yerel çıktıları `outputs/reports/dataset/effis_live_time_audit/`
altındadır.

| Denetim | Dosya | SHA-256 |
| --- | --- | --- |
| Katalog ve biçimler | `20261226T171716Z_ff15ad33/report.json` | `11d019f6355719da7e7c1481e92da10a585f313aaf8989dd1ef2adb67863940` |
| Dört ilde yedi günlük Atlas takvimi | `20261226T171808Z_4d771de9/readback.json` | `4f4738ebc9dff498a4966d0de1637100120e82779350145dc55296c160b2ca16` |

# Orman Atlası günlük yangın tehlikesi takvimi

13 Aralık 2026 · Yerel önizleme

Araştırmacı günlük meteorolojik yangın tehlikesini ana kullanım olarak
seçti. Yürüyüş ve kamp planlaması sonraya bırakıldı.

## Hangi bilgi gösteriliyor?

| Katman | Kontrol | Sonuç |
|---|---|---|
| EFFIS/GWIS | Antalya, İzmir, Mersin ve Muğla’da birer nokta, 13–19 Aralık | 28 sayısal yanıt, zaman bilgisi doğrulanan 0 sınıf |
| Hava | Muğla ve Fethiye’de tarayıcı kontrolü | Sıcaklık, nem, rüzgâr ve yağış karşılaştırması. Kısmi güne yıldız, eksik değere çizgi |
| Aylık bitki nemi | Muğla C546/R883 hücresi | 1 Aralık referansı, 10 Aralık hesaplaması, 2–31 Aralık 2026 UTC dönemine ait 0,254975 NDMI |

Günlük tehlike, bir noktada yangın çıkma olasılığını vermez.
[EFFIS sınıfları](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
ile hava değişkenleri ve aylık uydu indeksi ayrı tutulur.
Altı renk yalnız temsili örneklerde görüldü. Gri günler için resmî
haritaya bağlantı bulunuyor.

## Canlı bağlantı

`/api/context` yerel arazi ve aylık NDMI kayıtlarını, `/api/weather`
günlük meteorolojiyi, `/api/fire-weather` günlük tehlike sorgularını
sağlar. Üç yanıt bağımsız işlenir. Eski `/api/plan` adresi birleşik
yanıt vermeye devam eder. İki dış kaynağın ayrı yenileme düğmeleri
vardır. Harita veya yer adı değişince önceki yanıtlar atılır.
Kapsam dışı seçimler haritanın altında da görünür.
Türkiye saatine göre gün değişimi ve 15 dakikalık yenileme yalnız
görünür sayfada denetlenir. Yer listesi cihazda aranır.

Konum kapsamı kontrolünden sonra WMTS kataloğunda listelenen günler
için WMS nokta yanıtları incelenir. Yerel önbelleğin süresi katalog
için 60 dakika, başarılı nokta sorgusu için 15 dakika, başarısız
nokta sorgusu için 1 dakikadır. Süreler tahmin güncelliği kanıtı
olarak kullanılmaz. Sunucu işleminde aynı anda en fazla üç nokta
isteği çalışır. Dakikada 35, kayan 24 saatte 700 nokta isteği sınırı
yerel trafik tercihidir. Sınırda bilinmeyen sınıf korunur.

## Kanıt ve açık konu

Yerel denetim dizini
`outputs/reports/dataset/atlas_live_calendar_v1/20261213T103551Z_8e4a0f6a`.
`report.json` SHA-256 değeri
`6d3051eb045b7e368b8d2a2260f63ad6736dc40161f798f22275300b71c8c639`.
Bir katalog ile 28 nokta yanıtının toplam gövde boyutu 3.436.389 bayt.
Boyutlar ve içerik kimlikleri yeniden denetlendi. Her nokta yanıtında
sekiz sayısal alan okundu. Katalogda son gün 22 Aralık. Bu bilgi
tahminin üretildiği saati veya geçerlilik süresini belirlemiyor.
İlk denetim yanıt özetlerini topluca kaydetti. Sonraki çalıştırmalarda
her yanıt kimliğinin yanına açık kontrol noktasının istek adresi de yazılır.

Canlı sınıflar için model başlangıcı, yayın zamanı, günün Türkiye
takvimine karşılığı ve güncelliğin hangi ana kadar doğrulanabildiği
belgelenmeli. [CEMS veri erişimi](https://confluence.ecmwf.int/spaces/CEMS/pages/382667784/CEMS-Fire%2BData%2Baccess)
ve [EFFIS hizmetleri](https://forest-fire.emergency.copernicus.eu/applications/data-and-services)
incelendi. Bu denemede alınan nokta kayıtlarına özgü zaman bilgisi
doğrulanamadı. Erişim zamanı bu alanlara kopyalanmadı.

Muğla örneği [kayıtlı deneyin](FOREST_ATLAS_NDMI_DECEMBER_REFERENCE_2026-12-10.md)
kimliği kontrol edilerek okunur. Son seçili görüntü 16 Kasım.
Kayıt, hesaplandığı andan 1 Ocak 2027 00.00 UTC’ye kadar gösterilebilir.
Dönemin bir kısmı hesaplama anında geçmişti. Yöntem farkı korunur.
Yeni eğitim, kapalı final veri okuması veya veri birleştirmesi yapılmadı.

## Yeniden kontrol

Yerel arazi ve NDMI kartlarının iki dış servis yanıt vermeden
açılabildiği, ayrı yenileme işlemleri ve kapsam dışı konumun
haritadaki bildirimi arayüz testlerinde denetlendi. İzmir’in aylık
NDMI referansı 1 Aralık, diğer üç hücreninki 8 Aralık.

Yerel önizleme için [çalıştırma kılavuzu](../web/forest-planner/README.md).
Takvim ve ilişkili kaynaklar için 93 Python testi ve 7 JavaScript
arayüz testi geçti. Testlerdeki doğrulanmış sınıflar yapay örnektir.
Tarayıcıda 320, 390, 768, 1024 ve 1366 piksel genişliklerde sayfa
taşması ölçülmedi. Fiziksel telefon kontrolü yapılmadı.

```powershell
$tests = (Get-ChildItem tests/test_atlas*.py,tests/test_fire_weather*.py,tests/test_forest_planner.py,tests/test_fire_danger_presentation.py).FullName
.\.venv\Scripts\python.exe -m pytest -q $tests
npm run test:atlas
```

Yeni bir canlı denetim gerektiğinde proje kökünden
`.\.venv\Scripts\python.exe -m scripts.quality.check_atlas_live_calendar --run`
çalıştırılır. Bu komut dış kaynaklara istek yapar ve yeni sonuç dizini açar.

## Konum ve tarih seçimi

13 Aralık akşamındaki arayüz kontrolünde üst çubuk, yer araması,
il düğmeleri ve yedi günlük takvim birlikte denendi. Tarayıcıda
1440, 320, 768, 1024 ve 375 piksel genişliklerine sırayla geçildi.
Her geçişten sonra dört il etiketi bölge görünümünde kaldı.
Sayfa genişliğinde yatay taşma görülmedi. Dar ekranda haftalık
kartlar kendi alanında yatay kaydırılabiliyor.

Çevrimdışı sunumda İzmir için 14 Aralık seçildiğinde gün kartı
ve takvim aynı temsili rüzgârı gösterdi (18 km/sa). Aylık kartta
1 Aralık referanslı 0,2365 NDMI okundu. Menülerin klavye ve odak
davranışını da içeren 12 JavaScript testi geçti. Mobil kontroller
tarayıcıda yapıldı. EFFIS kaydının zamanına ilişkin belirsizlik sürüyor.

## Sunum sürümü son kontrolü

Yeniden denetimde 13–19 Aralık için dört noktadan 28 sayısal EFFIS
yanıtı alındı. Her noktada yedi kayıt zaman bilgisi doğrulanamadığı
için gri kaldı. Denetim dizini
`outputs/reports/dataset/atlas_live_calendar_v1/20261213T163603Z_122092f4`.
`report.json` SHA-256 değeri
`62510349f06aa6ca202612e1b80ae8a898509e23723039bbe71aa3caad7a217e`.
[ECMWF erişim belgesi](https://confluence.ecmwf.int/spaces/CEMS/pages/382667784/CEMS-Fire%2BData%2Baccess)
gerçek zamanlı ürünler için EFFIS ve GWIS’i gösteriyor. MARS
yedek arşivi 30 günden eski ürünleri kapsıyor.

Tarayıcıda dört örnek hücrenin NDMI değerleri kontrol edildi.
Muğla’da 0,2187, Antalya’da 0,0448, İzmir’de 0,2365 ve Mersin’de
0,0155 gösterildi. Mersin’de 14 Aralık’a geçilip rüzgâr karşılaştırması
açıldı. Aynı yerel sayfada hava verisi görüntülenirken tehlike durumu
griydi. Çevrimdışı sunumun örnek tarihleri üretim tarihine sabitlendi.
Sunumda ikinci güne geçiş ve İzmir’in 1 Aralık referanslı bitki nemi
kartı tarayıcıda kontrol edildi. 111 Python ve 12 JavaScript testi geçti.

## Canlı veri görünümünün yeniden kontrolü

13 Aralık takviminde Muğla’nın 13–18 Aralık günleri için hava
değerleri görüldü. 19 Aralık’ta saatlik hava değeri boştu.
Seçilen model başlangıcı 13 Aralık 09.00 Türkiye saatiydi.
Antalya, İzmir, Mersin ve Muğla’nın örnek alanlarında sıcaklık ve
tarihli aylık NDMI kartı ayrı ayrı açıldı. EFFIS, geçerli günün
doğrulanamadığını gösterdi. Takvimde hava kapsamı ve tehlike sınıfı
durumu ayrı yazıldı. Kısmi günün yağış kartı 24 saatlik toplamın
bulunmadığını belirtti.

Harita betiği devre dışı bırakılarak veri isteklerinin çalıştığı
ve alternatif konum menüsünün kullanılabildiği sınandı.

## Harita ve kart etkileşimi

928 piksel genişlikte ilk ölçümde il seçimi sırasında takvim günlerinin
başlangıcı 1.251 pikselden 1.048 piksele kaydı. Hava alanı ve takvim
kontrolleri, kaynak yanıtı beklenirken yerleşimden çıkıyordu. Bu alanlar
sabit tutuldu ve eski ölçümler yerine geçici çizgi kullanıldı.

1280 ve 390 piksel genişlikte İzmir seçilirken harita, günlük kart
ve takvim günlerinin üst konumları aynı kaldı. Haritanın boş bir
noktasından kapsam dışındaki bir alan seçilince de düzen korundu.
Fare tekerleği iki yönde çalıştı. Bilgi paneli fare üstüne geldiğinde
açıldı, Esc ile kapandı ve 390 pikselde ekrana sığdı.

## NOAA bölgesel FWI kartı

Canlı görünümde hava panelinin altında NOAA/CPC GEFS günlük
FWI değeri bulunur. Seçili Türkiye günü, model başlangıcı ve
NetCDF üretim saati ayrı gösterilir. Kullanıcı noktası en yakın
0,5° NOAA merkezine bağlanır. Deniz ve çalışma alanı dışında
kart boş kalır. Sayısal gösterge, EFFIS sınıflarından ayrı tutulur.

12 Aralık 00.00 UTC koşusu için Atlas API’sinin 13–19 Aralık
tarihindeki dört ildeki 28 değeri [kaynak denetimiyle](FOREST_ATLAS_ALTERNATIVE_FWI_2026-12-13.md)
aynı bulundu. Dosyanın üretimi 13 Aralık 04.30 UTC.
Tarayıcıda 19 Aralık seçildiğinde Antalya 0,29, İzmir 0,51,
Mersin 0,05 ve Muğla 0,38 FWI gösterdi. Dört seçimde de
takvimin üst konumu sabit kaldı. EFFIS gri kalırken NOAA
kartı okunabildi. NOAA bölümü çevrimdışı sunumda gizli.

Yerel Atlas NOAA kataloğunu arka planda en çok altı saatte bir
kontrol eder. Yeni NetCDF ancak zaman ekseni ve ızgara
doğrulandıktan sonra tek güncel dosya olarak yerleştirilir.
72 saatlik koşu yaşı, bu ayrı deneysel kart için seçilen
gösterim sınırıdır. Sağlayıcının yayın taahhüdü ve yaz sezonu
başarımı [ayrı değerlendirmede](FOREST_ATLAS_NOAA_SUMMER_CHECK_2026-12-13.md)
açık kalıyor.

## Kullanıcı ekranı ve tanıtım

EFFIS’in üretim zamanı ve geçerli gün bilgisi açıklığa kavuşana kadar
canlı arayüzden EFFIS sorgusu ve tehlike sınıfı görünümü kaldırıldı.
Sunucunun kaynak denetimleri korunuyor. Canlı takvim hava değerlerini,
NOAA kartı seçili günün bölgesel FWI değerini gösteriyor. Renkli
sınıflar yalnız temsili senaryoda yer alıyor.

13 Aralık tarayıcı kontrolünde dört il için 14 Aralık hava tahmini ve
NOAA değeri görüldü. Mobil genişlikte gün seçimi kart tarihini değiştirdi
ve sayfa genişliğini aşan içerik oluşmadı. 13 JavaScript ve 92 Python
testi geçti. Çevrimdışı HTML yeniden oluşturuldu ve README’nin masaüstü
ile mobil görselleri güncellendi.

## Çalışma ili sınırları

Antalya, Muğla, İzmir ve Mersin sınırları, doğrulanmış yerel FAO GAUL
2025 kaydından bir harita katmanı olarak hazırlandı. Ortak il sınırları
birlikte sadeleştirildi. Kaynak geometrisi ve sunucunun kapsam hesabı
korundu. Eşit alan projeksiyonunda, sadeleştirme öncesi dört ilin
yaklaşık 60.727 km²’lik alanının 0,61 km²’si tutulan hücrelerin dışında
kaldı. Haritadaki çizgiler, dolayısıyla il kapsamını görsel olarak anlatır.
Nokta uygunluğunu sunucu belirler.

Masaüstü ve mobil Atlas görünümünde dört il çizildi. Sokak görünümünde
yakınlaştırılan Antalya sınırı ve çevrimdışı sunumda dört il görüntülendi.
Denize tıklanınca kapsam dışı yönlendirme mesajı görüldü. Katman aynı
girdiden aynı dosya özetiyle yeniden üretildi. 14 JavaScript ve 92 Python
testi geçti. [Sınır veri kaynağı](https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2025_level1).

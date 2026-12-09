# Orman Atlası günlük ve aylık kaynak kontrolü

## Günlük EFFIS katmanı

Güncel EFFIS WMTS belgesinde `ecmwf.fwi` katmanının tek tarih
boyutu `time`. Belge 2.544 tarih listeliyor ve son tarih
18 Aralık 2026. Varsayılan tarih aralığı 2024'ten kalmış.
10–16 Aralık için Muğla, İzmir, Antalya ve Mersin örnek
koordinatlarında yapılan 28 sayısal nokta isteğinin tümünde
sekiz indeks değeri okundu. Nokta dosyalarında model başlangıcı,
yayımlanma zamanı ve kaynak gününün saat anlamı yok.
ECMWF, operasyonel GEFF hesabının yerel öğleni temsil ettiğini
açıklıyor. WMS tarihinin hangi koşuyla eşlendiği bu açıklamadan
belirlenemiyor. Arayüz erişim saatini gösteriyor, sınıf gri
kalıyor. [ECMWF yerel zaman açıklaması](https://www.ecmwf.int/en/newsletter/173/news/fire-can-now-be-found-mars)

WMTS belgesi 3.415.925 bayt. SHA-256 değeri
`5d7e0fde7df29524bf02542d774761432b5ca4a41b67510f256c27bd1609e791`.
Nokta yanıtlarının toplamı 15.367 bayt. Gösterim dosyalarını
bağlayan kayıt `configs/atlas_effis_week_receipt_v1.json`.
Arayüz kesin eşleşen koordinat ve gün için kayıt zamanını
gösteriyor. Başka noktaya bu kayıt taşınmıyor.

## Aylık uydu katmanı

Temmuz 2022'deki dört örneğe karşılık aynı hücrelerin
29 Kasım 2022 ayar girdileri seçildi. Eski 30/60 günlük Landsat
özetleri ile yerel okuyucudan çıkan aynı iki zaman penceresi
karşılaştırıldı. Sabit XGBoost modelinde yalnız dört uydu
girdisi değiştirildi. Gelecek hedef açılmadı. Elde edilen
farklar kaynak değişimine duyarlılığı gösterir.

| İl | 30 gün geçerli alan payı | 30 günlük NDMI farkı | Sabit model çıktısı farkı |
|---|---:|---:|---:|
| Antalya | %99,94 | +0,000032 | +0,000032 |
| İzmir | %100 | +0,017527 | +0,021001 |
| Mersin | %88,93 | +0,000650 | −0,000124 |
| Muğla | Hesaplanamadı | — | — |

İzmir'de eski arşivin 30 günlük parti kaydında 3 Kasım 2022
Landsat 8 sahneleri bulunuyor. Aynı bölge ve tarih için USGS
iki ürün kaydı döndürdü. Planetary Computer aynı sorguda boş
liste verdi. Bu, sahne kapsamı farkının somut kanıtıdır.
0,021001 NDMI farkının her sahneye düşen katkısı ölçülmedi.
Mersin yeniden denemede tamamlandı. Muğla'da 14.406 baytlık
raster cevabı TIFF imzası taşımadığı için o kapsamda gösterge
üretilmedi.
[USGS açık katalog açıklaması](https://www.usgs.gov/landsat-missions/spatiotemporal-asset-catalog-stac)

Ham veriler, eşleştirme ve fark kayıtları
`outputs/reports/dataset/atlas_autumn_ndmi_v1/` içindeki
`20261209T230137Z_17c0c67f`, `20261209T230537Z_b9465beb` ve
`20261209T230911Z_82469590` klasörlerinde. Üç işlemde toplam
658 HTTP isteği ve 31.953.420 gövde baytı kaydedildi. Yeni eğitim,
2025 değer okuması ve güncel model çıktısının yeni konuma
genişletilmesi yapılmadı.

Kullanıcının önceki tek hücre kararı kapsamında mevcut Muğla
deneyi yerel Atlas'ta açıldı. Geçmiş özet 0,224254 NDMI, 29 Kasım–29 Aralık
2026 için deneysel model çıktısı 0,241573 NDMI. Son kaynak
görüntüsü 16 Kasım. Kart yalnız kayıtlı hücrede ve zaman aralığı
bitene kadar geçerli. Görüntülenen sayı yöntem eşdeğerliği ve
bu 30 günlük tahminin gözlemle doğrulanması anlamına gelmez.

## Tarayıcı ve sonraki veri koşulları

94 ilgili test, Ruff ve JavaScript sözdizimi kontrolü geçti.
Yerel uygulama 320, 390 ve 1440 pikselde sınandı. Muğla
kartında iki değer ve doğru dönem açıldı. İzmir'e geçildiğinde
Muğla değeri saklandı. Hava ve arazi katmanları dört örnekte
okundu. Yerel önizleme çalışıyor. Herkese açık tehlike yayını
için EFFIS'ten koşu zamanı taşıyan kaynak bilgisi ve aylık katman
için eşleşen uydu sahneleriyle yeni yöntem doğrulaması gerekiyor.

## EFFIS kaynak sorusu için e-posta taslağı

Alıcı `jrc-effis@ec.europa.eu`.
[JRC dağıtım iletişimi](https://confluence.ecmwf.int/spaces/CEMS/pages/304221150/CEMS-Fire%2BData%2Bavailability%2Band%2BGovernance)

**Subject** — Forecast run and validity metadata for EFFIS ECMWF FWI

Dear EFFIS team,

I am an undergraduate student building a non-commercial forest conditions
planner for four provinces in Türkiye. I can retrieve numerical ECMWF FWI
values from the public GWIS WMS layer `ecmwf.query` and list dates from the
EFFIS WMTS `ecmwf.fwi` layer. The point responses I checked do not expose
the initialisation or publication time.

Is there a public endpoint or accompanying metadata that identifies
the forecast run and publication or update time for a requested point
and date? Could you also confirm what the WMS `TIME=YYYY-MM-DD` date
represents for Türkiye, including how the GEFF local-noon field maps
to a calendar day? A short example for one point and forecast date
would help me report the data timestamp correctly.

Thank you,

[Your name]

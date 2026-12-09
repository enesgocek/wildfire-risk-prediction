# Günlük hava tehlikesi için sayısal erişim kontrolü

9 Aralık 2026. NDMI modelinin ilk ayrı yıl değerlendirmesi tamamlandıktan
sonra takvimli ürünün ayrı hava tehlikesi veri yolu incelendi. Bu işlem
model eğitimi/değerlendirmesi veya yangın etiketi üretimi değildir.

## Bulunan güncel yol

[EFFIS'in indirme belgesi](https://forest-fire.emergency.copernicus.eu/downloads-instructions)
eski `/effis` adresini örnekliyor. Önceki metadata incelemesinde bu
uçtaki `mf010.fwi`/`mf010.ffmc` katmanları sorguya kapalıydı. Yeniden
okumada ayrı `mf010.query` katmanının sorgulanabilir olduğu görüldü.
Bu uçtan alınan metin yanıtında alanlar boş, HTML yanıtında ise `[FWI]`
gibi doldurulmamış şablonlar vardı; bunlar sayısal veri sayılmadı.

[Eski görüntüleyici](https://forest-fire.emergency.copernicus.eu/apps/effis_current_situation/index.html)
kullanımdan kaldırıldığını ve yeni sürüme geçişi bildiriyor.
[Güncel resmî uygulamanın](https://forest-fire.emergency.copernicus.eu/apps/effis.csv/)
herkese açık giriş ve yapılandırma kodu okunarak gerçek istek yolu izlendi:

- Servis: `https://maps.effis.emergency.copernicus.eu/gwis/wms`.
- Harita katmanı `ecmwf.fwi`, ayrı nokta katmanı `ecmwf.query`.
- WMS 1.1.1; EPSG:4326 boylam/enlem; `GetFeatureInfo`, HTML yanıtı.
- Geçerlilik günü `TIME` parametresinde ayrı gönderilir.

Sorgu katmanının `queryable=1` olduğu güncel metadata ile kontrol edildi.
Tek Muğla noktasında 10 Aralık için sekiz sayısal indeks geldi. Bu yol
resmî uygulamanın kaynak kodundan doğrulandı; erişim engeli aşılmadı,
anahtar/hesap/ücretli servis kullanılmadı. İlk yerel deneme HTTP yanıtına
ulaşmadan bağlantıda durdu; izinli ağ yürütmesiyle sınırlandırılmış
okuma yapıldı. Eski başarısız/boş kayıtlar değiştirilmedi.

## Küçük takvim ve konum kontrolü

13 istek, toplam 6.565 yanıt gövde baytı ve 8,64 saniyelik ayrı kontrolde
12 tam sayısal yanıt, bir destek dışı/boş kontrol yanıtı alındı.

| Muğla örnek noktası için istenen kaynak günü | Dönen FWI |
|---|---:|
| 10 Aralık 2026 | 3,8755062 |
| 11 Aralık 2026 | 0,0092166299 |
| 12 Aralık 2026 | 0,000000031421358 |
| 13 Aralık 2026 | 0,000040297306 |
| 14 Aralık 2026 | 0,07196185 |
| 15 Aralık 2026 | 0,18884476 |
| 16 Aralık 2026 | 0,36005363 |
| 17 Aralık 2026 | 0,62474996 |
| 18 Aralık 2026 | 1,2838101 |
| 15 Ocak 2027 — uzak tarih kontrolü | Kullanılabilir sayısal yanıt yok |

Muğla örneği 28,3° D/37,1° K'dır. Diğer üç ilde birer örnek nokta için
10 Aralık yanıtı da alındı: Antalya 30,6° D/37,05° K → 9,7049932;
İzmir 27,1° D/38,35° K → 4,3211083; Mersin 34,5° D/36,9° K → 0,37175256.
Bunlar il ortalaması, orman konumu kabulü veya konut ölçeği ölçümü değil.
Sayısal alanları boş olan tarih sıfıra veya düşük sınıfa çevrilmedi.

Dokuz farklı günün farklı sayısal değer vermesi ve uzak tarih kontrolünün
boş dönmesi, bu örnekte tarih parametresinin çalıştığını destekliyor.
Bu örnek, her konum/her gün kesintisiz erişim veya bütün zamanlar için
sabit dokuz günlük sözleşme değildir. Metadata'nın geniş tarih aralığı
ve varsayılan günü tek başına erişilebilir takvim sayılmıyor.

## Zaman, ölçek ve gösterim sınırları

Yanıt tarihi 9 Aralık 2026 14:25 UTC civarında kaydedildi. HTTP `Date`
alma saatini destekler; tahminin başlatılma/yayımlanma saati değildir.
`Last-Modified` yoktur; başlatılma ve yayımlanma zamanı henüz bilinmiyor.
Kaynak gününün Türkiye yerel günüyle eşleştirilmesi ayrıca açık.
İndeks için kullanılan nem durumları bu projede yeniden başlatılmadı;
değerler üreticinin mevcut indeks hesabından alındı.

[Üreticinin yöntem açıklaması](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
ECMWF katmanını yaklaşık 8 km ve altı tehlike sınıfıyla tanımlar. Bu bilgi
5 km hücrede veya dağ evi konumunda aynı doğruluğu kanıtlamaz. FWI bir
yangın tutuşma olasılığı yüzdesi değildir. Bu kontrolde gelecekteki gerçek
hava/yangın sonuçlarıyla tahmin doğruluğu ölçülmedi.

Kaynağın altı sınıfını koruma veya üç renge indirgeme gösterim tercihi
araştırmacıya soruldu; yanıt gelmeden sınıf/renk eşlemesi uygulanmadı.
Aylık NDMI tahmini ile günlük kaynak indeksi ayrı kalacak. Güncel uydu ve
11 geçmiş hava girdisinin eğitilmiş aylık modelle canlı uyumu henüz bu
kontrolle çözülmüş sayılmıyor. Web uygulaması/publikasyon yapılmadı.

[Veri lisansı](https://forest-fire.emergency.copernicus.eu/about-effis/data-license)
kaynak belirtme ve değişiklikleri bildirme koşulunu açıklar; ürün içinde
üretici/katman/geçerlilik günü/alma zamanı ve belirsiz zaman alanları
görünür tutulacak. Boş veya güncelliği bilinmeyen veri güvenli/yeşil sayılmaz.

## Kod ve kanıt

- Yeni kaynak özeti: `configs/fire_weather_service_access_v1.json`.
- Sayısal yanıtlara güvenli okuyucu: `src/wildfire_risk_prediction/fire_weather_service.py`.
- Eski servis ilk sorgu: `fire_weather_point_probe_v1/20261209T141705Z_8b989fb5`.
- Eski HTML biçim kontrolü: `fire_weather_point_format_probe_v1/20261209T141945Z_0055894c`.
- Güncel servis ilk sorgu: `fire_weather_gwis_point_probe_v1/20261209T142154Z_0f6739cd`.
- Takvim kontrolü: `fire_weather_calendar_probe_v1/20261209T142505Z_e1d7cbe5`.
- Takvim makbuz SHA: `c95807e88a2394e99fa59e12fcbe151e30c36c4a3f0a8458e6d2ac73b214df58`.
- Resmî yapılandırma modülü SHA: `de847022a380bc4902a9d85b0397e43d119edb2c27bf6d5955214b9cc8c8c23a`.

Dokuz yapay HTML/koordinat testi geçti: gerçek sıfır, boş/şablon/sonsuz
değerler, negatif anomali, yinelenen alan ve boylam/enlem merkezi kontrol
edildi. 13 ham yanıta ayrı geri okuma, hash ve yeniden ayrıştırma kontrolü
yapıldı; bu model puanlaması değildir. Ham HTML/JS dosyaları ve veri
yanıtları Git'e gönderilmiyor; küçük kod, yapılandırma ve rapor izleniyor.

## 9 Aralık devamı: kaynak zamanı için resmî metadata kontrolü

Gözlenen GWIS WMS belgesinin ilan ettiği `ecmwf.query` ve `ecmwf.fwi`
metadata bağlantıları okundu: iki başarılı XML, **24.983 bayt**, yaklaşık
**0,954 saniye**. Ham gövdeler ayrı hash kontrolünden geçirildi. Yeni
meteorolojik değer/2025 verisi veya model çıktısı istenmedi.

İki XML'de de `dateStamp` boş, dönem 2018-01-01/2099-12-31 ve HTTP
Last-Modified yok. Bu geniş dönem gerçek tahmin ufku değildir. HTTP Date,
cevabın sunucu saatidir; modelin başlatılma/yayımlanma saati yapılmadı.
Geçerli günün saat dilimi veya Türkiye sivil günüyle ilişkisi bu XML'lerde
açıklanmıyor. Kaynak saati bulunamadı; bulunmuş gibi kabul edilmedi.

`ecmwf.fwi` XML özeti “reanalysis” ifadesi kullanırken güncel
[EFFIS yöntem sayfası](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
ve [GWIS yöntem sayfası](https://gwis.jrc.ec.europa.eu/about-gwis/technical-background/fire-danger-forecast)
ECMWF bölümünü ileri tehlike tahmini olarak tanımlar. Bu genel metadata
metni tek başına her TIME yanıtının üretim türünü veya başlangıcını
doğrulamaz. Önceki takvim yanıtlarında 10–18 Aralık Muğla FWI değerleri
günlere göre değişir; uzak tarih boş döner. Bunlar erişim kanıtıdır,
forecast-run kimliği kanıtı değildir.

Hazırlanan teknik gösterim sınırı: kaynağın verdiği tarih ve **alma
saati** ayrı alanlarda tutulur; bilinmeyen **üretim saati/geçerli saat/
saat dilimi** boş kalır. Kullanıcıya veri yeni üretildi veya belirli bir
saatte geçerli denmez. Boş yanıt düşük sınıf/yeşil olmaz. Üretime kabul
ve sınıf/renk gösterimi henüz uygulanmış değildir.

Sonuç: `outputs/reports/dataset/fire_weather_time_metadata_v1/20261209T162441Z_0ee4337e`.
Küçük iz kaydı `configs/fire_weather_time_metadata_receipt_v1.json`;
okuyucu `scripts/quality/probe_fire_weather_time_metadata.py`.

## Altı sınıf kararı ve belirsizlik gösteriminin teknik hazırlığı

Araştırmacı altı kaynak sınıfını korumayı seçti; üç renk gruplaması
uygulanmadı. `fire_danger_presentation.py`, FWI sayısından kaynak bandını
ayırırken **gösterilen durumu** ayrıca kontrol eder. Üretim/güncellik
kanıtı olmayan mevcut adaptör `freshness_unknown` kullanır; sayısal FWI
düşük olsa bile gösterim gri ve "Güncellik doğrulanmadı" kalır. Eksik
değer gri "Veri yok" olur. Model/kaynak doğrulama işini bu küçük gösterim
fonksiyonu yapmaz; güvenilir adaptörün bildirdiği durum ayrıca kanıt ister.

Resmî tablodaki ortak sınırlar için üst bant kullanılır: 11,2 orta;
21,3 yüksek; 38 çok yüksek; 50 aşırı. Metin çok aşırıyı **70'ten büyük**
tanımladığından tam 70 aşırı kalır. Bu açık uygulama kuralıdır; üretici
haritasının tam sınır pikseliyle eşdeğerlik testi yapılmış değildir.
İndeks eşikleri gerçek tutuşma olasılığı değildir; NDMI bunlara katılmaz.
Kesin renk kodları ve web görünümü henüz seçilmedi/oluşturulmadı.

19 yeni sınır/eksiklik/yanlış değer/güncellik testi ve mevcut okuyucunun
dokuz testi birlikte **28 geçti**. Eski 13 ham takvim yanıtı yeni koda
çevrimdışı aktarıldı; hash'ler ve sekiz ham indeks yeniden ayrıştırılıp
karşılaştırıldı. **12 sayısal fakat güncelliği belirsiz, bir boş kayıt**
korundu; 13'ünde de gösterilen sınıf boş/gri kaldı. Yeni HTTP isteği,
aylık model çağrısı veya web uygulaması yoktur.

Gösterim kararı `configs/fire_danger_presentation_v1.json` içindedir;
önceki erişim kaydındaki bekleyen tercih bu karar öncesinin durumudur.
Çevrimdışı çıktı:
`outputs/reports/dataset/fire_danger_calendar_preview_v1/20261209T163044Z_d0688cdc`.

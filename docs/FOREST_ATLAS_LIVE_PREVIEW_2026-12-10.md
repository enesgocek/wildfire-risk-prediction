# Orman Atlası canlı hava önizlemesi

10 Aralık 2026 yerel doğrulaması. Konum seçimi ve ileri tarih, aynı
planlayıcının harita, yer araması ve takvim ekranlarını günceller.

## Veri ve işlem

- 2.889 hücreli mevcut kapsam denetimine GeoNames kaynaklı 117 il,
  ilçe ve yerleşim referansı bağlandı. 44 Antalya, 33 İzmir, 21 Mersin,
  19 Muğla referansının tamamı mevcut kapsam içinde çözüldü. Arama
  Türkçe karakterler olmadan da çalışır. İşaret, kaynak referans
  konumunu gösterir. [GeoNames veri açıklaması](https://download.geonames.org/export/dump/readme.txt)
- Sunucu, en az yedi saat önce başlamış en yeni 00/06/12/18 UTC ECMWF
  IFS koşusunu Open-Meteo Single Runs üzerinden ister. Bu yedi saat,
  veri alma için seçilen bekleme payıdır. Kaynağın yayımlama saati
  bilinmiyor. Yanıtın ilk ve devam eden saatleri, birimleri ve dönen
  model konumu denetlenir. Saatler Türkiye günlerine gruplanır.
  Ekran minimum/maksimum sıcaklık, minimum nem, en yüksek saatlik
  rüzgâr ve günün saat kapsamını gösterir.
  [Open-Meteo koşu belgeleri](https://open-meteo.com/en/docs/single-runs-api)
- 9 Aralık 12.00 UTC koşusundan dört il örneğinde 10–16 Aralık için
  toplam 28 günlük özet alındı. Her noktada 240 ardışık saatlik
  kaynak tahmini vardı. Deniz kontrolü kapsam dışında kaldı ve
  hava isteği oluşturmadı. Bu kontrol erişim ve okuma davranışını
  gösterir. Saha düzeyinde tahmin doğruluğu ölçülmedi.
- Yanıt gecikmesi, eksik saat veya servis kotasında hava paneli
  açık durum metni verir. Sunucu başına eşzamanlı istek sınırı
  üç, son dakika 20 ve 24 saat 200 istektir. Sonuçlar 15 dakika
  bellekte saklanır, başarısız istek bir dakika bekletilir.
  Yer araması tarayıcıda çalışır. Hava isteğinde yalnız seçilen
  noktanın koordinatı kaynakla paylaşılır.

## Tehlike sınıfı ve aylık uydu katmanı

EFFIS indirme belgesindeki eski TIFF katmanı `LayerNotDefined` döndü.
Güncel GWIS `ecmwf.fwi` servisi 32×32 boyutlu 4.514 baytlık TIFF verdi.
Bu dosyada konum/izdüşüm etiketleri bulundu. Model başlangıcı,
yayımlanma zamanı ve yerel geçerlilik günü için kanıt çıkmadı.
ECMWF'nin CEMS-Fire arşivi güncel erişim için bir yol sağlamıyor.
EFFIS sınıfları güncel görünümde gri kalıyor. Altı sınıf yalnız ayrı
örnek senaryoda yer alıyor.
[EFFIS indirme açıklaması](https://forest-fire.emergency.copernicus.eu/downloads-instructions)
[ECMWF erişim açıklaması](https://confluence.ecmwf.int/spaces/CEMS/pages/382667784/CEMS-Fire%2BData%2Baccess)

Bitki örtüsü panelinde genel canlı tahminin henüz doğrulanmadığı
belirtilir. Muğla'daki tek araştırma denemesinden dört il için çıktı
üretilmedi. Herkese açık yayına geçmeden önce EFFIS kaynağının koşu ve
geçerlilik kanıtı ile kullanım ortamının testi tamamlanacak.

## Kontroller

63 ilgili Python testi geçti. JavaScript sözdizimi ve değişen
Python dosyalarının Ruff denetimi geçti. 320, 390 ve 1440 pikselde
tarayıcı akışı gözlendi. `Cesme` araması Çeşme'ye, gün seçimi
11 Aralık ayrıntısına ve harita doğru koordinata geçti. Bu örnekte
13,5–17 °C, %63 minimum nem ve 24,3 km/sa en yüksek saatlik rüzgâr
gösterildi. Sayfada yatay taşma gözlenmedi. Örnek senaryoda altı sınıf
ve bir boş gün açıldı, canlı hava kutusu gizlendi. Cihaz genişliği
tarayıcıda canlandırıldı.

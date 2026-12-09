# Orman Atlası web önizlemesi

9 Aralık 2026. Araştırmacı açık topoğrafik atlası seçti. İlk çalışan
taslak, haritadan veya listeden yer seçme, yedi günlük takvimi gezme ve
gün için sade açıklama alma akışını kuruyor. “Orman Atlası” geçici ürün adı.
Masaüstünde harita ve gün bilgisi yan yana, mobilde harita ve takvim
sırasıyla yer alıyor. Geçmiş analiz Power BI kapsamında kalıyor.

## Harita seçimi

| Seçenek | Kazanım | Bu sürümdeki gerekçe |
|---|---|---|
| Leaflet 1.9.4 ve yerel rölyef | Dokunma, klavye, yakınlaştırma, küçük ve sabit bölgesel taban | Seçildi. Dört ildeki ilk akış için harita sunucusu ve WebGL zorunluluğu yok |
| MapLibre GL JS ve OpenFreeMap | Ayrıntılı vektör katmanları, stil özelleştirme, daha fazla yakınlaştırma | İleride sokak düzeyinde referans haritası gerekirse değerlendirilebilir. WebGL ve ağ erişimi için alternatif görünüm gerekir |
| Standart OpenStreetMap raster servisi | Zengin referans haritası | Ortak servisin kullanım ve önbellek şartları var. Yerel bölge haritası bu bağımlılığı kaldırır |

Resmî belgeler. [Leaflet](https://leafletjs.com/reference.html),
[MapLibre](https://maplibre.org/maplibre-gl-js/docs/examples/),
[OpenFreeMap](https://openfreemap.org/quick_start/),
[OSM karo kullanım şartları](https://operations.osmfoundation.org/policies/tiles/).

Harita Natural Earth kamu malı rölyefinden ve 1:50m kıyı geometrisinden
üretilmiş 1460 × 960 piksellik 40.620 baytlık tek WebP dosyasıdır. Bölgesel
genel görünüm için tasarlanmıştır. Büyütme parsel ayrıntısı sağlamaz.
[Rölyef verisi](https://www.naturalearthdata.com/downloads/50m-gray-earth/gray-earth-with-shaded-relief/) ·
[Kullanım koşulları](https://www.naturalearthdata.com/about/terms-of-use/).

## Uygulamanın çatısı

HTML, CSS ve JavaScript tarayıcıda yer ve gün seçimini yönetir. Yerel Python
sunucusu konum–tarih çekirdeğini çağırır, önceki denetim makbuzlarından
coğrafya ve kaynak dosyası kimliklerini kontrol eder. Sunucudan yalnız
izin verilen dosyalar ve günlük plan cevabı sunulur. Kullanıcı arayüzünden
kişisel konum servisine veya dış harita sunucusuna istek gitmez.

Varsayılan kaynak ekranı eksik veya doğrulanmamış değerleri gri tutar.
Altı sınıf ayrı lejantta tanımlıdır. Örnek senaryoda yedi temsili kartla
altı renk ve veri yok durumu gösterilir. Bu modun uyarısı her zaman
görünür. Günlük kaynak üretim ve geçerlilik kanıtı ile aylık modelin genel
kaynak uyumu yayına geçiş işidir. Günlük sınıf ve bitki örtüsü birbirinden
bağımsız sunulur. Canlı uyarı, hesap, adres araması ve mobil uygulama
paketi ilk önizlemenin kapsamı dışındadır.

## Kalite ölçütleri ve kontrol sınırı

Klavye ile yer ve gün seçimi, görünür odak, dar ekrana yeniden yerleşim,
44 piksel dokunma hedefi ve renk yanında metin kullanılıyor. WCAG 2.2
erişilebilirlik rehber alındı. Üretim hedefleri saha ölçümlerinde LCP
≤ 2,5 s, INP ≤ 200 ms ve CLS ≤ 0,1. Yerel boyut ve görünüm denemesi bu
saha ölçümlerinin veya WCAG uygunluk denetiminin yerine geçmez.
[WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [Web Vitals](https://web.dev/articles/vitals).

Chromium tarayıcıda 320 ve 390 piksel telefon yerleşimleri ile 1440 piksel
masaüstü düzeni kontrol edildi. Harita, il seçimi, klavyeyle gün seçimi,
altı örnek sınıf ve gri kaynak durumuna dönüş sınandı. iOS Safari,
Android cihaz ve bağımsız Firefox doğrulaması henüz yapılmadı. Yerel
API'de kapsam içi/kapsam dışı, hatalı istek ve ham dosya yoluna erişim
kontrolleri yapıldı. Önizleme çalışma bilgisayarının loopback adresinde
sunulur. Başka fiziksel cihazdan erişim için ayrıca yayın ortamı gerekir.

## Takvim odaklı tasarım turu

Araştırmacının ürün görünümü geri bildirimiyle uzun karşılama bölümü
kaldırıldı. Yer ve seçili gün, “Nerede?” ve “Ne zaman?” alanlarında bir
araya geldi. Yedi gün ilk ekranda yer alır. Tarih, seçili gün ve tehlike
sınıfı ayrı görsel öğelerle okunur. Önceki ve sonraki gün düğmeleri ile
sol/sağ, Home ve End tuşları aynı gün ayrıntısını günceller. Telefonda
gün ayrıntısı takvimin hemen altında, masaüstünde haritanın yanında yer
alır. Gösterge rehberi açılır bir bölüm oldu.

Tarayıcıda 320, 390 ve 1440 piksel genişliklerde sayfa taşması, gün
seçimi, son gün sınırı, konum değişikliği ve gri kaynak görünümü sınandı.

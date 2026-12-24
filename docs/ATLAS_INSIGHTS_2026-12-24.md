# Orman Atlası · Model açıklamaları ve hücre profilleri

24 Aralık 2026

## Model tahmininin açıklaması

[Üretim betiği](../scripts/web/atlas_insights.py), kayıtlı XGBoost modelini
ve dört örneğin 28 girdisini dosya kimliklerini kontrol ederek okur.
Yeniden eğitim yapılmadı. Modelin hedefi, önceki 30 günün NDMI değerine göre
değişimdir. Önceki değere modelin başlangıç değeri ve 28 SHAP katkısı
eklenince dört tahmin de 0,000001 NDMI toleransı içinde tekrar elde edildi.
Arayüz en büyük dört mutlak katkıyı işaretleriyle gösterir. Kalan 24 katkının
toplamı ve başlangıç değeri ayrıntı bölümündedir. Katkılar model davranışını
açıklar. Fiziksel nedensellik ve yangın olasılığı bu çalışmada ölçülmedi.

Referans 15 Aralık 2026, hesaplama 22 Aralık, hedef 16 Aralık 2026 ile
14 Ocak 2027 arasındaki 30 gün (UTC). Karşılaştırma için 2018–2021 öğrenme
satırlarında aynı hücrenin aralık referanslı, önceki 30 güne ait NDMI
özetleri kullanıldı. Hedef dönem ocak ayına da uzanır. Cetvel geçmiş aralık
referanslarını gösterir, birebir aynı gelecek pencerenin veya iklimin
normalini vermez. Özetlerin bazıları ortak uydu görüntüleri içerir.

| Örnek alan | Önceki NDMI | Tahmin | Aralık özeti | Temsil edilen yıllar | Geçmiş ortanca |
|---|---:|---:|---:|---|---:|
| Muğla | 0,2248 | 0,2313 | 13 | 2018–2020 | 0,2462 |
| Antalya | 0,0607 | 0,0843 | 5 | 2018–2019 | 0,0562 |
| İzmir | 0,2892 | 0,2633 | 12 | 2018–2021 | 0,2173 |
| Mersin | −0,0410 | −0,0466 | 2 | 2019 | Karşılaştırma gösterilmedi |

Cetvel en küçük, 25. yüzdelik, ortanca, 75. yüzdelik ve en büyük değeri
kullanır. Gösterim için en az iki yıl, dört özet ve sıfırdan farklı açıklık
arandı. Bunlar görsel sunum kurallarıdır. İstatistiksel yeterlilik testi
yapılmadı. Mersin'deki iki özet tek yılda aynı değeri verdi.

## Harita ve arazi

Üç ana tabloda 2018–2023 döneminin 531.115 satırından yalnız hücre,
referans tarihi ve geçmiş 30 günlük NDMI alındı. 2.389 ayrı hücrenin
2.386'sında yaz, 2.192'sinde kış, ikisinde yalnız diğer mevsimler var.
Mevsim, referansın UTC ayına göre belirlendi. Yaz haziran–ağustos, kış
aralık–şubat. Uçlar gözlenen en küçük ve en büyük değerlerdir. Çizim
çalışma alanına kırpılmış gerçek hücre geometrilerini kullanır.
2.889 çalışma hücresinden 500'ü bu üç tabloda yoktur.

1 Ocak 2022 tarihli [Geofabrik](https://download.geofabrik.de/europe/turkey.html)
arşivindeki OpenStreetMap yol çizgileri 2.658 hücrede haritalanmış,
231 hücrede çizgi bulunmamıştır. Yoğunluk, hücre içi kilometrenin
haritalanan km²'ye oranıdır. Yol verisinin kaynağı
[© OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright)
(ODbL). 2017 Copernicus örtü haritasında 1.628 hücrede orman veya çalılıkla
yerleşimin ortak sınır uzunluğu sıfırdan büyüktür. Bu ölçüler güncel
trafik veya tutuşma göstergesi olarak kullanılmaz.

## Günlük grafik ve aktarım

[Erişilebilir EFFIS eşikleri](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
11,2 / 21,3 / 38 / 50 / 70 değerleridir. Grafik kayıp günlerde kesilir.
Yayın saati doğrulanmadan günlere canlı sınıf veya renk atanmaz.

Yerel uygulama, koordinat ve tarihi URL parçasıyla geri yükler.
Statik sunum hava koşullarını örnek takvimden alır. Tarihli NDMI kayıtlarını
arşiv olarak gösterir. [Kurulum ve paylaşım](../web/forest-planner/README.md#paylaşım).

## Kontrol

Dört hücre bloğu ve aylık tahmin dosyası önceki sürümle bayt düzeyinde
eşleşti. Yeni özet paketi aylık dosyanın SHA-256 kimliğiyle eşleştirildi.
Yerel tarayıcıda dört il örneği ve dar ekran kontrol edildi. Otomatik
kontroller katkı toplamı, takvim boşlukları, kapsama, iç boşluklu çokgen,
ortak sınır ve QR içeriğinin yayın durumuna göre değişimini sınar.
Pages dosyalarının üretilmesi genel erişimin açıldığını göstermez.

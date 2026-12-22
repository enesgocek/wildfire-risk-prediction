# Orman Atlası yerel önizlemesi

## Sunum

Windows’ta [Atlas başlatıcısı](../../scripts/web/start_forest_planner.cmd)
ile yerel canlı arayüz açılır. Açılan komut penceresi oturum boyunca
açık kalır. İnternet kesintisi için tek HTML dosyası hazırlanabilir.

Güncel veri için başlatıcının açtığı `http://127.0.0.1:…/` adresini
kullan. Kaynak `index.html` dosyasına çift tıklayarak yerel veri
sunucusu başlatılamaz.

```powershell
.\.venv\Scripts\python.exe -m scripts.web.build_atlas_presentation
```

`outputs/presentation/Orman-Atlasi-Sunum.html` dosyasını çift tıklamak
yeterlidir. Aynı harita, yer araması ve gün seçimi dosyanın içinde
çalışır. Renkli takvim ve hava karşılaştırması temsili senaryoya,
NDMI ve arazi kartları tarihli proje kayıtlarına dayanır.
Süresi geçen NDMI arşivde kendi tarihleriyle gösterilir.
Örnek hafta, dosyanın Türkiye saatine göre hazırlandığı gün başlar.
Tarihler dosya daha sonra açıldığında sabit kalır.

Proje kökünde Python 3.12 ile `uv sync --locked --extra current-inputs`
ve Node.js 26 veya üstüyle `npm ci` çalıştır.
Ardından PowerShell'de şu komutu çalıştır ve çıkan yerel adresi aç.

```powershell
.\.venv\Scripts\python.exe scripts/web/serve_forest_planner.py
```

Üst çubuktaki **Konum** menüsünden dört ilden birini seçebilir
veya en az iki harfle yer arayabilirsin. Haritadaki il adları da
seçilebilir. **Tarih** menüsü bugünden başlayarak yedi günü gösterir.
Günler arasında sağ ve sol ok tuşlarıyla dolaşabilir, Enter ile
seçebilir, Esc ile menüyü kapatabilirsin.

İlk açılış **Güncel** ekranıdır. Konum ve gün seçilince
ECMWF IFS hava tahmini Open-Meteo üzerinden alınır. Gün ayrıntısında
sıcaklık, bağıl nem, saatlik rüzgâr, toplam yağış ve modelin başlangıç
saati yer alır. Günlük toplam yalnız 24 saat yağış desteği varsa gösterilir.
06 veya 18 UTC hava tahmini takvimin sonuna kadar uzanmıyorsa, altı saat
önceki tahminin istenen bütün günleri kapsayıp kapsamadığı kontrol edilir.
Tam kapsam varsa tek bir önceki çalıştırma kullanılır. Kartta o çalıştırmanın
başlangıcı görünür. Farklı çalıştırmalardan saatler birleştirilmez.
Takvim haritanın altındadır. Seçili günün ayrıntısı geniş ekranda
haritanın yanında, telefonda takvimin altında açılır.
Hava tahmini ve yerel arazi, NDMI ve bölgesel FWI bilgileri bağımsız
yüklenir. Hava panelindeki **Yenile** düğmesi hava tahminini günceller.
Kapsam dışındaki seçim haritanın altında belirtilir. Takvimde
bir hava değişkeni seçildiğinde yedi günün değerleri aynı birimde
gösterilir. Yıldız kısmi günü, çizgi veri eksikliğini belirtir.
Renkli yangın tehlikesi sınıfları **Örnek senaryo** görünümünde yer alır.

**EFFIS FWI** seçilince Atlas, seçilen konum ve yedi günlük takvim için
[AB · Copernicus EFFIS](https://forest-fire.emergency.copernicus.eu/applications/data-and-services)
servisine sorgu gönderir. Yaklaşık 8 km çözünürlüklü ECMWF endeksini
günler arasında karşılaştırabilirsin. Günün altındaki saat Atlas’ın veriyi
aldığı Türkiye saatidir. Kaynağın gün etiketi UTC’dir. Son model çalıştırması
ve kesin yayın saati her değer için doğrulanamıyor. Eksik gün çizgiyle,
0 ile 0,01 arasındaki pozitif değerler “<0,01” olarak gösterilir.
Gösterim için nokta seçimi ve yuvarlama uygulanır
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
Takvimde konum değişirse yalnız bu seçenek açıkken yeni EFFIS isteği
gönderilir. Aynı konum ve gün için başarılı okuma 15 dakika saklanır.
[Dört ilde kaynak kontrolü](../../docs/ATLAS_EFFIS_2026-12-18.md).

**Bölgesel FWI** kartı, hava tahmininin altında seçili gün için
NOAA/CPC GEFS değerini, kaynağı ve Türkiye saatiyle model başlangıcı ile
üretim saatlerini gösterir. FWI sayısı en yakın 0,5° ızgara
merkezine aittir. NOAA’nın küresel dosyası yerelde saklanır
ve konum eşleştirmesi cihazda yapılır. Güncel sayfa açıksa
sunucu başarılı bir kontrolden altı saat, başarısız bir denemeden
beş dakika sonra yeni talep geldiğinde NOAA kataloğuna bakar ve
yeni bir 00 UTC koşusu varsa tek dosya indirir. Koşu 72 saatlik
yaşa ulaştığında veya seçili gün için değer bulunmadığında kısa
bir durum mesajı görünür. NOAA kartı için `uv sync --locked --extra current-inputs`
ile NetCDF okuyucusu kurulabilir.
[Bölgesel NOAA denetimi](../../docs/FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#noaa-bölgesel-fwi-kartı).

**Örnek senaryo** düğmesi, altı sınıfın görünüşünü göstermek için sabit
temsili günler yükler. Harita, il listesi ve yer adı araması aynı konum
denetimini kullanır. Yer dizini tarayıcıda aranır ve 117 il/ilçe/yerleşim
referansı içerir. GeoNames arşivinin kimliği `places.json` içinde
kayıtlıdır. Aynı arşiv `outputs/cache/geonames/TR.zip` içindeyse
`scripts/web/build_atlas_places.py` ile dizin yeniden üretilebilir.
Arazi ve bitki örtüsü kartı, seçilen çalışma hücresinin tarihli harita
özetini gösterir. Orman/çalılık payı 2017 örtü haritasına dayanır.
Haritadaki **Örnek alanlar** bağlantısı, takvimin altındaki
**Aylık tahmin için örnek alanlar** bölümünü açar. Burada
Muğla, Antalya, İzmir ve Mersin için birer hücre seçilebilir. Seçim
günlük hava konumunu da değiştirir ve aynı karttaki tahmini yeniler.
Kart hedef dönemini gösterir. Referans ve hesaplama tarihleri,
kartın bilgi düğmesiyle açılır. Dört örneğin referansı 15 Aralık
2026 ve hesap tarihi 22 Aralık 2026. Hedef dönem 16 Aralık–14 Ocak
dahil UTC. Hücre dışına çıkınca aylık değer kaldırılır.
[Konum ve dönem kontrolleri](../../docs/ATLAS_VALIDATION_2026-12-18.md#22-aralık-hava-girdileri-ve-tahminler).

Sunucu yalnız `127.0.0.1` üzerinde dinler. Desteklenen koordinat ve
tarihler için canlı hava tahmini alınır. Arayüz testleri `npm run test:atlas`
ile ağ bağlantısı olmadan çalışır. [Kaynak denetimi ve sınırlar](../../docs/FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md).

## Harita

Antalya, Muğla, İzmir ve Mersin’in il sınırları **Çalışma ili sınırı**
işaretiyle Atlas, Sokak ve çevrimdışı sunum görünümlerinde çizilir.
Nokta bazında veri kapsamı, sunucudaki çalışma hücreleriyle belirlenir.
Sınır katmanı, **CC BY 4.0** lisanslı [FAO GAUL 2025](https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2025_level1)
verisinin harita için sadeleştirilmiş sürümüdür. Yerel doğrulanmış
`provinces.geojson` ve yanındaki `readback.json` ile
`python -m scripts.web.build_atlas_boundaries <provinces.geojson>`
komutu katmanı yeniden oluşturur.

İl ve ilçe etiketleri konumu seçip yakınlaştırır. Seviye 9’dan başlayarak
çevrimiçi görünüm sokaklara geçer. **Atlas** ile yerel örtüye dönülür.
**Bölgeye dön** otomatik geçişi yeniden açar. İmleç harita üzerindeyken
fare tekerleği yakınlaştırır veya uzaklaştırır. Artı ve eksi düğmeleri
de kullanılabilir. Esc büyütülmüş görünümü kapatır.

Konum değişirken takvim ve bilgi kartları yerlerini korur. Yeni
değerler gelene kadar ilgili hücrede çizgi gösterilir. Yuvarlak bilgi
düğmeleri kaynak ve kapsam açıklamalarını açar. Fareyle üzerine gel,
klavyeyle Enter’a bas veya dokun. Esc açık bilgi kutusunu kapatır.

## Arayüz kodu

| Dosya | Sorumluluk |
|---|---|
| `index.html` ve `style.css` | Ekranın yapısı ve masaüstü ile mobil yerleşimi |
| `app.js` | Konum ve gün seçimi, veri istekleri ve bilgi kartları |
| `map.js` | Leaflet haritası, yakınlaştırma, katmanlar ve seçilen hücrenin sınırı |

Harita konum seçimini arayüze iletir. `app.js` seçimi uygular ve
veri isteklerini yönetir. Canlı önizleme iki betiği ayrı sunar.
Sunum üreticisi aynı betikleri tek HTML içine yerleştirir.

## Harita kaynakları

Sokak görünümü görünen bölgeyi OpenStreetMap’ten ister. Çevrimdışı
dosyaya yalnız yerel bölge haritası, ana yollar ve yer adları eklenir.
[OpenStreetMap kullanım kuralları](https://operations.osmfoundation.org/policies/tiles/).

Orman rengi CORINE 2018 sınıfları 311, 312 ve 313’e dayanır.
Arazi kartının 2017 örtü ölçüsü ve deneysel NDMI tahmini kendi
kaynaklarını kullanır. Harita 24,3–38° D ve 34,3–41,4° K bölgesini
kapsar. Görsel harita, konum denetiminin kullandığı çalışma alanı sınırıyla
aynı şey değildir. Kullanıcı noktası yerel sunucuda denetlenir. Kaynak
arşivleri `outputs/cache/atlas_sources/` içinde, doğrulanmış CORINE
rasteri ve GeoNames TR.zip proje dizinlerinde hazırken
`.\.venv\Scripts\python.exe -m scripts.web.build_atlas_map` ile
`atlas.webp` ve `atlas-roads.json` yeniden üretilebilir.
Arşivler [Natural Earth yolları](https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_roads.zip),
[rölyef](https://naturalearth.s3.amazonaws.com/50m_raster/GRAY_50M_SR.zip)
ve [Natural Earth kıyı indirmesi](https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_land.zip)
adreslerinde bulunur. Üretici kaynak kimliklerini doğrular. Günlük kullanımda bu arşivler
gerekmez. Sunucu `web/forest-planner/data/manifest.json` ile birlikte
gelen harita ve hücre dosyalarını SHA-256 üzerinden doğrular.

### Gösterim paketini yeniden üretme

2.889 hücrenin sınırları FAO GAUL 2025 çalışma alanına göre kırpılmıştır.
Arazi kartı Copernicus CGLS-LC100 Collection 3 (2017) ve çalışmanın
arazi özetlerini, aylık kart Landsat ve meteoroloji verilerinden üretilen
dört tarihli örneği kullanır. [Veri kaynakları](../../docs/PROJECT.md)

Araştırma klasöründeki doğrulanmış kaynaklardan yeni bir aday üretmek için
`python -m scripts.web.atlas_bundle --export outputs/atlas-aday` çalıştırılır.
Hedef dizin yeni olmalıdır. Bu komut dağıtılan paketin üzerine yazmaz.
Harita görseli, yol ve yer dosyalarının kimlikleri de pakete bağlıdır.
İçerik değiştiğinde kaynağı, sayımları ve dosya kimliklerini tekrar
kontrol et. Haritayı yeniden üretme adımları yalnızca geliştirme içindir.

Çalışma için [tasarım kaydı](../../docs/FOREST_ATLAS_WEB_2026-12-09.md)
ve [günlük ve aylık kaynak doğrulaması](../../docs/FOREST_ATLAS_SOURCE_VERIFICATION_2026-12-10.md).

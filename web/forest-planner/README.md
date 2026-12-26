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
çalışır. Takvim 9–15 Haziran 2022 tarihsel FWI haftasını gösterir.
NDMI ve arazi kartları tarihli proje kayıtlarına dayanır.
Arşivdeki NDMI tahminleri kendi hedef dönemleriyle gösterilir.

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

İlk açılış **Güncel** ekranında Yangın Hava Endeksi görünümüdür.
**EFFIS verisini al** düğmesi seçili konum için sorguyu başlatır.
**Yaz haftasını aç** düğmesi tarihsel, renkli takvime geçer.
Konum ve gün seçilince
ECMWF IFS hava tahmini Open-Meteo üzerinden alınır. Gün ayrıntısında
sıcaklık, bağıl nem, saatlik rüzgâr, toplam yağış ve modelin başlangıç
saati yer alır. Günlük toplam yalnız 24 saat yağış desteği varsa gösterilir.
06 veya 18 UTC hava tahmini takvimin sonuna kadar uzanmıyorsa, altı saat
önceki tahminin istenen bütün günleri kapsayıp kapsamadığı kontrol edilir.
Tam kapsam varsa tek bir önceki çalıştırma kullanılır. Kartta o çalıştırmanın
başlangıcı görünür. Farklı çalıştırmalardan saatler birleştirilmez.
Yangın tehlikesi takvimi ve aylık model tahmini sayfanın üstündedir.
Geniş ekranda yan yana, dar ekranda alt alta görünür. Harita ve günlük
hava ayrıntıları bu iki kartın altında yer alır.
Hava tahmini ve yerel arazi, NDMI ve bölgesel FWI bilgileri bağımsız
yüklenir. Hava panelindeki **Yenile** düğmesi hava tahminini günceller.
Kapsam dışındaki seçim haritanın altında belirtilir. Takvimde
bir hava değişkeni seçildiğinde yedi günün değerleri aynı birimde
gösterilir. Yıldız kısmi günü, çizgi veri eksikliğini belirtir.
Canlı renkler yalnız kaynak zamanı, geçerli gün ve güncellik doğrulanınca görünür.

**EFFIS verisini al** seçilince Atlas, seçilen konum ve yedi günlük takvim için
[AB · Copernicus EFFIS](https://forest-fire.emergency.copernicus.eu/applications/data-and-services)
servisine sorgu gönderir. Yaklaşık 8 km çözünürlüklü ECMWF endeksini
günler arasında karşılaştırabilirsin. Günün altındaki saat Atlas’ın veriyi
aldığı Türkiye saatidir. Kaynağın gün etiketi UTC’dir. Son model çalıştırması
ve kesin yayın saati her değer için doğrulanamıyor. Eksik gün çizgiyle,
0 ile 0,01 arasındaki pozitif değerler “<0,01” olarak gösterilir.
Gösterim için nokta seçimi ve yuvarlama uygulanır
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
Konum değişirse bu oturumda EFFIS FWI seçildikten sonra yeni EFFIS isteği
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

**Yaz haftası** düğmesi 9–15 Haziran 2022 için dört örnek alanın
[Copernicus CEMS tarihsel indeksini](https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1?tab=overview)
gösterir. En yakın 0,25° ızgara merkezindeki FWI değerlerine [EFFIS eşikleri](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
uygulanır. Harita, il listesi ve yer adı araması aynı konum
denetimini kullanır. Yer dizini tarayıcıda aranır ve 117 il/ilçe/yerleşim
referansı içerir. GeoNames arşivinin kimliği `places.json` içinde
kayıtlıdır. Aynı arşiv `outputs/cache/geonames/TR.zip` içindeyse
`scripts/web/build_atlas_places.py` ile dizin yeniden üretilebilir.
Arazi ve bitki örtüsü kartı, seçilen çalışma hücresinin tarihli harita
özetini gösterir. Orman/çalılık payı 2017 örtü haritasına dayanır.
Haritadaki **Örnek alanlar** bağlantısı, model kartındaki örnek alan
seçimini açar. Burada
Muğla, Antalya, İzmir ve Mersin için birer hücre seçilebilir. Seçim
günlük hava konumunu da değiştirir ve aynı karttaki tahmini yeniler.
Kart hedef dönemini gösterir. SHAP katkıları ve geçmiş karşılaştırması
**Tahminin ayrıntıları** altında açılır. Güncel model örneklerinin
süresi geçtiğinde **Tarihli model örneklerini aç** düğmesi arşive gider.
Referans ve hesaplama tarihleri,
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

## Nem ve çevre

Haritadaki ızgara düğmesi **Nem profili · 5 km** katmanını açar.
Çizgiler araştırma hücrelerinin çalışma alanında kalan bölümünü gösterir.
Seçilen noktanın yaz ve kış aralığı hem haritada hem arazi kartında görünür.
2.889 çalışma hücresinin 2.389'u modelin geçmiş veri tablosunda yer alır.
2.386 hücrede yaz, 2.192 hücrede kış gözlemi vardır. İki hücrede yalnızca
diğer mevsimlerden kayıt vardır. Haritada çizilen alanların tümü için
güncel aylık tahmin üretilmez.

Dört aylık örnekte önceki 30 günün değeri, tahmin, geçmiş ayın ortancası
ve ortadaki %50 gösterilir. Yeterli farklı kayıt yoksa cetvel yerine kayıt
sayısı yer alır. SHAP çubuklarının yönü modelin tahmin ettiği NDMI
değişimine katkıyı gösterir. Ayrıntılar için
[24 Aralık yöntem ve kontrolleri](../../docs/ATLAS_INSIGHTS_2026-12-24.md).

## Paylaşım

Konum kartındaki paylaş düğmesi koordinat ve günü bağlantının `#` bölümüne
yazar. Canlı sunucunun adresi yalnız aynı bilgisayarda ve aynı port açıkken
çalışır. Yerel sunucu, paylaşım açıldığında yalnız yayın takviminin
`atlas-v2.json` dosyasını denetler. Konum bu denetime gönderilmez.
Seçilen gün yayımlanmış takvimdeyse QR sunum bağlantısını içerir.
Aksi halde QR koordinat ve günü düz metin olarak taşır. Tek dosyalık
çevrimdışı sunum ağ isteği yapmaz. Statik web sürümünde hem QR hem bağlantı
sunum adresini kullanır. Takvimde olmayan bir tarih açılırsa ilk gün
seçilir ve ekranda bilgi verilir.

Statik vitrin tarihli aylık model örneklerini ve Haziran 2022 FWI haftasını sunar.
GitHub Pages kaynağı GitHub Actions olarak ayarlandıktan sonra
[Atlas static presentation](../../.github/workflows/atlas-pages.yml)
iş akışı `main` üzerinde elle başlatılır. Yalnız `index.html` ve
`atlas-v2.json` yayımlanır. Yerelde aynı paketi hazırlamak için
`python -m scripts.web.build_atlas_presentation --pages --output outputs/pages/index.html`
çalıştırılır.

## Arayüz kodu

| Dosya | Sorumluluk |
|---|---|
| `index.html` ve `style.css` | Ekranın yapısı ve masaüstü ile mobil yerleşimi |
| `app.js` | Konum ve gün seçimi, veri istekleri ve bilgi kartları |
| `insights.js` | Nem cetveli, SHAP, haftalık grafik, çevrimdışı konum sorgusu ve QR |
| `map.js` | Leaflet haritası, yakınlaştırma, katmanlar ve seçilen hücrenin sınırı |

Harita konum seçimini arayüze iletir. `app.js` seçimi uygular ve
veri isteklerini yönetir. Canlı önizleme betikleri ayrı sunar.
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

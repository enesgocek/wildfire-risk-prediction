# Orman Atlası yerel önizlemesi

Projenin kendi çalışma klasöründe `npm ci` ile ön yüz paketlerini kur.
Ardından PowerShell'de şu komutu çalıştır ve çıkan yerel adresi aç.

```powershell
.\.venv\Scripts\python.exe scripts/web/serve_forest_planner.py
```

İlk açılış **Güncel görünüm** ekranıdır. Konum ve gün seçilince
ECMWF IFS hava tahmini Open-Meteo üzerinden alınır. Gün ayrıntısında
sıcaklık, bağıl nem, saatlik rüzgâr, toplam yağış ve modelin başlangıç
saati yer alır. Günlük toplam yalnız 24 saat yağış desteği varsa gösterilir.
Sunucu EFFIS kayıtlarını ayrıca inceler. Kullanılabilir bir sınıf
bulunmadığında veya güncellik doğrulanamadığında kart gri görünür.
**Örnek senaryo** düğmesi, altı sınıfın görünüşünü göstermek için sabit
temsili günler yükler. Harita, il listesi ve yer adı araması aynı konum
denetimini kullanır. Yer dizini tarayıcıda aranır ve 117 il/ilçe/yerleşim
referansı içerir. GeoNames arşivinin kimliği `places.json` içinde
kayıtlıdır. Aynı arşiv `outputs/cache/geonames/TR.zip` içindeyse
`scripts/web/build_atlas_places.py` ile dizin yeniden üretilebilir.
Arazi ve bitki örtüsü kartı, seçilen çalışma hücresinin tarihli harita
özetini gösterir. Orman/çalılık payı 2017 örtü haritasına dayanır.
Muğla'nın seçili örnek hücresinde kayıtlı NDMI deneyi, özgün dönem ve
son görüntü tarihiyle gösterilir. Diğer konumlarda aylık değer yoktur.

Arazi görseli Natural Earth 1:50m Gray Earth rölyefi ve kıyı geometrisinden
üretildi. EPSG:3857'ye dönüştürülmüş 24,3–38° D ve 34,3–41,4° K bölgesini
kapsar. Görsel harita, konum denetiminin kullandığı çalışma alanı sınırıyla
aynı şey değildir. Kullanıcı noktası yerel sunucuda denetlenir. Kaynak
arşivleri `outputs/cache/atlas_sources/` içinde varsa
`scripts/web/build_atlas_map.py` ile görsel yeniden üretilebilir.
Arşivler [Natural Earth rölyef indirmesi](https://naturalearth.s3.amazonaws.com/50m_raster/GRAY_50M_SR.zip)
ve [Natural Earth kıyı indirmesi](https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_land.zip)
adreslerinde bulunur. Üretici iki dosyanın kimliğini doğrular. Harita görseli
ve kaynak arşivleri yerelde üretilen dosyalardır. Sunucunun konum ve kaynak
kontrolü için mevcut proje veri ve denetim çıktıları gerekir.

Çalışma için [tasarım kaydı](../../docs/FOREST_ATLAS_WEB_2026-12-09.md)
ve [günlük ve aylık kaynak doğrulaması](../../docs/FOREST_ATLAS_SOURCE_VERIFICATION_2026-12-10.md).

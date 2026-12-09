# Orman Atlası yerel önizlemesi

Projenin kendi çalışma klasöründe `npm ci` ile ön yüz paketlerini kur.
Ardından PowerShell'de şu komutu çalıştır ve çıkan yerel adresi aç.

```powershell
.\.venv\Scripts\python.exe scripts/web/serve_forest_planner.py
```

İlk açılış **Kaynak durumu** görünümüdür. Sunucu yerel olarak denetlenmiş
veri kayıtlarını okur. Güncelliği doğrulanamayan kayıtlar gri görünür.
**Örnek senaryo** düğmesi, altı sınıfın görünüşünü göstermek için sabit
temsili günler yükler. Harita işaretine tıklamak veya konum listesinden
seçmek yer bilgisini, gün kartı seçmek açıklamayı günceller.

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

Çalışma için [tasarım ve doğrulama kaydı](../../docs/FOREST_ATLAS_WEB_2026-12-09.md).

# Orman Atlası

Orman Atlası, Antalya, Muğla, İzmir ve Mersin’de orman koşullarını harita
üzerinde incelemek için geliştirilen bir bitirme projesidir. Haritadan bir
konum, takvimden bir gün seçerek hava tahminini, bölgesel yangın hava
endeksini ve çevredeki arazi örtüsünü görebilirsin.

![Orman Atlası masaüstü görünümü, dört çalışma ilinin sınırları ve yedi günlük takvim](docs/assets/atlas/atlas-desktop.jpg)

## Atlas’ta neler var?

- **Etkileşimli harita.** Çalışma illerinin sınırları, yer adıyla arama, orman örtüsü ve yakın planda yol ve yerleşim ayrıntıları.
- **Yedi günlük hava takvimi.** Sıcaklık, nem, rüzgâr ve yağışı günler arasında karşılaştırma.
- **Bölgesel yangın hava endeksi (FWI).** NOAA/CPC göstergesi, geçerli gün ve kaynak tarihleriyle sunulur. Yaklaşık 44 × 56 km’lik bir bölgenin yangına elverişli hava koşullarını özetler.
- **Uyduyla bitki nemi tahmini.** Dört örnek alanda, haritada işaretlenen alanın 30 günlük deneysel NDMI tahmini ve ait olduğu dönem görüntülenebilir.

Günlük hava tahmini, bölgesel FWI ve aylık bitki nemi ayrı göstergelerdir.
Atlas yangın çıkma olasılığı hesaplamaz. Örnek senaryonun hava ve yangın tehlikesi değerleri temsilidir.
[Harita ve veri kaynakları](web/forest-planner/README.md#harita).

<details>
  <summary>Mobil görünüm</summary>
  <br>
  <img src="docs/assets/atlas/atlas-mobile.jpg" width="320" alt="Orman Atlası telefonda, dört çalışma ilinin sınırları ve günlük hava kartı">
</details>

## Atlas’ı aç

Python 3.12, [uv](https://docs.astral.sh/uv/) ve Node.js ile proje
kökünde bağımlılıkları kur.

```bash
uv sync --locked --extra current-inputs
npm ci
```

Windows’ta [Atlas başlatıcısını](scripts/web/start_forest_planner.cmd) aç.
Diğer başlatma seçenekleri, yerel veri gereksinimleri ve tek HTML dosyasıyla
çalışan çevrimdışı sunum [Atlas kullanım rehberinde](web/forest-planner/README.md) yer alır.

## Bitirme araştırması

XGBoost modeli, geçmiş uydu gözlemleri, meteoroloji, arazi ve örtü
bilgileriyle sonraki 30 günlük bitki nemi indeksini (NDMI) tahmin eder.

| Aylık NDMI deneyi | Sonuç |
| --- | --- |
| Eğitim · 2018–2021 | 357.962 kayıt, 28 girdi |
| Model seçimi · 2022 | 86.655 kayıt |
| Ayrı değerlendirme · 2023 | 86.498 kayıt |
| Seçilen model | 1.200 ağaçlı XGBoost |
| 2023 ortalama mutlak hata | 0,01978 NDMI · Önceki 30 günün NDMI değerini sabit alan referansa göre %27,44 daha düşük |

[Model karşılaştırması](docs/MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md) ·
[Araştırma planı](docs/research/RESEARCH_PLAN.md) ·
[Proje belgeleri ve kod yapısı](docs/README.md)

# Orman Atlası

Orman Atlası, Antalya, Muğla, İzmir ve Mersin’de orman koşullarını harita
üzerinde incelemek için geliştirilen bir bitirme projesidir. Haritadan bir
konum, takvimden bir gün seçerek hava tahminini, bölgesel yangın hava
endeksini ve çevredeki arazi örtüsünü görebilirsin.

![Orman Atlası haritası, dört çalışma ilinin sınırları ve yedi günlük takvim](docs/assets/atlas/atlas-desktop.jpg)

## Atlas’ta neler var?

- **Etkileşimli harita.** Çalışma illerinin sınırları, yer adıyla arama, orman örtüsü ve yakın planda yol ve yerleşim ayrıntıları.
- **Yangın tehlikesi takvimi.** İlk ekranda aylık model tahmininin yanında yer alır. **EFFIS verisini al**, güncel noktayı sorgular. **Yaz haftasını aç**, dört örnek alan için 9–15 Haziran 2022 Copernicus CEMS değerlerini ve EFFIS sınıflarını gösterir.
- **EFFIS FWI.** Takvimde bu seçeneği açınca seçilen konum için yaklaşık 8 km çözünürlüklü yangın hava endeksi görünür. Gün UTC, erişim saati Türkiye saatiyle gösterilir. Canlı sınıf, model çalıştırması, yayın zamanı ve geçerli gün doğrulandığında renk alır.
- **Bölgesel yangın hava endeksi (FWI).** NOAA/CPC göstergesi, geçerli gün ve kaynak tarihleriyle sunulur. Yaklaşık 44 × 56 km’lik bir bölgenin yangına elverişli hava koşullarını özetler.
- **Açıklanabilir bitki nemi tahmini.** Dört örnek alanda 30 günlük deneysel NDMI tahmini, değişime en çok katkı yapan dört girdi ve yeterli kayıt bulunan hücrelerde aynı referans ayının geçmiş dağılımı.
- **5 km nem profili.** 2.389 araştırma hücresinin sınırları ve gözlem bulunan mevsimlerde yaz ile kış aralıkları. Tarihli yol yoğunluğu ve yerleşimle ortak sınır arazi kartında yer alır.
- **Konum paylaşımı.** Haritadaki seçim ve takvim günü bağlantı ile paylaşılabilir. [QR kodu ve statik sunum](web/forest-planner/README.md#paylaşım).

Günlük hava tahmini, bölgesel FWI ve aylık bitki nemi ayrı göstergelerdir.
Yaz haftası tarihsel yeniden analiz verisine dayanır. Aylık model kartı kendi başlangıç ve bitiş tarihini taşır.
[Harita ve veri kaynakları](web/forest-planner/README.md#harita) ·
[EFFIS zaman ve değer kontrolü](docs/ATLAS_EFFIS_2026-12-18.md).

<details>
  <summary>Mobil görünüm</summary>
  <br>
  <img src="docs/assets/atlas/atlas-mobile.jpg" width="320" alt="Orman Atlası telefonda, dört çalışma ilinin sınırları ve günlük hava kartı">
</details>

## Atlas’ı aç

Python 3.12, [uv](https://docs.astral.sh/uv/) ve Node.js 26 veya üstünü kur.
Aşağıdaki komutları proje kökünde çalıştır. Windows’ta ilk iki komuttan
sonra [Atlas başlatıcısına](scripts/web/start_forest_planner.cmd) çift
tıklayarak da uygulamayı açabilirsin.

```bash
uv sync --locked --extra current-inputs
npm ci
uv run --no-sync python -m scripts.web.serve_forest_planner --port 0 --open-browser
```

Uygulama yalnızca bu bilgisayarda açılır. Durdurmak için terminalde
**Ctrl+C** kullan. Harita, 2.889 çalışma hücresi ve dört tarihli nem
örneği depoda bulunur. Atlas için kişisel anahtar, `.env` veya araştırma
arşivi gerekmez. Güncel hava, NOAA ve çevrimiçi sokak haritası internet
bağlantısı ister. NOAA’nın ilk indirmesi sırasında diğer kartlar kullanılabilir.

### Çevrimdışı sunum

```bash
uv run --no-sync python -m scripts.web.build_atlas_presentation
```

Oluşan `outputs/presentation/Orman-Atlasi-Sunum.html` dosyası tek başına
açılır. 9–15 Haziran 2022 tarihsel FWI haftasını ve tarihli aylık model
çıktılarını gösterir. Canlı ekran, dönemi bitmiş nem kayıtlarını gizler.
[Harita, veri kaynakları ve kullanım](web/forest-planner/README.md)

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
| Sırayla bir il eğitim dışında bırakıldığında | 0,02336 NDMI · Aynı referansa göre %14,32 daha düşük |

Her iki karşılaştırma da daha önce incelenen 2023 kayıtlarına dayanıyor.
Yüzdeler bitki nemi tahminindeki hata azalmasını ölçüyor.

[Model karşılaştırması](docs/MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md) ·
[İl sınaması ve uydu tespitleri](docs/ATLAS_VALIDATION_2026-12-18.md) ·
[Araştırma planı](docs/research/RESEARCH_PLAN.md) ·
[Proje belgeleri ve kod yapısı](docs/README.md)

### Deneyi yeniden çalıştırma

Aylık veri setinde toplam **531.115 satır ve 40 sütun** var. Model 28
sütunu girdi olarak kullanır. Kalan sütunlar hedef, kimlik, dönem ve izleme
bilgilerini taşır. Eğitim verileri ve model ağırlıkları depoda bulunmaz.

[Onaylı veri paketine](docs/MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md)
sahipsen ZIP dosyasının yolunu belirt. Araştırma klasöründe onaylı
dosyalar zaten varsa `--archive` seçeneğini ve yolunu kaldır.

```bash
uv run --no-sync python -m scripts.training.replay_monthly --execute --archive "aylik_bitki_ortusu_egitim_verisi_v1.zip"
```

Yedi adım her çalıştırmada yeni bir `outputs/replays/<kimlik>/` dizini
kullanır. Veri kimliği, 2022 seçimi veya kayıtlı modelin dosya özeti
eşleşmezse işlem durur. Başarılı çalışmanın ölçümleri `receipt.json`
içindedir. 2023 daha önce değerlendirmede kullanılmıştır. Bu komut
2025 final verisini açmaz.

## Kalite kontrolleri

```bash
uv run --no-sync python -m pytest -q -rs
npm test
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync python scripts/quality/check_git_privacy.py --scope tracked
uv build
```

Git kopyasında çalıştırılan kontroller, yerel araştırma arşivlerine
ihtiyaç duyan testleri gerekçeleriyle atlar. Arşivler mevcutsa bu testler
de çalışır. `npm run test:atlas` yalnızca Atlas arayüzünü sınar.
[Otomatik denetim iş akışı](.github/workflows/release-checks.yml)

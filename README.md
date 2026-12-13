# Orman Atlası · Orman yangınları üzerine bitirme projesi

Orman Atlası, Antalya, Muğla, İzmir ve Mersin için konum ve gün seçerek
önümüzdeki yedi günün hava koşullarını incelemeye yarayan yerel bir web
uygulamasıdır. Harita orman alanlarını, yolları ve yerleşimleri gösterir.
Dört örnek alanda XGBoost ile hesaplanmış 30 günlük deneysel bitki nemi
tahmini de görülebilir.

## Atlas ekranları

![Orman Atlası masaüstünde bölge haritası, günlük hava ve yedi günlük örnek takvim](docs/assets/atlas/atlas-desktop.jpg)

Çevrimdışı sunumun örnek takviminde hava ve tehlike sınıfları temsili,
uydu kartları ise tarihli proje sonuçlarına dayalıdır.

![Mobil Orman Atlası ekranında konum, tarih ve gün ayrıntıları](docs/assets/atlas/atlas-mobile.jpg)

Mobil güncel görünüm, zaman bilgisi doğrulanamayan EFFIS kaydını gri gösterir.
Harita rölyefi ve ana yollar Natural Earth, yer adları GeoNames kaynaklıdır.
Orman alanları Avrupa Birliği finansmanıyla üretilen CORINE 2018 verisinden
Atlas için yeniden örneklendi ve renklendirildi.
[Harita ve kaynaklar](web/forest-planner/README.md#harita).

## Yerel kullanım

Proje verileri ve bağımlılıklar hazırsa Windows’ta
[start_forest_planner.cmd](scripts/web/start_forest_planner.cmd) ile Atlas’ı
aç. Aynı rehberde komut satırı başlangıcı, yerel veri gereksinimleri,
ayrıntılı harita ve tek HTML dosyasından çalışan çevrimdışı sunum anlatılır.
[Atlas kullanım rehberi](web/forest-planner/README.md).

Güncel görünümde sıcaklık, nem, rüzgâr ve yağış tahminleri gösterilir.
EFFIS verisinde üretim zamanı ve geçerli gün doğrulanamadığında tehlike
kartı gri kalır. Çevrimdışı ve örnek görünümlerde tehlike sınıfları
senaryoyu göstermek için etiketlenir.
[Kaynak ve canlı önizleme denetimi](docs/FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md).

## Araştırma sonuçları

| Aylık bitki nemi deneyi | Sonuç |
|---|---|
| Veri | 28 girdi ve 1 hedef. 2018–2021 eğitiminde 357.962, 2022 model seçiminde 86.655, 2023 değerlendirmesinde 86.498 kayıt. |
| Model | 1.200 ağaçlı XGBoost, gelecekteki 30 günlük NDMI değerini tahmin etmek için geçmiş nem göstergesindeki değişimi öğrenir. |
| 2023 değerlendirmesi | Ortalama mutlak hata 0,01978 NDMI. Geçmiş NDMI’yi sabit alan referansa göre %27,44 daha düşük hata. |

İlk araştırma sorusu olan 24 saat içinde yeni yangın başlangıcı için
dört ildeki olay kayıtlarının zaman, konum ve gözlem kapsamı ayrıca
doğrulama gerektiriyor. Atlas’ın günlük hava verisi ile deneysel aylık
bitki nemi tahmini iki ayrı bilgi katmanıdır.
[Model karşılaştırması](docs/MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md) ·
[Güncel durum](docs/STATUS.md).

## Belgeler

- [Belge dizini ve mimari](docs/README.md)
- [Güncel durum](docs/STATUS.md) · [Aşamalı yol haritası](docs/ROADMAP.md)
- [Araştırma planı](docs/research/RESEARCH_PLAN.md) · [Kanıt dizini](docs/research/EVIDENCE_REGISTER.md)
- [Geçmiş 2209-A hazırlığı — etkin plan değil](docs/research/2209A_PREPARATION.md)
- [Araştırma günlüğü](Diary/README.md) · [Araç kullanım kaydı](docs/research/AI_USE.md)
- [Betikler ve komutlar](scripts/README.md)

## Kurulum

Python 3.12 ve uv ile kurulum ve test.

```bash
uv sync --locked
uv run --locked pytest
```

Windows kurulum betiği `scripts/setup.ps1`. Atlas arayüzü için proje
kökünde `npm ci` çalıştırılabilir. Arayüz test komutu `npm run test:atlas`.
Veri arşivleri ve deney çıktıları yerelde tutulur. Yerel Atlas için
gerekli girdiler web rehberinde açıklanır.

## Klasör düzeni

| Konum | Sorumluluk |
|---|---|
| `src/` | Ortak Python kütüphanesi |
| `scripts/` | Görev bazlı hazırlama, yürütme ve doğrulama komutları |
| `configs/` | Gizli bilgi içermeyen proje ve işlem yapılandırmaları |
| `tests/` | Davranış, veri sözleşmesi ve hata senaryosu kontrolleri |
| `web/forest-planner/` | Atlas arayüzü, konum ve takvim akışı ile Leaflet harita katmanı |
| `data/` | Kaynak, ara ve modelleme verileri |
| `outputs/` | Üretilmiş raporlar, deneyler, görseller, paketler ve doğrulama çıktıları |
| `docs/` | Yöntem, uygulama, sonuç ve tarihsel araştırma belgeleri |
| `Diary/` | Tarihli araştırma kayıtları |

Yeni katkılarda [çalışma kuralları](AGENTS.md) uygulanır. Paket kimlikleri ve
checkpoint yolları, belge düzenlemesi gerekçesiyle değiştirilmez.

Önemli güncellemeler, gerekli kontrollerden sonra commit edilip GitHub'a
gönderilir. Her gönderimden önce dosya listesi/diff incelemesi ve
`python scripts/quality/check_git_privacy.py --scope staged` kontrolü uygulanır.
Kontrol bulguları gizli değeri yazdırmaz. Ham veri, özel bağlantılar ve sonuç
arşivleri gönderilmez; otomatik tarama tek başına bütün gizlilik risklerinin
bulunmadığını kanıtlamaz.

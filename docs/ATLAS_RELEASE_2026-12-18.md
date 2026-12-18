# Orman Atlası teslim kontrolü

## Kapsam

Windows üzerinde [kurulum adımları](../README.md#atlası-aç) yalnız Git
indeksindeki kaynaklarla ayrı bir klasörde sınandı. Python 3.12, kilitli
paketler, Node.js 26 ve npm kullanıldı. Harita, yol katmanı, 2.889 hücrenin
gösterim değerleri ve dört tarihli nem örneği depo içinde taşınıyor.
Uygulama yerel adreste çalışır. Genel erişime açık bir sunucu kurulmadı.

## 14 Aralık 2026 sonuçları

| Kontrol | Geçti | Atlandı | Başarısız |
| --- | ---: | ---: | ---: |
| Python, temiz kurulum | 3.013 | 92 | 0 |
| Python, yerel arşivlerle iki ayrı test grubu | 3.104 | 1 | 0 |
| JavaScript, temiz kurulum | 20 | 2 | 0 |
| JavaScript, yerel arşivlerle | 42 | 0 | 0 |

Temiz kopyada arşiv bulunmayan testler gerekçeleriyle atlanıyor.
JavaScript'te eksik arşivler dosya düzeyinde raporlanıyor. Yerel Python
sınamasında arşiv grubunda 519, diğer grupta 2.585 test geçti. Windows
sembolik bağlantı oluşturma izni gerektiren bir test atlandı. Kaynak
dağıtımı ve Python wheel paketi oluşturuldu. Ruff biçimlendirmesinde
SHA-256 kimliği deneye bağlı olan `run_current_monthly_diagnostic.py`
korunuyor. Kod denetimi bu dosyayı da kapsıyor.

Yedi aşamalı [yeniden çalıştırma](../scripts/training/replay_monthly.py)
yerel onaylı verilerle `b0b2b64911d7` kimlikli ayrı dizinde tamamlandı.
Onaylı ZIP'ten çıkarılan sütun sözlüğü ve üç Parquet girdisi aynı dosya
özetlerini verdi. ZIP yoluyla ilk adım da sınandı. Önceki çalışmanın
çıktıları üzerine yazılmadı. 600 ve 1.200 ağaçlı modellerin SHA-256
özetleri kayıtlı modellerle eşleşti. 2023'te 86.498 kayıt için ortalama
mutlak hata 0,019778 NDMI, basit referansın hatası 0,027258 NDMI oldu.
%27,44 azalma bu karşılaştırmaya aittir. 2025 finali kapalı kaldı.

## 18 Aralık 2026 teslim dosyası

Yerel çıktı `outputs/presentation/Orman-Atlasi-Teslim-20261218.html`
tek dosya olarak açılır. Otomatik sayfa sınamasında harita ve dört alanın
aylık bilgileri yüklendi. 1 ve 9 Ocak 2027 tarihli üretim senaryoları
da sınandı. Tarih aralığı geçmiş nem kayıtları çevrimdışı arşivde kendi
dönemleriyle gösterilir. Canlı görünüm süresi dolan aylık örneği gizler.

18 Aralık'ta 172 hedefli Python testi ve 42 JavaScript testi geçti.
Yerel sunucuda 12 arayüz dosyası okundu. 18–24 Aralık takviminde
Antalya, İzmir, Mersin ve Muğla için birer örnek noktada 28 hava
özeti ve 28 bölgesel FWI değeri alındı. Kullanılan hava modelinin
başlangıcı 18 Aralık 00 UTC, NOAA GEFS başlangıcı 17 Aralık 00 UTC idi.
NOAA dosyası ilk açılışta arka planda indirildi.

Güncel ekran için dış kaynakların kullanılabilirliği her açılışta
değişebilir. Kısa hava tahminlerinde tek bir önceki çalıştırma ancak
istenen günlerin tamamı varsa seçilir. Başlangıç bilgisi kartta görünür.
Günlük hava ve NOAA endeksi ayrı kaynaklardır. Dört noktanın kontrolü
bütün alanlarda hizmet garantisi veya yangın olasılığı doğrulaması sağlamaz.

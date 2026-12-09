# Aylık veri seti — son kontrol ve birleştirme kararı

**9 Aralık sonraki durum:** kullanıcı bu belirli rapora nihai onay verdi.
Değişmeyen kimliklerle birleşim yapıldı, bağımsız veri/paket denetimi geçti.
[Tamamlanan teslim](MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md).
Aşağıdaki içerik, onaya sunulduğu andaki rapor ve koşulların kaydıdır;
hash bağlı JSON inceleme dosyası değiştirilmedi.

9 Aralık 2026. **İlk iki kapanış işi tamamlandı:** seçilen yıl/kalite
kuralları uygulandı, beş parça güncel olarak denetlendi. Henüz nihai
birleştirme veya eğitim yapılmadı; gerçek kullanıcı onay makbuzu yok.

## Onaya sunulan veri

| Rol | Dönem | Ana kurala uygun kayıt |
|---|---|---:|
| Öğrenme | 2018–2021 | 357.962 |
| Ayar karşılaştırması | 2022 | 86.655 |
| Ayrı değerlendirme | 2023 | 86.498 |
| Toplam | Üç rol birlikte | **531.115** |

Tam havuz **1.011.150 hücre–kesim satırı** olarak korunacak. Ana çalışma
dışındaki 480.035 satır silinmeyecek; nedenleri işaretlenecek. Bir kayıtta
birden fazla neden bulunabilir; neden sayıları ayrı satır sayısı diye
toplanmayacak. Kaynak dosyaların üstüne yazılmayacak.

Kullanıcı seçimi: iki geçmiş uydu özeti ve gelecek hedefin destek/AOI
oranı en az **0,80**, mevcut tam alan hava kuralı, sonlu 28 girdi,
gözlenen hedef ve hedefin kendi rolünün zaman sınırında kalması.
0,50/0,95 yardımcı maskeleri korunacak. Bu oran yaklaşık destek ölçüsüdür;
kesin alan yüzdesi veya evrensel doğrulanmış kalite eşiği değildir.

- 73.326 bilinmeyen hedef boş kalır; sıfır/negatif hedef yapılmaz.
- Gelecek gözlemi sonraki role taşan 8 tarih/23.112 olası eşleşme ana
  deney dışında kalır, havuzda korunur. Aynı rol içindeki her yıl geçişi
  otomatik eleme değildir.
- Ana gruptaki 24.730 satırda destek oranı aşım işareti var. Ham oran
  kırpılmadı; kapsamda önceden ölçülen en yüksek oran 1,021187 idi.
  Bunlar kesin yüzde veya aşımın kök nedeni kanıtı diye sunulmayacak.

## Hedef ve girdiler

Hedef; takvimden önceden seçilmiş 30–36 gün ileri kesimdeki, son 30 günün
geçerli kara piksellerinden hesaplanan alan ağırlıklı zamansal medyan
NDMI özetidir. Girdi görüntü zamanlarıyla kesişmez. Tek bir gelecek
günün görüntüsü, ormana özel mutlak yakıt nemi veya gerçek yangın çıkma
olasılığı değildir; karma tarım/yapay yüzey bağlamı korunur.

28 birincil girdi: 11 geçmiş hava, 12 örtü/arazi, geçmiş 30/60 gün için
dört NDVI/NDMI ve tahmin anında takvimden bilinen uç ufku. Gelecekteki
gerçek hava, hedef değeri ve hedefin bulut/destek/yaş bilgileri bu
girdilere alınmadı. Kalite/eksiklik alanları ayrı; yol/insan erişimi
ölçüleri bu nem modeline gerekçesiz eklenmedi.

Bu **geriye dönük indeks araştırmasıdır**: ERA5-Land yeniden analizdir;
tarihsel yayımlanma ve canlı uydu/hava girdi uyumu kanıtlanmadı. Harita
referans yılı yayımlanma tarihi değildir. 2023 değerleri teknik veri
kontrolünde görüldü; daha önce açılmamış test diye sunulmaz. Yeni modelin
öğrenme/ayarında kullanılmamış ayrı değerlendirme yılıdır. Başlangıçları
1 Ocak–29 Kasım, hedef uçları en çok 29 Aralık 2023'tür. Eski yangın
araştırması ve kapalı 2025 final testi korunur.

## Güncel son kontrol

Meteoroloji, arazi/örtü, geçmiş uydu, gözlem/kalite ve gelecek hedef ayrı
manifest ve güncel baytlarıyla doğrulandı. 350 tarih grubunun bütün
satırları yeniden okundu: hücre/anahtar, şema, boşlar, kesin geçmiş
saatleri, hedef aralığı, indeks sınırları, yıl ayrımı, yardımcı maskeler
ve neden bitleri bağımsız hesapla uyuştu. Ana grupta **14.871.220 sonlu
girdi değeri** kontrol edildi. Kaynak defterlerinin bağladığı ham/tablo/
manifest dosyalarının güncel hash'leri de yeniden kontrol edildi. Süre
53,969 saniye. Bu, yerel bütünlük kontrolüdür; saha doğrulaması değildir.

Yıl/kalite ile eski/yeni onay kapılarının **42 ilgili testi** tek koşuda
geçti. Cache eklentisi kapalıyken bir `cache_dir` uyarısı vardı. Gerçek
raporla birleştirici onaysız çağrıldığında reddetti ve birleşik veri
klasörü oluşmadı. Tamamlanmış makbuzdan sonra kapanmayan kendi terminali
kapatıldı; kesinti çıkışı temiz Python çıkışı diye sunulmadı.

Eski yangın görevinin `final_merge_gate.py` kodu değişmedi. Yeni görevin
sürümlü `monthly_ndmi_final_merge_gate` koruması, birleştiricide
`final_merge_gate.require_final_merge_approval` olarak çağrılır. Kesin
rapor hash'i, açık kullanıcı kararı, UTC kayıt saati ve bütün güncel
parça/kaynak/kod kimlikleri gerekir. Eski split adına farklı anlam
verilerek koruma aşılmadı. Sentetik test makbuzları gerçek onay değildir.

## Onaydan sonra

Bu rapora bağlı açık onay kaydedilir; güncel kaynaklar korumadan tekrar
geçirilir. Yeni klasörde tam havuz Parquet'i, üç ana rol için Parquet ve
CSV'ler, sütun sözlüğü ve manifest üretilir. Ardından bağımsız geri okuma
girdi/hedef/rol/sayımlar ile CSV–Parquet uyuşmasını kontrol eder; manuel
eğitim başlangıç yönergesi eklenir. **Bu son okuma geçmeden hazır denmez.**
Model eğitimi/puanlama kullanıcıda; web ve Power BI bu onayla başlamaz.
Günlük canlı hava tehlikesinin sayısal erişim/gerçek ufuk doğrulaması
ayrıca açıktır. Kaynak/kod değişirse güncel rapor ve yeni onay gerekir.
Bu karar ücretli kaynak, bulut veya dış iletişim açmaz.

## Kesin onay kimliği

- Rapor: **`MNDMI-20261209T004857Z_b761c843`**.
- Kanonik SHA256:
  `a01487b446c9801c7f7dfba2e81b35adaaa5e0e87bf61517df9e6f77e1f12378`.
- Dosya: `outputs/reports/dataset/monthly_ndmi_final_review_v1/MNDMI-20261209T004857Z_b761c843/review.json`.
- Dosya SHA256: `1702cb5457f7481ef33fe5334f6191f8f72260441ae0bd0f67df37c5d1b0d396`.
- Yöntem: `configs/monthly_ndmi_dataset_protocol_v1.json`, SHA
  `7247574700b4b89372ce1c9cf29fe6d3750d1f52d8672bfe60d50ddf1aa75d00`.

JSON her parçanın manifest/dosya SHA256'sını, kaynak defterlerini ve
kod kimliklerini içerir. Aynı klasördeki 15 satırlık yalnız kalite/neden
örneği tam veri seti değildir. Büyük/ham çıktılar Git'e alınmadı.
**Nihai birleştirme için açık kullanıcı kararı bekleniyor.**

# Bitki örtüsü kaynaklarının tam denetimi ve aylık hedef hazırlığı

Kayıt: 9 Aralık 2026, Türkiye saati. Yerel denetim; yeni indirme, bulut,
model eğitimi veya nihai veri seti kabulü değildir.

## Tamamlanan kaynak kontrolü

Önceki 8 Aralık envanteri 355 manifest ve yalnız 24 örnek tabloyu ayrıntılı
incelemişti. Bu yeni koşu 2018–2023 içindeki **355 tarihin tamamını** okudu:

| Ölçü | Denetlenen miktar |
|---|---:|
| Tarih / geçmiş özet penceresi | 355 / 710 |
| Ham JSON parçası | 32.660 |
| CSV hücre–pencere satırı, 2.899 kaynak hücresi | 2.058.290 |
| Aynı satırların 2.889 hücrelik mevcut kapsamı | 2.051.190 |
| Okunan ham ve tablo baytı | 1.470.653.269 |
| Kaynak denetiminin süresi | 345,281 saniye |

Manifestler önceki envanterin hash'leriyle; her tablo ve ham parça kendi
kayıtlı hash'iyle karşılaştırıldı. Bütün hücre/pencere anahtarları, AOI
alanları, kaynak sözleşmesi, QA bitleri, yansıma ölçeği ve üretici kimliği
kontrol edildi. Ham alan ağırlıklı integrallerden NDVI, NDMI, gözlem sayısı
ve görüntü yaşı yeniden hesaplandı; CSV ile uyuştu. Görüntü zamanları her
30/60 günlük `[T-window,T)` aralığının kesin geçmişinde kaldı. Eksik destek
eksik indeks olarak korundu; sıfır veya yangın yokluğu yapılmadı.

Bu, kayıtların kendi kaynağıyla bütünlük ve hesap uyuşmasıdır. Uydu
ölçümünün saha doğruluğu, geçmişte yayımlanmış olma veya gerçek yakıt nemi
doğrulaması değildir. Sahne kimliği/zamanı ham **parti** düzeyinde var;
her pikselin katkıcı görüntü kimliği saklanmamış. CSV'deki son sahne saati
parti düzeyindedir, hücrenin son geçerli piksel saati diye sunulmaz.

## Gelecek dönem için etiketsiz takvim

Her kesim T için, mevcut düzenli takvimden `T+30 gün` veya sonrasındaki ilk
kesim seçildi; seçim gelecekteki bulut/kalite sonucuna göre yapılmadı.
Seçilen gelecek kesimdeki son 30 gün, girdi için kullanılan son 30/60
günle zaman bakımından kesişmiyor. Henüz hedef değeri atanmış tablo yok.

- 350 tarih eşleşmesi × 2.889 hücre = **1.011.150 olası hücre eşleşmesi**.
- Başlangıç kesimleri 1 Ocak 2018–29 Kasım 2023; son gelecek kesim
  29 Aralık 2023. Son beş 2023 kesimi için izinli kaynak döneminde gelecek
  uç yok; bunlar negatif hedef olarak tamamlanmadı.
- Kesim ufukları: 30 gün için 120, 31 gün için 205, 32 gün için 1,
  35 gün için 20, 36 gün için 4 tarih. Gelecek gözlem penceresinin
  başlangıcı T'den 0–6 gün sonra olabilir. Bu tek bir tam 30-gün ufku
  veya hedef kesimindeki anlık indeks olarak tanımlanamaz.
- Örnek: 29 Mart 2020 girdisi için gelecek kesim 29 Nisan; hedef adayı
  gözlem aralığı **30 Mart–29 Nisan**, 31 gün ileride biten 30-gün özeti.
- Tam 30-gün ufku şartında 120 tarih ve pozitif destekli 316.483 hücre
  eşleşmesi kalır. Bu kesit her yılda yalnız Nisan, Haziran, Eylül ve Kasım
  başlangıçlarını içerir; tüm mevsimleri temsil eden serinin yerine
  sessizce kullanılmayacak.
- 25 eşleşme takvim yılı sınırını geçiyor. Bunlar otomatik silinmedi.
  Her eğitim/doğrulama/CV sınırında hedef aralığı ayrıca incelenmeli;
  aynı eğitim rolündeki iki yılın her sınırı zorunlu eleme değildir.

Her iki geçmiş özet ve gelecek 30-gün özetinde gözlem desteğine göre
aşağıdaki **duyarlılık sayıları** hesaplandı; kabul eşiği veya eğitim
örneklemi olarak seçilmedi:

| Üç özette gereken destek/AOI oranı | Hücre eşleşmesi |
|---|---:|
| Pozitif destek ve geçmişte sonlu NDMI | 882.139 |
| En az 0,50 | 741.618 |
| En az 0,80 | 661.235 |
| En az 0,95 | 550.106 |

882.139, bağımsız olay veya son eğitim sayısı değildir. Zaman içinde
aynı hücre ve örtüşen gözlem pencereleri tekrar eder. Gelecek değerinin
gözlenmesi bulut/örtü/mevsimle ilişkili olabilir; gözlenen alt kümeye
ilişkin başarım bütün eksik günlere genellenmeyecek. 30-gün gelecek
özetleri birbirleriyle de örtüşebilir; ayrım/örtüşme kontrolleri gerekir.

Ayrı denetçi 350 takvim satırının tamamını ve 21 tarih çifti için **42
kaynak tablodan** destek sayımlarını bağımsız hesapladı; uyuştu. Bu,
bütün hücrelerin bağımsız ikinci görüntü indirgemesi değildir.

## Destek oranının 1'i aşması

Tam okumada görülen bu durum için ek yerel inceleme yapıldı. 2.899 kaynak
hücresinde 60.752 hücre–pencere satırı/236 hücrede oran `1+1e-7` üstünde.
Mevcut 2.889 kapsam hücresinde **60.175 satır/231 hücre**; bunların 612'si
1,01'i aşıyor. Kapsamdaki en yüksek oran **1,021187**. Kapsam dışındaki
88,57 m²'lik kıyı parçasında en yüksek oran **1,315005**.

Üretici piksel alanı toplamını vektör AOI alanına bölüyor; bu oran doğrudan
kesin geçerli alan yüzdesi değildir. Raster/geometri indirgemesi olası
bir açıklamadır; bu oturumda tek başına kök neden kanıtlanmadı. Kaynak
vektör/piksel sınırı davranışı ve kalite kuralı, son veri kabulünde
değerlendirilecek. Oranlar 1'e kırpılmadı, hücre silinmedi ve bu sayısal
uyuşma kalite sorunu yok diye raporlanmadı. Yukarıdaki eşik sayıları
bu sınırlamayı taşır; yeterli kalite kabulü değildir.

## Araştırmacının seçtiği sonraki yön

9 Aralık açık A kararı: **mevcut seriyle yaklaşık aylık uydu nem indeksi
tahmini için veri hazırlığı**. 7–14 günlük yeni görüntü hedefi şimdiki
öncelik değil. Bu karar yalnız ayrı bitki örtüsü AI araştırma bileşenini
ilgilendirir. Günlük yangın hava tehlikesi katmanı korunur; onun canlı
sayısal kaynağı, birimi ve gerçek tahmin ufku ayrıca doğrulanmalıdır.

İndeks, alan ağırlıklı geçerli kara piksellerinin özetidir; bütün katkıcı
piksellerin orman olduğu kanıtlanmış veya ormana özel maske uygulanmış
değildir. Tarım/yapay yüzey karışımı ayrı örtü bağlamıyla görünür tutulmalı.
NDMI tahmini; gerçek orman nem yüzdesi, yeni yangın olasılığı veya yangın
başarım ölçümü değildir. Yol/insan erişimi gibi özellikler bu nem hedefinin
girdisine bilimsel gerekçe olmadan zorla eklenmeyecek.

Sıradaki teknik hazırlık; seçilen yön için zaman/hedef sözleşmesi,
gelecekten bilgi taşımayan ayrı girdi ve hedef aday parçaları, kalite ve
örnekleme raporudur. Tarihsel yayın saatleri bilinmediği için bu kaynaklar
geriye dönük araştırma adayıdır; canlı uydu girdisiyle uyumluluk kanıtı
ayrıca gerekir. 2024 değerlendirme kapsamı ve zaman bölmeleri ayrıca
hazırlanacak; **2025 final değerleri kapalı**. Kullanıcı eğitimleri kendisi
yürütecek. Son parça kontrolü ve rapora bağlı nihai birleştirme onayı
alınmadan son etiketli eğitim veri seti yapılmayacak.

## Tekrarlanabilir kayıtlar

| Kayıt | Yerel çıktı klasörü / readback SHA256 |
|---|---|
| Tam kaynak denetimi | `full_vegetation_source_audit_v1/20261208T235815Z_3fe7713f` / `12555904b2b00f92de4b6640eee8cd1016404b8b95f12301b387a18cdc6e349c` |
| Bağımsız takvim denetimi | `vegetation_future_calendar_audit_v1/20261209T000425Z_675fe1ba` / `3bb29af558177ad6301cf9b709df85822c66fd7717698e8a66f46bf42b9de2fa` |
| Destek aşımı incelemesi | `vegetation_support_bounds_v1/20261209T000708Z_492582c9` / `18e6ba2c7281880312b2a96a4f918eb7e17e5b8b00370dee6f3bb83cdfba0824` |

Klasörler `outputs/reports/dataset/` altındadır. Kaynak koşusu UTC 8
Aralık'ta başladı, 9 Aralık'ta bitti; Türkiye saatiyle çalışma tarihi 9
Aralık. Önceki envanter/çıktılar değiştirilmedi. Yeni denetçi ve yardımcı
üretim öncesi biçim/lint kontrolünden geçti; **12 davranış testi** başarılı.
Boş gözlemi koruma ve hatalı integral/tarih/anahtarı reddetme sınandı.
Pytest cache eklentisi kapalı koşuda `cache_dir` için bir yapılandırma
uyarısı verdi; sonuç 12 geçti. Tamamlanmış makbuzdan sonra kapanmayan
yerel komut oturumu kapatıldı; bu oturumların kesinti çıkış kodu temiz
Python çıkışı diye sunulmadı. Ayrı takvim denetçisi normal çıkışla tamamlandı.

Eski 44.082 satırlık araştırma dosyası SHA
`b8f389c97f8cd3c7bbd7d90cd33d08e12d989ea29916f8316277909ec99db694`
ve ürün yönü v1 SHA
`2db29b7bb3a46c8d160889596d1f687dcacddef991f630cb4d1bdf29026a1f90`
korundu. Yeni etiket değeri üretimi, eğitim, puanlama, web işi veya nihai
birleştirme bu denetim oturumunun sonucu değildir.

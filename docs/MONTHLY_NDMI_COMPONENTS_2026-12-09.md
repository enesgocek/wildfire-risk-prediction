# Aylık bitki örtüsü tahmini için ayrı aday veri parçaları

9 Aralık 2026. Araştırmacı, mevcut seriyle yaklaşık aylık uydu nem indeksi
tahmini hazırlığını seçti. Bu kayıt bu seçimin teknik uygulanmasıdır;
eğitim, nihai birleştirme veya çalışır günlük tahmin ürünü kabulü değildir.

## Hazırlanan parçalar

2018–2023 kaynaklarından 350 kesim × mevcut 2.889 hücre kullanıldı. Eski
yangın/uydu adaylarına göre seçilmiş 44.082 satırlık takvim kullanılmadı.
Veri tüm korunan hücreleri kapsar; bu hücrelerin tümü saf orman sayılmaz.

| Ayrı parça | Satır | Bayt |
|---|---:|---:|
| Geçmiş uydu girdileri | 1.011.150 | 97.890.061 |
| Gelecekte gözlenen indeks hedef adayları | 1.011.150 | 44.469.304 |
| Geçmiş meteoroloji | 1.011.150 | 83.751.297 |
| Arazi ve örtü bağlamı | 2.889 | 671.605 |

Bunlar **ayrı Parquet dosyalarıdır**. Tam birleştirilmiş X–y eğitim tablosu
oluşturulmadı. Her parçada `eligible_for_training=false`; bu bayrak yeni
protokol ve son veri kabulü olmadan kaldırılmayacak. Uydu parçalarının
28'er satırlık ayrı CSV örnekleri de var. Büyük/ham çıktılar Git'e alınmadı.

- Gelecek NDMI 937.824 satırda gözlenmiş, 73.326 satırda eksik; eksikler
  sıfır yapılmadı ve gelecekte daha açık başka tarihe kaydırılmadı.
- Her iki geçmiş NDMI ve gelecek NDMI için pozitif destek bulunan
  882.139 eşleşme, önceki bağımsız takvim sayımıyla aynı.
- Geçmiş dört indeksin en az biri 74.154 satırda eksik.
- Hava parçasında 63.700 satırda en az bir model alanı eksik. Mevcut
  hava desteği kuralında 838.950 satır tam alan, 862.050 satır en az
  0,90 alan profiline uyuyor. Bunlar yangın etiketi veya yeni modelin
  eğitim kabulü değildir.
- Girdi/hedef ve bütün hava alanları gözlenen 826.182 eşleşme var.
  Hiçbir kalite eşiği nihai örnek seçimi olarak uygulanmadı.

## Hedefin kesin anlamı ve girdiler

`configs/monthly_ndmi_preparation_v1.json` mevcut A kararına bağlı hazırlık
sözleşmesidir. T kesiminden 30–36 gün sonra biten, önceki 30 günü kapsayan
**alan ağırlıklı zamansal medyan NDMI özeti** hedef adayıdır. Bu tek bir
gelecek günün görüntüsü veya ölçülmüş mutlak yakıt nemi değildir. Geçerli
kara pikselleri tarım/yapay yüzey de içerebilir; ayrı orman/çalı maskesine
indirgenmiş indeks diye sunulmaz. Örtü oranları ve karma alan bilgisi korunur.

Gelecek uç, sabit takvimden kaliteye bakılmadan seçildi. 30/60 günlük
geçmiş görüntüler ile gelecek hedefin görüntü zaman aralıkları kesişmez.
Değişken 30–36 günlük ufuk, tahmin anında takvimden bilinen metadata olarak
girdi parçasındadır. Örneğin 29 Mart kesimi için 29 Nisan uçlu, 30 Mart–29
Nisan özeti; 31 günlük ufuk. Kısa 7/14-gün tahmini diye etiketlenmeyecek.

Girdiler için 11 geçmiş hava alanı, 12 örtü/arazi adayı ve dört geçmiş
NDVI/NDMI ölçüsü mevcut. Görüntü yaşı/destek/gözlem sayısı kalite katmanıdır;
bunların modele alınması sonraki kullanıcı kontrollü deneyde açık seçilecek.
Gelecekteki gerçek hava ve gelecekteki bulut/destek bilgisi geçmiş girdi
dosyasına girmedi. Hedefe ait kalite yalnız hedef parçasındadır. Yeni yol
ve insan erişimi ölçüleri fiziksel gerekçe olmadan bu nem modeline eklenmedi;
ürünün ayrı bağlam havuzunda korunur. Bütün grupların tek ortak yangın puanına
zorla çevrilmesi yapılmadı.

Meteoroloji yalnız T öncesindeki kayıtları kullanır; yağışın 24/72/168/336
saat sınırları ve negatif yağış politikası korunur. ERA5-Land geriye dönük
yeniden analizdir. Tahmin anındaki gerçek yayımlanma zamanı ve canlı girdi
uyumu henüz kanıtlanmadı. Statik haritanın referans yılı ile yayımlanma
tarihi aynı değildir; bu parçalar geriye dönük araştırma adaylarıdır.

## Bağımsız kontroller

Uydu denetçisi bütün **1.011.150 girdi ve 1.011.150 hedef aday satırının**
anahtar, zaman, gözlenebilirlik ve toplamlarını okudu. 21 tarih çifti/
60.669 hücre eşleşmesinde ilgili sayısal alanları ham kaynak CSV'leriyle
yeniden karşılaştırdı; uyuştu. Bu sayı bütün ham uydu indirgemesinin ikinci
defa yapılması değildir; tam ham kaynak kontrolü önceki raporda ayrıdır.

Hava denetçisi 350 tarihin **11.122.650 sayısal değerini** özgün günlük
CSV'lerle karşılaştırdı. Yağış için küçük negatif toplamların sıfırlanması
ve büyük negatiflerin boş kalması bağımsız hesaplandı; uydu hedefi bu
hesapta kullanılmadı. Statik parça 2.889 hücrenin kaynak sütunlarıyla
tam karşılaştırıldı. Bütün parça anahtarları uyuştu. Birleşik kalite
desteği yalnız sayım olarak incelendi; birleşik değer tablosu kaydedilmedi.

7 yeni ayırma/sızıntı testi ve 9 mevcut zaman penceresi testi birlikte
**16 geçti**. Gelecek hedefin değeri veya desteği değişince geçmiş girdi
dosyasının değişmediği, eksik hedefin boş kaldığı ve örtüşen/kapalı yıl
aralıklarının reddedildiği sınandı. Lint/biçim kontrolleri geçti. Önceki
kaynak denetiminin 12 testi bu 16 sayısına eklenerek yeni tek koşu diye
sunulmadı. Pytest cache eklentisi kapalıyken bir `cache_dir` uyarısı vardı.

Arazi hazırlığının ilk koruması bütün kaynak hücrelerinde sonlu yön değeri
istediği için çıktı üretmeden durdu. Kaynaktaki üç düz/sıfır aspect alanlı
hücrede yönün tanımsız olması mevcut sözleşmeyle uyumluydu; eksiklik–alan
eşleşmesi kontrol edilerek koruma düzeltildi. Bu üç hücre önceki su
kapsamında zaten dışarıda; kaynakta doldurma veya yeni eleme yapılmadı.

## Kalite ve değerlendirmede açık kalanlar

Kaynak denetiminde kapsam içinde en büyük destek/AOI oranı 1,021187 idi.
Yeni parçalarda bu ham oranlar ve aşım işaretleri korundu; yüzde olarak
yorumlanmadı/kırpılmadı. Geçmiş girdi parçasında 34.338, hedef parçasında
25.255 satır aşım işaretli. Sabit geçerli piksel alanlarının aynı olduğu
kanıtlanmadı; bulut/örtü değişimi gözlenen indeksi etkileyebilir. Destek
ve eksiklik duyarlılığı model değerlendirmesinde ayrıca gösterilmeli.

Yeni aylık hedef için **2024 tam uydu serisi bu depodaki snapshot alanında
yok** (yalnız dosya adı envanteri: 0 manifest/0 tablo). Yeni kaynak alma
veya 2024/2025 bilimsel değer okuma yapılmadı. Yıl ayrımı aşağıda yalnız
öneri olarak sayıldı; eski yangın çalışmasının ayrımı değiştirilmedi.

| Yeni aylık model için öneri | Sınır içinde kalan tarih | Girdi–hedef–hava gözlenen aday | Henüz kabul edilmemiş 0,80 uydu/tam hava profili |
|---|---:|---:|---:|
| 2018–2021 öğrenme | 233 | 543.803 | 357.962 |
| 2022 ayar karşılaştırması | 55 | 132.420 | 86.655 |
| 2023 ayrı değerlendirme | 54 | 133.520 | 86.498 |

İlk iki sınırda geleceği sonraki role geçen dörder kesim var: toplam
8 kesim/23.112 olası hücre eşleşmesi. Bunlar mevcut aday dosyalarından
silinmedi; ayrım kabul edilirse eğitim/ayar maskesinde dışarıda kalacak.
Sonuç aralığı sınır gününde bitiyorsa `[başlangıç,bitiş)` tanımına göre
önceki role sığar. Aynı rol içindeki bütün yıl geçişleri otomatik silinmez.
2023 önerisi 1 Ocak–29 Kasım başlangıçlarını kapsar; Aralık başlangıçları
2024 hedefleri olmadığı için bu tabloda yoktur. 2023 indeksleri bu oturumda
teknik veri/kalite hazırlığında görüldü; önceden hiç açılmamış test diye
sunulmayacak. Yeni modelin eğitim/ayarında kullanılmamış ayrı değerlendirme
yılı olması öneriliyor; henüz yeni model kurulmadı.

Araştırmacıya sunulan seçim: mevcut dönemle bu yeni ayrımı hazırlamak veya
eski 2024 değerlendirmesi için ek uydu hazırlığı yapmak. Bu yöntem yönü,
kalite profili veya nihai merge izni yerine geçmez. Son kontrol raporu ve
rapora bağlı açık kullanıcı onayı ayrıca gerekir. Mevcut
`final_merge_gate.require_final_merge_approval` yalnız eski
`train_2018_2023` sözleşmesini kabul ediyor; yeni protokol kabul edilmeden
eski alanlara farklı anlam verilerek bu koruma aşılmayacak. Uyumlu yeni
kapının sürümü ve testleri, kabul edilen yöntemle ayrıca hazırlanmalı.

Günlük hava tehlikesi modülü ayrı korunur; sayısal canlı erişim/gerçek ufuk
hala açık. Aylık NDMI tahmini gerçek yangın olasılığı başarımı olmayacak.
Web işi, yeni model eğitimi/puanlama ve Power BI uygulaması başlatılmadı;
eğitim ve Power BI araştırmacının manuel işidir. 2025 final kapalı.

## Kaynak kimlikleri

Klasörler `outputs/reports/dataset/` altındadır; SHA sütunu readback dosyasıdır.

| Kayıt | Klasör | SHA256 |
|---|---|---|
| Uydu girdisi ve hedef adayları | `monthly_ndmi_components_v1/20261209T001622Z_2e716caf` | `48d23d4b1c3759c852ba2f3122260a51acce4cf5836306493c7937f45eea80d8` |
| Bağımsız uydu parça denetimi | `monthly_ndmi_components_audit_v1/20261209T001819Z_ac7d6028` | `69747e02bea86c18f50913837d4b6f701765b76aba4c8d7713d8acc65afb10d8` |
| Hava ve statik adaylar | `monthly_ndmi_environment_v1/20261209T002123Z_bc6d1294` | `44d267e4379fc96856607d987bcddeb9f9bfa16ae59486ed1f6bbb3fa5e1cd77` |
| Bağımsız hava/statik ve ayrım sayımı | `monthly_ndmi_environment_audit_v1/20261209T002425Z_1c0cb288` | `a36f16bab1e3a96ed1c06c1b14c14319881aa760bb3e71f2cf25493da03cb5df` |

Hazırlık sözleşmesi SHA
`6f095c70f251bf43c7d9bd6b38488608bb9f77f412e3aaed0ee97c237ee65ca6`.
Çıktılar elle değiştirilmedi; eski araştırma/ürün kaynakları korunuyor.

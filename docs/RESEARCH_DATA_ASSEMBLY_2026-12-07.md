# Birleşik araştırma verisi ve teslim yolu — 7 Aralık 2026

## Tamamlanan iş ve dosyayı açma

Araştırmacı, üyelik/kota arası sonrasında veri hazırlığını hızlandırma ve
doğru birleştirmeyle ilerleme talimatı verdi. Mevcut deneysel S/U yönü
korundu; bu yön tekrar seçilmesi gereken yeni bir karar yapılmadı. Nihai
etiketli birleştirmenin rapora bağlı onay koşulu değiştirilmedi.

**Mevcut 2018–2022 deneysel kohort için tek araştırma inceleme tablosu
hazırlandı ve ayrı denetlendi.** Eski özellikler, kaynak/kalite bilgileri
ve dokuz adaylık ayarı ortak hücre–gün anahtarında birleştirildi. Yeni
özellik, yangın etiketi, örnekleme ağırlığı veya model skoru üretilmedi.
Bu, 2018–2023 tam panelinin nihai etiketli birleştirmesi değildir.

Yerel kök:
`outputs/reports/dataset/research_assembly_review_v1/20261207T171802Z_ddc70e99/`.

- `BASLA.html`: dosyalara ve mevcut 44.082 satırlık inceleme ekranına giriş.
- `research_review.parquet`: 5.615.809 bayt; türleri ve tam hassasiyeti korur.
- `research_review.csv`: 75.089.074 bayt; aynı tablonun düz metin karşılığı.
- `schema.json`: 27 özellik, diğer sütunlar, birimler ve dokuz S önerisi.
- Beş `*_review.json`: ayrı parça kontrolleri; `assembly_review.json`: kapsam/kapı sonucu.

Bu başlangıç sayfası yerel proje konumuna bağlıdır; yeni taşınabilir ZIP
iddiası yok. Mevcut filtreli ekran değiştirilmedi. Beş bağlantı otomatik
dosya kontrolüyle doğrulandı; yeni gerçek tarayıcı görsel kontrolü yapılmadı.
Araştırmacıya rutin sayım/filtre testi görevi verilmedi.

## Sayılar ve anlamları

| Ölçü | Bugünkü birleşik inceleme kapsamı |
|---|---:|
| Tekil hücre–gün | 44.082 |
| Farklı hücre | 822 |
| Özellik | 27 |
| Anahtar/özellik/kalite/kaynak/üyelik toplam sütunu | 106 |
| 27 özelliği tam satır | 41.358 |
| En az bir özelliği eksik satır | 2.724 |
| Meteorolojide en az bir eksik bulunan satır | 1.374 |
| Bitki örtüsünde en az bir eksik bulunan satır | 1.380 |
| Arazi/örtü özelliklerinde eksik satır | 0 |
| İki eksiklik ailesinde ortak satır | 30 |
| Gerçek hedef / kabul edilmiş L atanmış satır | 0 / 0 |
| Günlük gözlemi unknown olan satır | 44.082 |
| Negatif etiket izni verilen satır | 0 |

Örnek: bir günün sıcaklık, yağış ve NDVI değerleri ile hangi dokuz ayarda
aday önerisi sayıldığı artık aynı satırda görülebilir. Aday önerisi gerçek
Y=1, öneri bulunmaması Y=0 yapılmadı. Eksik bir NDVI yerine sıfır yazılmadı.
106 sütunun tamamı model girdisi değildir; kaynak/kalite/hedef metadatası
girdiye karıştırılmamalı. Veri bütün 2.889 hücre için tam nüfus paneli
veya temsili örneklem değildir. Dokuz ayardan biri sonuçlara göre seçilmedi.

## Bugünkü kontrol kapsamı

1. Eski paketin içerik/üyelik/zaman ve ZIP denetimi yeniden çalıştırıldı;
   44.082 anahtar/27 alan/dokuz bayrak korunuyor. Tarihsel makbuzlar değişmedi.
2. Kohort özelliklerinin bağlı olduğu **3.670 dosyada 8.053.045.148 bayt**
   güncel SHA-256 kontrolünden geçti; 60 ay makbuzu da eşleşti. Son koşu
   65,187 saniye. Bu, ham NASA/meteoroloji üretiminin yeniden yapılması veya
   tam 2018–2023 beş parça kabulü değildir. Dosya kimlikleri kontrol edildi.
3. Birleştiricide anahtar tekilliği/eşleşmesi, satır sırası, sütun çakışması,
   27 alan eksiklikleri, statik alanın hücre içinde sabitliği ve altı kaynak
   zamanının kayıtlı kesime uyumu kontrol edildi. Gerçek tarihsel yayın/
   erişim saati doğrulanmış sayılmadı.
4. Ayrı okuyucu birleşim yardımcısını çağırmadan her kaynak sütununu geri
   karşılaştırdı: tekrar eden anahtarlar dahil 110 sütun kontrolü. CSV ve
   Parquet bütün sütunlarda birebir geri okundu. Çıktı/girdi hash'leri ve
   beş parça makbuzu eşleşti. Nihai birleştirme kapısının kapalı kaldığı
   ayrıca doğrulandı; gerçek onay makbuzu oluşturulmadı.
5. Altı yeni birleştirme davranışı, üç katalog koruması ve mevcut aktarım/
   final kapısı kontrolleriyle **26 ilgili test** geçti. Yeni kodlarda Ruff
   geçti. Eski 40 veya 33 test bu sayıya eklenmedi.
6. Önceki 198 dosyalık yerel araştırma tesliminin dizin/manifest ve ZIP
   bayt kontrolü yeniden geçti. Eski model/arayüz paketi yeniden üretilmedi.

Bağlı dosya denetleyicisinin ilk koşusunda aynı 8 GB eşleşti; üyelik
ifadesinin biçim uyarısı düzeltilmeden önceki kod anlık görüntüsü kendi
ilk çıktı klasöründe korundu. Son kodla denetim yeniden koşuldu; yukarıdaki
makbuz son koşudur. Eski kabul edilmiş JSON/CSV/arşiv elle düzeltilmedi.

## Model aşamasına teknik devir

Mevcut dokuz tam-alan meteoroloji kurallı XGBoost modelinin dosya hash'leri
ve **15 özellik sırası** tek tek doğrulandı. Model yüklenmedi, yeni fit
veya tahmin yapılmadı; 2018–2021 öğrenme rolü değiştirilmedi. Yeni birleşik
tablonun bu 15 alanı sağladığı ve QA/S/target sütunlarını içermediği kaydedildi.

| Yıl | Kohort satırı | 15 alanı sonlu | Sonlu 15 alan + mevcut tam-alan meteoroloji kuralı |
|---|---:|---:|---:|
| 2018 | 6.620 | 6.324 | 5.167 |
| 2019 | 7.964 | 7.416 | 6.194 |
| 2020 | 9.806 | 9.039 | 7.373 |
| 2021 | 13.119 | 12.597 | 10.790 |
| 2022 | 6.573 | 5.982 | 4.841 |
| Toplam | 44.082 | 41.358 | 34.365 |

Bunlar teknik girdi desteği sayılarıdır; yeni eğitim izni, güvenilir etiket
veya 34.365 gerçek yangın/negatif örnek demek değildir. Satırlar tablodan
silinmedi. Böylece sonraki yazılım/model çalışması sütun sırasını yeniden
keşfetmeden sabit veri ve model kimliğine bağlanabilir.

## Dört hücrelik uydu genişletmesinin ayrı sonucu

Son hazırlanan dört il/2022/30–60 gün önerisi, araştırmacının 7 Aralık
hızlandırıp devam etme talimatıyla ayrı yürütme kaydına bağlandı. Açık A
harfi yanıtı uydurulmadı; öneri dosyası değiştirilmedi. 900 saniye/256 MiB/
2.048 istek/40 sahne sınırları korundu; GCP/ücretli işlem yok.

Antalya ve İzmir'de toplam dört pencere özeti tamamlandı. Bu kesitte en
büyük mutlak NDVI farkı 0,0000660353, NDMI farkı 0,0000430749. Bağımsız
alan/piksel medyanı/skaler özet geri hesabı geçti; bu yöntem eşdeğerliği
veya yangın başarımı değildir. Mersin'de `LC08_L2SP_176034_20220609_02_T1`
NIR bandı yanıtı 12.351 bayt HTML içeriği olduğu için raster açılamadı.
Yanıt HTTP 206 dönmüş olsa da görüntü kabul edilmedi. Kayıtlı yanıtın
imzalı sorgu deseni kontrolü olumsuz; ham HTML sohbet/günlüğe yazdırılmadı.
Bu bulgu, HTML'nin sağlayıcıda mı yoksa aktarım yolunda mı oluştuğunu
kanıtlamaz. Eksik sahne atılıp tam pencere üretilmedi. Muğla'ya geçilmedi.

Koşu 125,654204 saniyede durdu; sayaç 21.960.582 HTTP gövde baytı ve 467
deneme. Aracı süreç günlüğü 463 isteği kapsıyor; ilk dört katalog isteğinin
1.782.849 gövde baytı sayaç farkından çıkarılıyor, ayrı tam başlangıç
istek günlüğü yok. Bu fark bağımsız ağ paket ölçümü diye sunulmaz. Dört il
provası tamamlanmadı. Bu yeni sonuçlar 44.082 satırlık tabloya eklenmedi;
tüm 2024 üretimi veya bitki örtüsü eşdeğerliği kabul edilmedi.

## Teslim için kalan gerçek işler

7 Aralık'tan tahmini 1 Ocak 2027'ye **25 takvim günü** var. İki haftalık
arada yeni üretim yapılmış gibi bir ilerleme yazılmadı. Hızlandırma;
mevcut veriyi yeniden toplamak veya küçük modelleri gerekçesiz çoğaltmak
yerine aşağıdaki somut çıktılara dayanır:

1. **Deneysel çalışma verisini ve teknik devri sabitlemek:** bu devamda
   birleşik inceleme dosyası, ayrı denetim ve dokuz modelin şema bağlantısı
   tamamlandı. Deneysel S/U yönünü tekrar seçtirmeye gerek yok.
2. **Mevcut deney/model/arayüzü teslim akışına bağlamak:** önceki sonuçlar
   korunarak veri/model/sunum aynı sürüme bağlanır; yeniden eğitim gerekli
   ise sorusu ve protokolü belli ayrı deney olur. Geçmiş skorlar yeni
   başarı diye sunulmaz. Kullanıcı teknik test kapısı konmaz.
3. **Son iddia–kanıt ve teslim kontrolü:** hazır rapor/arayüz okul teslim
   biçimine uyarlanır; veri/deney/sınırlama kayıtları eşleştirilir. Yeni
   araştırma yönleri teslim dosyasıyla karıştırılmaz. Takvim tek başına
   bilimsel hedefin kabulü veya yetişme garantisi değildir.

Gerçek 24 saatlik yeni orman/çalılık yangınına olay/konum/örtü, PU seçimi/
gürültüsü ve uygun değerlendirme dayanağı açık. Ayrıca aynı 15 alanla
2024 karşılaştırması için bitki örtüsü girdisi tamam değil. Bugünkü tablo
bu sorunları çözmüş gibi sunulamaz. Ana araştırma sorusu ve 2025 kapısı
korunuyor; tamamlanmış teslim temeli koşullu sıralama araştırmasıdır.

Beş parça incelemesinde üç özellik ailesinin teknik kontrolü bu kohort
için geçti; gözlem unknown ve gerçek hedef boş. Bu yüzden
`all_parts_final_review_passed` veya `scientific_protocol_status=accepted`
yazılmadı. Nihai 0/1 etiketli 2018–2023 birleşimi çalıştırılmadı. Genel
hızlandırma talimatı bu rapordaki açık bilimsel koşulları onaylamış sayılmadı.

## Makbuz kimlikleri

Klasörler `outputs/reports/dataset/` altında; hash ilgili `readback.json`:

| İş | Klasör | SHA-256 |
|---|---|---|
| Güncel bağlı dosya denetimi | `research_input_chain_refresh_v1/20261207T171557Z_aa0007c6` | `dbffeb163ad2aad5d5c83c6ae61b0ff0050c86536b36a655e95c67e6cd11411c` |
| Birleşik inceleme tablosu | `research_assembly_review_v1/20261207T171802Z_ddc70e99` | `0e4cb3c9c767faf05599fd0ec20f9ea1eb06cc4809f9bcf409694704f0bf723b` |
| Ayrı tablo denetimi | `research_assembly_audit_v1/20261207T172107Z_2925af0f` | `8a61125b66495325ae375fc4b47aa17db2a51863945969a7e125bc9a8481341e` |
| Eksik dört-il provası | `landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00` | `02ddb86f4748714fecda33d394d664abb42cc1b8a5c9ceeb609bf9b1cace1027` |
| Model şema devri | `research_model_handoff_v1/20261207T172704Z_effec3df` | `4ddefe8d8edbe4c7c1fcc7a6355665c6b3c33e1e6effcbe88bf364e1290cb909` |
| Kısmi uydu denetimi | `landsat_spatial_partial_audit_v1/20261207T172354Z_f14d6c56` | `e1df91269a012f3e7d6a89e1ff5ad23efe0e2ee32e37c3fef4655f36f684dd98` |

Model devir klasörü `research_model_handoff_v1/20261207T172704Z_effec3df`;
15 alan sırası ve dokuz modelin tam hash'leri makbuzunda. Ayrı kısmi uydu
denetimi `landsat_spatial_partial_audit_v1/20261207T172354Z_f14d6c56` içinde.
Yeni araştırma tabloları, modeller veya ham yanıt parçaları Git'e gönderilmez.
Parquet SHA `b8f389c97f8cd3c7bbd7d90cd33d08e12d989ea29916f8316277909ec99db694`;
CSV SHA `dbeaa34dc6e9ff45eb04886fd46f7444562edd7405226b38eb40e32919c4da17`.

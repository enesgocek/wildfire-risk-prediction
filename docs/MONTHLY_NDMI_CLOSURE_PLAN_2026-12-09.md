# Aylık model veri setinin kalan kapanış işleri

9 Aralık 2026. Araştırmacı önerilen yeni yıl ayrımını seçti: 2018–2021
öğrenme, 2022 ayar karşılaştırması, 2023 ayrı değerlendirme. Bu yalnız yeni
aylık NDMI araştırmasına aittir; eski yangın araştırmasının yılları ve
kapalı 2025 final testi değişmedi. Karar nihai birleştirme/eğitim izni değil.
`configs/monthly_ndmi_split_direction_v1.json` karar kaydıdır. Hash bağlı
önceki hazırlık sözleşmesi ve veri parçaları değiştirilmedi.

**9 Aralık teslim güncellemesi:** dört iş paketi de tamamlandı. Açık son
rapor onayı alındı, birleşim/bağımsız geri okuma ve ZIP denetimi geçti.
Kullanıcının manuel eğitimine hazır veri teslim edildi.
[Sonuç ve dosyalar](MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md).
Aşağıdaki plan/ara durumlar kendi gerçekleşme anlarının kaydıdır.

**9 Aralık aynı gün ilerleme:** 0,80 ana kalite/tam hava ve 0,50/0,95
yardımcı seçiminden sonra aşağıdaki 1 ve 2 tamamlandı. Son rapor
`MNDMI-20261209T004857Z_b761c843`; gerçek onay yok. Şimdi 3'te açık
karar bekleniyor, ardından 4 yürütülecek.
[Son kontrol ve birleştirme kapsamı](MONTHLY_NDMI_FINAL_REVIEW_2026-12-09.md).

## Hazır olanlar

Geçmiş uydu, gelecek indeks adayı ve hava parçaları ayrı ayrı 1.011.150
satır; statik bağlam 2.889 hücre. Kaynaklar ve bağımsız denetim sonuçları
[parça raporunda](MONTHLY_NDMI_COMPONENTS_2026-12-09.md) kayıtlıdır. Bunlar
aynı hücre/tarihin ayrı parçaları; üç milyon bağımsız örnek sayılmaz.
Veri toplamanın ana kısmı tamam; yeni 2024 uydu serisi seçilen yolun
ön koşulu değil. 2023 değerleri teknik veri/kalite kontrolünde görüldü;
bu yıl önceden açılmamış test diye sunulmayacak.

## Kalan dört iş paketi ve bitiş koşulları

1. **Yıl ayrımı ve kalite kurallarını uygulamaya hazırlamak.** Seçilen yıl
   rollerini açık protokole aktarmak; gelecek hedefi sonraki role taşan
   kayıtları ayırmak; eksik veri, destek alanı ve oran aşımı için gerekçeli
   kalite kuralını/sayımını netleştirmek. Eksikler sıfır yapılmayacak,
   ham kayıtlar silinmeyecek. Çıkış: her role kaç kullanılabilir aday
   kaldığı ve neden ayrıldığı belli, sınanmış kurallar.
2. **Birleştirme öncesi güncel son kontrolü tamamlamak.** Uydu girdisi,
   hava, arazi, hedef ve kalite parçalarının mevcut dosya kimliklerini,
   sütunlarını, anahtarlarını, boşlarını, zaman sınırlarını ve protokol
   uygunluğunu birlikte denetlemek. Yeni yönteme uygun birleştirme
   korumasını test etmek; eski kapıya yanlış split adı vererek geçmemek.
   Çıkış: kimliği/hash'i belirli son kontrol raporu ve incelenebilir örnek.
3. **Son kontrol raporu için araştırmacının açık birleştirme onayını almak.**
   Hangi parçaların hangi kurallarla birleşeceği, sayımlar ve sınırlamalar
   sohbette anlaşılır biçimde sunulur. Onay yalnız o rapor kimliğine
   bağlanır. Genel devam veya yıl tercihi bu onay sayılmaz.
4. **Onaylanan parçaları birleştirip eğitim paketini doğrulamak.** Onay
   koruması ve güncel dosya doğrulamasıyla veri dosyalarını üretmek;
   ardından bağımsız geri okumada satır/sütun, hedef, rol ve eksiklik
   sayılarını karşılaştırmak. Veri sözlüğü, sürüm bilgisi, dosyalar ve
   kullanıcıya manuel eğitimi başlatma yönergesi birlikte hazırlanır.
   Bu iş paketi model eğitimi/puanlama içermez.

Bu dört iş paketi yüzlerce yeni veri toplama aşaması değildir; alt
kontroller kapanış paketlerinin içinde izlenecek. Yeni somut hata çıkarsa
ilgili pakette çözülür; sırf daha fazla kontrol yapılabilir diye kapsam
sürekli büyütülmez. Bu ilk plan kaydı tek başına paketleri tamamlamadı;
aynı gün gerçekleşen tamamlanma yukarıdaki ayrı raporla belgelendi.

## Ne zaman "hazır" denebilir?

Dördüncü paketin bağımsız geri okuması geçtiğinde, **yeni aylık bitki örtüsü
modelinin geriye dönük araştırma eğitim/değerlendirme veri seti hazır**
denebilir. Bu, bütün kayıtların eksiksiz olması veya modelin başarılı
olduğunun peşinen bilinmesi değildir. Dosyalarda korunmuş eksiklikler ve
hangi kayıtların eğitim/ölçümde kullanılabildiği açık olmalıdır.

Bu kapanış; günlük canlı hava tehlikesi katmanının sayısal erişimini,
gerçek tahmin ufkunu veya canlı uydu girdi uyumunu tamamlamış sayılmaz.
Bunlar ürünün ayrıca doğrulanacak parçalarıdır. Web ürünü ve Power BI,
eğitim veri seti teslimiyle karıştırılmayacak; model eğitimi araştırmacının
manuel yürüttüğü sonraki aşamadır. Bitiriş saati henüz ölçülmüş değildir;
takvim garantisi veya yüzde ilerleme uydurulmaz.

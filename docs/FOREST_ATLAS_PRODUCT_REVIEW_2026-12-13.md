# Orman Atlası için teslim önerisi

13 Aralık 2026. Bu bir yöntem ve kapsam önerisidir. Kayıtlı proje başlığı,
model, ürün ayarları ve veri kabul koşulları değiştirilmedi.

## Üç ayrı soru

| Kullanıcının sorusu | Dayanak | Bu teslimde önerilen karşılık |
|---|---|---|
| Önümüzdeki 24 saatte burada yeni bir orman yangını başlayacak mı? | Zamanı, yeri ve kapsama düzeyi bilinen yeni olay kayıtları | Araştırma sorusu olarak korunur. Günlük olasılık veya olay sınıfı yayımlanmaz. |
| Hangi gün hava koşulları yangın açısından daha tehlikeli? | Günlük tahminle hesaplanan yangın hava indeksi (FWI) | Kaynak ve gün doğrulanırsa altı sınıflı takvim. Belirsizlikte gri. |
| Bitki örtüsünün nem göstergesi hangi yönde değişebilir? | Geçmiş hava, uydu, arazi ve takvimle eğitilmiş XGBoost | Yeterli gözlem olan hücrelerde ayrı 30 günlük NDMI tahmini, dönemi ve veri yaşı. |

## İlk hedefin sınırı

Yangın nedenlerinin tek tek bilinmesi, bütün nedenleri kapsayan bir
oluşum modelinin ön koşulu değildir. Ölçülmesi gereken sonuç, seçilen
yerde ve sürede yeni bir başlangıç olup olmadığıdır. Bir yangının
devamındaki sıcak noktalar yeni başlangıçlarla karışabilir. Geçişler
arasında sona eren yangınlar, bulut ve yoğun duman nedeniyle uydu bazı
olayları kaçırabilir. [NASA FIRMS gözlem sınırları](https://firms.modaps.eosdis.nasa.gov/alerts/notes.php).

Türkiye'de [OGM Karar Destek Sistemi](https://www.ogm.gov.tr/sanliurfaobm/haberler/orman-yanginlari-ile-mucadelede-yapay-zeka-donemi-yangin-karar-destek-sistemi)
yangın çıkma ihtimalini görevleri arasında sayıyor. Kurumun açıklaması
yerel model için bir doğruluk ölçümü sunmuyor. Taranan açık kaynaklarda
dört ilde 5 km ve 24 saat için eksiksiz, bağımsız başlangıç kaydı ve
gözlem kapsamı birlikte doğrulanamadı. [Mersin arşivinde](MERSIN_OPEN_INCIDENT_ARCHIVE_2026-11-08.md)
2018–2023 döneminde 506 coğrafi kayıt ile il istatistiklerindeki
518 olayın bire bir eşleşmesi gösterilemedi. [Mesogeos incelemesi](MESOGEOS_CANDIDATE_REVIEW_2026-11-25.md)
de yeni başlangıçların bağımsız doğrulamasını sağlamadı.

| Çalışma | Ölçülen olay | Bu projeye etkisi |
|---|---|---|
| [Kondylatos vd., 2022](https://doi.org/10.1029/2022GL099368) | EFFIS'teki 30 hektardan büyük yanmış alanlar ve MODIS ile belirlenen başlangıç günü | Büyük olaylara odaklanmak uygulanabilir. Küçük yangınları da kapsayan yerel başarı çıkarılamaz. |
| [A Global Probability-Of-Fire Forecast](https://doi.org/10.1029/2023GL107929) | Yaklaşık 9 km ölçekte günlük MODIS aktif yangın gözlemleriyle değerlendirme | Gelecekte uydunun görebileceği yangın etkinliği ayrı bir araştırma hedefi olabilir. |
| [Dört ilde 2022 denememiz](NONLINEAR_RANK_RESULTS_2026-11-23.md) | Aynı hücre ve ayda bir ila üç gün aralıklı aday ve belirsiz günlerin sıralanması | Dokuz ayarda yardımcı çift AUC 0,517–0,570 oldu. Bu ölçekte 0,50 rastgele sıralama düzeyidir. Gerçek tutuşma doğruluğu ölçülmedi. |

Yardımcı modeller [Mersin Haziran 2022 karşılaştırmasında](FWI_REFERENCE_RESULTS_2026-11-23.md)
yedi kaynak gününden türetilmiş 196 çiftte önceki gün FWI'sine karşı
belirgin üstünlük göstermedi. Bu deneyde bugünkü aylık model sınanmadı.

## Ürün ve teslim

[MGM MEUS](https://www.mgm.gov.tr/arastirma/dogal-afetler.aspx?s=ormanyangin)
meteorolojik erken uyarıya, [Météo-France](https://meteofrance.com/actualites/la-meteo-des-forets-sinformer-sur-le-danger-de-feux)
günlük tehlikenin vatandaşlara aktarılmasına örnek sunuyor.
[EFFIS'in ECMWF katmanı](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
yaklaşık 8 km çözünürlükte altı sınıf sağlıyor. [FWI](https://natural-resources.canada.ca/forests-forestry/wildland-fires/fire-weather)
olası yangın şiddetine ilişkin bir göstergedir. Kaynak çözünürlüğü
rotanın her noktasındaki koşulları vermez.

1. Günlük sınıf için tahminin üretim zamanını, geçerli olduğu günü ve
   güncelliğini doğrula. [28 nokta-gün denetiminde](FOREST_ATLAS_SOURCE_VERIFICATION_2026-12-10.md)
   sayılar alındı, zaman bilgisi eksik kaldı. Çözülemezse canlı hava ve
   açıkça işaretlenmiş örnek takvim ayrı sunulur. Eski sınıflar bugüne taşınmaz.
2. Konum ve gün seçimi ile sıcaklık, nem, yağış ve rüzgâr karşılaştırmasını
   önceliklendir. Yürüyüş kullanımında bölgesel meteorolojik tehlike ile
   resmî erişim kararları ayrı belirtilir. [Geçmiş Muğla kararı](https://www.mugla.gov.tr/orman-yanginlarinin-onlenmesi-hakkinda-genel-emir-20241)
   bu ayrımı örnekler. Güncel izin durumu bu kayıttan çıkarılamaz.
3. [NDMI](https://www.usgs.gov/landsat-missions/normalized-difference-moisture-index)
   bitki örtüsünün su içeriğiyle ilişkili bir uydu indeksidir.
   [2023 değerlendirmesinde](MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md)
   ortalama mutlak hatadaki %27,44 azalma, geçmiş 30 günlük indeksin
   sabit kalacağı varsayımıyla karşılaştırıldı. Günlük sınıfa katkısı
   ölçülmedi. [8 Aralık kontrolü](FOREST_ATLAS_NDMI_DEC08_2026-12-13.md)
   bu yüzden takvimden bağımsız ilerler.
4. Danışmanla başlık ve teslim iddiasını netleştir. İlk hedefe ileride
   dönüldüğünde tahmin öncesi bilinen girdiler, kayıt kapsamı ve başlangıç
   zamanı doğrulansın. Ayrı tarihlerde FWI tek başına ve bitki bilgisiyle
   birlikte karşılaştırılsın. Gerçek olay dayanağı oluştuğunda ana ölçüt
   ortalama kesinlik (AP), ek ölçüler kaçırılan olay ve yanlış alarm sayısı olsun.

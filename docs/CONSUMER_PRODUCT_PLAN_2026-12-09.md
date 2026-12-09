# Son kullanıcı ürünü ve ilk iki aşamanın çalışma planı

9 Aralık 2026. Araştırmacının son açıklamasıyla web ürününün amacı tekrar
netleştirildi: konum ve gelecek gün için kullanılabilir bir karar bağlamı
sunmak. Geçmiş verilerin incelenmesi Power BI'ın görevidir. Bu belge bir
ekranın son tasarımı veya kaynakların üretime kabulü değildir.

## Önerilen temel kullanım

Kullanıcı orman çevresinde gitmeyi düşündüğü yeri seçer, desteklenen günleri
karşılaştırır ve seçtiği gündeki yangına elverişli hava koşullarını anlar.
Uygun kanıt bulunduğunda ayrı bitki örtüsü bağlamı da sunulur. Örnek ürün
ifadesi: “Seçtiğiniz gün hava kaynaklı yangın tehlikesi yüksek.” Bu cümle
bir kullanım örneğidir; gerçek konum/gün uyarısı üretilmiş değildir.

Önceki harita ana ekran tercihi korunur. Günlük kartlar ve harita
birbirini tamamlayabilir: harita “neresi”, takvim
“hangi gün” sorusunu yanıtlar. Yer seçme, gün karşılaştırma ve kısa açıklama
ilk öneridir. Ürün adı, ekran düzeni, içerik ve ayrıntı seviyesini araştırmacı
3. aşamada belirleyecektir; şimdi web kodu veya yeni bir veri tarayıcısı
yapılmaz. Bildirim/rota/kişisel hesap gibi ek özellikler ilk teslimin
zorunlu parçası olarak eklenmez.

## Nesnel sınırlar ve yapay zekânın gerçek rolü

- Günlük tehlike, resmî hava tahmininden türetilmiş FWI katmanıdır.
  [EFFIS yöntem kaynağı](https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast)
  yaklaşık 8 km ECMWF kaynağı, 1–9 gün ve altı sınıf tanımlar. Gerçek
  erişilebilir günler ayrıca her cevapta doğrulanır; kaynak ilanı servis
  kullanılabilirlik garantisi değildir.
- Kendi XGBoost modelimiz gelecek dönem NDMI özetini öğrenmiştir. Bu
  günlük yangın sınıflandırıcısı veya gerçek yakıt su yüzdesi modeli
  değildir. Günlük sınıfı kendi yapay zekâmız üretiyormuş gibi sunmayız.
- Aylık indeks değişimini günlük FWI'ye keyfî ağırlıkla eklemeyiz. Bitki
  örtüsü, arazi ve insan–orman teması uygun tarih/alan kanıtıyla ayrı
  bağlam olabilir; tek başına günlük tehlikeyi yükseltip düşürmez.
- Düşük sınıf “yangın çıkmaz”, yüksek sınıf “kesin çıkar” değildir. Ürün
  gezi için güvenlik garantisi veya giriş/ateş yakma izni vermez.
- Bir haftanın ortalama sınıfı veya “bu hafta yangın olasılığı” hesaplanmaz.
  Günlerin hepsi doğrulanmışsa en yüksek günlük sınıf ve gün dağılımı
  özetlenebilir; eksik günler varken bütün hafta düşük ilan edilmez.
- 5 km AI hücresi ve yaklaşık 8 km hava katmanı aynı destek değildir.
  Seçilen kesin koordinat, ev/parsel ölçeğinde doğruluk kanıtı sayılmaz.

Özgünlük adayı; gün seçimi, günlük tehlike, ayrı öğrenilmiş bitki örtüsü
eğilimi ve veri belirsizliğini tek kullanışlı akışta buluşturmaktır. Bunun
literatürde ilk olduğu veya yangın tahmininde doğrulanmış yeni başarı
sağladığı henüz gösterilmemiştir. Sadece başka bir haritayı tekrar sunmak
da kendi başına yapay zekâ katkısı sayılmaz. Modelin araştırma sonucu ile
ürünün kullanıcıya sunduğu işlev ayrı açıklanacaktır.

## 1. aşama — güncel kaynak ve kullanım koşulları

Tamamlananlar: günlük sayısal erişim örneği, iki CDS dosyası, tek konumda
güncel uydu hazırlığı, sınırlı aylık model deneyi ve altı sınıf kararı.
Açık kalanlar: günlük üretim/geçerli saat ve gün anlamı; kaynağın güncellik
kanıtı; aylık yerel yöntemin genel uyumu. Aynı boş metadata istekleri
tekrarlanmaz; yeni resmî kanıt yolu varsa sınırlı kontrol yapılır.

Kaynak güncelliği doğrulanmazsa gri durum korunur. Veri azlığı ve üretim
saati belirsizliği birbirinden ayrılır. Eski araştırma verisi ve eğitilmiş
model yeniden oluşturulmaz. Tek Muğla deneyinin yetkisi bütün konumlarda
aylık tahmine genişletilmez; yeni kullanım kabulü ayrıca değerlendirilir.

## 2. aşama — konum ve tarih için sonuç hazırlayan servis mantığı

Webden bağımsız Python katmanı hazırlanacaktır. Seçilen nokta korunur;
çalışma alanında olup olmadığı denetlenir. Aylık model için uygun hücre
ayrıca bulunur; kapsam dışı yer en yakın şehre taşınmaz. Hücre sınırında
birden çok aday varsa bu belirsizlik korunur.

Her günün kaynak cevabı aynı koordinat, istenen gün ve veri kanıtıyla
eşleşmelidir. Farklı şehirden/komşu noktadan eski cevap yeniden kullanılmaz.
Günlük kaynak tarihi ve alma saati saklanır; bilinmeyen üretim saati ve
saat dilimi uydurulmaz. Kamuya gösterilecek cevap ham eğitim satırları,
model puan tabloları ve araştırma tanılarını içermeyecektir.

Bu katmanın çevrimdışı/sentetik testi üretime hazır servis, gerçek yeni
tahmin veya tamamlanmış 1. aşama olarak sunulmaz. Kaynak kabulü sağlanmadan
canlı tehlike sınıfı açılmaz; web geliştirmesine 3. aşamada geçilir.

## Bu devamda gerçekten yapılanlar

`forest_planner.py` konum ve günlük cevap mantığı yazıldı; web/HTTP ekranı
kurulmadı. Tutulan 2.889 hücrenin her birinde bir iç temsil noktası
doğru hücreye eşleşti. Bu geometri testi, hücrelerin tamamında tahmin
doğruluğu veya bütün il alanlarının kapsanması değildir. Yedi gerçek
kaynak/kapsam senaryosunda dört ilin örnekleri, Muğla'da yedi gün, uzak
tarih, komşu nokta ve kapsam dışı İstanbul kontrol edildi.

Teknik durum: 24 yeni planlayıcı testi, üç bayt sınırı testi ve mevcut
kaynak/gösterim kontrolleriyle **55 test geçti**. Kayıtlı kaynaklar hâlâ
güncellik/gün anlamı kanıtı taşımadığı için sayısal olan günler gri,
uzak/eksik günler veri yok kaldı. Varsayılan dokuz günlük sorgu sınırı
kanıtlanmış erişim ufku yapılmadı. Tamamen doğrulanmış günlerin dönem
özeti bir yangın olasılığına dönüştürülmedi. Sentetik testteki örnek
kabul bayrakları gerçek veri kabulü sayılmadı.

Güncellik kanıtı zamanla sınırsız geçerli sayılmıyor: gelecekte güvenilir
adaptör bir geçerlilik sonu sağlayamazsa veya kanıt sona ermişse renkli
sınıf açılmıyor. Bu kod kendi başına bir kaynak kabul protokolü değildir;
bilinmeyen güncelliği doğru bildirmek için yazılmış altyapıdır.

1. aşamada, servisin gerçekten ilan ettiği GML biçimi ve uygulama
kodundaki yeni WMTS yolu denendi. 506 bayt GML yalnız katman adı ve
koordinat verdi. WMTS büyük gövdesinde duruldu; toplam 2.097.658 bayt
okundu, 2.097.152 sınırı son okumada **506 bayt aşıldı**. Hata kaydı
değiştirilmedi; üretici kod snapshot'ı hash ile korundu. Kalan bayttan
fazlasını okumayan düzeltme üç çevrimdışı testten geçti. Aynı istekler
yeniden yapılmadı. WMTS içeriği tamamlanmış veya kaynak zamanını
çözmüş sayılmaz; üretim saati bu denemede de doğrulanamadı.

Son konum/gün denetimi:
`outputs/reports/dataset/forest_planner_audit_v1/20261209T165622Z_c17b17ad`.
Yeni kaynak denemesi:
`outputs/reports/dataset/fire_weather_time_formats_v1/20261209T165349Z_3cd8611e`.
Küçük güncel iz kaydı `configs/forest_planner_readiness_v1.json`.

**Aşama durumu:** 1. aşamada üretici zamanı ve gün anlamı açık; 2. aşamada
çevrimdışı sonuç mantığı tamam, canlı kaynak adaptörü/kabulü açık;
3. aşama web uygulaması henüz başlamadı. Yeni model eğitimi/tahmini,
nihai veri birleştirme, 2025 verisi veya Power BI düzenlemesi yapılmadı.

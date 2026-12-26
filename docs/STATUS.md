# Proje durum raporu — 26 Aralık 2026

Bu rapor, en son paylaşılan çalışma çıktısını ve kayıtlı yerel denetimleri
ayrı belirtir. Canlı VM/API sorgusu yerine geçmez.

## Güncel aşama

**26 Aralık, Power BI hazırlığı.** 2023 NDMI karşılaştırması, veri
kapsamı ve FIRMS işaretleri için üç içe aktarım dosyası hazırlandı
ve kaynakla karşılaştırıldı. Power BI Desktop'ta sayfaları
araştırmacı kuracak. [Kurulum ve kontrol değerleri](POWER_BI_RAPOR_KURULUMU_2026-12-26.md).

**26 Aralık, Atlas web teslimi.** İlk ekranda yangın endeksi ve
aylık tahmin öne alındı. Güncel EFFIS sorgusu ile tarihsel renkli
takvime ayrı düğmeler var. Modelin hedef dönemi ve NDMI değişimi
görünür. SHAP ve geçmiş dağılım ayrıntıları açılır bölümde.
Güncel örnek kalmadığında kart tarihli örnekleri açabiliyor.

**26 Aralık, canlı EFFIS güncellik denetimi.** Dört örnek konumda
26 Aralık–1 Ocak haftasının 28 FWI değeri okundu. WMS ve WMTS
yanıtlarında değere bağlı çalıştırma ve yayın zamanı bulunmadı.
Canlı takvim sayıları gösteriyor. Doğrulanmış renkli gün sayısı sıfır.
[Kaynak ve ölçümler](ATLAS_EFFIS_2026-12-18.md#26-aralık-canlı-güncellik-denetimi).

**26 Aralık, Atlas yaz haftası.** Yangın tehlikesi takvimi ile aylık
NDMI tahmini ilk ekrana taşındı. Tarihsel Copernicus CEMS kaydından
9–15 Haziran 2022 için dört örnek noktanın 28 FWI değeri alındı.
Sınıflar EFFIS eşiklerinden hesaplandı. Canlı takvimde renk verilmesi
doğrulanmış konum, geçerli gün ve kaynak zamanına bağlı.
Çevrimdışı sunum aynı tarihsel hafta ile açılır.

**26 Aralık, Atlas dağıtım kontrolü.** GitHub Windows çalıştırmasında
iki eski bulut testi hata verdi. Geçici klasör ve saat koşulları
düzenlendi. İlgili testler ile Atlas dağıtım kontrollerinin 39'u
yerelde geçti. [Denetim kapsamı](../Diary/26-12-2026.md).
GitHub Pages henüz etkinleştirilmedi.

**24 Aralık, Atlas açıklamaları ve paylaşım.** Dört deneysel aylık
tahminin SHAP katkıları doğrulandı. Üç hücrede geçmiş aralık cetveli
gösteriliyor. Mersin'de iki özet aynı yıldan ve aynı değerde.
2.389 araştırma hücresinin harita katmanı, tarihli yol ve yerleşim
bilgileri, haftalık grafik, EFFIS referans eşikleri ve konum paylaşımı
eklendi. [Yöntem, kapsam ve doğrulama](ATLAS_INSIGHTS_2026-12-24.md).

**22 Aralık, aylık bitki nemi tahmini.** Dört ERA5-Land paketi, 14
Aralık 23.00 UTC'ye kadar altı değişkeni ve 336 saati içeriyor.
Dört örnek hücrenin tahmini 15 Aralık referansıyla 22 Aralık'ta
hesaplandı ve Atlas'a aktarıldı. 30 günlük hedef 16 Aralık–14 Ocak
dahil UTC. [Hesaplar ve doğrulama](ATLAS_VALIDATION_2026-12-18.md#22-aralık-hava-girdileri-ve-tahminler).

**18 Aralık, bölge sınaması ve sunum.** 2023'te 86.498 kayıtta
önceki ayın nem indeksini sabit alan yönteme göre hata azalması
asıl modelde %27,44, sırayla bir ili eğitimden çıkarınca %14,32.
FIRMS eşleşmeleri betimsel tutuldu. Dört aylık örnek tekrar üretildi
ve Ocak sunumu çevrimdışı sınandı. Üç Landsat ürünü doğrulandı
ve dört örnek hücre 15 Aralık uydu desteği eşiğini geçti. Aylık
güncelleme için 14 Aralık sonuna kadar saatlik hava verisi bekleniyor.
[Yöntem ve bulgular](ATLAS_VALIDATION_2026-12-18.md).

**18 Aralık, EFFIS yanıtı ve tarihli endeks.** Canlı takvime isteğe
bağlı EFFIS FWI seçeneği eklendi. Dört örnek noktada 18–24 Aralık
için 28 nokta değeri aynı servisin harita değerleriyle eşleşti.
Kaynak gününü UTC, erişim saatini Türkiye saatiyle gösteriyoruz.
Kesin yayın saati ve son çalıştırma doğrulanamadığından sınıf
verilmiyor. NOAA ayrı kalıyor. [Kapsam ve kanıt](ATLAS_EFFIS_2026-12-18.md).

**18 Aralık, Orman Atlası teslim provası.** Web uygulaması artık Git
kopyasındaki harita, hücre ve tarihli örneklerle kurulabiliyor. Yerel
araştırma arşivleri yalnızca ilgili deneyler ve kapsamlı testler için
gerekli. Canlı takvim, bölgesel NOAA endeksi ve aylık NDMI ayrı gösteriliyor.
Çevrimdışı sunumdaki hava koşulları temsili. [Kurulum, sınamalar ve
teslim kapsamı](ATLAS_RELEASE_2026-12-18.md).

**14 Aralık, aylık veri ve sonuçların tekrar sayımı.** Üç ana dosyada
531.115 satır, 40 sütun, 2.389 farklı hücre ve 342 başlangıç tarihi
bulundu. 2023’teki 86.498 satırın 57.664’ünde XGBoost, 28.834’ünde
geçmiş NDMI’yi sabit tutan yöntem gözleme daha yakındı. Kayıtlı
tahminlerden hesaplanan ortalama mutlak hata azalması %27,44.
[Yıllık dağılım ve karşılaştırma](MONTHLY_NDMI_RECOUNT_2026-12-14.md).

**13 Aralık, dört çalışma ilinin sınırları Atlas’a eklendi.**
Sınırlar Atlas, Sokak ve çevrimdışı sunum haritalarında görünüyor.
Mobil yerleşim ve kapsam dışı nokta seçimi tarayıcıda kontrol edildi.
[Harita denetimi](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#çalışma-ili-sınırları).

**13 Aralık, Atlas’ın Türkçe yazı görünümü düzeltildi.**
Manrope yazı tipinin Türkçe harf kapsamı yerel font dosyalarıyla eşitlendi.
Masaüstü ve mobil görünüm kontrol edildi, çevrimdışı sunum yenilendi.

**13 Aralık, Atlas’ın kullanıcı ekranı ve GitHub tanıtımı güncellendi.**
Canlı takvim yedi günlük hava tahminini gösteriyor. EFFIS sınıfları,
kaynak zaman bilgisi açıklığa kavuşana kadar canlı ekranda beklemede.
NOAA’nın tarihli bölgesel FWI göstergesi ayrı kartta yer alıyor.
Dört ilde hava ve FWI kartları ile mobil gün seçimi tarayıcıda
kontrol edildi. [Ekran denetimi](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#kullanıcı-ekranı-ve-tanıtım).

**13 Aralık, NOAA bölgesel FWI kartı canlı Atlas’a eklendi.**
Antalya, İzmir, Mersin ve Muğla’da yedi günün 28 değeri API
üzerinden doğrulandı. Tarayıcıda gün ve il seçimi kontrol edildi.
Kart NOAA kaynağını, geçerli günü, model başlangıcını ve üretim
saatini gösteriyor. [Tarayıcı ve veri denetimi](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#noaa-bölgesel-fwi-kartı).

**13 Aralık, NOAA yaz arşivi kontrolü.** Açık katalog 8 Ekim’de
başlıyor. Haziran–Ağustos için erişilebilir CPC FWI tahmini bulunamadı.
Ekimde dört örnek noktada 28/28 değer var. Ekim dosyasının üretimi
ilk geçerli günden sonra gerçekleşmiş. Haziran CEMS referansında
0,5° ızgara etkisi ayrı ölçüldü. NOAA, bölgesel sayısal
karşılaştırma adayı olarak duruyor.
[Yaz arşivi ve çözünürlük kontrolü](FOREST_ATLAS_NOAA_SUMMER_CHECK_2026-12-13.md).

**13 Aralık, alternatif FWI denetimi.** NOAA/CPC GEFS’in tarihli
dosyasında dört ilde 13–19 Aralık için 28/28 FWI değeri okundu.
Tüm çalışma noktaları 64 bölgesel NOAA merkezine düştü. Kaynak
bölgesel karşılaştırma için uygun. EUMETSAT’ın daha ince ham ürünü
erişim doğrulaması istedi. [Kaynak denetimi](FOREST_ATLAS_ALTERNATIVE_FWI_2026-12-13.md).

**13 Aralık, Atlas harita etkileşimi iyileştirildi.** Tekerlek
yakınlaştırması ana haritada açıldı. Konum değişirken hava, takvim,
aylık nem ve arazi alanlarının yerleri korundu. Ayrıntılar yuvarlak
bilgi düğmelerinden açılıyor. [Tarayıcı kontrolü](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#harita-ve-kart-etkileşimi).

**13 Aralık, Atlas veri görünümü yeniden kontrol edildi.** Antalya,
İzmir, Mersin ve Muğla örnek alanlarında güncel hava ve tarihli
aylık NDMI kartları tarayıcıda açıldı. Muğla’da yedi günlük
takvimin altı gününde hava verisi vardı. Takvim hava verisinin
bulunduğu gün sayısını EFFIS durumundan ayrı belirtiyor.
Harita betiği eksik olduğunda konum menüsü ve veri istekleri çalışıyor.
[Canlı kontrol](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#canlı-veri-görünümünün-yeniden-kontrolü).

**13 Aralık, Atlas kod düzeni ve GitHub önizlemesi.** Leaflet
harita kodu `map.js` içinde toplanıyor. Canlı Atlas ve çevrimdışı
sunum aynı arayüz kodunu kullanıyor. Ana README’ye masaüstü ve
mobil ekran görüntüleri ile güncel model sonuçları eklendi.
[Atlas arayüz kodu](../web/forest-planner/README.md#arayüz-kodu).

**13 Aralık, yerel klasör düzeni ve disk temizliği.** 161 geçici test
klasöründen 3,32 GB kaldırıldı. İndirilenler’deki 10 proje dosyası
ham veri altına aktarıldı ve proje içinde SHA-256 değeri aynı olan
76 kopya kaldırıldı. İndirilenler’de işlem gören 86 dosyanın proje
kopyaları doğrulandı. Atlas’ın dört örnek alanı ve 12 arayüz testi geçti.

**13 Aralık, Atlas sunum sürümü hazır.** Canlı hava, konum ve gün
seçimi, dört örnek alan ve çevrimdışı dosya tarayıcıda doğrulandı.
Çevrimdışı örnek haftası 13 Aralık’a sabitlendi. EFFIS yeniden
denetiminde 28 yanıt alındı ve zaman bilgisi doğrulanan sınıf
sayısı sıfır kaldı. Güncel tehlike durumu gri gösteriliyor.
Teslim sırası Atlas, Power BI ve bitirme raporu.
[Son kontroller](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#sunum-sürümü-son-kontrolü).

**13 Aralık, ayrıntılı Atlas haritası.** Yerel haritaya 2018 orman
örtüsü, ana yollar ve ölçeğe göre değişen yer adları eklendi.
Çevrimiçi sokak görünümü Dalaman'da, tek dosyalık sunum Muğla'da
kontrol edildi. [Harita kaynakları ve kullanım](../web/forest-planner/README.md#harita).

**13 Aralık, Orman Atlası seçim ekranı.** Konum araması ve yedi
günlük tarih seçimi üst çubukta birleşti. Haritadaki il adları
seçilebiliyor. Hava ve tehlike kartları seçilen günü izliyor.
Çevrimdışı sunum yenilendi. 12 arayüz testi geçti.
[Etkileşim ve ekran kontrolleri](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md#konum-ve-tarih-seçimi).

**13 Aralık, Atlas arayüz yenilemesi.** Harita öne alındı, takvim
altına yerleşti. Seçili günün ayrıntıları geniş ekranda yanda,
telefonda takvimin altında. Çevrimdışı sunum aynı düzenle yeniden
üretildi. Tarayıcı kontrolleri ve 10 arayüz testi tamamlandı.
[Atlas kullanım rehberi](../web/forest-planner/README.md).

**14 Aralık danışman görüşmesi için sunum.** Tek dosyalık
çevrimdışı Atlas üretildi. Harita, arama ve günlük karşılaştırma
dosyada çalışıyor. Tehlike ve hava değerleri temsili. Dört bölgenin
bitki nemi ve arazi kartları tarihli proje sonuçlarından geliyor.
Windows başlatıcısı canlı önizlemeyi açıyor. Canlı EFFIS renkleri
için koşu ve geçerlilik kanıtı gerekiyor.
[Sunum ve başlatma rehberi](../web/forest-planner/README.md#sunum).

**13 Aralık, Atlas arayüz denetimi.** Yerel arazi ve aylık NDMI
kartları hava ve EFFIS sorgularından bağımsız açılıyor. İki dış
kaynak ayrı ayrı yenilenebiliyor. Kapsam dışı seçim haritanın altında
bildiriliyor. İzmir 1 Aralık referansıyla gösteriliyor. Canlı tehlike
sınıfı için EFFIS koşu, yayın ve geçerlilik bilgileri bekleniyor.
[Takvim denetimi](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md).

**13 Aralık, Muğla ve İzmir uydu kontrolü.** Ortak Landsat ürünü
dosya kimlikleriyle doğrulandı. Muğla’da 30 günlük geçerli alan
%84,97 ve 8 Aralık referanslı tahmin `0,21868541` NDMI.
İzmir’in düzeltilen hava paketi geçti. Uydu penceresinde geçerli
alan %80’in altında kaldığı için Atlas’ta 1 Aralık kaydı gösteriliyor.
[Uydu ve tahmin denetimi](FOREST_ATLAS_NDMI_DEC08_2026-12-13.md).

**13 Aralık, 8 Aralık referanslı bitki nemi.** Antalya ve Mersin
hava paketlerinde gerekli tüm piksellerde 336 saat doğrulandı.
Kayıtlı XGBoost, 9 Aralık 2026–7 Ocak 2027 UTC dönemi için
Antalya’da `0,04475666`, Mersin’de `0,01553391` NDMI üretti.
Her iki sonuç yeniden üretildi ve Atlas’taki ilgili örnek
hücrelere bağlandı.
[8 Aralık denetimi](FOREST_ATLAS_NDMI_DEC08_2026-12-13.md).

**13 Aralık, dört ilde aylık bitki nemi.** Yerel Orman Atlası’nda
Muğla, Antalya, İzmir ve Mersin’de birer örnek hücre açıldı.
1 Aralık referanslı dört hesabın 28’er girdisi ve kayıtlı model
çıktısı tekrar üretildi. 2.889 hücrenin her birinde bir nokta
denendi. Sadece bu dört hücrede aylık değer gösterildi.
[Dört hücrenin denetimi](FOREST_ATLAS_MONTHLY_CELLS_2026-12-13.md).

**EFFIS iletişim durumu.** [10 Aralık tarihli metin](FOREST_ATLAS_SOURCE_VERIFICATION_2026-12-10.md)
taslaktır. Asistan e-posta göndermedi. Araştırmacıdan gönderim
teyidi alınmadı. Günlük tahminin kaynak zamanı ve yerel gün bilgisi açık.

**13 Aralık, Orman Atlası.** Günlük yangın tehlikesi önceliği seçildi.
Yürüyüş ve kamp kapsamı ertelendi. Yerel haritada seçilen destekli
konum için hava tahmini ve EFFIS ayrı sorgulanıyor. 13–19 Aralık için
dört kontrol noktasında 28 yanıt okundu. Kaynak zamanı ve Türkiye günü
doğrulanan sınıf sayısı sıfır. Altı renk örnek görünümünde.
Muğla'daki tek deneysel hücrede 1 Aralık referansı kullanılıyor.
[Canlı takvim ve kabul sınırı](FOREST_ATLAS_LIVE_CALENDAR_2026-12-13.md).

**13 Aralık kapsam incelemesi.** Günlük meteorolojik yangın tehlikesini
merkezde tutmak, yürüyüş planlamasını kullanım örneği olarak ele almak
ve aylık bitki nemi tahminini ayrı göstermek önerildi. Dört ilde
24 saatlik yeni yangın olasılığını doğrulayacak olay kapsamı açık.
Başlık veya ürün değişikliği yapılmadı.
[Araştırma ve teslim önerisi](FOREST_ATLAS_PRODUCT_REVIEW_2026-12-13.md).

**1 Aralık referansı, üç il.** Antalya, İzmir ve Mersin’de birer
kontrol hücresinin Landsat pencereleri %80 alan desteğini geçti.
Kayıtlı model 2 Aralık–1 Ocak penceresi için Antalya’da
`0,06104574`, İzmir’de `0,23654316`, Mersin’de `0,01244564`
NDMI tahmini üretti. Araştırmacının tamamladığı Antalya ve İzmir
çalıştırmasında girdi zamanları ve model kimliği ayrıca doğrulandı.
[Üç il denetimi](FOREST_ATLAS_NDMI_DECEMBER_PROVINCES_2026-12-10.md).

**10 Aralık’ta hazır olan aylık referans.** Muğla C546/R883 için 1 Aralık
referansının ERA5-Land ve Landsat girdileri doğrulandı. Kayıtlı
model 10 Aralık 13.38 Türkiye saatinde 2 Aralık–1 Ocak penceresi
için `0,25497501` NDMI tahmini üretti. CDS formunun gösterdiği hava
kapsamı 8 Aralık referansı için yetersiz. GFS araştırma çıktısı
olarak kalıyor. [Zaman ve kaynak denetimi](FOREST_ATLAS_NDMI_DECEMBER_REFERENCE_2026-12-10.md).

**Genişletilmiş GFS aylık NDMI sınaması.** Kayıtlı modeller 22
yeni 2022 tarihinde, tahmin anında erişilebilen GFS verileriyle
2.186 hücrede 31.382 ortak tahmin üzerinden karşılaştırıldı.
Toprak nemi eklendiğinde MAE 0,03956’dan 0,04022’ye çıktı.
Katkı 22 tarihin 11’inde ve dört ilin birinde olumluydu.
Mevsim, arazi ve örtü modelinin MAE’si 0,03831. Seçili ERA5-Land
modeli ve ayrı GFS modelleri korundu.
[Genişletilmiş deney](FOREST_ATLAS_GFS_NDMI_EXPANDED_2026-12-10.md).

**Ayrı GFS aylık NDMI modeli.** 2021’deki 29.385 kayıtla
eğitilen model, erişilebilirliği arşiv zamanlarıyla denetlenen
girdilerle 2022 panelindeki 17 kaydın tamamında tahmin üretti.
0–10 cm toprak nemiyle MAE 0,04421, toprak nemi çıkarıldığında
0,04804 oldu. Mevsim ve arazi/örtü kontrolünün MAE’si 0,04455,
RMSE’si GFS’li sürümden daha düşük. Üç tarihli bu deneyin modeli
ayrı saklanıyor. Seçili ERA5-Land modeli korundu.
[Yöntem ve sonuçlar](FOREST_ATLAS_GFS_NDMI_PILOT_2026-12-10.md).

**2022 alternatif hava kaynağı.** NOAA GFS'nin üç kesimden önce
arşivlenen saatlik dosyaları bulundu. GFS'nin üst toprak katmanı
0–10 cm, kayıtlı modelinki 0–7 cm. Open-Meteo IFS arşivi 17 kayda
ait 11 hava özetini verdi. Özgün koşu ve yayın saatleri doğrulanmadı,
girdiler arşiv ERA5-Land değerlerinden ayrıştı. 17 eşleşmede aylık
model çalıştırılmadı. [Kaynak ve uyum ölçümü](FOREST_ATLAS_2022_WEATHER_SOURCES_2026-12-10.md).

**Aylık tahminde erişim zamanı kontrolü.** 2022 panelinde 290 Landsat
dosyasının başlığı incelendi. Zamanı desteklenen sahnelerle 16/17
uydu penceresi çifti kalite sınırını geçti. ERA5-Land'ın kesim anında
hazır olmayan son saatleri nedeniyle tarihsel tahmin üretilmedi.
Muğla'nın seçili hücresinde 10 Aralık 2026'da, önceki gün doğrulanmış
28 girdiyle yapılan hesap `0,24157285` NDMI verdi. Hedef dönem
29 Kasım–29 Aralık. [Erişim zamanı ve yeniden hesaplama](FOREST_ATLAS_NDMI_AVAILABILITY_2026-12-10.md).

**Aylık uydu kaynağı karşılaştırması genişletildi.** Dört ilde altı
hücre ve üç 2022 kesiminden 17 kabul edilmiş kayıt incelendi.
Mersin ve Muğla için dört USGS ürünü ve 24 dosya doğrulandı.
Tamamlanan sahne listeleriyle arşiv tahmininden en büyük mutlak
fark `0,00004264` NDMI, en düşük pencere alan desteği %92,89 oldu.
Kesim günü veya sonrasında işlenen ürünleri çıkarınca bir eşleşme
destek eşiğini kaybetti ve en büyük fark `0,02761630` NDMI oldu.
Fiilî yayın zamanı ve canlı hava girdilerinin uyumu açık.
[Çok hücreli ölçüm](FOREST_ATLAS_NDMI_SOURCE_PANEL_2026-12-10.md).

**İzmir USGS karşılaştırması:** 3 Kasım 2022 tarihli 181/033 ve
181/034 ürünlerinin 12 dosyası indirildi ve yerelde doğrulandı.
29 Kasım 2022 referansında, yalnız ayna sahneleriyle arşiv girdisine
göre `+0,021001` NDMI olan sabit model farkı, iki resmî sahne eklenince
`+0,000026` NDMI oldu. İki pencere de `0,80` alan desteğini geçti.
Bu ölçüm bir İzmir hücresi ve bir tarih içindir. Aylık katmanın canlı
kaynak eşdeğerliği ayrıca doğrulanmalıdır.
[Dosya listesi ve karşılaştırma](FOREST_ATLAS_IZMIR_USGS_2026-12-10.md).

**Çalışan yerel Atlas ve son kaynak kontrolü:** 10–16 Aralık için
28 EFFIS nokta yanıtı ve 18 Aralık'a kadar katalog tarihleri doğrulandı.
Model koşu/yayın saati kanıtı olmadığı için sınıflar gri. Sonbahar
uydu kontrolünde üç il tamamlandı. İlk İzmir ölçümünde Planetary Computer
arşivdeki iki sahneyi döndürmedi. Sonraki USGS karşılaştırması yukarıda.
Genel uydu kaynağı geçişi açık. Muğla'nın
29 Kasım–29 Aralık deneysel çıktısı yerel sitede yalnız kendi
hücresinde gösteriliyor. 94 ilgili test geçti.
[Kaynak ayrıntıları ve EFFIS soru taslağı](FOREST_ATLAS_SOURCE_VERIFICATION_2026-12-10.md).

**Orman Atlası yağış ve arazi güncellemesi:** 28 canlı günlük yağış
özeti ve 2.889 hücrenin tarihli örtü profili bağlandı. 14 hücrede
arazi desteği yetersiz olduğundan yükselti/eğim saklı. 69 ilgili
test ve üç tarayıcı genişliği geçti. NASA'nın 7 Aralık koşusundan
10, 11 ve 15 Aralık dosyaları tarihli FWI sayısı verdi. Üç dosyada
temsil noktalarının %43,3–57,1'i kapsandı ve Mersin örneği boş kaldı.
Bu bulgu ana günlük kaynak değişimini desteklemiyor.
[Veri ve ekran kontrolleri](FOREST_ATLAS_LANDSCAPE_AND_FWI_2026-12-10.md).

**Orman Atlası yerel önizlemesinde canlı hava:** 117 yer adı araması,
harita ve takvim birbirine bağlı. 10–16 Aralık için dört il örneğinde
yedişer gün sıcaklık, nem ve rüzgâr geldi. Kaynak ECMWF IFS/Open-Meteo;
model başlangıcı ve gün aralığı ekranda. 320/390/1440 piksel genişlikte
tarayıcı kontrolü tamamlandı. 63 ilgili test geçti.

Güncel GWIS TIFF'inde koşu ve yayın saati yoktu. EFFIS tehlike sınıfları
kaynak doğrulanıncaya kadar gri, örnek senaryonun altı sınıfı temsili.
Aylık uydu katmanının genel kullanım doğrulaması ve herkese açık yayın
bekliyor. [Canlı kaynak ve ekran kontrolü](FOREST_ATLAS_LIVE_PREVIEW_2026-12-10.md).

**Takvim odaklı web güncellemesi:** uzun girişin yerini doğrudan yer ve
gün seçimi aldı. Daha belirgin tarih kartları, klavye gezinmesi ve
mobilde takvimin altında gün ayrıntısı eklendi. 320/390/1440 piksel
tarayıcı kontrolleri geçti. Yerel önizleme ve kaynak kabul durumu ayrıdır.

**3. aşamanın yerel web önizlemesi çalışıyor.** Kullanıcı açık topoğrafik
atlası seçti. Harita, dört örnek konum, nokta seçimi, yedi günlük takvim ve
gün açıklaması ilk arayüzde birleştirildi. Sağlayıcı zamanı doğrulanmayan
günler kaynak görünümünde gri kalıyor. Ayrı örnek senaryoda altı sınıf ve
boş gün gösteriliyor. Canlı yayın ve kaynak kabulü açık. Web araştırması,
kurulum ve cihaz kontrolü [tasarım kaydında](FOREST_ATLAS_WEB_2026-12-09.md).

**Son ürün açıklaması ve ilk iki aşamada yeni ilerleme:** web, seçilen yer
ve gelecek gün için son kullanıcı ürünüdür; geçmiş analiz Power BI'dadır.
Öneri: yer seçimi → desteklenen günleri karşılaştırma → sade açıklama;
önceki harita ana ekran tercihi korunur. Günlük resmî FWI ile kendi aylık
NDMI modeli ayrı; literatürde ilk ürün veya yangın olasılığı iddiası yok.
[Ürün ve aşama planı](CONSUMER_PRODUCT_PLAN_2026-12-09.md).

Webden bağımsız konum–tarih çekirdeği yazıldı. 24 yeni planlayıcı testi,
üç okuma sınırı regresyon testi ve 28 mevcut kaynak/gösterim testiyle
55 test geçti. Gerçek geometride 2.889 temsil noktası ve yedi kullanım
senaryosu kontrol edildi; dört il örneği doğru kapsamda, kapsam dışı
nokta taşınmıyor, komşu noktaya kaynak cevabı kopyalanmıyor. Eksik günlerle
haftalık düşük sınıf üretilmiyor. Kullanıcı cevabına ham eğitim satırı/
araştırma puanı konmadı; tek aylık deney genel kullanıma açılmadı.

1. aşamada yeni GML yanıtı üretim saati vermedi. Yeni WMTS yolu boyutta
durdu: 2 MiB sınırı son okumada 506 bayt aşıldı, bu hata kaydedildi.
Üretici kodun o anki kopyası korundu; okuyucu kalan bayta göre okuma
yapacak biçimde düzeltildi ve üç test geçti. Aynı istekler yenilenmedi;
WMTS belgesi tamamlanmış/yorumlanmış sayılmaz. Güncellik/gün anlamı
hâlâ açık; gerçek örnekler gri kalıyor. 2. aşamada çevrimdışı mantık
tamam, canlı kaynak adaptörü kabulü açık. 3. aşama web başlamadı.
`configs/forest_planner_readiness_v1.json` güncel iz kaydıdır.

**9 Aralık son devam — iki resmî hava paketi ve tek güncel deney tamam:**
İkinci CDS isteği başarılı oldu ve dosya alındı. İki ZIP toplam 173.498
bayt; dosya başına altı değişken × 336 saat, toplam 4.032 ham sayı ve
22 hava özeti denetlendi. Sekiz yeni okuyucu testi ve toplam 91 ilgili
test geçti. Model paketleri değişmedi; h5py 3.15.1 ayrı `current-inputs`
ek bağımlılığına ve kilit dosyasına alındı.

Muğla C546/R883 için altı Landsat sahnesinden 30/60 günlük iki yerel
özet hazırlandı: destek/AOI oranları 1,0; NDMI 0,22425389 / 0,22411755.
İndirme 5.523.410 bayt/137 istek/24,89 saniye; ücretli bulut yok.
28 aday girdide eksik yok. Dört 2022 örneğinde yalnız yerel uydu
özetleri değiştirilince sabit model tahminindeki en büyük fark
0,00064654 NDMI; genel kaynak eşdeğerliği kanıtlanmış değildir.

Araştırmacı önce son hazır referansın açık gösterimini, ardından yalnız
bu Muğla hücresinde yöntem farkı belirtilen deneysel çıktıyı seçti.
Tek sabit-model çağrısı: geçmiş NDMI **0,22425389**, 29 Kasım–29 Aralık
2026 hedef döneminin deneysel NDMI çıktısı **0,24157285**; fark
**+0,01731895 indeks birimi**. Referans 29 Kasım; 9 Aralık'ta veri yaşı
yaklaşık 10,68 gün. Bu bugünden başlayan 30 günlük tahmin, gerçek nem
yüzdesi, yangın olasılığı veya bu dönemde ölçülmüş doğruluk değildir.

Eski kaynak kontrolü iki yöntem farkını hâlâ reddeder; dar deney ayrı
yetki planıyla çalıştı. Üretime/bütün konumlara kabul ve yeni eğitim yok.
Eğitim veri seti hazır ve seçilmiş model korunuyor; bu, veri hazırlığını
baştan açma işi değildir. Yeni küçük kayıt:
`configs/monthly_ndmi_current_source_receipt_v1.json`.
[Kanıt ve sonraki sınır](MONTHLY_NDMI_INPUT_READINESS_2026-12-09.md#9-aralık-son-devam-iki-resmî-paket-ve-güncel-tek-konum-deneyi).

Günlük FWI için ilan edilen iki resmî metadata XML'i de incelendi:
24.983 bayt/0,954 saniye. `dateStamp` boş; geniş 2018–2099 dönemi gerçek
ufuk sayılmadı, HTTP Date model saati yapılmadı. Kaynağın gün/saat dilimi
ve üretim saati hâlâ belirsiz. Kaynak tarihi/alma saati ayrı; bilinmeyen
alanlar boş tutulacak. Sınıf/renk gösterimi kullanıcı kararını bekliyor.
`configs/fire_weather_time_metadata_receipt_v1.json` yeni kanıttır.
İki ek tarih testi, gecikmeli referansın hedef dönemini korumasını ve
süresi dolmuş hedefi reddetmesini sınadı; son odaklı 26 test geçti.

**Son gösterim kararı:** araştırmacı altı kaynak tehlike sınıfını korumayı
seçti. Sınıf sınırları ve eksik/güncellik-belirsiz veride gri durum için
kod eklendi; 19 yeni test, mevcut okuyucuyla birlikte 28 test geçti.
13 eski takvim yanıtı çevrimdışı işlendi: 12 sayısal ama güncelliği
doğrulanmamış, bir boş; hepsi gri kaldı. Düşük FWI değerinden güvenli
renk türetilmedi. Güncel gösterim kaydı `configs/fire_danger_presentation_v1.json`;
önceki "seçim bekleniyor" notları bu karardan öncedir. Web ekranı ve
kesin renk tonları henüz oluşturulmadı; yöntem/ürün kabulü ayrı kalır.

Aşağıdaki Accepted/giriş/indirme bekleniyor notları aynı günün önceki
adımlarının tarihsel durumudur; ikinci dosya artık yerelde doğrulanmıştır.

Son devam: kullanıcı CDS'ye giriş yaptı; asistan iki küçük isteği
formdan gönderdi. Tarihsel ZIP 86.749 bayt/dört NetCDF; altı ham
değişkenin 336'şar tam UTC saati/koordinatı/birimi yerelde kontrol
edildi. 11 eski özetle en büyük sıcaklık farkı 0,00001564 °C; genel
kaynak kabulü yapılmadı. h5py==3.15.1 ek okuyucu olarak kuruldu,
model paketleri değiştirilmedi. İkinci küçük istek son olarak Accepted.
Kullanıcı Escape ile tarayıcı denetimini durdurdu; başka UI işlemi
yapılmadı. İkinci dosya henüz doğrulanmadı. Sonuç klasörü:
`outputs/reports/dataset/era5_land_source_pilot_v1/20261209T155027Z_e50f7d14`.
43 ilgili test geçti. Eğitim veri seti ve seçilmiş model korunur.

Aşağıdaki gönderilmemiş/giriş bekleniyor notu önceki hazırlıktır;
güncel küçük JSON kaydı son durumu içerir.

**9 Aralık modelin kullanım girdileri için ilk prova geçti; güncel kaynak
kabulü açık:** Hazırlanmış 28 girdi için birim, zaman, yerel alan desteği,
geçmiş uydu penceresi ve takvim kontrolü eklendi; 16 davranış testi geçti.
Kabul edilmiş ayrı hava/uydu/arazi parçalarından 2022'nin altı anahtarı
hazırlandı: 168 girdide ve altı sabit-model tahmininde fark 0. İzmir'deki
seçilmiş iki gün ana kabul tablosunda yoktu, atlandı; prova üç ilde kaldı.
Hedef/gelecek kalite, 2023 veya 2025 değerleri açılmadı; yeni eğitim ve
nihai birleştirme yok. Bu, eğitim veri setini yeniden hazırlama işi değildir.

Güncel Muğla örneği için açık ERA5-Land aynasında 336 saatin sıcaklık/
çiy noktası/toprak suyunda 312'si dolu, rüzgâr/yağışta sıfırı dolu çıktı.
Eksikler sıfır yapılmadı. Landsat 8/T1 aynası beş sahne verdi; en yeni
edinim 16 Kasım 2026, henüz raster/yerel destek kabulü yok. Resmî USGS
metadata denemesi ilk 200-dışı yanıtta durdu; nedeni tahmin edilmedi.
CDS'de aynı kaynağın tek yerel pikseli için iki küçük 14 günlük/altı
değişkenli kontrol hazır, gönderilmedi. Kullanıcı hesap girişi bekleniyor.
Geciken yeniden analiz bugünün tahmini yapılmaz; güncel model henüz
üretime kabul edilmedi. [İş ve kanıt](MONTHLY_NDMI_INPUT_READINESS_2026-12-09.md),
`configs/monthly_ndmi_inference_readiness_v1.json`. Hava tehlikesi ayrı
EFFIS yolu; eğitim veri/model seçimi korunur, web başlatılmadı.

**9 Aralık açık eğitim devri ve kontrollü iyileştirme tamamlandı:** Kullanıcı
yeni eğitim/deney/puanlama yürütmesini asistana devretti. Önceki manuel
çalışmalar korunur; yeni iş bölümü AGENTS ve ayrı yetki planında kayıtlı.
Asistan 2018–2021/2022 ayrımında sekiz aday + üç tanı modelini yerelde
4 CPU iş parçacığıyla 541,125 saniyede tamamladı. Veri yeniden birleşmedi;
eski 600 ağaçlı model ve onay kayıtları değişmedi.

2022'de seçilen aday geçmiş 30 günlük NDMI'ye göre değişimi öğrenen,
derinlik 8/düzenlemeli 1.200 ağaçlı XGBoost: MAE 0,01794144418,
RMSE 0,02526253619. Sabit geçmişe göre MAE azalması %26,85; eski modele
göre %8,35. Havasız tanı MAE 0,01915359622, yalnız dört uydu+takvim tanısı
0,02218826758; sabit ayarlarda tam model daha düşük hata verdi. Nedensellik
veya bütün ayarların en iyisi iddiası yok. İç 2021 kontrolünde MAE
0,01914783246; 264.541 öğrenme/88.969 değerlendirme ve 4.452 sınır temizliği.

Seçim 2022 ile sabitlendikten sonra daha önce görülmüş 2023 benchmark'ı
bir kez yeniden karşılaştırıldı: MAE 0,01977837431/RMSE 0,02889216152;
sabit geçmişe göre %27,44/%25,44 hata azalması. İlk modele göre MAE %8,61
daha düşük. Bu yeni kör final test değildir; 2023'e göre yeni ayar yapılmadı.
2025 kapalı. Aktif araştırma adayı `configs/monthly_ndmi_assistant_selection_v1.json`;
ham model çıktısı değişim olduğu için geçmiş NDMI tekrar eklenmelidir.
11 denemenin hash/anahtar/hedef/hata geri okuması ve 2023 devam kontrolü
geçti; grafikler incelendi. [Sonuçlar](MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md),
[kod ve mülakat rehberi](MODEL_TRAINING_EXPLAINED_2026-12-09.md).
Canlı girdi uyumu/ürün kabulü ayrı; web özelleştirmesi ve Power BI kullanıcıda.
32 ilgili test ve lint geçti. Model/şema, hedef dönüşümü, geçmişten
hesaplanan referans ve tarih sınırı kontrolleri korundu. Güncel sonuç
kimliği `configs/monthly_ndmi_optimization_receipt_v1.json` içindedir.

**9 Aralık ürün verisinde ilerleme: güncel sayısal FWI yolu bulundu.**
Eski `/effis` sorgusu boş/şablon alanlar döndürdü. Güncel resmî EFFIS
uygulamasının açık yapılandırması `/gwis/wms` ve `ecmwf.query` yolunu
gösterdi; bu uçtan sekiz sayısal indeks alındı. Ayrı 13 istekli kontrolde
Muğla örneği için 10–18 Aralık 2026'nın dokuz gününde sayısal değerler,
diğer üç ilde birer örnek için 10 Aralık değeri geldi. 15 Ocak 2027 uzak
tarih kontrolü boş; sıfır/yeşil yapılmadı. Takvim yanıtları toplam 6.565
bayt/8,64 saniye; 12 sayısal yanıt ve bir boş kontrol.

9 yapay okuyucu/koordinat testi ve 13 ham yanıtta ayrı hash/ayrıştırma
kontrolü geçti. Model çalıştırılmadı; 2025 araştırma verisi istenmedi.
Bu belirli gün/noktalarda erişim kanıtıdır; bütün konumlarda sürekli
dokuz gün veya gerçek tahmin doğruluğu kanıtı değildir. Başlatılma/
yayımlanma saati ve kaynak gününün Türkiye gününe karşılığı hâlâ açık;
alma saati bunların yerine konmadı. Altı sınıf/üç renk gösterim yönü
kullanıcıya soruldu; seçim henüz uygulanmadı. Güncel uydu/geçmiş hava
girdilerinin aylık modelle uyumu da ayrı teknik iştir. Web başlatılmadı.
[Sayısal erişim ve sınırlar](FIRE_WEATHER_NUMERIC_ACCESS_2026-12-09.md),
`configs/fire_weather_service_access_v1.json` güncel kaynak kaydıdır.

**9 Aralık ilk eğitim ve 2023 ayrı değerlendirme tamamlandı:** Araştırmacı
sabit 600 ağaçlı modeli yeniden eğitmeden 86.498 ana satırda değerlendirdi.
MAE 0,02164154659/RMSE 0,03113771508 NDMI; aynı satırlarda basit referans
0,02725793237/0,03875217171. Hata azalması %20,60459/%19,64911.
Kesimler 1 Ocak–29 Kasım 2023, 2.385 farklı hücre ve 11 ay; Aralık yok.
Mevcut 11 ayın hepsinde hem MAE hem RMSE basit yöntemden düşük.
MAE katkısı Mart %6,39, Temmuz %31,19, Ağustos %33,32; modelin en yüksek
aylık MAE'si Mart'ta. Gelecek yıllar/yeni bölgeler/canlı ürün için genel
doğruluk veya bağımsız örnek anlamlılığı iddiası yapılmadı.

Sonuç/model/kod/girdi/çıktı hash'leri, JSON–CSV aylık değerleri, toplamlar,
ağırlıklı MAE/RMSE aritmetiği ve tahmin anahtarlarının ay sayıları uyuştu.
Asistan yeni fit/predict veya ham tahminlerden puanlama yapmadı; 2023'e
göre ayar değiştirilmedi. Sonuç SHA
`aec55a54e3237e444b633641733fd168035bb87a1b1c72091fdb120937969521`.
[Sonuç raporu](MONTHLY_NDMI_MODEL_RESULTS_2026-12-09.md) ve
`configs/monthly_ndmi_experiment_receipt_v1.json` güncel kapanış kaydıdır.
Sıradaki öncelik: aylık modelin güncel girdi uyumu ile ayrı günlük hava
tehlikesi kaynağının sayısal erişim/ufuk kontrolü. İlk araştırma deneyi
tamam; canlı ürün kabulü değil. Yeni eğitim komutu gerekmiyor; web/Power BI
iş bölümü korunuyor. 2023 önceden teknik QA'da görüldü; 2025 kapalı.

**9 Aralık 600 ağaçlı model seçildi; 2023 değerlendirmesi kullanıcıda:**
Araştırmacının çalıştırdığı `monthly_ndmi_xgboost_600_v1/20261209T135651Z_c3bcaeef`
2022'de aynı 86.655 ayar satırında MAE 0,01957636557/RMSE 0,02743031320
NDMI verdi. Basit referansa göre hata azalması %20,17994/%19,86480;
300 sınırına göre MAE ayrıca %3,15940 azaldı. Süre 19,628 saniye.
600'üncü ağaç en iyi; bu, daha yüksek sınırın faydasız veya modelin
en iyi olası model olduğunu kanıtlamaz. Önceden kaydedilmiş iki denemeli
seçim kuralıyla bu model sabitlendi; yeni ayar araması yapılmıyor.
Sonuç/dosya/kod/girdi hash'leri ve ilk 300 turun eğri eşitliği doğrulandı.
Seçilen sonuç SHA `44654082b76cba30ca152c35e37ca66f11e5134e3db5cf8b35aa632d3d8f205b`.

`configs/monthly_ndmi_frozen_selection_v1.json` model ve seçim kaydını
hash ile sabitler. `scripts/training/05_assess_frozen_model_2023.py --run`
hazır: kullanıcı kayıtlı modeli yeniden eğitmeden 2023'ün 86.498 ana
satırında puanlayacak; basit referans aynı 2023 satırlarında hesaplanacak.
Genel MAE/RMSE ile kesim ayına göre sonuçlar kaydedilecek. 2023 sonuçları
bu hazırlıkta hesaplanmadı; asistan fit/predict/gerçek veri puanlaması
yapmadı. 2023 önceden teknik veri QA'sında görüldü; kör test iddiası yok.
2025 kapalı, canlı yangın olasılığı/ürün doğrulaması hâlâ ayrı.
27 ilgili test geçti. Kayıtlı modelin yüklenmesi ve 600 ağaç/28 girdi
bilgisi tahmin üretmeden denetlendi; yardım/varsayılan yol veri okumuyor.

**9 Aralık ilk manuel XGBoost tamamlandı:** Araştırmacının çalıştırdığı
`monthly_ndmi_first_xgboost_v1/20261209T135053Z_e71737cd` sonucu, 2022'nin
86.655 ayar satırında MAE 0,02021503899/RMSE 0,02828078861 NDMI verdi.
Aynı satırlardaki basit referansa göre hata azalması sırasıyla %17,57583
ve %17,38022; bu yangın doğruluğu veya final değerlendirme değildir.
357.962 öğrenme satırı/28 girdi, 13,716 saniye; en iyi tur 299 (300 ağaç).
Model/tahmin/eğri/başlangıç, kaynak kodu ve girdi hash'leri doğrulandı;
asistan yeni fit/predict/gerçek veri puanlaması yapmadı. Sonuç SHA
`d8d0c6ad4968ffa0c3cb1feefeb07885cdfb7f39a73a58a2644dbae18d5287e7`.

Hata eğrisinin en iyi değeri son turda: son 25 tur MAE düşüşü yaklaşık
0,00009918 NDMI. Daha yüksek sınırın faydası henüz ölçülmedi. Aynı bütün
ayarlarla yalnız üst sınırı 600 yapan ikinci manuel deneme hazır:
`scripts/training/04_train_xgboost_600.py --run`. İlk plan/kod/dosyalar
korundu. Bu ek denemeden sonra düşük 2022 MAE'li model (eşitse ilk)
seçilip seçim sabitlenecek; otomatik yeni ayar araması yapılmayacak.
Sonra ayrı 2023 değerlendirmesi kullanıcı için hazırlanacak. 2023/2025
değerleri bu hazırlıkta açılmadı. 600 sınırının gerçek sonucu henüz yok.
23 ilgili test ve veri okumayan yardım/varsayılan komut kontrolü geçti.

**9 Aralık basit referans tamam, ilk XGBoost kullanıcıda:** Araştırmacının
çalıştırdığı `monthly_ndmi_persistence_v1/20261209T133801Z_cdc12052` kaydı
2022'nin 86.655 ayar satırında MAE 0,02452562039 ve RMSE 0,03423004449
NDMI birimi verdi. Asistan sonuç kaydı ile altı bağlı dosya/kod hash'ini
doğruladı; gerçek veri üzerinde yeniden puanlama yapmadı. Referans sonuç
SHA `d9df320f92fc56fed84fcbe75273d0ba2646ca292db2e5caa7b0a86cfd532fe5`.
Bu hata düzeyi tek başına iyi/kötü model veya gerçek yangın başarımı değil.

İlk manuel eğitim `scripts/training/03_train_first_xgboost.py --run` ile
hazır: 2018–2021 öğrenme, aynı 2022 satırlarında MAE karşılaştırması;
en fazla 300 ağaç/derinlik 4/hız 0,05/CPU 4 iş parçacığı/tohum 42.
2022 MAE'si 30 tur iyileşmezse erken durur; bu nedenle 2022 sonucu
ayar kanıtıdır, ayrı nihai değerlendirme değildir. Model, ham tahminler,
öğrenme eğrisi ve kaynak hash'leri yeni deney klasörüne kaydedilecek.
21 yapay veri testi geçti; gerçek eğitim/puanlama asistan tarafından
çalıştırılmadı. 2023/2025 değerleri bu hazırlıkta açılmadı.

**9 Aralık manuel öğrenme adımı tamam:** Araştırmacının paylaştığı terminal
sonucu ilk veri açma adımında 357.962 × 28 X ve 357.962 y gösteriyor;
dönem 2018–2021. Bu yalnız veri okuma; eğitim veya tahmin değil.
2022'de geçmiş 30 günlük NDMI özetini gelecek özet yerine kullanan basit
referans için `scripts/training/02_persistence_baseline.py` hazırlandı.
Araştırmacı `--run` ile çalıştıracak; gerçek veri hata sonucu henüz yok.
Asistan yalnız yapay küçük sayılarla 8 test ve veri okumayan CLI kontrolü
yaptı. 2023/2025 değerleri bu adımda açılmadı; yeni model kurulmadı.

**9 Aralık teslim: aylık gözlenen NDMI veri seti manuel eğitime hazır.**
Açık rapor onayıyla birleşim yapıldı; bağımsız veri/paket denetimi geçti.
Dört kapanış tamam. Ana grup 357.962 öğrenme/86.655 ayar/86.498 ayrı
değerlendirme; 28 girdi ve bir sürekli hedef. 1.011.150 satırlık tam havuz
boşlar/nedenlerle korundu. 29.323.350 sayı kaynakla birebir; üç CSV–Parquet
karşılaştırmasında en büyük fark 0. ZIP'in 19 üyesi ve taşınabilir ön
kontrol doğrulandı. Yeni 10 ilgili test geçti. Teslim:
`monthly_ndmi_training_package_v1/20261209T011203Z_9d24bdcc/package`.
Bağımsız kabul SHA `e84f550efd7ab260cbf2476fc6910fe1075c5bf5885cdde493c6980e41cdf23c`.
Sıradaki iş araştırmacının manuel eğitimi; asistan fit/puanlama çalıştırmadı.
Canlı günlük hava tehlikesi ürünü ayrı doğrulama gerektirir, 2025 kapalı.
Üretim manifesti tarihsel durumuyla korundu; hazır kabulü ayrı rapordadır.
[Teslim dosyaları ve kabul kanıtı](MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md).

**9 Aralık son: ilk iki kapanış işi tamam; rapora bağlı birleştirme onayı bekleniyor.**
Araştırmacı 0,80 ana uydu destek/tam hava kuralını, 0,50/0,95 yardımcı
maskeleri seçti. 1.011.150 kayıt için yıl/kalite işaretleri hazır;
ana grup 357.962 öğrenme/86.655 ayar/86.498 ayrı değerlendirme kaydı.
Beş parçanın güncel baytları, bütün satırları ve kaynak defterleri;
14.871.220 sonlu ana girdi değeri, maskeler/nedenler doğrulandı.
42 test ve gerçek raporla onaysız yazmayı reddetme kontrolü geçti.
Rapor `MNDMI-20261209T004857Z_b761c843`, kanonik SHA
`a01487b446c9801c7f7dfba2e81b35adaaa5e0e87bf61517df9e6f77e1f12378`.
Gerçek onay/birleşik veri klasörü yok. Kalan: açık onay, ardından
birleştirme/bağımsız okuma ve manuel eğitim paketi. Eğitim, puanlama,
web veya 2025 final değeri erişimi yapılmadı.
[Son kontrol ve onay kapsamı](MONTHLY_NDMI_FINAL_REVIEW_2026-12-09.md).

**9 Aralık yeni karar: aylık modelin yıl ayrımı seçildi.** Araştırmacı
2018–2021 öğrenme/2022 ayar/2023 ayrı değerlendirme önerisini kabul etti.
Eski yangın ayrımı ve kapalı 2025 korunuyor; nihai birleştirme onayı değil.
Ayrı parçalar hazır. Kapanış dört iş paketidir: yıl/kalite protokolü,
güncel son parça denetimi, rapora bağlı kullanıcı onayı, birleştirme ve
bağımsız geri okuma/eğitim paketi. Bu karar dosyaları değiştirmedi veya
bu paketleri tamamlamadı. Günlük canlı ürün doğrulamaları ayrıca açık.
[Dört iş paketi ve hazır tanımı](MONTHLY_NDMI_CLOSURE_PLAN_2026-12-09.md).

**9 Aralık sonraki işlem: aylık indeksin dört ayrı veri parçası hazır.**
350 tarih/2.889 hücre: geçmiş uydu girdisi, hedef adayı ve hava parçası
1.011.150'şer satır; statik bağlam 2.889 satır. 937.824 hedef gözlenmiş,
73.326 eksik; boşlar korunuyor. Tüm parça anahtar/zamanları, 60.669 hücre
eşleşmesinde uydu sayısal örneği ve bütün 11.122.650 hava sayısı ayrı
denetlendi. 16 ilgili test geçti. Bu tam X–y birleştirmesi değil;
kalite/eğitim kabulü ve yeni aylık modelin yıl ayrımı açık. Yeni ayrım
önerisi 2018–2021 öğrenme/2022 ayar/2023 değerlendirme; 2024 tam uydu
serisi yok. Araştırmacıya yöntem seçimi soruldu. Eğitim/puanlama/web,
nihai merge ve 2025 final değeri erişimi yapılmadı.
[Parçalar, gerçek sayımlar ve ayrım önerisi](MONTHLY_NDMI_COMPONENTS_2026-12-09.md).

**9 Aralık: bitki örtüsünün 355 tarihi tam denetlendi; aylık hedef hazırlığı seçildi.**
2018–2023 için 32.660 ham parça, 2.058.290 hücre–pencere satırı, bütün
hash/anahtar/zaman ve ham integral–CSV hesapları uyuştu. 350 örtüşmeyen
gelecek takvim eşleşmesi, pozitif destekle 882.139 hücre eşleşmesi var;
bunlar son eğitim örnekleri değil. Ayrı denetimde 350 takvim/21 çift/42
tablo ve 12 davranış testi geçti. Destek/AOI oranı kapsam içindeki 60.175
satırda 1'i aşıyor (en çok 1,021187); yüzde diye sunulmadı, kırpılmadı.
Araştırmacı mevcut seriyle yaklaşık aylık bitki örtüsü hedefinin hazırlığını
seçti. Günlük hava tehlikesi ayrı; son hedef/kalite parçaları, 2024 kapsamı,
operasyonel uyum ve rapora bağlı son birleştirme onayı henüz tamam değil.
Yeni etiket/model/eğitim/nihai merge ve 2025 final değeri erişimi yok.
[Tam sayımlar, sınırlar ve karar](VEGETATION_SOURCE_AUDIT_2026-12-09.md).

**9 Aralık: iki tarihli yol bağlamının teknik hazırlığı tamamlandı.**
Küçük ohsome parçası da eksik footer ile durunca tarihli açık Geofabrik
arşivlerine geçildi. 2018/2022 OSMHeader saatleriyle iki ayrı 2.889 hücre
tablosu hazır: 5.778 hücre–tarih satırı. Haritalanmış çizgi bulunan hücre
sayıları 2.593/2.658; sıfırlar fiziksel yokluk değildir. 12.333 sıkıştırılmış
blok, bütün hücre alan/oranları ve 50 ayrı hücre–tarih uzunluğu denetlendi;
55 ilgili test geçti. `multifactor_feature_registry_v2.json` güncel aday
havuzudur, v1 korunur. Günlük yıl ataması/operasyonel erişilebilirlik,
yola uzaklık ve yeni ürünün eğitim hedefi henüz kabul edilmedi. Eski
44.082 satır değişmedi; eğitim/puanlama/nihai birleştirme ve 2025 final
değeri erişimi yok. Eski anahtarlı yol komutları sıradaki görev değildir.
[Kaynak ve iki dönem sonucu](ROAD_ARCHIVE_RECOVERY_2026-12-09.md).

**8 Aralık en son: Antalya alındı, İzmir'in eksik dosya sonu ayrıldı.**
Teşhisli gerçek koşu 1/8 tamamlandı: Antalya/2017 için 16.220.623 bayt,
54.299 çizgi kaydı; bağımsız hash/alan/tarih/kimlik/etiket denetimi geçti.
İzmir/2017 yanıtı 11.955.561 baytta kapanış işareti olmadan bitti;
karantinada, kabul edilmedi. Son 1 MiB taramada okunabilir tamamlanmış
Parquet prefix bulunmadı; kesin sunucu/ağ nedeni bilinmiyor. Kalan yedi
kutunun her biri dört parçaya bölündü: 28 küçük sorgu, aynı tarih/filtre/
alan, başarılı Antalya tekrar istenmez. 35 ilgili test ve çevrimdışı
kapsama/bütçe kontrolü geçti. Önceki 36.826.766 bayt dahil 512 MiB,
28 yeni/eskiyle 31 istek, yeni 30 dakika pencereyle somut komut kullanıcıya
verildi; yeni parçalar henüz alınmış sayılmıyor. Etiket/eğitim/nihai merge yok.
[Gerçek sonuç ve küçük parçalı devam](PROJECT_CONTINUATION_2026-12-08.md#antalyanın-kabul-edilen-kaynak-kontrolü-ve-izmirin-eksik-dosya-sonu).

**8 Aralık son aktarım: ilk bölgesel dosya kontrolde durdu, teşhisli devam başladı.**
İlk kullanıcı koşusu 44,063 saniyede 8.650.582 bayt aldı; 0/8 kaynak
tamamlandı. Genel ValueError, reading_response evresi; 64 MiB dosya/300s
işlem sınırına ulaşılmadı. İlk sürücü ayrıntıyı tutmayıp gövdeyi kaldırdığı
için tam kontrol dalı bilinmiyor; anahtar/kota/sunucu/bozuk dosya nedeni
kesinleştirilmedi. Önceki kayıt korunarak ayrı neden kodu, boyut/Parquet
sonu/metadata kontrolü ve eksik dosyayı karantinada tutan devam hazırlandı.
Önceki 8.650.582 bayt 512 MiB toplamdan düşüldü; en fazla 8 yeni istek,
eskiyle toplam 9, yeni 900s pencere. Araştırmacı komutu çalıştırdığını
bildirdi; `road_regional_diagnostic_v2/20261208T202843Z_d5733cd4` ilk
istekte çalışıyor. 11 yeni + 20 önceki ilgili test geçti; gerçek sonuç
henüz kabul edilmedi. Etiket/eğitim/nihai merge yok.
[Durma bulgusu ve teşhisli devam](PROJECT_CONTINUATION_2026-12-08.md#ilk-bölgesel-dosyanın-durması-ve-teşhisli-devam).

**8 Aralık en son: küçük yol geometrisi geldi ve bağımsız ölçüm geçti.**
29 çizgi kaydının WGS84 jeodezik toplamı 8.056,579 m; servis 8.057 verdi.
0,421 m fark en yakın tam metreye yuvarlamayla uyumlu. Alan, tarih
aralığı ve tekil OSM kimlikleri kontrol edildi. Bu örnek birimi destekler;
fiziksel harita doğruluğu/tamlığı veya yol yokluğu kanıtı değildir.
Önceki 12 istatistik ve eksik geometri durumu aşağıda tarihsel korunur.
Dört il × iki tarih için sekiz bölgesel dosya planı hazır: 2.899 AOI
parçasının tamamını, 2.889 korunan hücreyi kapsar. En fazla 8 istek,
512 MiB toplam yanıt gövdesi, 15 dakikalık aktarım penceresi; kapanış
en fazla 20 saniye ek pay gerektirebilir. Yeni 26 çevrimdışı davranış/
ölçüm testi, lint ve gerçek girdilerle anahtarsız plan kontrolü geçti.
Gerçek bölgesel dosyalar henüz alınmış sayılmıyor; gizli anahtar girişi
araştırmacıda. Sonrasında geometri/tarih ve örtüşen nesnelerin yerel
birleştirilmesi denetlenecek. İki tarih yıllık yol kapsamı sayılmayacak;
nihai günlük veri seti veya etiket/eğitim kabulü yok.
[Ölçüm ve toplu edinim hazırlığı](PROJECT_CONTINUATION_2026-12-08.md#ham-yol-geometrisi-doğrulandı-ve-bölgesel-edinim-hazırlandı).

**8 Aralık son yol sonucu: 12/13 parça alındı.** Yeni kullanıcı koşusunda
dört ilin seçilmiş yerleşim hücreleri iki tarihte pozitif ham istatistik
verdi. Eşdeğer Polygon/BBOX aynı sonucu verdi; 12 JSON/2.151 bayt ayrı
hash/tarih/alan denetiminden geçti. Orman hücresi iki tarihte sıfır; gerçek
yol yokluğu sayılmadı. Birim/jeodezik karşılaştırma için tek çizgi dosyası
eksik. Paket genel yanıt/ağ kontrolünde durmuş; boş HTTP hata listesi tam
başarı değil. Son 30,64 saniye kısa istemci sınırıyla uyumlu, kesin neden
eski logdan çıkarılamıyor. Yalnız son dosya için tek istek/1,5 MB ve 270
saniye soket beklemesiyle ayrı komut hazır; beş yeni test/çevrimdışı plan
geçti. Kişisel anahtar girişi kullanıcıda. Yeni yol özelliği/etiket/model/
nihai merge yok.
[Kısmi sonuç ve son parça](PROJECT_CONTINUATION_2026-12-08.md#yol-kontrollerinde-12-istatistik-alındı-tek-çizgi-dosyası-kaldı).

**8 Aralık tarihsel yol kontrolü:** İlk kişisel sorgunun yerel yanıtı
doğrulandı: C550/R879, 2017 sonu, sıfır haritalanmış uzunluk. Yol yokluğu
veya ölçü birimi kanıtı değildir. Dört il/tarih ve küçük çizgi denetimi
için 13 istek/2 MiB planı hazır; 25 yeni protokol/çalıştırıcı testi geçti.
Gerçek çalıştırma ilk istekte **HTTP 403** ile durdu: sıfır yeni parça,
yalnız state kaydı. Klasör oluşması indirme tamamlandı sayılmadı. Kullanıcı
ilk görüntüleri ORS sekmesiydi; son ohsome görüntüsünde Stats 249/250,
Extraction 250/250. Gösterilen anahtarın günlük kotası dolu değil;
terminalde aynı anahtarın girildiği ve 403 nedeni henüz doğrulanmadı.
Planı değiştirmeyen güvenli hata sürücüsü hazır; kategori/sayısal başlık
tutar, hata metni/anahtar tutmaz. Güncel 32 ilgili test ve çevrimdışı plan
geçti. Kullanıcıdan anahtarı yeniden kopyalayıp teşhisli komutu bir kez
çalıştırması istendi; yeni denemenin sonucu henüz yok. Otomatik tekrar yok.
Yeni yol sütunu/etiket/model/final merge yok. Geofabrik tarihsel PBF
yalnız katalog adayı; büyük dosya indirilmedi.
[Kontrol, plan ve erişim durumu](PROJECT_CONTINUATION_2026-12-08.md#tarihsel-yol-yanıtının-incelenmesi-ve-403-erişim-engeli).

**8 Aralık son kapsam açıklığı: çok etkenli elverişlilik, yalnız hava değil.**
Kullanıcı mevcut veriyi koruyup gerekli insan/doğa/örtü etkenlerinin
araştırılmasını ve uygun yeni sütunların hazırlanmasını istedi. 27 mevcut
özellik korunuyor; yeni kaynak/özellik kayıt sözleşmesi hazır. İki örtü
temasının uzunluk/yoğunluğuyla dört aday sütun üretildi: 2.889 kapsam
hücresinde 1.628 yapay yüzey, 2.321 tarım teması. 25 hücrede 50 ayrı
poligon hesabı uyuştu. 355 uydu snapshot metadata'sı ve 24 tablodaki
139.152 hücre–pencere satırı incelendi; bir hafta kaydırılan 30-gün
hedefinin 23 günlük girdi örtüşmesi gösterildi. 18 yeni davranış testi
geçti. Yeni etiket, eğitim veya nihai günlük birleştirme yok. Mevcut CGLS
2017-conso sürümü 8 Eylül 2020'de yayımlandığından 2018'de bilinen girdi
olarak gösterilmeyecek. Bugünkü yollar geçmişin haritası sayılmayacak;
incelenen MTG yıldırım ürününün 2024 başlangıcı 2018–2023 kapsamını sağlamıyor.
Yeni özellikler gerçek yangın etiketi veya ortak risk puanı oluşturmaz.
Araştırmacı tarihsel yol kaynağı için ücretsiz HeiGIT hesabı açmayı seçti;
kayıt yönlendirmesi ve gizli terminal girişli tek hücre komutu hazır.
On ek protokol testi geçti (oturumdaki yeni toplam 28); gerçek
ohsome erişimi kullanıcı anahtarını gerektiriyor. Anahtar sohbetten alınmaz.
İki sınırlı
GRIP sorgusu Muğla örneğinde bu servis için sıfır kayıt verdi; yol yokluğu
sayılmadı, geometri alınmadı.
[Çok etkenli altyapı kaydı](PROJECT_CONTINUATION_2026-12-08.md#çok-etkenli-elverişlilik-için-veri-altyapısı).

**8 Aralık son seçim: Orman Koşulları ve Yangına Elverişlilik Asistanı.**
Kullanıcı ilk alternatifi seçti: konum/takvim günü için tahmin edilen
yangın hava tehlikesi, ayrı uydu bitki örtüsü durumu ve veri güncelliği.
Gelecek gün hesabı yine hava tahminine dayanır; gerçek yangın çıkma yüzdesi
değildir. Eski olay/PU hedefleri tarihsel tutulur; yeni veri seti olarak
yeniden adlandırılmaz. Yeni yön sözleşmesi hazır. Bir açık WMS metadata
isteği yanıtlandı; iki Météo-France katmanı bulundu, sayısal nokta erişimi
ve takvim ufku henüz doğrulanmadı. Yeni eğitim/web yok; öncelik yeni veri.
[Seçim ve ilk kaynak kontrolü](PROJECT_CONTINUATION_2026-12-08.md#seçilen-ürün-ve-yeni-veri-hazırlığı).

**8 Aralık son açıklama: yalnız üniversite yazısı yolu kapalı; bireysel talepler açık.**
Kullanıcı bireysel veri gönderimlerini kendisinin yaptığını açıklaştırdı.
Önceki bütün bireysel iletişimi kapatan yorum fazla genişti; düzeltildi.
Kullanıcı ürün alternatiflerini değerlendirmeye açık, fakat yeni hedef seçmedi.
Asıl yangın riski hedefi, eğitim/web bekleme düzeni ve final merge kapısı
karar gelene kadar korunuyor. Yangına elverişli koşullar/bitki nem indeksi
öngörüsü ve yangın sonrası yeşillenme öngörüsü yalnız öneri olarak incelendi;
hiçbiri için yeni veri, eğitim veya web uygulaması başlatılmadı.
[Seçenekler ve veri gereksinimleri](PROJECT_CONTINUATION_2026-12-08.md#ürün-seçenekleri-ve-yazışma-tercihinin-açıklığı).

**8 Aralık önceki iletişim yorumu — bireysel talep kapsamı son açıklamayla düzeltildi.**
Kullanıcı üniversite yazısı ve bireysel OGM e-postasını şimdilik sürdürmek
istemiyor. Önceki taslak/telefon önerisi etkin görev değil; mesaj gönderilmedi.
Asıl 24 saatlik orman/çalı yangını hedefi korunuyor. Açık veriler ve mevcut
koşullu PU hazırlığı sürdürülecek; bu karar uydu kaydını gerçek yangın
etiketine çevirmiyor veya eksik bilimsel değerlendirmeyi tamamlamıyor.
Yeni eğitim ve web yok; kullanıcının manuel eğitim iş bölümü korunur.

Aynı devamda 2.724 eksik satırın iş listesi hazırlandı: hava eksikleri
28 hücrede, bitki eksikleri 140 hücre–ay/pencere planlama grubunda.
Bunlar onarım veya gerçek kaynak görüntü sayısı değil; boş kaynak kimlikleri
uydurulmadı. Ayrı 2.724 anahtar/ay sayacı denetimi geçti. Ana tablo değişmedi.
[Son tercih, liste ve sınırlar](PROJECT_CONTINUATION_2026-12-08.md#yeni-yazışma-olmadan-devam-ve-eksik-girdi-iş-listesi).

**8 Aralık sonraki tercih: üniversite yazısı olmadan öğrenci olarak OGM'ye e-posta talebi denenecek.**
Kullanıcı doğrudan öğrenci başvurusu yolunu önerdi; dört il için tek talep
taslağı sohbette hazırlandı. Bu, üniversite adına temsil veya resmî yazı
koşulunun kalktığı anlamına gelmez. Merkez dairenin uygun veri talebi
e-posta adresi doğrulanamadı; resmî birim sayfasındaki 0312 296 41 19
telefonundan doğru adresin öğrenilmesi önerildi. Henüz e-posta gönderilmedi,
kurum yanıtı/veri alınmadı. Vekil hedefe geçiş, etiket veya final merge yok.

**8 Aralık sonraki veri işi: gerçek hava tahmini örneği hazır; hedef kararı açık.**
Mevcut Muğla hücresinde 2024'ün tek tahmin koşusundan beş değişken/25 saat
hazırlandı; 125 ham değer ve 24 doğru yağış aralığı ayrı kontrol edildi.
On test geçti. Erişim zamanı, nokta–alan ve geçmiş–gelecek özellik ayrımları
nedeniyle bu örnek henüz eski modele girdi değil. Daha eski yıllar için
GDEX GFS tahmin arşivi belgelendi. Altı kaynak incelemesi yeni kabul edilmiş
yangın etiketi sağlamadı. Sıradaki insan kararı gerçek hedef için kayıt
edinme yolunu yeniden açmak veya açık uydu kaydı hedefini seçmek; hedef
kendiliğinden değiştirilmeyecek. Web/eğitim yok, nihai merge hâlâ kapalı.
[İş, kanıt ve somut seçenekler](PROJECT_CONTINUATION_2026-12-08.md#açık-kaynak-taraması-ve-gerçek-tahmin-verisinin-ilk-hazırlığı).

**8 Aralık son öncelik düzeltmesi: ürün geçmiş kayıt ekranı değil, konuma göre gelecek yangın riski.**
Kullanıcı web geliştirmesinin erken olduğunu açıkladı; veri hazırlığına dönüldü.
Web geliştirmesi askıda, geçmiş inceleme Power BI'nın görevi. Yeni hazırlık
kontrolü 44.082 satırda gerçek hedef/L alanlarının boş, gözlem durumunun bilinmiyor,
canlı kullanım izni olan satırın sıfır olduğunu doğruladı. 41.358 satırın 27
özelliği tam; bu bilimsel hedef/ürün kabulü değildir. Sonraki iş kabul edilebilir
olay/PU dayanağı ile tahmin anında mevcut hava/bitki girdisi sözleşmesidir.
Eğitim ve değerlendirmeyi kullanıcı manuel yapacak; nihai merge onayı korunur.
[Ürün amacı, eksikler ve veri işi](PROJECT_CONTINUATION_2026-12-08.md#ürün-amacına-dönüş-ve-veri-hazırlığının-gerçek-durumu).

**8 Aralık web ilerlemesi: harita ana ekranının ilk çalışan yerel sürümü hazır.**
Kullanıcı ana ekran için haritayı seçti. Yeni yerel uygulama ortak sunum verisini
okuyor; il/tarih/inceleme ayarı, harita seçimi, ayrıntı ve sayfalama çalışıyor.
12 davranış/HTTP testi ve gerçek tarayıcı kontrolü geçti. Mersin filtresi
2.038 kayıt/1.576 puan; 1 Temmuz 2022'de yedi kayıt. 27 alanın ayrıntısı
kaynakla eşleşti. Adlar ve birimler sadeleştirildi; kaynak değerler değişmedi.
Bu ilk teknik sürüm; son görsel/ürün tercihleri kullanıcıda. Eğitim, yeni
puanlama ve Power BI işlemi yok. Yerel test sunucusu ve kontrol sekmesi kapandı.
[Başlatma, kapsam ve kontrol](PROJECT_CONTINUATION_2026-12-08.md#harita-ana-ekranının-ilk-çalışan-sürümü).

**8 Aralık web ve Power BI görev paylaşımı:** Web sitesini asistan kodlar
ve teknik olarak kontrol eder; görünüm, içerik, özellik ve işleyiş kararları
kullanıcıya aittir. Somut seçeneklerle bu kararları al; kullanıcı adına son
ürün tercihleri belirleme. Power BI raporunu kullanıcı kendi uygular;
asistan veri dosyaları, adım adım yönerge ve sonuç açıklaması sağlar.
Kullanıcı yerine Power BI raporu oluşturma/düzenleme/yenileme/kaydetme.
Ortak veri hazırlığı ve teknik denetim devam edebilir. Bu iş bölümü önceki
genel web/BI otomasyon planının güncel açıklamasıdır.

**8 Aralık yeni çalışma düzeni: eğitim kullanıcı tarafından yürütülecek.**
İlerleme öğrenci dilinde; ne yapıldı, neden yapıldı ve ne kaldı açıklanacak.
Veri seti hazır olduğunda eğitimden önce durup açıkça bildir. Eğitim ve
model değerlendirme/puanlama adımlarını kullanıcı çalıştıracak; asistan
sıralı yönerge, beklenen çıktı ve sonuç açıklaması verecek. Genel devam
mesajı otomatik fit/deney/değerlendirme çalıştırma izni değildir. Önceki
modeller korunur; kullanıcının kendi eğitimi gibi sunulmaz. Veri ve uygulama
hazırlığını ilerlet; kullanıcıya rutin teknik kontrol görevi verme.

**8 Aralık teslim önceliği: web ve Power BI veri araştırmasının sonuna bırakılmayacak.**
Araştırmacı web sitesi, Power BI dosyası, eğitim/değerlendirme ve raporun aynı
teslimde olduğunu açıkça belirtti. Beş teslim hattı tek plana bağlandı;
12/18/24/29 Aralık ara hedefleri, 30–31 Aralık düzeltme payı. Bunlar planlama
hedefi; bilimsel kabul veya kesintisiz çalışma garantisi değildir.
Mevcut kaynaklardan ortak web/BI sunum verisi üretildi: 44.082 araştırma satırı,
80.604 kayıtlı ana model puan satırı (eksikler dahil), dokuz ayar/iki ayrı takvim.
1.190.214 özellik değeri ve bütün puan/null/anahtarlar ayrı okuyucuyla eşleşti.
Bu yeni eğitim, skor, nihai etiketli birleşim veya bitmiş PBIX/web değildir.
[Plan ve ortak aktarım](PROJECT_CONTINUATION_2026-12-08.md#bütünleşik-bitirme-teslimi-ve-hızlandırma).

**8 Aralık sonraki adım: dört hücrede 2024 yerel bitki örtüsü tanısı tamamlandı.**
1 Temmuz 2024 / 30–60 gün için 33 hücre–sahne eşleşmesi ve sekiz özet üretildi.
Bütün pencerelerde bileşik geçerli alan desteği %100; bu her sahnenin bulutsuz
olduğu anlamına gelmez. Ayrı özet/dosya denetimi ve 31 ilgili test geçti.
Muğla'da bağlantı kesintisinden sonra aynı başlangıç saati/sayaçla 30 dizi
korunup üçü tamamlandı: toplam 241,42 saniye, 39.916.925 bayt/768 istek.
İlk dört katalog isteğinin ayrıntılı günlüğü alt süreççe üzerine yazılmış;
toplam sayaçta dahil, tam tekil ağ günlüğü kabulü yok. Eski–yerel yöntem
farkı ve gerçek hedef kabulü açık. Aynı dört hücrede haftalık Temmuz girdisi
ve sabit model puanı için somut öneri hazır; henüz yürütülmedi.
[Sonuç ve deney yönü](PROJECT_CONTINUATION_2026-12-08.md#2024-dört-hücre-tanısı-tamamlandı).

**8 Aralık sonraki ilerleme: dört il uydu karşılaştırması tamamlandı.**
Eksik 14 hücre–sahne eşleşmesi üretildi; toplam 33 eşleşme/sekiz 30–60 günlük
özet hazır. 19 eski dizi ve dört eski özet değişmedi; ayrı dosya/sayaç/özet
hesabı denetimi geçti. Yeni koşu 54,68 saniye, 17.457.583 bayt/331 istek;
önceki denemeler dahil toplam 39.979.417 bayt/807 istek. 28 ilgili test geçti.
Yedi pencerede NDVI farkı en çok 0,0000661, NDMI 0,0000431; Mersin 60 günde
0,0015661/0,0020289 fark var. İki kenar ağırlığı hipotezi bunu kapatmadı.
Yerel yol çalışıyor; eski yöntemle eşdeğerlik/özellik kabulü açık. Aynı dört
hücrenin 2024 tanısı için sınırlı öneri hazır, henüz yürütülmedi.
[Ayrıntı ve sıradaki karar](PROJECT_CONTINUATION_2026-12-08.md#dört-il-karşılaştırmasının-tamamlanması).

**8 Aralık sonraki kontrol: eksik SR_B5 bandı yerelde doğrulandı.**
Araştırmacının EarthExplorer üzerinden indirdiği 99.739.999 baytlık görüntünün
930 bloğu/59.841.471 pikseli hatasız okundu. Ürün, Level-2 ölçeği, MTL köşe
koordinatları ve eski kırmızı bant başlığının grid bilgileri eşleşti;
Mersin örnek hücresi kapsanıyor. Doğrulanmış kopya proje veri klasöründe,
İndirilenler'deki asıl dosya korunuyor. Kayıt/giriş ve bu bant indirme adımı
artık beklenmiyor. Kalan 14 hücre–sahne eşleşmesi henüz tamamlanmadı;
yeni uzaktan aktarım, özellik, model veya etiket üretilmedi.
[Dosya kontrolü ve devam sınırı](PROJECT_CONTINUATION_2026-12-08.md#manuel-bant-edinimi-sonrası-yerel-kontrol).

**8 Aralık proje devamı: birleşik veriden model sonuçları birebir tekrar üretildi.**
Dokuz sabit modelde 2022'nin 4.841 uygun kaydı/43.569 sonlu puanı eski CSV
ve arayüz verisiyle tam eşleşti; 1.732 puansız kayıt korundu. Yeni eğitim,
yeni anahtar/yıl puanı veya nihai merge yok. Onaylı 774 saniyelik Landsat
devamı aynı 12.351 bayt TIFF olmayan yanıtta 3,36 saniyede durdu; 19 eski
dizi/dört özet değişmedi, yeni tamamlanan sahne yok. Ayrı sayaç/dosya
denetimi ve iki grupta 33 ilgili test geçti. Alternatif aynı ürünün tek
bandı ve metadata'sı için USGS EarthExplorer yolu doğrulandı; kullanıcı
hesabı olmadığını bildirdi, kayıt yönlendirmesi bekliyor. Ana hedef ve
2024 bitki örtüsü açıkları sürüyor.
[Sonuç, aşama ve kayıt/indirme yolu](PROJECT_CONTINUATION_2026-12-08.md).

**8 Aralık: akademik dil ve özet kontrolü tamamlandı.**
Türkçe ÖZET 8., İngilizce ABSTRACT 9. PDF sayfasında; şablondaki iki
ayrı bölüm korunur. Sohbet/otomasyon notları ana metinden ayrıldı;
giriş, literatür ve sonuç anlatımı düzenlendi. Kullanım kaydı ayrı
proje belgesinde korunur; manuel yazarlık iddiası eklenmedi. Son
Word/PDF 27 sayfa; 12 bölüm/43 paket parçası ve değişmez bilimsel
tablolar doğrulandı, bütün sayfalar görsel kayda bağlandı. Eski dosyalar
korunur; güncel gönderim kopyası aşağıdaki raporda. Yeni bilimsel
işlem veya final merge yoktur.
[Son kopya ve kontrol](THESIS_LANGUAGE_REVIEW_2026-12-08.md).

**7 Aralık son biçim karşılaştırması: gönderim kopyası v2 hazır.**
Şablonun alt başlık/sekme/şekil–çizelge/erişim tarihi kuralları
düzeltildi; araştırmacının sağladığı kapak ve danışman bilgisi eklendi.
Son kopya 28 sayfa; 12 bölüm/43 paket parçası ve değişmez bilimsel
tablolar kontrol edildi. İlk üç ana bölümün mevcut metni hazır;
4–5 eldeki deney sonuçlarıyla taslak. Bu nihai tez/yangın hedefi
kabulü değildir. Önceki dosya korunur; gönderim için v2 kullanılmalı.
[Son dosya ve bölüm durumları](THESIS_PROGRESS_TEMPLATE_2026-12-07.md#son-şablon-karşılaştırması-ve-gönderim-kopyası-v2).

**7 Aralık sonraki teslim: okul şablonunda ilerleme taslağı hazır.**
Mevcut veri, dokuz model, yardımcı ölçüler ve açık konular beş ana
bölümle Word/PDF'ye yerleştirildi. 28 sayfa, 258 tablo/sözlük hücresi;
ayrı CSV sayımı, 675 ölçü aritmetiği ve 12 sonuç aralığı denetlendi.
Şablonun 12 bölüm düzeni ve korunacak parçaları eşleşti. Son görsel
kontrol kaydı yerel dosyalardadır. Danışman bilgisi doldurma alanıdır;
bu ilerleme taslağıdır, resmî bitmiş tez veya gerçek risk doğrulaması
değildir. Oyun sırasında ön plan girdisi olmadan çalışıldı; e-posta,
yeni bilimsel veri/eğitim/skor veya final merge yok.
[Taslak, denetim ve kapsam](THESIS_PROGRESS_TEMPLATE_2026-12-07.md).

**7 Aralık sonraki teknik kapanış: tek açılış sayfalı çalışma paketi hazır.**
Birleşik 44.082 satırlık araştırma verisi, tam filtreli veri ekranı ve
değişmemiş haritalı 2022 model sonuçları 518 dosyalık/42.116.126 bayt
ZIP'te toplandı. Eski 499 dosya byte olarak korundu; ayrı dizin/ZIP
ve farklı klasöre çıkarma denetimi geçti. Altı yeni bağlantı taşınan
klasörde geçerli; gerçek tarayıcı renderi yapılmış sayılmaz. Yeni
model/skor/etiket/yıl/final merge yok. Teknik veri/model/paket bağlantısı
tamam; gerçek yangın hedefine bilimsel kabul ve 2024 açığı sürüyor.
[Tek açılış, kapsam ve makbuzlar](WORKING_RESEARCH_RELEASE_2026-12-07.md).

**7 Aralık: mevcut deneysel kohortun birleşik inceleme tablosu ve model devri hazır.**
44.082 anahtar/822 hücre/27 özellik, kalite/kaynak ve dokuz S önerisiyle
106 sütunlu CSV/Parquet'te toplandı. 41.358 tam/2.724 eksik satır;
gerçek Y/L boş, gözlem unknown, negatif izni false. 3.670 bağlı dosyanın
8.053.045.148 baytı ve 60 ay makbuzu yeniden hash ile eşleşti. Ayrı
okuyucu bütün kaynak sütunlarını ve iki biçimi eşledi; 26 ilgili test
geçti. Dokuz eski model/15 alan sırası değişmedi; 34.365 satır teknik
tam-alan/sonlu girdi desteğine sahip, yeni fit/tahmin yok. Bu 2018–2022
kaynak koşullu araştırma kohortudur; nihai 0/1 2018–2023 birleşimi değil.
Dört il Landsat önerisi devam talimatıyla yürütüldü; Antalya/İzmir dört
özeti tamam, Mersin NIR yanıtı HTML olduğu için durdu, Muğla işlenmedi.
2024 bitki örtüsü ve ana hedefe bilimsel aktarım açık. Tahmini 1 Ocak'a
25 gün; yetişme veya gerçek risk başarımı garantisi yok.
[Dosyaları açma, kontroller ve teslim yolu](RESEARCH_DATA_ASSEMBLY_2026-12-07.md).

### Önceki tarihli çalışmalar

**25 Kasım sonraki devam: tek hücrelik yerel Landsat provası tamamlandı.**
Yedi sahne, iki yıl/30–60 gün için dört tanısal özet; önceki denemeler
dahil 738,802 saniye, 13.028.791 yanıt gövdesi baytı ve 204 HTTP denemesi.
Özgün süre/bayt sınırı korundu; GCP veya ücretli hesap/işlem yok.
2022 eski karşılığa en büyük NDVI farkı 0,000153023, NDMI 0,000076771;
tek hücrede küçük fark, yöntem eşdeğerliği kabulü değil. 2024 iki sahne
kalite sonrası tümü eksik; iki pencerenin aynı olması ayrı doğrulandı.
40 ilgili test ve ayrı hash/sayaç/pikselden özet geri hesabı geçti.
İki basit sınır ağırlığı yaklaşımı farkı kapatmadı. Tüm 2024 üretimi,
model/etiket/final merge yok. Dört ilde birer hücre için 2022/15 dakika/
256 MiB genişletme önerisi hazır, henüz yürütülmedi; yeni karar gerekir.
[Sonuçlar, sınırlar ve somut öneri](LOCAL_LANDSAT_COMPATIBILITY_RESULTS_2026-11-25.md).

**25 Kasım sonraki devam: sınırlı 2024 kaynak/girdi incelemesi tamamlandı.**
2024'ten 2.960 katalog tespiti, 320 kaynak günü/505 hücre; bunlar yangın
veya yeni S sayısı değil. 366 günlük meteoroloji geri okumasında 1.061.034
hücre–gün ve 878.400 tam alan uygun kayıt doğrulandı. 1.797 tespit bağlı
meteoroloji kuralını geçiyor. Ana modelin dört NDVI/NDMI alanı için 2024
girdisi kontrol edilen tam depolarda ve küçük pilot takvimlerinde yok.
15 alanlı model çalışmadı; eksiklere değer uydurulmadı. 32 ilgili test ve
ayrı kaynak/meteoroloji sayım-hash denetimi geçti. 2024 meteorolojisinin
eski kontrollerde incelendiği ayrıca açıklandı; bütün yıl ilk kez/kör
açılmış gibi sunulmaz. Yeni öneri: GCP kullanmadan tek hücrede en fazla
128 MiB/900 saniye yerel Landsat uyumluluk provası; henüz yürütülmedi.
[Somut eksik, bulgular ve sonraki seçenek](2024_FEASIBILITY_RESULTS_2026-11-25.md).

**25 Kasım sonraki devam: aşama geçiş dosyası netleştirildi, ayrı yıl önerisi hazır.**
23 Kasım'da seçilmiş deneysel teknik/prototip geçişi tamamlanmış kabulüyle
kaydedildi; bu eski karar tekrar sorulmaz. Ana hedefin üç bilimsel kabul
konusu açık. Sekiz makbuz, dokuz sabit model ve 15 alan sırası güncel
kimliklerle eşleşti. Eski özellik dizininde 2.191 gün/2018–2023 var;
2024 bu dizinde yok, tüm diskte yokluğu iddia edilmiyor. Birleşik FIRMS
CSV'sinin yalnız şeması okundu. Yeni öneri: 2024'te ayrı yıl sınamasının
yerel uygulanabilirliğini 900 saniyede incelemek; yeni yıl bilimsel
erişimi henüz yetkilendirilmedi. Yeni model/tahmin/etiket veya nihai
birleştirme yok. [Aşama sonucu ve somut kapsam](STAGE_TRANSITION_REVIEW_2026-11-25.md).

**25 Kasım açık A sonrası: 32 kaydın ayrı aday hazırlığı tamamlandı.**
Ana 2017 merkez bağlamı 11 orman/çalılık, 8 tarım, 13 diğer; 32 hücre
su kapsamında korunuyor. İki koşullu saat/dokuz yakın-geçmiş ayarında
576 satır üretildi. Beş kayıt bütün 18 ayarda ve hedef gününde kararlı
koşullu öneri; gerçek beş yeni yangın değil. Dört kaydın hedef günü
saat duyarlılığında değişiyor. 30 ilgili test ve ayrı doğrudan raster/
standart saat/skaler mesafe denetimi geçti. Eski S/U/model değişmedi.
Teknik paket/prototip/rapor hazır; üç ana bilimsel geçiş konusu açık.
26–29 Kasım karar aralığı henüz geçmedi; tahmini 1 Ocak'a 37 gün var.
Doğrulanmış risk sistemi için yetişme garantisi yok.
[32 kayıt sonucu ve aşama değerlendirmesi](MESOGEOS_CANDIDATE_REVIEW_2026-11-25.md).

**25 Kasım sonraki devam: Mesogeos yardımcı kaynak pilotu ve ayrı denetimi tamamlandı.**
159.822.559 bayt kaynak, özgün 900 saniye sınırında alındı; yalnız
2018–2022 alanları ve dört ildeki 92 kaydın geometrileri incelendi.
30 kaynak noktası son yanmış alan içinde/sınırında, 62'si dışında;
hepsi 1 km içinde. Ham gün/hücre bağlam aramasında 60 eski S önerisi,
5 atamasız U ve 27 eski takvimde bulunmayan anahtar var. Bunlar gerçek
yangın veya yeni etiket sayısı değildir. 53 ilgili test ve ayrı ham
kayıt/geometri/hash denetimi geçti. HTTP durması sonrası normal tarayıcı
devamı ve kapanmış log hash istisnası ayrı kaydedildi. Yeni S/Y/L,
model, 2023–2025 değer erişimi veya final merge yok. Sıradaki yöntem
seçimi, farklı 32 durumun ayrı S önerisi hazırlığına aday edilmesi veya
yalnız yardımcı kanıt olarak tutulmasıdır.
[Bulgular, doğrulama ve sınırlar](MESOGEOS_REFERENCE_RESULTS_2026-11-25.md).

**25 Kasım önceki hazırlık: yeni yardımcı olay kaynağının somut pilot önerisi hazırlandı.**
Mesogeos'un açık ayrı vektör klasörü ve dosya başlıkları okundu. 34 alan,
EPSG:5643 ve hazır örneklerdeki eksi bir gün dönüşümü doğrulandı; yanlış
gün/CRS aktarımını önleyen inceleme planı hazırlandı. Yeni kaynaktan olay
satırı açılmadı. Yaklaşık 53 MB ilk tablo, ilgili kayıt varsa toplam 160 MB
yardımcı alan incelemesi; 900 saniye sınırı. Mevcut 65 uygun Mersin gününün
51–52'si yayımlanan üst tarihe kadar geliyor; bu yeni olay eşleşmesi değil.
43 ilgili test ve ayrı 19 girdi/sekiz destek sayısı denetimi geçti.
Yeni kaynak yöntem kapsamı için araştırmacıya A/B sunulacak; pilot henüz
yürütülmedi. [Bulgu ve somut öneri](MESOGEOS_REFERENCE_PROPOSAL_2026-11-25.md).

**24 Kasım sonraki devam: bütünleşik araştırma raporu hazır.**
Veri, yöntem, dört seçili gerçek çalışma, ortak çift sonuçları, kaynak
örtüşmesi, iyi/zayıf örnekler ve açık bilimsel konular 11 sayfalık PDF'de
toplandı. Sekiz tablonun 126 hücresi, 675 eski ölçünün aritmetiği ve 18
aralık hücresi ayrı geri okumayla eşleşti; 11 sayfanın tamamı asistan
tarafından görüntü olarak incelendi. Word render bileşeni yok; doğrulanmamış
DOCX teslim edilmedi. Yeni eğitim/tahmin/etiket/yıl/final merge yok.
Bu çalışma okul biçimine uyarlanmış son teslim veya ana yangın hedefinin
kabulü değildir. [Çıktı ve denetim](THESIS_RESEARCH_REPORT_2026-11-24.md).

**24 Kasım sonraki devam: taşınabilir inceleme paketi ve tek başlangıç sayfası hazır.**
Güncel v3 ekranı, ayrı veri/model parçaları, sonuç ekleri ve 272 belge
anlık görüntüsü 499 dosyalık / 24.032.305 bayt ZIP'te toplandı.
191 eski üye ve v3 bilimsel/UI byte'ları korundu; yalnız üç kanıt
bağlantısının adresi paket içine taşındı. 39 Python testi, dizin/ZIP
bütünlüğü, 20 HTML/üç kanıt bağlantısı ve farklı klasöre çıkarılan
arayüzün 14 DOM testi geçti. Gerçek tarayıcı görsel render kontrolü
değil; yeni fit/tahmin/etiket/yıl/final merge yok.
[Açılış, kapsam ve makbuzlar](PORTABLE_RESEARCH_RELEASE_2026-11-24.md).

**24 Kasım sonraki devam: konum ve kanıt gezinmeli araştırma prototipi v3 hazır.**
244 kayıtlı hücre kaynak grid geometrisiyle haritada seçilebilir;
yaklaşma/geri dönüş, 12 örneğe geçiş ve mevcut karşılaştırma özeti
eklendi. 89.527 köşe, örnek anahtarları ve mevcut aralıklar ayrı
eşleşti. Skor/özellik payload'ı ve hesap çekirdeği v2 ile byte olarak
aynı; yeni model/etiket/yıl/renk sınıfı yok. Bu devamda 30 Python
ve 14 çevrimdışı DOM testi geçti. Gerçek tarayıcı görsel render
doğrulanmadı; kullanıcı teknik test kapısı yok.
[Açılış, kullanım ve makbuzlar](GEOGRAPHIC_RESEARCH_PROTOTYPE_2026-11-24.md).

**24 Kasım A seçimi sonrası: kaynak-örtüşmesi sınaması tamamlandı ve ayrı doğrulandı.**
Araştırmacının “önerinden devam” yanıtı önerilen A'nın yürütme kararı
olarak kaydedildi. Mevcut skorlarla 405 ölçü / 47.889 model-grup çift
kaydı üretildi; 135 eski sonuç ve 270 yeni alt-kesit farkı ayrı hesapla
eşleşti. Ana model genel kredi aralığı G0'da 0,528110–0,566892,
G1'de 0,529817–0,577408, G2'de 0,523853–0,569444. Altı ortak
aynı-anahtar kaydı çıkarınca genel ayrım korunuyor; yakın gün ayrımı
zayıf kalıyor. Bu bulgu gerçek yangın doğrulaması veya eşdeğerlik
testi değil. Yerel MLflow 405 değeri aynen geri okudu; üç yeni dahil
34 ilgili test bu devamda geçti. Yeni fit/tahmin/Y/L/yıl/final merge yok.
[Sonuç, sınır, şekil ve makbuzlar](SOURCE_DISJOINT_EVALUATION_RESULTS_2026-11-24.md).
Aşağıdaki karar bekleyen hazırlık, bu A seçiminden önceki tarihsel durumdur.

**24 Kasım sonraki hazırlık: kaynak-örtüşmesini ayıran somut değerlendirme önerisi hazır; yeni ölçüm çalıştırılmadı.**
Ayrı Mersin'in 81 kaynak gününden 65'i ana kaliteye uygun. Altı uygun
gün aynı hücre/günde uydu S önerisiyle örtüşüyor; bu günler çıkarılınca
59 gün/1.744 çift, dört-il takviminde anahtarı hiç olmayan daha dar
kesitte 56 gün/1.656 çift kalıyor. Karşılaştırma günleri sabit, çıkarılan
kaynaklar U/negatif yapılmıyor. 81 anahtar ve 15 destek satırı özgün
CSV'lerden ayrı doğrulandı; üç yeni dahil 31 ilgili test bu devamda geçti.
Öneri en fazla 405 mevcut-skor ölçüsü/900 saniye; yeni fit/tahmin/yıl
yok. Aynı anahtar ayrılığı gerçek olay bağımsızlığı veya yangın doğrulaması değil.
[Kapsam, ölçülen destek, durma koşulları ve A/B kararı](SOURCE_DISJOINT_EVALUATION_PROPOSAL_2026-11-24.md).
Araştırmacı yeni değerlendirme kapsamını seçmeden önerilen sonuç hesabı başlatılmadı.

**24 Kasım sonraki devam: örnek düzeyinde sıralama incelemesi ve sonuç/tartışma taslağı hazır.**
251 kaynak-gün üyeliği envanteri korundu; dokuz ayarda destekli
165 dört-il ve 65 ayrı Mersin örneğinden alt/orta/üst 12 örnek aynı
kuralla seçildi. 3.132 ayar/gün karşılaştırması, 180 özellik bağlamı
ve 360 günlük sıra ayrı hesapla eşleşti. Dört ilde 57/165, ayrı
Mersin'de 27/65 örnekte dokuz ayarın kredileri 0,5'in iki tarafına
geçiyor; bu karar eşiği veya anlamlılık testi değil, duyarlılık tanısı.
108 eski ölçülük karşılaştırma şekli ve iki PNG hazır; üç yeni dahil
31 ilgili test bu devamda geçti. Yeni model/tahmin/etiket/yıl yok.
[Örnekler ve makbuzlar](FROZEN_CASE_REVIEW_2026-11-24.md) ·
[Bitirme sonuç/tartışma taslağı](research/RESULTS_DISCUSSION_DRAFT_2026-11-24.md).
[Bölüm iskeleti ve iddia–kanıt haritası](research/THESIS_CLAIM_MAP_2026-11-24.md)
de hazır; tarihsel koşular güncel sonuçlarla karıştırılmıyor.

**24 Kasım: sabit skor desteği, veri/model kartları ve denetlenmiş yerel araştırma teslimi tamam.**
Yeni eğitim/tahmin olmadan 54 genel, 864 bağlam, 6.456 kaynak-gün/model
ve 5.262 hücre-çıkarma satırı ayrı ilişkisel hesapla doğrulandı.
Ana modelin dört-il ölçüsü 135–143 hücreye yayılıyor; en yoğun hücre
çiftlerin %2,65–3,06'sını taşıyor. Bu tanı gerçek yangın hedefini
doğrulamıyor. 44.082 satır/27 özellik, ayrı üyelik ve kaynak parçaları,
dokuz model ve iki 2022 takviminin arayüzü 198 dosyalık yerel teslimde
toplandı; dizin/ZIP ve bilimsel kapsam denetimi geçti. 34 ilgili test
geçti; kullanıcıya teknik test görevi yok. Güncel teslim
`local_research_release_v2/20261124T023339Z_6f277b31`.
[Bulgular, kartlar, açılış ve makbuzlar](LOCAL_RESEARCH_RELEASE_2026-11-24.md).
Y/L, gözlem/negatif etiketi, 2023–2025 ve final merge kapıları korunur.
Geçmiş 23 Kasım ekran talebi aşağıda tarihsel kayıttır; güncel olarak
geri çekilmiştir, ilerleme koşulu değildir.

**23 Kasım teknik iş bölümü düzeltmesi: kullanıcı ekran testi kapısı kaldırıldı; v2 otomatik DOM kontrolleri geçti.**
Sayım/filtre/tıklama/sayfalama/grafik/özellik açılması asistanın
teknik işi olarak AGENTS.md'ye kaydedildi. jsdom 31.0.1 yalnız
geliştirme/test bağımlılığı olarak sabitlendi. Gerçek HTML ve
denetlenmiş payload ile dokuz çevrimdışı DOM testi geçti; kullanıcı
bildirimindeki 2.038 sayısı dört-il takvimi/Mersin ek filtresiyle
yeniden üretildi. Ayrı Mersin takvimi 2.383 / 1.929 verdi.
Puan kartı ve filtre bağlamı açıklaştırıldı; v2 veri/hesap kodu
v1 ile byte olarak aynı. Yeni model/etiket/yıl veya bilimsel sonuç
yok. Görsel tarayıcı render doğrulaması hâlâ yapılmış sayılmıyor;
bu sınırlama kullanıcı teknik onayı bekleme nedeni değildir.
[Güncel v2 dosyası ve kontrol makbuzu](RESEARCH_PROTOTYPE_2026-11-23.md#sonraki-teknik-kontrol-düzeltmesi-ve-v2).

**23 Kasım uzun devamı: kapsam/kalite işleri kapandı; açık A ile yerel araştırma prototipi hazır.**
İki 2022 takviminin 8.956 üyeliği / 245 ortak / 8.711 farklı
anahtarı, 80.604 skor satırı ve kaynak bağlantıları ayrı denetlendi.
Meteorolojide eksik alan desteği ile dolu ama kısmi alan ayrıldı;
3 Ekim'in üç profiliyle 540 sabit skor ölçüsü doğrulandı. Aynı
sabit model, ana tam-alan kuralıyla 23.280–29.140 fit satırında
dokuz kez kuruldu; 28,48 saniye, 900 saniye sınırı. Ortak tam-alan
2022 çiftlerinde yeni yardımcı AUC dört ilde 0,567280–0,601843,
Mersin'de 0,528110–0,566892; daha yüksek puan için kural gevşetilmedi.
270 ölçü ve model/fit/skor denetimi, yerel MLflow tam geri okuma geçti.
[Kapsam, kalite ve bütün makbuzlar](DATASET_SUPPORT_AND_WEATHER_REVIEW_2026-11-23.md).

Araştırmacı A ile koşulları açık araştırma prototipini seçti.
İki takvim, dokuz ayar, filtreler, aynı-hücre/ay sıra grafiği,
27 özellik ve kaynak/kalite ayrıntısı yerelde hazır. 65 farklı
ilgili Python ve yedi Node testi geçti; 241.812 skor ve aynı
sayıda özellik değeri ayrı eşleşti. Gerçek tarayıcı ekran kontrolü
kullanıcıda; eski ekran onayı yeni prototipe aktarılmadı.
[Açılış ve gerçek doğrulama sınırı](RESEARCH_PROTOTYPE_2026-11-23.md).
Teknik deneysel teslim hazır; ana hedefin üç bilimsel koşulu,
Y/L, risk renkleri, kapalı yıllar ve final merge kapıları korunuyor.

**23 Kasım sonraki devam: sabit dokuz XGBoost deneyi ve kapanışı tamam.**
Somut A önerisi sonrası devam talimatı ayrı yürütme kaydıyla
uygulandı. SHA ile sabitlenmiş XGBoost 3.4.1 kuruldu; aynı 15
dinamik alan/2018–2021 öğrenme ve iki mevcut 2022 takvimi kullanıldı.
Dokuz fit 56,27 saniyelik çocuk süreçte tamamlandı; 900 saniye
sınırı, dört CPU iş parçacığı ve sabit parametreler korundu.
Dört ilde yardımcı çift AUC yeni 0,565731–0,609741 (yalnız üç
ayarda artış); ayrı Mersin'de 0,553242–0,588235 (dokuz ayarda
artış). Yakın gün/yön ayrımı hâlâ sınırlı; gerçek yangın başarımı
veya en iyi üretim ayarı kabul edilmedi. Dokuz modelin yeniden
yüklenen skorları, çift kimlikleri ve 4.420 sonuç satırı ayrı hesapla
eşleşti; yerel MLflow 252 özeti tam geri okudu. Yedi yeni dahil
40 ilgili test ve beş Python dosyası kod/biçim geçti. 44.082
satırlık paket korundu; Y/L, kapalı yıllar, renk ve final merge yok.
[Sonuç ve denetim](NONLINEAR_RANK_RESULTS_2026-11-23.md).
[Veri/yöntem teslim taslağı](research/DATASET_METHODS_DRAFT_2026-11-23.md)
tamamlanan işlerle yazıldı; üç bilimsel geçiş koşulu açık.

**23 Kasım sonraki deney hazırlığı: doğrusal olmayan günlük sıralama önerisi hazır; eğitim başlamadı.**
Mevcut 44.082 satırdan aynı 15 dinamik alanla dokuz hücre–ay grup
envanteri çıkarıldı. Ayara göre 938–1.160 bilgi taşıyan öğrenme
grubu / 28.068–34.887 tam satır ve 28.081–39.014 potansiyel çift var.
2022'de aynı 5.982 tam satır/5.733–6.406 çift; sayılar eski doğrusal
karşılaştırmayla eşleşti. Mevcut ayrı Mersin kesiti 2.323 tam
satır/2.329 çifti koruyor. Tek sabit XGBoost rank:pairwise önerisi,
dokuz model, yeni ayar aramadan ve 15 dakika yerel hesaplama sınırıyla
araştırmacıya sunuldu. Paket kurulu değil; 3.4.1 bağımlılık planı
hazır, kurulum/eğitim yapılmadı. Beş yeni dahil 33 ilgili test ve
üç Python dosyası kod/biçim geçti. Yeni Y/L, 2023–2025 değeri,
skor, risk rengi veya final merge yok.
[Hipotez, sabit plan, kurulum ve karar kapsamı](NONLINEAR_RANK_PROPOSAL_2026-11-23.md).

**23 Kasım kullanıcı ekran kontrolü alındı; deneysel inceleme sürümü kapandı.**
Doğru v2 ekrandaki 44.082 / 6.573 / 242 sayım bağlamı ve satır
ayrıntıları araştırmacı tarafından doğrulandı. İlk 2.422 satırlık
sayfa eski v1 idi. Otomatik tarayıcı başarısı veya etiket kabulü
sayılmadı. On paket dosyası, makbuzlar ve ZIP güncel hash'lerle
eşleşti; dosyalar yeniden üretilmeden ayrı kapanış makbuzu yazıldı.
Yeni test/model/eğitim veya nihai birleştirme yapılmadı. İnceleme
sürümünün teknik veri ve kullanılabilirlik kontrolleri tamam;
ana yöntemin bilimsel geçişi açık.
[Kullanıcı bildirimi ve kapanış kaydı](EXPERIMENTAL_SU_PACKAGE_2026-11-23.md#sonraki-kullanıcı-doğrulaması-ve-kapanış).

**23 Kasım açık A kararı: incelenebilir deneysel S/U paketi hazır; ekran kontrolü kullanıcıda.**
2018–2022 mevcut kaynak koşullu takviminden 44.082 satır/822 hücre,
27 özellik; 41.358 tam/2.724 eksik satır korundu. 1.670 birleşim
önerisi ve dokuz ayrı ayar (412 ayara duyarlı anahtar) görünür.
Yeni Y/L veya negatif etiket oluşturulmadı; eski U örnekleme
ağırlıkları aktarılmadı. Birebir kaynak CSV kopyaları, tam kaynak/
zaman bilgisi, HTML inceleme ve 15,9 MB ZIP üretildi. Ayrı 396.738
üyelik işareti, anahtar/eksik/zaman ve ZIP üye/CRC kontrolü geçti.
Beş yeni dahil 33 ilgili test ve dört Python dosyası kod/biçim geçti.
Tarayıcı aracı yerel file protokolünü reddetti; gerçek ekran
çalışması görülmüş sayılmadı, kullanıcıya 44.082 / 6.573 / 242
filtre kontrolü sunuldu. Ana yöntem bilimsel kabulü ve nihai
etiketli birleştirme açık; yeni fit veya veri edinimi yok.
[Paketi açma, somut örnek ve makbuzlar](EXPERIMENTAL_SU_PACKAGE_2026-11-23.md).

**23 Kasım devamı: sınırlı FWI referans karşılaştırması ve ayrı denetimi tamam.**
Somut A önerisi sonrası devam talimatıyla 7 Mersin hücresi / 203 gün
ve aynı 196 çift incelendi. FWI önceki nominal günden alındı; bütün
satırlar sonlu, veri kaybı yok. Yardımcı çift AUC: FWI 0,637755,
dokuz mevcut model 0,612245–0,642857. Yakın 1–3 gün çiftlerinde
FWI 0,547619; model aralığı 0,476190–0,547619. Belirgin model
üstünlüğü/gerçek yangın başarımı kabul edilmedi. 196 çift yalnız 7
kaynak gününe dayanıyor. 203 örnek, 1.827 eski skor, 196 çift ve
50 özet/70 hücre ölçüsü ayrı hesapla eşleşti. Yerel MLflow 50 tam
ölçüyü geri okudu. Altı yeni dahil 39 ilgili test ve beş Python
dosyası kod/biçim geçti. Yeni model yükleme/fit, veri indirme, kapalı
yıl, gerçek Y/L, risk rengi veya final merge yok. Üç bilimsel geçiş
konusu açık; otomatik yeni model/indirme kuyruğu açılmadı.
[Sonuç, somut günlük örnek ve açık kalan karar](FWI_REFERENCE_RESULTS_2026-11-23.md).
Sonraki [deneysel S/U hazırlığı / yalnız doğrulanmış hedefle geçiş
seçenekleri](STAGE_ONE_NEXT_SCOPE_2026-11-23.md) somutlaştırılarak
araştırmacıya sunuldu; henüz yön seçilmiş sayılmadı.

**23 Kasım tek günlük GRIB kontrolü tamam; NetCDF ile sayısal eşitlik doğrulandı.**
2.088 baytlık tek alan, aynı 49 × 21 ızgara: 873 sonlu değer birebir
aynı, 156 eksik noktanın maskesi aynı. PDT 4.93 başlığı yerel 12:00
ve enterpolasyon yöntemi içeriyor; genel okuyucunun sıfır geçerli
saati reddedildi. İlk 00–21 saat enumerasyonu artım sayısını alan
sayısı yorumladığından ayrı makbuzla geri çekildi. Güncel yorum
8 adet 3 saat artımı kaydıdır; son kullanılan alan veya gerçek
yayımlanma saati doğrulanmış değil. Aynı-gün 00:00 erişimi ve
otomatik T−1 kabul edilmedi. 41 ilgili test ve beş yeni Python dosyası
kod/biçim kontrolü geçti. Sonraki yöntem kararı için 2–30 Haziran
Mersin kesitinde dokuz ayarda aynı 203 anahtar/7 hücre/7 kaynak
anahtarı ve FWI desteği öncesi 196 çift sayıldı; yeni karşılaştırma
ve fit yapılmadı. Yeni indirme, kapalı yıl, Y/L, risk rengi veya merge
yok. [İnceleme ve somut A/B karşılaştırma yönü](FWI_LOCAL_TIME_REVIEW_2026-11-23.md).

**22 Kasım FWI kullanıcı teslimi: başlık ve sayısal kalite kontrolü tamam.**
100.424 baytlık özgün NetCDF, Haziran 2022'nin 30 gününü ve 49 × 21
noktalı 0,25° ızgarayı içeriyor. Toplam 30.870 nokta-günün 26.190'ı
sonlu, 4.680'i sağlayıcı maskesiyle eksik; maskelenmemiş NaN/sonsuz
ve negatif 0. Eksikler korundu, 100 üstündeki bir FWI değeri yüzde
veya otomatik hata sayılmadı. Nominal 00:00 ekseni forecast reference
olarak tanımlı; yerel öğlen/forcing ve erişim zamanı eşleşmesi açık.
Bir günlük GRIB eş dosyasıyla özgün başlık kontrolü sırada; okuyucu
hazır, gerçek GRIB henüz yok. 36 ilgili test, dört Python dosyası
kod/biçim ve özgün girdi/çıktı/üretici hash kontrolleri geçti.
2023–2025, yeni fit, özellik bağlama, etiket ve nihai birleştirme yok.
Önceki aşağıdaki “dosya yok” notları edinimden önceki tarihli durumu
yansıtıyor. [Ölçümler, sınırlama ve tek günlük indirme seçimi](FWI_RECEIVED_REVIEW_2026-11-22.md).

**22 Kasım devamı: birinci aşama karar dosyası ve dosya metadata envanteri tamam.**
Doğrulanmış özellik aday dizinindeki 2018–2023 için 2.191 gün /
4.382 dosya mevcut, kayıtlı boyutlarla uyumlu; eksik dosya ve boyut
uyuşmazlığı 0. İçerik değerleri okunmadı, günlük içerik hash'leri
yenilenmedi. Bu dizin 2024/2025'i kapsamıyor; diskte başka kaynak
olmadığı veya o yılların bilimsel değerlerinin açıldığı anlamına
gelmiyor. Ek hazırlık bağımlılığı teslim planında görünür tutuldu.
Üç bilimsel geçiş konusu, desteklenen/varsayılan/açık yönleriyle
[karar dosyasında](STAGE_ONE_DECISION_PACKET_2026-11-22.md) toplandı.
Üç yeni envanter testi dahil 31 ilgili koruma testi ve iki Python
dosyası kod/biçim kontrolü geçti. FWI dosyası hâlâ yok; yeni model,
etiket, geçiş kabulü veya birleştirme yapılmadı.

**22 Kasım teslim planı ve kesinti sonrası devam düzeni gözden geçirildi.**
Tahmini 1 Ocak'a 40 takvim günü var; 26–29 Kasım ilk aşama karar
hedefi henüz geçmedi. Teknik ilerleme belirgin, fakat kaynak/PU/
değerlendirme geçişi açık ve yetişme garantisi yok. Sürekli prompt
varsayımı yerine toplu iş/karar, değişmez makbuzdan devam ve Aralık
sonunda teslim payı belgelendi. Üç mevcut temel makbuzun hash'i
kayıtlı kimlikle eşleşti; yeni deney/test sonucu üretilmedi.
FWI klasörü boş; araştırmacı henüz indirmediğini ve edinim adımını
yapacağını bildirdi. [Koşullu plan ve ilerleme karşılaştırması](DELIVERY_PLAN_REVIEW_2026-11-22.md) ·
[Bir sonraki oturumda ilk iş](NEXT_SESSION.md).

**21 Kasım ayrı Mersin takvimi ve dokuz sabit-model sınaması tamamlandı.**
A seçimiyle 2.383 anahtar, 11 ay/336 gün, 672 güncel dosya hash/
geçmiş pencere kontrolünden geçti. 2.323 tam/60 eksik satır korundu;
81 kaynak gününün 79'u tam. 318 eski X/QA birebir aynı; ayrı
UTC/rol/ay kontrolü ve gözlenen grafik bağı (ortak fit bloğu 0)
geçti. Aynı dokuz model yeniden fit edilmeden 2.329 çiftte
incelendi: yardımcı AUC 0,522542–0,540575; 1–3 gün aralığında
0,450000–0,465909. Farklı kaynağa güçlü günlük aktarım gösterilmedi;
kaynak konum/saat/kapsam belirsizliği nedeniyle gerçek yangın
başarımı veya yalnız model hatası sayılmadı. Skorlar, çiftler ve
45 ölçü ayrı hesapla doğrulandı; yerel MLflow tam geri okuması geçti.
Yeni fit, gerçek Y/L, risk rengi, kapalı yıl veya final merge yok.
[Tamamlanan çalışma ve incelenebilir dosyalar](CROSS_SOURCE_CALENDAR_RESULTS_2026-11-21.md).

Plana bağlı FWI/resmî meteorolojik tehlike referansının küçük
Haziran 2022 veri denemesi hazırlandı. Resmî EWDS formu incelendi;
giriş/lisans gerekiyor, indirme yapılmadı. Boyut/yol/gerçek NetCDF
ve CF-zaman başlığı okuyucusu hazır, mevcut netCDF sürücüsü yeterli.
FWI değeri okunmadı/hesaplanmadı veya veri setine eklenmedi.
[İnsan işlemi, tam seçimler ve kabul sınırı](FWI_REFERENCE_PILOT_2026-11-21.md).
Birinci aşamanın hedef/yöntem bilimsel kabulü hâlâ açık.
Son ilgili birleşik koşu 57 test; bu aşamanın yedi Python dosyası
kod/biçim ve üç bilimsel makbuzun güncel üretici/çıktı hash'i geçti.

**21 Kasım A seçimiyle dokuz günlük doğrusal sıralama pilotu tamamlandı.**
35.376 benzersiz fit satırı, 15 dinamik alan ve ayara göre
28.081–39.014 gün çiftiyle dokuz model kuruldu; 2022'nin aynı
5.733–6.406 tam-girdi çiftinde yardımcı AUC 0,585685–0,595230.
Tam RF'den 8/9 ayarda küçük farkla yüksek; gerçek yangın başarımı
değil. 1–3 gün aralıklı çiftlerde 0,520107–0,541187; günlük uyarı
iddiası açık. Dokuz model/fit ölçeği/çift kimliği ve 36 ölçü ayrı
doğrulandı, yerel MLflow'da tam değerlerle okundu. İlk ek il tablosu
ASCII/Türkçe ad farkında iki ili boş saydı; özgün kayıt korundu,
36 il–ayar/144 ölçü ayrı düzeltildi. Korunmuş tespit/önceki yedi gün
tanısı sorunu tek başına çözmedi; bilinmeyen gün negatif yapılmadı.
Son birleşik koşuda 36 ilgili test geçti. Yeni gerçek Y/L, kapalı yıl,
üretim ayarı/risk rengi veya final merge yok. Onaylı pilot tamam;
birinci aşama bilimsel kabulü açık.
[Sonuç ve somut günlük örnek](TEMPORAL_PAIRWISE_RESULTS_2026-11-21.md).

Sıradaki farklı-kaynak incelemesi için Mersin'in mevcut 81 kaynak /
87 U anahtarı yalnız iki tam aynı-hücre/ay çifti sağlıyor. 78 kaynak
hücre–ayında 2.383 günlük ayrı takvim, 318 mevcut / 2.065 ek yerel
X ihtiyacı var. Yeni X/skor/fit yapılmadı; yeni kaynak/takvim yönü
[somut A/B önerisinde](CROSS_SOURCE_CALENDAR_PROPOSAL_2026-11-21.md).

**21 Kasım sabit modellerin günlük takvim tanısı tamamlandı.**
27 mevcut RF yeniden fit edilmeden aynı 6.573 adet 2022 anahtarında
incelendi. Aynı hücre–yıl–ayda tam RF yardımcı çift AUC'si
0,568463–0,587403; meteoroloji 0,553183–0,581686; statik model
tam 0,5. İki tarafta meteoroloji tam olduğunda tam RF aralığı
0,576583–0,594518. İl tanısında Muğla meteoroloji aralığı
0,491701–0,582492; bütün illerde günlük risk başarımı gösterilmiş
sayılmadı. 27 tahmin ve 162 ölçü ayrı yöntemle doğrulandı, yerel
MLflow kaydı yedekli tamamlandı. 26 ilgili test/altı Python dosyası
kod-biçim geçti. Devam/özerklik talimatı somut sabit-model planına
bağlandı; yeni fit, gerçek Y/L, risk rengi veya final merge yok.
Geniş takvimde 2 km/72 saat gözlenen grafik üzerinden dönemler arası
ortak blok 0; fiziksel olay bağımsızlığı kanıtı değil. Tam 15 günlük
alanla olası fit çifti 28.081–39.014, 2022 çifti 5.733–6.406.
Bir ek destek testiyle son birleşik koşu 27 test/yedi Python dosyası
kod-biçim kontrolü geçti. Yeni kayıp/öğrenme yönü gerektiren
[dokuz küçük günlük çift modeli A önerisi](TEMPORAL_PAIRWISE_PROPOSAL_2026-11-21.md)
somutlaştırıldı; yeni fit yapılmadı. Birinci aşama bilimsel kabulü açık.
[Sonuç, anlaşılır örnek ve sınırlamalar](SOURCE_CALENDAR_DIAGNOSTIC_2026-11-21.md).

**21 Kasım takvim kontrolünün özellik hazırlığı ve ayrı geri okuması tamamlandı.**
44.082 anahtar / 60 ay / 1.824 gün, 3.648 dosya güncel hash/geçmiş
pencere kontrolü geçti. 41.358 satırda 27 X tam, 2.724 eksik satır
korundu. 2022 tanısında 6.573 satırın 5.982'si tam; meteorolojisi
tam 6.207, eksik 366. Bütün havuzda 45 hücre–ay grubunun 1.374
satırında tam hava vektörü yok; 1.398 grupta günlük vektör değişiyor.
Önceki 1.689 X/QA birebir aynı; özgün U/ağırlıkları korundu.
Yeni S/Y/L, eğitim, kapalı yıl veya nihai birleştirme yok. 42 ilgili
test ve beş Python dosyası kod/biçim kontrolü geçti. Takvim bağlamı
7.124 adet 2022 başka-tarih karşılığı sağlıyor; bunlar karşıt yangın
etiketi çiftleri değil. Mevcut 27 RF'yi yeniden fit etmeden yalnız
bu 2022 takviminde inceleme planı hazır; puanlama/yeni yardımcı
gösterge kullanımı için yön soruldu, henüz çalıştırılmadı. Birinci
aşama bilimsel kabulü açık. [Tam sonuç ve dosyalar](SOURCE_CALENDAR_FEATURE_PREPARATION_2026-11-21.md#tamamlanan-x-ve-eksiklik-sonucu).

**21 Kasım sonraki devam: ayrı takvim kontrolünün X hazırlığı sürüyor.**
Önerilen 44.082 anahtarın yerel özellik/zaman/eksiklik hazırlığı
devam talimatıyla başlatıldı. 2018–2019'un ilk 24 ayı beklenen
14.584 satırla hash'li ay makbuzlarına alındı. Kalan aylar sürüyor;
tam sonuç makbuzu henüz yok. 42 ilgili hazırlık/ay kontrolü/ayrı
okuyucu testi geçti. Yeni eğitim, S/Y/L atama veya final merge
açılmadı; özgün U ve kapalı yıllar korunuyor.
[Kapsam, devam mekanizması ve güncel çalışma](SOURCE_CALENDAR_FEATURE_PREPARATION_2026-11-21.md).

**21 Kasım devam kontrolü: onaylı 18 ek model ve ayrı tanı tamam; yeniden fit yok.**
20 Kasım makbuzları, 36 model/skor dosyası, girdi ve üretici kimlikleri
doğrulandı. Yalnız meteoroloji yardımcı S AUC'si 0,656835–0,666836;
yalnız statik örtü/arazi 0,755997–0,785273. Statik model altı ayarda
önceki tam RF'den yüksek; gerçek yangın/günlük risk başarımı değil.
Aynı hücrede statik skor bütün günlerde sabit. Mevcut örneklemde
aynı hücre+aynı ay karşılaştırması yalnız üç çift; günlük ayrım
iddiası için yeterli destek sayılmadı. 18 model, fit medyanları ve
skaler çift AUC ayrı doğrulanmış; yerel MLflow'a 18 ölçü yedekli
kaydedildi. Son koşuda 62 ilgili test/beş Python dosyası kod-biçim
geçti. Yeni Y/L, 2023–2025 erişimi, risk rengi veya final merge yok.
Sıradaki ayrı takvim kontrolü için 1.443 hücre–yıl–ay / 44.082
anahtarın yalnız metadata kapsamı hazır; 42.393 ek X incelemesi
gerekir. Özgün 2.048 U korunuyor. Yeni havuz kaynak koşullu tanı
olacağı için yöntem yönü araştırmacıya soruldu; henüz seçilmedi,
özellik çıkarımı/ek eğitim başlamadı. Birinci aşama kabulü açık.
[Tamamlanan 18-model sonucu, üç çiftlik açık ve somut sonraki öneri](SATELLITE_PU_ABLATION_RESULTS_2026-11-21.md).

**20 Kasım yeni A kararıyla dört ildeki 27 yardımcı model tamamlandı.**
2018–2021 fit / 2022 tanısında dokuz ayar × lojistik/RF/eksiklik
kontrolü çalıştı. Yardımcı aday üyeliği AUC aralıkları 0,732975–0,756560 /
0,748275–0,780221 / 0,527009–0,530883; bunlar gerçek yangın başarımı
veya olasılığı değil. 27 modelin tahminleri birebir, fit-only medyan/
ölçekleme ve bütün çiftlerin ayrı skaler AUC hesabı doğrulandı.
Aynı ay+örtü bandı+ortak il RF tanısı 0,727735–0,766310; yalnız
317/400 U karşı grup buluyor, 83 U dosyada korunuyor. Aynı 400 U'da
RF sıralama korelasyonu 0,970092–0,990483 olsa da ilk 40 listenin
27–38'i ayarlar arasında ortak. Tek ayar/risk eşiği seçilmedi.
Sonuçlar yerel MLflow'a yedekli kaydedildi; dış izleme/bulut yok.
Sekiz yeni davranış dahil 54 ilgili test ve beş Python dosyası kod/
biçim kontrolü geçti. Yeni Y/kabul edilmiş L, ana yangın modeli,
2023–2025 değerleri ve nihai birleştirme yok. **Bu sınırlı deney
tamam; birinci aşamanın bilimsel kabulü açık.** Statik örtü seçilmesi
ile günlük meteoroloji katkısını ayıracak aynı dokuz ayarda 18 ek
yardımcı RF denemesinin somut planı hazır; ek fit yapılmadı,
önceki 27-model izni genişletilmedi.
[Sonuçlar, somut karşılaştırmalar ve sıradaki deney önerisi](SATELLITE_PU_PILOT_RESULTS_2026-11-20.md).

**20 Kasım örtü A kararı uygulandı; yeni yardımcı deney için somut plan hazır.**
2017 ana / 2018 yardımcı bağlamıyla 1.670 farklı hücre-gün için olası
L önerisi hazırlandı; 62.331 ilk-hücre satırı, karışık kayıtlar ve
önceki WF1538/Salur/Marmaris kararları korundu. Gerçek Y ve kabul
edilmiş L boş. Özgün 2.048 U ile birlikte 3.718 X anahtarı hazır:
3.344 tam / 374 eksik, doldurma veya yeniden örnekleme yok. Öneriler
için 797 günün 1.594 dosyası güncel hash/geçmiş pencere kontrolünden
geçti; U'nun önceki değerleri birebir korundu. Bir metadata CSV tür
hatasında ilk koşu durdu, kısmi dosyalar korundu; düzeltmeden sonra
tam yeni koşu başarıyla geri okundu. Öneri/X/rol tabloları ayrıca
doğrulandı. Aynı 1.648 fit / 400 inceleme U ile dokuz ayarda sabit
lojistik, küçük RF ve eksiklik kontrolü (en çok 27 yardımcı fit)
önerisi somutlaştırıldı. Ortak gözlenen grafik bloğu yok; gerçek olay
bağımsızlığı ve kör test kabulü yok. **Yeni model denemesi için ayrı
araştırmacı kararı bekleniyor; eğitim çalıştırılmadı.** 289 ilgili
test ve 15 Python dosyasının kod/biçim kontrolü geçti; son pin eklemesi
sonrası ilgili on test yeniden geçti. Nihai birleştirme, risk rengi,
gerçek yangın AP'si veya birinci aşama bilimsel kabulü yok.
[Uygulanan karar, somut sayımlar ve deney planı](SATELLITE_PU_PROTOCOL_PREPARATION_2026-11-20.md#4-örtü-a-kararı-sonrası-tamamlanan-somut-pilot-girdileri).

**20 Kasım A yönü sonrası dört ilde başlangıç ve yerel örtü hazırlığı tamamlandı.**
Aynı 28.396 fit tespiti dokuz ayarda başlangıç geçmişi korunarak işlendi;
sonraki birleşmelerin gizleyebildiği 33–191 ek hücre-gün anahtarı ayara
göre korundu. Bunlar ek gerçek yangın/başarı değil. Üç ek zaman kesiti
geçmişi birebir korudu; dokuz DAG ve ilk-hücre/üyelik sayımı ayrı okundu.
Her 28.396 merkez iki tarihsel haritayla incelendi; 62.331
ilk-hücre×başlangıç×ayar satırı gerçek ilk merkezlerle bağlandı. Örnek
1 km/24 saatte 2017 haritasında bütün ilk merkezleri odunsu olan bir
grubu bulunan 1.357 fit anahtarı, iki haritada aynı şartla 491 anahtar
var. Bu sayımlar örtü doğruluğu/L saflığı değil. CORINE 2018'in 2018
olayını izleyebilmesi nedeniyle bu ilk tanıda ana/yardımcı harita
rolü soruldu; sonraki A kararı ve uygulaması yukarıda. Bu ilk koşuda
12 yeni dahil 271 ilgili test geçti.
Yeni L/Y, model, üretim ayarı veya nihai birleştirme yok; bilimsel
birinci aşama kabulü değişmedi.
[Tamamlanan protokol girdileri, somut örnek ve açık karar](SATELLITE_PU_PROTOCOL_PREPARATION_2026-11-20.md).

**20 Kasım dört ilde uydu adaylarıyla PU protokolü hazırlama A yönü seçildi.**
Eski 7.610 anahtarlık envanterin 6.514'ü fit-rolü 2018–2022 kesitinde;
4 yıl-sonu anahtarı ve 1.092 kalibrasyon-rolü anahtarı özgün dosyada
korunuyor. Bu gerçek yangın veya kabul edilmiş L sayısı değil. Özgün
2.048 U'nun ikisinde aday bağlamı var; ikisi de silinmeden/etiketlenmeden
korundu. Aynı kaynakla dört il PU protokolü önerisi araştırmacı tarafından
seçildi; yeni karar yalnız protokol/yerel tanı için. Dokuz ayarda aynı
fit kaynağının başlangıç geçmişi hazırlanacak; üretim ayarı seçilmedi.
Ana hedef, gerçek Y'nin boşluğu, eğitim ve nihai birleştirme kapıları
değişmedi. [Sayımlar, birincil yöntem bağlamı ve A kararı](SATELLITE_PU_DIRECTION_2026-11-20.md).
Son bu kapsamda 233 ilgili test, sekiz Python dosyası kod/biçim ve
18 staged metin dosyasının gizlilik kontrolü geçti; ham/ara veri dışarı alınmadı.

**20 Kasım dört ilde aynı 2.048 U anahtarının özellikleri ve 2.422 satırlık inceleme paketi hazırlandı.**
1.477 hücre/1.241 gün için 2.482 günlük dosya hash/zaman/şema kontrolü
geçti. 1.763 U satırında 27 özellik tam; 285 eksik satır korundu.
Mersin'in eski 503 U değeri birebir yeniden üretildi. İl alanı kesişim
sayımları Antalya 679, İzmir 423, Mersin 503, Muğla 471; sınırdaki 28
U nedeniyle bu sayılar toplanmaz. Yeniden örnekleme veya doldurma yok.
374 Mersin kaynak hipoteziyle birlikte yalnız inceleme amaçlı 2.422
anahtar (2.125 tam/297 eksik) HTML/CSV/ZIP paketine alındı. Gerçek Y
boş, model/risk rengi/nihai etiketli birleştirme yok. Bu örneklem bütün
72 aylık arşiv veya dört ilde doğrulanmış pozitif havuzu değil.
CSV/gömülü JSON/ZIP ve özgün anahtar/ağırlık/zamanlar ayrı geri okundu.
Tarayıcı kontrolü yerel erişim ve güvenilir adres saptama engeliyle
tamamlanmadı; filtrelerin görsel/etkileşim kabulü iddia edilmedi.
Yüzde gerektirmeyen yeni sıralama aritmetiği yalnız sentetik örneklerde
doğrulandı; gerçek yangın AP'si hesaplanmadı. 26 yeni dahil 228 ilgili
test geçti. Araştırmacı, 2.422/503 ekran sayımlarını ve satır ayrıntılarını
kendi tarayıcısında doğruladığını bildirdi; ayrı hash bağlı UI makbuzu
kaydedildi. Bu yöntem/etiket veya birleştirme onayı değil. Kaynak–hedef/PU ve
değerlendirme dayanağı açık, birinci aşama kabul edilmiş değil.
[İnceleme paketi, somut sayımlar, değerlendirme hazırlığı ve açık işler](PU_REVIEW_PACKAGE_2026-11-20.md).

**20 Kasım sonraki ürün yönü: yüzde zorunlu değil, kırmızı/sarı/yeşil göreli risk.**
Araştırmacı bu sunumu önerdi; ana yangın hedefi bırakılmadı ve önceki
A/B teslim daraltma önerilerinden biri onaylanmış sayılmadı. Düşük
risk “yangın yok”, yüksek risk “kesin yangın” demeyecek; girdi yetersizliği
ayrı gri durumunda gösterilebilecek. İlk ürünün yüzde kalibrasyonu
zorunlu değil; gerçek yangın sıralaması ile geçerli değerlendirme
dayanağı hâlâ gerekli. Mevcut S kaynak skorları doğrudan doğrulanmış
yangın rengi yapılamaz. Kategori eşikleri seçilmedi; mevcut 24 saatlik
ufuk ve veri rolleri korundu, yedi günlük tahmin yetkilendirilmedi.
Yeni model/etiket/harita/birleştirme yok. Birinci aşamanın açık işi,
gerekçeli PU hedef/sıralama ve değerlendirme protokolü; mutlak yüzde
üretmek artık ilk ürün sunumunun zorunlu koşulu değil.
[Karar, renk anlamları ve kalan bilimsel ayrım](SOURCE_RANKING_COMPARABILITY_2026-11-20.md#aynı-gün-sonraki-ürün-kararı-yüzde-yerine-göreli-risk).

**20 Kasım sabit kaynak skorlarının mevsim/örtü tanısı tamamlandı; teslim yönü soruldu.**
Yeni eğitim yapılmadan aynı 168 anahtar/7.047 kaynak-U çifti incelendi.
RF kaynak AUC'si tüm çiftlerde 0,854264; aynı ayda 0,803630; aynı ay
ve geniş CGLS 2017 orman+çalı bandında 0,711779 (399 çift). Son dar
hesapta 31 U karşı grup bulamıyor, dosyada korunuyor. 81 kaynağın
80'i, 87 U'nun 59'u yüksek örtü bandında; düşük bantta yalnız bir
kaynak var. Çift bileşimi değiştiği için fark nedensel yanlılık veya
düzeltilmiş yangın başarımı değildir. 15 yeni davranış testi, bütün
çiftlerin ayrı standart-kütüphane sayımı ve görüntü kontrolü geçti.
Y boş; yeni L/model/nihai birleştirme yok, 2023–2025 açılmadı.
Kaynak–hedef/karışım/gerçek değerlendirme açıkları kapanmadı.
Sınırları açık zayıf gözetim araştırmasını teslim odağı yapma veya
doğrulanmış olasılık sonucunu tek kabul hedefi olarak tutma seçenekleri
araştırmacıya sunuldu; **yeni yön henüz seçilmedi**. Araştırmacı veri
yeterliliği ve risk hedefinden vazgeçme ayrımının açıklanmasını istedi;
bu yanıt onay sayılmadı, ana amaç değiştirilmedi. PU'nun bütün U'yu
negatife çevirmeyi gerektirmediği; kaynak skoru, gerçek olay sıralaması
ve kalibre edilmiş olasılığın farklı kanıt istediği açıklandı. 15 yeni
dahil 135 ilgili test geçti. Birinci aşama
başarılı kabul edilmiş değil.
[Somut sonuçlar, sınırlar ve karar seçenekleri](SOURCE_RANKING_COMPARABILITY_2026-11-20.md).

**20 Kasım etiketsiz özellik incelemesi ve izinli ilk yardımcı model pilotu tamamlandı.**
380 kaynak satırı/374 farklı merkez anahtarı ile 503 U anahtarı için
27 özellik ve ayrı provenance hazırlandı: 877 anahtar, 667 gün,
1.334 dosya hash kontrolü. 790 anahtarın 27 özelliği tam; 87 eksik
satır doldurulmadan/elenmeden inceleme CSV'sinde korundu. Araştırmacı
ilk küçük model denemesi için A'yı seçti; yeni yürütme kararı yalnız
kaynak üyeliği S'yi kapsıyor, gerçek yangın Y'yi değil. 708 fit ve
168 adet 2022 inceleme anahtarında lojistik/Random Forest/eksiklik
kontrolü çalıştı. Kaynak üyeliği ROC-AUC sırasıyla 0,820065 / 0,854264 /
0,534483; gerçek yangın AUC/AP veya risk yüzdesi hesaplanmadı.
Bir sınır anahtarı, WF1538 kararı ve eski L/U korundu. 120 ilgili test,
ayrı AUC/fit-istatistiği/model geri okumaları geçti. İlk kısmi RF
denemesi paralel yuvarlama farkında durdu; sabit sıralı tahminle yeni
koşu tamamlandı; deney yerel MLflow'a da kaydedildi. Ana yangın modeli/veri seti kabulü, kaynak–hedef
ilişkisi ve gerçek değerlendirme dayanağı açık; nihai birleştirme yok.
[İncelenebilir tablo, birincil yöntem, karar ve pilot sonucu](CONDITIONAL_PU_RANKING_2026-11-20.md).

**19 Kasım teslim planı ve sabit kaynak havuzunda zaman bağlamı ilerletildi.**
Araştırmacı teslimi tahminen 1 Ocak 2027 bildirdi. Birinci aşamada
26–29 Kasım gerekçeli geçiş veya durdurma/kapsam kararı hedefleniyor;
bilimsel tamamlanma garantisi yok. Kabul sağlanırsa veri paketi için
önceki 2–4 aktif gün tahminiyle 30 Kasım–4 Aralık planlandı; Aralık
son haftası rapor/sunum ve gecikme payına ayrıldı. Eğitim ve sonraki
kapsam kararları ayrıca koşullara bağlı, bu planla yetkilendirilmedi.
Mevcut 72 aylık özellik üretimi 2018–2023; 2024/2025 girdilerinin tümü
hazır varsayılmadı. [Koşullu takvim ve üç açık iş](DATASET_STAGE_TIMELINE_2026-11-19.md).
380 sabit kaynak satırının dokuz hipotezi katalogla incelendi. Merkez/
aynı gün 49 satırda tespit bağlamı; bunların üçünde önceki yedi günde
de tespit var. Aynı olay/devam veya gerçek yeni yangın sonucu çıkarılmadı.
84 ilgili test ve 3.417 aralığın ayrı zaman hesabı geçti; hedefler boş,
önceki L/U ve WF1538 korundu. Birinci aşama açık; yeni etiket/eğitim yok.
[Sınırlı zaman kontrolü ve sayımlar](SOURCE_CONDITIONED_PU_PROTOCOL_2026-11-19.md#teslim-takvimi-devamında-katalog-zaman-bağlamı).

**19 Kasım A kararıyla kaynak koşullu PU protokolü ve bağımsız hazırlıkları tamamlandı.**
Karar yeni sürümlü ayara işlendi; genel kaynak kullanımının araştırılması,
etiket/eğitim kabulü değil. 380 odak kaydında 250 m çevre 60, 1 km çevre
219 satırda birden fazla hücreye taşıyor. Dokuz konum/gün senaryosu
etiket üretmedi; fit dışına kayan alternatif ve U çakışması korunuyor.
2.048 U değişmeden, Mersin ile pozitif alan paylaşan 734 hücreden gelen
503 satır ayrı coğrafi inceleme kesitine alındı. Bu sınıf koşullu eşitlik
kanıtı veya kabul edilmiş eğitim nüfusu değil. Olası ortak anahtarlar
31 kaydı 14 bağımlılık bloğuna bağlıyor; gerçek olay/fold ataması yok.
Önceki CORINE kanıtı fit havuzuna aktarıldı: 266 orman/çalı, 103 tarım,
11 diğer merkez; tarım merkezlerinin 63'ünde 250 m'de odunsu örtü örneği
var. Otomatik örtü elemesi yapılmadı. 74 ilgili test ve ayrı geri
okumalar geçti. 424 kaynak satırı, WF1538 kararı, önceki iki olası L ve
2.048 U korundu; yeni L/etiket yok. Birinci aşamanın bilimsel kabulü,
kaynak–hedef ilişkisi, PU varsayımları ve değerlendirme dayanağı açık.
[Tamamlanan protokol, somut bulgular ve geçiş koşulları](SOURCE_CONDITIONED_PU_PROTOCOL_2026-11-19.md).

**19 Kasım 424 satırlık kaynak havuzunun yöntem seçenekleri hazır; araştırmacı yönü bekleniyor.**
Mersin 2018–2022 arşivinin dondurulmuş 424 satırı korundu. 381'i yayımlanan
merkez ve iki saat yorumunda aynı koşullu hücre-güne taşınabiliyor; bu bir
etiket kabulü değil. WF1538 dışarıda tutulunca 380 satır/374 farklı anahtar
kalıyor; beş anahtardaki çoğul kayıtlar ayrı yangın sayılmadı. 21 konum,
6 geçici saat bağlantısı ve 16 gün belirsizliği olan satır korunuyor.
Kaynak koşullu hata içerebilen pilot protokolü ile yalnız tekil dış kanıta
dayalı devam seçenekleri somutlaştırılıp araştırmacıya soruldu. Önceki
tekil L kararları genel merkez-hücre kuralına çevrilmedi. 29 ilgili test ve
424 satırın ayrı saat/geometri geri okuması geçti. Özgün Çile medyası ve
Güvercinlik telemetrisi yeni başlangıç kanıtı sağlamadı; yokluk negatif
yapılmadı. İki olası L, 2.048 U ve WF1538 kararı korundu; yeni L/etiket yok.
Birinci aşama, PU varsayımları ve değerlendirme dayanağı açık; eğitim yok.
[Sayımlar, kaynak sınırı ve somut A/B yönleri](SOURCE_COHORT_DIRECTION_2026-11-19.md).

**19 Kasım Antalya 2018 için yeni yayınevi kaynağı ve yıllık konum kontrolü tamamlandı.**
16 sayfalık bildirinin yöntem/harita/koordinat tablosu incelendi.
Seçili merkezi kayıt, ortalama merkezden ayrıldı; gün/kimlik yok.
Koşullu boylam/enlem yorumunda iki kutuda korunmuş adaylar ve özgün
iki kaynak CSV'sinin 2018 satırlarında eşleşme bulunmadı. Sıfır sonuç
negatif veya kaynak hatası yapılmadı; tarih türetilmedi. Ayrı geometri
hesabı aynı sayımları verdi; 15 davranış testi ve kod kontrolleri geçti.
Yeni L/etiket yok; iki olası öneri, 2.048 U ve WF1538 kararı korundu.
Birinci aşama ve PU/değerlendirme dayanağı açık; eğitim/birleştirme yok.
[Somut kaynak, sayımlar ve kabul sınırı](ANTALYA_ANNUAL_REFERENCE_2026-11-19.md).

**19 Kasım Tırazlı 2019 için yeni yazar kaynaklı tez incelendi.**
157 sayfalık PDF yerelde korundu; dört ilgili sayfa görüntüden ve erken
fotoğrafın gömülü metadata alanları kontrol edildi. Başlangıç girdisinin
OGM kökenli olduğu yazar beyanı var; kullanılabilir açık başlangıç
koordinatı çıkarılmadı, simülasyon haritası gerçek başlangıç sayılmadı.
Dokuz kaynak dosyası ve önceki L/U/karar girdileri hash ile geri okundu.
Yeni L/etiket yok; iki olası öneri ve 2.048 U korundu. Birinci aşama,
PU varsayımları ve değerlendirme dayanağı açık; eğitim/birleştirme yok.
[Yeni kaynak, bulunan bilgi ve kabul sınırı](TIRAZLI_SOURCE_REVIEW_2026-11-19.md).

Aynı devamda Muğla 2010–2019 başlangıç verisini kullanan yayınevi
makalesi de yerelde incelendi. Tarih–koordinat eşli olay satırları elde
edilmedi; risk haritası etikete çevrilmedi. Altı kaynak dosyası doğrulandı.
Her iki yeni kaynak bağlam düzeyinde; birinci aşamanın kanıt açığı sürüyor.

**19 Kasım WF1538 insan örtü notu ve A kararı kaydedildi; bu ölçüm paketi kapatıldı.**
Araştırmacı A'yı daha ağaçlık/yol/kısa bitki örtüsü, B'yi yaklaşık %45
orman, %35 dağlık ve kalan yol benzeri görünüm olarak yorumladı.
Yüzdeler ölçüm değil; arazi şekli örtüden ayrı tutuldu, yol oranı türetilmedi.
Kaynak/uydu/alan aynı C642/R876 hücresinde ve aynı hedef gününde;
126 m kaynak–piksel ayrımı ve konum anlamı belirsiz. Araştırmacı A'yı
seçti: WF1538 korunuyor, L'ye eklenmiyor. Sekiz ilk çift/tek takip
kontrolü tamam; 10 satır kayıtlı, iki kaynak metadata sınırı sürüyor.
41 ilgili test ve karar/girdi/boş-hedef geri okuması geçti. Önceki iki
olası L önerisi ve 2.048 U değişmedi. Birinci aşama, PU kabulü ve
etiketli veri seti açık; yeni etiket, eğitim veya nihai birleştirme yok.
[İnsan notu, A kararı ve 10 satırın kapanışı](WF1538_DAYTIME_REVIEW_2026-11-19.md#aynı-gün-araştırmacı-notu-ve-a-kararı).

**19 Kasım WF1538 gündüz ham/örtü/zaman incelemesi tamamlandı; insan örtü notu bekleniyor.**
İndirilen çiftte tek katalog adayı ham 807/4012 pikseliyle eşleşti:
nominal yangın maskesi 8, giriş kalite alt yedi biti 0. Kaynak noktası
komşu kara pikselinde ve yaklaşık yangın alanının 126 m dışında;
aynı olay kabul edilmedi. 201 kaynak-nokta taraması ayrıca incelendi.
Eski haritalar çoğunlukla orman/çalılık; 18/23 Mayıs Sentinel görüntülerinde
düzenli doku ve açık/yeşil alanlar karışık. İki tarihli A/B örtü ön yorumu
araştırmacıya soruldu. Mayıs'ın 75 kayıtlı AOI adayında dokuz ayar/18 kesitte
katalog başlangıcı 27 Mayıs 10:30 UTC'de kaldı; gerçek tutuşma doğrulanmadı.
111 ilgili test geçti; ilk geçici alan/QA yorumları korumalarla düzeltilip
yeni sürüm üretildi. Yeni L/etiket, eğitim veya nihai birleştirme yok.
Saat standardı/konum rolü ve birinci aşamanın bilimsel kabulü açık.
[Ölçümler, iki tarihli görüntü ve insan incelemesi](WF1538_DAYTIME_REVIEW_2026-11-19.md).

**19 Kasım kaynak örnekleminin sekiz ham geçişi tamamlandı; WF1538 gündüz takibi hazır.**
Yedi yeni çiftin makbuz/bayt/hash'leri doğrulandı. Önceki WF1206 ile
sekiz çiftte 1.617 tarama, 13 yerel bağlam incelendi; ham tanıklar ayrıca
geri okundu. Yedi noktada nominal kara; WF1431'de komşu taramalarda
silinmiş piksel/bulut. İncelenen geçişlerde nokta/çevrede yangın sınıfı
yok; negatif veya yakalama oranı çıkarılmadı. 10 kaynak satırı korunuyor,
iki metadata engeli sürüyor. Mevcut katalogda WF1538'in 367,60 m yakınında
10:30 UTC'de tek NOAA-20 adayı bulundu; ilk ham çift gece geçişiydi.
Saat standardı seçilmedi; katalog adayının bağımsız olay eşitliği bilinmiyor.
Bu adaya yönelik tek ek ham çift planı hazır: 186.934.166 bayt/15 dakika,
özel giriş gerekiyor. Takip seçimi sonuç odaklı; ilk örneklem değişmedi.
167 ilgili test geçti. İki olası L önerisi ve 2.048 U değişmedi;
yeni L/etiket, eğitim veya nihai birleştirme yok. Birinci aşama açık.
[Kayıt tablosu, bulut örneği ve yeni indirme adımı](SOURCE_SAMPLE_NATIVE_2026-11-19.md).

**19 Kasım WF1206 ham nokta incelemesi tamamlandı; kalan yedi çift toplu indirmeye hazır.**
Araştırmacının indirdiği SNPP çiftinin bayt/hash/başlıkları ve 202 taraması
kontrol edildi. Kaynak noktasını kapsayan tek yerel tarama 23:09 UTC'de;
projeksiyon düzlemindeki 250 m/1 km çevreler yaklaşık piksel geometrisinde
nominal kara, maske 5. İki saat yorumuna göre bildirilen zamandan yaklaşık
9/12 saat sonra; söndürülme zamanı ve koordinatın başlangıç rolü bilinmiyor.
Tespit yokluğu negatif yapılmadı. 10 kaynak satırı korunuyor: biri ham
incelendi, yedisi ölçüm için indirme bekliyor, ikisinin metadata sorunu sürüyor.
Kalan yedi çift için dört açık CMR metadata sorgusu ve standart plan kontrolleri
tamamlandı: toplam 1.258.097.196 bayt, tek özel giriş, bir işçi, indirmeler
en fazla 60 dakika; her çocuk en fazla 15 dakika, ilk hatada durma.
Ham indirme henüz başlamadı. 154 ilgili test ve ayrı ham tanık geri okuması
geçti. Yeni L/etiket yok; iki olası L önerisi ve 2.048 U değişmedi.
Birinci aşamanın bilimsel kabulü açık.
[Bulgu, sınırlar ve tek girişli indirme komutu](SOURCE_SAMPLING_REVIEW_2026-11-19.md#aynı-gün-wf1206-ham-sonucu-ve-yedi-çiftlik-kuyruk).

**19 Kasım Marmaris A kararı uygulandı; kaynak-temelli kontrol örneklemi hazır.**
C541/R878, 21 Haziran hücre-günü için tek olası L önerisi hazırlandı;
diğer iki hücre atamasız, M2 belirsiz. Salur ile iki vaka/iki öneri
inceleme dizininde; 2.048 U anahtarı değişmedi, hedefler boş.
Kaynak seçimini incelemek için Mersin'in 2018–2022 coğrafi tablosundaki
424 satırdan yalnız kimlik/yıl ile iki/yıl, toplam 10 satır donduruldu.
Saat bağlantısı belirsiz ve Mersin dışı koordinatlı iki satır çıkarılmadı;
sekizi mevcut metadata ile ölçüm aktarımına elverişli. İlk WF1206
kontrolü için yaklaşık 176 MB/15 dakika tek çift planı hazır; özel
Earthdata indirmesi gerekiyor. 124 ilgili test geçti. Örnekleme ve
ölçüm hazırlığı L/etiket/yöntem kabulü veya eğitim değil; birinci aşama açık.
[Karar, örneklem, eksikler ve sonraki ölçüm](SOURCE_SAMPLING_REVIEW_2026-11-19.md).

**19 Kasım Marmaris ham/örtü ve sınırlı zaman incelemesi tamamlandı.**
Araştırmacının indirdiği çiftte beş ana merkez ve bağlantı bağlamındaki
15 merkez tek tek eşleşti. İki tarihli olay öncesi görüntüde beş alanın
örtü notu alındı: M1/M4 yol içeren ağaçlık, M3/M5 yükseltili ağaçlık;
M2 belirsiz. %90/%90–95 görsel tahmin, ölçüm/eşik değil. Dokuz gruplama
ayarında ilgili katalog ataları 21 Haziran 23:22 UTC'de başlıyor;
sonraki kayıtlar geçmişi değiştirmiyor. Bu gerçek tutuşma doğrulaması değil.
Yalnız kaynak sembol alanıyla eşleşen C541/R878 için olası L önerisi
hazırlama ve diğer hücreleri atamasız koruma seçeneği somutlaştırıldı;
Salur kararı genellenmedi. Üyelik yönü araştırmacının kararını bekliyor.
114 ilgili test geçti; yeni L/etiket, eğitim veya nihai birleştirme yok.
[Ham sonuçlar, insan notu ve üyelik seçenekleri](MARMARIS_SOURCE_MARKER_2026-11-19.md#aynı-gün-indirme-sonrası-ham-örtü-ve-zaman-sonucu).

**19 Kasım L adaylarını genişletmek için Marmaris kaynak haritası incelendi.**
2022 bildirisindeki başlangıç sembolü yedi görüntü bölgesiyle konumlandı;
aynı referanstaki dört bölgeyle duyarlılığı kontrol edildi. Sembol merkezi
kırpılmış AOI dışında, görünür işaret alanı tek hücreyle kesişiyor; en yakın
kara hücresine zorlanmadı. Belediye üç, saha raporu dört başlangıç anlatıyor;
gerçek yangın sayısı çıkarılmadı. Yeni L/etiket yok. Fit-rolü döneminden tek
NOAA-20 ham çifti için yaklaşık 176 MB/15 dakika planı ve iki güncel CMR
kimlik kontrolü hazır. Araştırmacının özel Earthdata indirmesi gerekiyor.
İndirme sonrası beş ilk katalog merkezinin ham eşleşmesi kontrol edilecek;
bu işlem kaynak uyuşmazlığını veya PU kabulünü tek başına çözmeyecek.
99 ilgili test geçti; birinci aşama açık.
[Kaynaklar, ölçüm, sınırlar ve sonraki adım](MARMARIS_SOURCE_MARKER_2026-11-19.md).

**19 Kasım hata içerebilen pozitiflerle PU pilotunun girdileri hazırlandı.**
Araştırmacı A yönünü seçti. Salur'un ilk gruptaki 74 kaydı aynı ham
tarama aralığında; katı giriş kalite kesimi 54'ünü ve yüksek güvenli
24 kaydın tamamını çıkarıyor. Bu kesim uygulanmadı. İki birincil
çalışmanın hata içerebilen pozitif/PU koşulları ve oran düzeltmeleri
incelendi. Fit-rolü döneminden, sonuca bakmadan 2.048 U anahtarı seçildi.
İkinci A kararıyla kaynakla eşleşen tek Salur hücresi için olası L
üyeliği önerisi hazırlandı; diğer üç hücre korundu. Bütün hedefler boş.
Tek vaka oran/karışım tahmini için yeterli dayanak sağlamıyor; bilimsel
kabul ve birinci aşama açık. Hedef etiketi, eğitim ve nihai birleştirme yok.
[Bulgular, kaynaklar, kararlar ve incelenebilir girdiler](NOISY_POSITIVE_PU_PILOT_2026-11-19.md).

**19 Kasım Salur'da kaynak işareti ve ilk tespit örtüsü ayrıldı.**
Üç konumun dokuz çevresi iki eski haritada ölçüldü; CORINE alanları
ayrı hesapla doğrulandı. Olay öncesi görüntüdeki A ağaçlık, B ağaçlık–
açık alan karışımı ön notlarına araştırmacı katıldı. Eski harita payları
gerçek örtü yüzdesi sayılmadı. İlk tespitin tek ham çifti için güncel
CMR kimliği kontrol edilip yaklaşık 187 MB/15 dakika yerel plan hazırlandı.
Araştırmacının indirmesi sonrası ham 19/5113 pikseli tek eşleşti:
yüksek güven maskesi, M13 kalite uyarısı ve 0,314 km² yaklaşık alan.
Önceki çemberin dışındaki %37,6 için araştırmacı karışık örtü notuna
katıldı; aradaki bölümdeki yaklaşık %60 orman tahmini görsel ön not,
ölçüm veya eşik değil. Bu örneğin teknik örtü/ham merkez incelemesi tamamlandı.
Kalite uyarısı otomatik yanlış tespit sayılmadı. Etiket yok; 137 ilgili
test geçti. Birinci aşama halen açık.
[Örtü bulgusu, araştırmacı notu ve indirme adımı](SALUR_LOCAL_COVER_2026-11-19.md).

**19 Kasım grup düzeyindeki PU yönteminin tam metni incelendi.**
Bao ve arkadaşları (2018) üye düzeyinde sınıflandırma yolu da sunuyor;
eşit test oranlı sınıflandırma doğrudan kalibre edilmiş hücre riski değil.
Bu ayrım tam kesirli yapay örnekle kontrol edildi. Yöntem mevcut pozitif,
seçilme ve değerlendirme açıklarını kendiliğinden çözmüyor; kabul edilmedi.
[Tam yöntem, proje çıkarımı ve yeniden üretim](PU_MIL_FEASIBILITY_2026-11-19.md).

**19 Kasım açık envanterin yayınevi eki de alan düzeyinde incelendi.**
Eker ve arkadaşlarının 2021 büyük yangınları için yayımladığı Word
ekinde S1 tablosunun 30 veri satırı ve sekiz sütunu doğrulandı.
15 satırın yer etiketi çalışma illerini içeriyor; saat ve başlangıç
koordinatı sütunu yok. Tarih kökeni OGM, mekânsal kapsam yangın sonrası
görüntü. Önceki sicile ayrı yeni olay diye eklenmedi. Birinci aşama açık.
[Ek dosya, kaynak bağımlılığı ve kontrol](MUGLA_PUBLIC_SOURCE_EXTENSION_2026-11-19.md#aynı-gün-ek-kaynak-takibi).

**19 Kasım hücre kapsamı için bütün alanda harita karşılaştırması yapıldı.**
2.899 AOI kesişiminde CORINE sınıf alanları ölçüldü. Su kuralını geçen
2.889 hücrede %50 kesimi CGLS 2017 ile 2.044, CORINE 2018 ile 1.656
hücre bırakıyor; bu doğruluk veya gerçek örtü değişimi değil. Henüz
asgari örtü oranı eşiği/ek filtre uygulanmadı. Araştırmacı A'yı seçti:
asgari yüzdeyle eleme yapmadan aynı 2.889 hücre inceleme havuzunda
korunacak; olayın yerel örtüsü ayrı kontrol edilecek. Yeni sürümlü
karar ve hücre anahtarları doğrulandı. Etiket kapıları kapalı.
40 ilgili davranış testi geçti. Birinci aşamanın olay/PU/değerlendirme
kabulü halen açık.
[Seçenekler, sonuçlar ve doğrulama](CELL_COVER_SCOPE_OPTIONS_2026-11-19.md).

**19 Kasım yeni yazışma açmadan Muğla kaynakları genişletildi.**
MGM, belediye ve meslek derneği yayınları incelendi. Dört yeni bağlam
kaydıyla seçili sicil 27 satıra, temsil edilen eğitim il-yılı 14/24'e
çıktı; bunlar bağımsız yangın sayısı veya eksiksiz envanter değil.
İhbar/başlangıç saati, bölge/il ve idari satır/olay ayrımları korundu.
Beş belge ve iki PDF görseli hash ile doğrulandı. Yeni etiket kabulü yok.
[Kaynak bulguları, kapsam ve devam sınırı](MUGLA_PUBLIC_SOURCE_EXTENSION_2026-11-19.md).

**19 Kasım kaynak kabul taslağı hazırlandı; Mersin yöntem metnine erişildi.**
Yayınevinin yöntem ve erişim bölümleri web aracıyla incelendi. Kaynak,
operasyonel olay kayıtları ve betimleyici koordinat kullanımını açıklıyor.
Konumun başlangıç rolü, saat standardı, dosyalar arası anahtar ve kayıt
birimi/kapsamı belirsizliğini koruyor. Dört teknik soru ve doğrulanmış yazar iletişim yolu
hazırlandı. Araştırmacı yeni yazışma açmadan açık kaynaklarla devam
etmeyi seçti. Taslak etkin gönderim görevi değil; etiket izinleri kapalı.
[Kabul düzeyleri, yeni kaynak bilgisi ve karar](SOURCE_ADMISSION_PROTOCOL_DRAFT_2026-11-19.md).

**19 Kasım planlanmış Anamur/Menderes izleme karşılaştırması kapatıldı.**
19 farklı tespitin 27 grup×ayar karşılaştırması ve 54 zaman kesiti
önceki başlangıçları korudu. Yeni bağımsız yangın etiketi kabul edilmedi.
Birinci aşamada kalan açık konular pozitif kabulü, PU dayanağı ve
değerlendirme kapsamı. Bitiş tarihi belirlenemiyor. Sonraki üç aşama
için kabul sonrası 2–4 aktif gün, ölçülmemiş koşullu planlama tahmini.
[Dört aşama, teknik kapanış ve süre varsayımları](DATASET_STAGE_TIMELINE_2026-11-19.md).

**19 Kasım A yönü seçildi ve başlangıç geçmişi izleme provası tamamlandı.**
Başlangıç ve birleşme düğümleri ayrı saklanıyor. Salur'un dokuz ayarında
36 zaman kesiti geçmiş kayıtları değiştirmedi; bilinen sonraki birleşme
iki başlangıcı da korudu. Aynı 5.304 tespitte 4–426 başlangıç hipotezi
oluşuyor; bunlar yangın sayıları değil ve eşik seçilmedi. 35 test geçti.
Sonraki iş Anamur/Menderes karşılaştırması. Etiket kabulü ve birinci aşama açık.
[Yöntem yönü, prova ve sınırlamalar](EVENT_LINEAGE_PROTOTYPE_2026-11-19.md).

**19 Kasım Salur'da sonraki grafik birleşmesinin etkisi kanıtlandı.**
İşaret çevresindeki aynı 11 tespit dokuz ayarda incelendi. En geniş
ayarda, 25,8 km uzaktaki eski kayıt iki gün sonraki bir kenarla birleşip
ilk hücreyi değiştiriyor. Hedef gün sonu kesiminde dokuz ayar Salur'u
aynı dört ilk hücre içinde koruyor. 20 zaman kesiti ve 9 test geçti.
Başlangıç geçmişini koruyan izleme provası ile gün sonu kesitleri yönü
araştırmacı kararına hazır. Etiket ve birinci aşama kabulü açık.
[Vaka, bağlantı tanığı ve seçenekler](SALUR_EVENT_CONTEXT_2026-11-19.md).

**19 Kasım PU yöntemlerinin bilgi gereksinimleri incelendi.**
Sınıf oranı bilinmeden SCAR sınaması öneren 2026 çalışmasının tam yöntemi
kontrol edildi. Başlangıç pozitifleri ve istatistiksel varsayımlar halen
gerekli. Tam kesirli üç sentetik dünyada gözlenebilir dağılım aynı olduğu
halde gerçek risk sıralaması değişebiliyor; bu gerçek yangın deneyi değil.
Grup etiketleri ve yıllık toplamların hücre-gün etiketine doğrudan
çevrilemeyeceği örneklendi. Birinci aşama açık; eğitim başlatılmadı.
[Yöntem incelemesi ve yeniden üretim](PU_METHOD_REVIEW_2026-11-19.md).

**18 Kasım birinci aşamanın kabul koşulları birlikte değerlendirildi.**
23 seçili vaka sicili, 479 Mersin satırı ve sonraki görsel/zaman notları
uzlaştırıldı. Teknik kaynak kontrolleri kayıtlı. Güvenilir yeni olay
eşleşmeleri, dört ilde değerlendirme kapsamı ve PU varsayımlarına dayanak
açık. Ülke envanterinin güncel API yanıtı ambargolu ve açık dosya sayısı
sıfır. Birinci aşama kabulü ek kanıt bekliyor.
[Ortak kabul incelemesi ve devam sınırı](STAGE_ONE_ACCEPTANCE_REVIEW_2026-11-18.md).

**18 Kasım Mersin kaynağının güncel sürümü doğrulandı.**
Zenodo sürüm listesinde tek sürüm 1.0.0 var; yayımlanan ZIP'in MD5
özeti yerel dosyayla eşleşiyor. Crossref ve Europe PMC yayın kimliğini
doğruladı. Yayınevi HTML/XML erişimi 403 verdi; yöntem metni doğrulanamadı.
Bu kontrolde yeni arşiv sürümü bulunmadı. Gülnar koordinatlarının
başlangıç/yayılma rolleri ve dört ilde değerlendirme dayanağı açık.
[Kaynak sürümü ve kabul durumu](MERSIN_SOURCE_REFRESH_2026-11-18.md).

**18 Kasım Gülnar–Silifke başlangıç/yayılma bağlamı incelendi.**
07.12 ihbar, 07.13 bildirilen başlangıç, 07.20 ilk müdahale ve yaklaşık
07.30 ertesi gün anlatımı ayrı kaydedildi. Sekiz saat/UTC senaryosunda
hedef günü 7 Eylül kaldı. Kaynaklar Gülnar'dan Silifke'ye yayılmayı
destekliyor; WF1578/WF1579'un başlangıç rolleri açık. İki 1 km çevrede
ilk katalog kayıtları 09.58/10.49 UTC. 36 ilgili test geçti.
[Başlangıç ve yayılma bağlamı](GULNAR_START_CONTEXT_2026-11-18.md).

**18 Kasım iki yeni alanda araştırmacı örtü ön notları kaydedildi.**
Kullanıcı WF1578 için açık alan/yol/ağaçlık karışımı, WF1579 için
daha yoğun ağaçlık ve aralarda yol/açıklık yorumlarına katıldı.
Notlar, gösterilen görsel ve üç kaynak makbuzunun hash'lerine bağlandı.
Olay kimliği, gerçek başlangıç konumu ve başlangıç/yayılma ayrımı açık.
Birinci aşama bu ayrımın kaynak zaman çizelgesiyle incelenmesiyle sürüyor.
[Araştırmacı görsel değerlendirmesi](MERSIN_LOCAL_EVIDENCE_2026-11-18.md#araştırmacının-görsel-ön-değerlendirmesi--18-kasım).

**18 Kasım açık vaka ve görüntü karşılaştırması yeni kesitlere bağlandı.**
Üç Mersin vakası ve önceki 14 kesit, arşiv koordinatlarıyla karşılaştırıldı.
Önceki kesitlerde konum/tarih ortak desteği bulunmadı. Gülnar–Silifke'de
WF1578 ve WF1579 için 31 Ağustos ve 5 Eylül 2022 kesitleri alındı.
Sekiz dosya hash'i ve dört SCL hesabı doğrulandı. 37 ilgili test geçti.
Araştırmacı görsel örtü ön değerlendirmesi bekleniyor. Olay kimliği açık.
[Mevcut kanıt ve yeni kesitler](MERSIN_LOCAL_EVIDENCE_2026-11-18.md).

**18 Kasım Mersin kanıtları 479 kayıtta birlikte izlendi.**
Saat/konum, CORINE merkez/çevre örtüsü ve yakın kayıt işaretleri bağlandı.
Ortak 250 m grubundaki 375 kaydın 268'inin merkezi orman/çalılık; bunların
112'sinde 250 m çevrede tarım pikseli de var. Dördü 60 dk/5 km yakın
kayıt işareti taşıyor. Harita 2018'e ait; olay tarihi örtüsü ve özgün
olay kimliği açık. Bu tablo inceleme amacıyla üretildi. Birinci aşama sürüyor.
[Ortak referans tablosu](MERSIN_JOINT_REFERENCE_2026-11-18.md).

**18 Kasım Mersin'de konum ve saat belirsizliği birlikte sınandı.**
479 kaydın 458'inde iki saat yorumu aynı hedef gününü veriyor. Hedef
günü aynı kalan ve 250 m çevresi tek hücrede olan 375 kayıt var;
1 km ölçekte 174 kayıt var. Çevreler varsayımsal konum duyarlılığıdır.
WF1487'de saat yorumu hem hedef günü hem taramanın önce/sonra yorumunu
değiştiriyor. 958 bağımsız geometri karşılaştırması ve 54 test geçti.
Olay kimliği, örtü ve kayıt kapsamı uzlaştırması açık.
[Referans kararlılığı](MERSIN_REFERENCE_STABILITY_2026-11-18.md).

**18 Kasım uygun zamanlı çiftte gerçek nokta pikselleri incelendi.**
176.557.039 baytlık çiftin dosya/header kabulü tekrar doğrulandı. WF1487
noktası ve 250 m/1 km çevresi, 23.16 UTC taramasında yaklaşık geometriyle
tam kara sınıfında. Bulut veya yangın maske sınıfı görülmedi. Arşiv 0,05 ha
son alan bildiriyor. Yangının geçiş sırasında etkinliği, başlangıç konumu
ve saat standardı açık. Birinci aşama sürüyor.
[Gerçek piksel sonucu](MERSIN_POINT_RESULT_2026-11-18.md).

**18 Kasım nokta piksel kontrolü hazırlandı.**
Uygun zamanlı tek çiftin tamamlanmış indirme kaydı başlangıç kontrolünde
bulunmadı. Kullanıcı indirme adımına yönlendirildi. Nokta, 250 m ve 1 km
çevrelerinin yaklaşık piksel geometrisiyle incelenmesi hazır. 34 test ve
Ruff geçti. Gerçek sınıflandırma ve birinci aşama açık.
[Piksel incelemesi hazırlığı](MERSIN_POINT_PIXELS_2026-11-18.md).

**17 Kasım ham kaynakların gerçek zaman uygunluğu sınandı.**
Sekiz çiftin 1.617 taraması, tarih kesişimi olan WF1487 kaydının hedef
penceresinden önce. Uygun zamanlı çift `N20:2021228.2312` olarak
belirlendi. Yaklaşık 177 MB'lık tek çift planı hazır ve normal girişten
doğrulandı. İndirme için kullanıcı Earthdata girişi bekleniyor.
Nokta sınıflandırması ve birinci aşama açık.
[Gerçek saatler ve çalıştırma adımı](MERSIN_NATIVE_TIMES_2026-11-17.md).

**17 Kasım nokta incelemesi için yerel ham kaynaklar doğrulandı.**
24 kayıt ve iki saat yorumunun 77 nominal gününe karşı, 196 dosyalık
önbellekte sekiz tam çift bulundu. Hepsi 15 Ağustos 2021 nominal gününe
ait. 16 dosyanın boyut ve SHA-256 kontrolü geçti. Sıradaki iş arşiv
koordinatını piksel geometrisiyle karşılaştırmak. Birinci aşama açık.
[Yerel kaynaklar](MERSIN_LOCAL_SOURCES_2026-11-17.md).

**13 Kasım Mersin arşiv saatleri tek tek uydu taramalarıyla karşılaştırıldı.**
24 arşiv satırı, iki saat yorumu ve 77 nominal gün incelendi.
Türkiye saati yorumunda 1 ha altındaki 12 kaydın tamamında aynı
proje gününde sonraki kara taraması bulundu. Sonraki ısıl merkezli
tarama küçük grupta 0/12, en az 1 ha grubunda 6/12. Örneklem saat
uçlarından seçildi. Olay noktasındaki gözlem yeterliliği açık.
[Mersin tarama saatleri](MERSIN_SCAN_TIMES_2026-11-13.md).

**9 Kasım İzmir kamera kaydı ve Mersin gözlem bağlamı denetlendi.**
Kuşçular ekranında iki ayrı saat okundu. Görünür kırmızı alan üç
hücreyi kesiyor. Ekran dışı kesit korunduğunda altı hücre kalıyor.
Mersin'de saat bağlantılı 479 arşiv satırı incelendi. Türkiye saati
yorumunda, seçili kara merkezi ve 12 saatten kısa nominal aralık
bulunan satırlarda başlangıç dakikasında veya sonrasında aynı hücrede
aday 1 ha altında 16/308, en az 1 ha için 39/94. Birinci aşama açık.
[İzmir ve Mersin gözlem denetimi](PUBLIC_OBSERVATION_CONTEXT_2026-11-09.md).

**8 Kasım Manavgat Salur başlangıç işareti 5 km hücreye bağlandı.**
Yayımlanmış işaret, iki görüntüde altı yol referansıyla konumlandırıldı.
İki çözüm 16,2 m arayla aynı hücrede; 500 m çevre tek hücrede,
1 km çevre iki hücrede kaldı. Bildirilen 08.58 UTC'den sonra 1 km
içindeki ilk katalog adayı 10.12 UTC'de. Harita işaretinin özgün
ölçümü ve dört ildeki kayıt kapsamı açık. Etiket izinleri değişmedi.
[Salur başlangıç işareti](SALUR_START_MARKER_2026-11-08.md).

**8 Kasım Mersin olay kimliği ve İzmir video kaynağı denetlendi.**
Mersin'de saati ve tek hücreye düşen konumu olan 479 arşiv satırında,
60 dakika ve 5 km sınırında 7 çift, 5 inceleme grubu bulundu.
Açık vaka kayıtları hem ilçeler arası yayılmayı hem aynı gün birden
çok başlangıcı gösteriyor; yakın satırlar birleştirilmedi. Çile olayını
anlatan video kopyasında İHA karelerinin tarihi 27 Temmuz; 2 Ağustos
olayına bu kopyadan konum atanmadı. Birinci aşama için bağımsız
başlangıç ve kayıt kapsamı kanıtı açık.
[Olay kimliği ve video denetimi](INCIDENT_IDENTITY_PUBLIC_CHECK_2026-11-08.md).

**8 Kasım Mersin açık idari olay arşivi denetlendi.**
2018–2023 döneminde 506 coğrafya satırı, 505 saat satırı
bulundu. Ortak görünen kimlikler iki tabloyu güvenilir biçimde
bağlamıyor. Tarih, ilçe ve alanın iki tarafta tekil olduğu
500 olası bağlantı ayrı denendi. Mersin sınırı içinde 485
nokta tek bir proje hücresine düştü. Gülnar ve Silifke'nin
aynı saatli iki satırı ile Anamur'daki saat ve alan farkı,
özgün olay kimliği ve başlangıç koşullarının ayrıca
sınanması gerektiğini gösteriyor. Birinci aşama devam ediyor.
[Mersin arşivi denetimi](MERSIN_OPEN_INCIDENT_ARCHIVE_2026-11-08.md).

**8 Kasım açık belediye kaynaklarıyla birinci aşama sürdürüldü.**
İzmir'in 2019–2022 dosyalarında 48.910 müdahale satırı ve
iki ilgili belediye kategorisinde 1.018 satır sayıldı. Urla,
Kuşçular'ın güncel mahalle sınırı altı proje hücresiyle
kesişiyor. İki uydu adayı tek hücrede, yer kamerasına
dayanan duyuruda başlangıç koordinatı açık değil. Mersin'in
dört raporunda olay başlangıcını hücre ve günle eşleştiren
bir çizelge görülmedi. Kamuya açık kanıtla devam edilir.
Birinci aşamanın etiket kabulü açık, ikinci aşama bekliyor.
[Belediye kaynakları denetimi](OPEN_MUNICIPAL_REFERENCE_2026-11-08.md).

**8 Kasım birinci aşamada gözlem koşulları 72 ay için karşılaştırıldı.**
7.610 katalog adayı ve tam 2018–2023 hücre-gün takvimi birlikte
incelendi. İl, yıl ve mevsim dağılımı eşitlendiğinde 12 saatlik
nominal gözlem boşluğu adaylarda %10,46 ve karşılaştırma grubunda
%24,59. Bağımsız olay konumu ve değerlendirme kapsamı açık.
[Birinci aşamanın kanıt ve kabul durumu](STAGE_ONE_EVIDENCE_2026-11-08.md).

### Aynı gün sonbahar yangın tabloları

**8 Kasım sonbahar yangın tabloları denetlendi.**
Kasım 2018 ve Ekim 2019 tablolarında dört il için 98
satır ayrıldı. İki Antalya satırında metin görünümleri
farklı. Uyuşan 96 satır, başlangıç konumu ve kaynak
zaman standardı eksikleri nedeniyle kaynak incelemesinde.
[Sonbahar kayıt denetimi](AUTUMN_REFERENCE_TABLES_2026-11-08.md).

### Aynı gün açık vaka dağılımı

**8 Kasım açık vaka dağılımı dört il için denetlendi.**
2018 Antalya ve Buca ile 2020 Menderes–Çile'den üç yeni
bağlam eklendi. 23 kaydın 21'i Temmuz veya Ağustos'ta.
24 il-yılın 13'ünde en az bir inceleme kaydı var.
Eşleştirme incelemesine hazır başlangıç kaydı bulunmadı.
[Açık vaka dağılımı](PUBLIC_CASE_DISTRIBUTION_2026-11-08.md).

### Aynı gün OGM il-yıl toplamları

**8 Kasım OGM il-yıl toplamlarının kapsam denetimi tamamlandı.**
Dört il ve 2018–2023 için 24 satırda 4.449 kayıt sayıldı.
15 satırda aynı adlı orman bölge müdürlüğü sayısı il
sayısından farklı. Toplamlar ileride bir olay listesinin
idari kapsamını kontrol etmeye yarar. Bağımsız olay
başlangıcı ve günlük gözlem yeterliliği açık.
[OGM il-yıl denetimi](OGM_PROVINCE_YEAR_2026-11-08.md).

### Aynı gün Temmuz vakalarında açık kayıt erişimi

**8 Kasım Temmuz vakaları için olay kaydı erişimi ve tarih etkisi denetlendi.**
Zenodo idari envanterinde açık dosya sayısı sıfır ve dosya listesi
erişim reddi verdi. Yalnız yerel tarih kullanıldığında 2019–2020'nin
731 takvim gününün tamamı iki UTC hedef penceresine dokunuyor.
Menderes ve Anamur için bağımsız başlangıç konumu açık.
[Erişim ve tarih denetimi](JULY_REFERENCE_ACCESS_2026-11-08.md).

### Aynı gün Temmuz vakalarında hedef kabulü

**8 Kasım Menderes ve Anamur için hedef kabul karşılaştırması tamamlandı.**
Beş ısıl tespitli hücre-günden üçü dokuz ayarda ilk uydu adayı.
Menderes güneyde EFFIS alanının %83,4'ü ilk tespit hücresinin
komşusunda. Anamur'da iki kayıt aynı keşif grubuyla ertesi UTC
penceresine düşüyor. Başlangıç konumu, ilk örtü ve kaynak kapsamı
açık. Beş hedef boş.
[Hedef kabul karşılaştırması](JULY_CASE_ADMISSION_2026-11-08.md).

### Aynı gün Menderes örtü ve saha kaydı

**8 Kasım Menderes'te örtü, mahalle sınırı ve EFFIS denetimi tamamlandı.**
Kuzeyde üç eşikte en büyük değişim parçasının tamamı CORINE 2018'in
sulanmayan ekilebilir arazi sınıfında. Kuzey parçası EFFIS alanından
5,06–5,08 km uzakta. Güneyde 0,15 eşiğindeki 35,72 ha parçanın
35,69 ha'sı EFFIS sınırında. İlçe müdahale kayıtları kuzey parçasına
bağlanamadı. Tutuşma ve hedef kabulü açık.
[Menderes örtü ve saha kaydı](MENDERES_PATCH_CONTEXT_2026-11-08.md).

### Aynı gün Menderes optik karşılaştırması

**8 Kasım Menderes'te olay öncesi ve sonrası optik karşılaştırma tamamlandı.**
Beş Sentinel-2 sahnesinde güneyde 29,60–39,88 ha,
kuzeyde 3,20–10,88 ha bitişik değişim parçaları ölçüldü.
Üç eşikte iki çevreye değen ortak parça görülmedi.
Kuzeydeki değişimin nedeni, olay kimliği ve tutuşma konumu açık.
[Menderes optik denetimi](MENDERES_BURN_SIGNAL_2026-11-08.md).

### Aynı gün Menderes arşiv geçmişi

**8 Kasım Menderes tespitlerinin arşiv geçmişi denetlendi.**
Kuzeydeki iki merkezin 1 km çevresinde 2022'den aynı tek
kayıt, güneyde 2019'dan iki kayıt görüldü. Diğer gün
kayıtlarının üçü de Type 0. Olay kimliği ve gözlem
yeterliliği açık. [Menderes arşiv denetimi](MENDERES_RECURRENCE_2026-11-08.md).

### Aynı gün Menderes Hona Boğazı denetimi

**8 Kasım Menderes Hona Boğazı kaynakları ve uydu grupları denetlendi.**
Tarihli kroki yer adlarını ilişkilendirdi. 5 km çevresindeki
14 tespit dokuz ayarda 12 ve 2 olarak ayrıldı. Üç hücredeki
sensör ve dakika toplamları yerel taramalarla uyuştu.
Fiziksel olay kimlikleri ve başlangıç noktası açık.
[Menderes Hona Boğazı denetimi](MENDERES_HONA_CONTEXT_2026-11-08.md).

### Aynı gün İzmir Temmuz olay denetimi

**8 Kasım İzmir'de dört Temmuz 2023 olayının saat ve yer bağlamı denetlendi.**
Kemalpaşa ve Menemen'de aynı ekip çıkışı (14.17) ve ilk seçili
uydu dakikası (11.22 UTC) görüldü. Yer referansları 50,03 km
aralıklı. Menderes'te iki harita noktasının 5 km sayımları
14 ve 0. Özgün tutuşma noktası ve etiket kabulü açık.
[İzmir Temmuz olay denetimi](IZMIR_JULY_EVENT_CONTEXT_2026-11-08.md).

### Aynı gün İzmir müdahale kayıtlarının yayın kapsamı

**8 Kasım İzmir'in 2023 müdahale kayıtlarının yayın kapsamı denetlendi.**
İndirilebilir dosyadaki 12.986 kayıt yıllık raporla eşleşti.
Açık API'de 736 satır eksik, bunların 607'si Aralık ayına ait.
Eksiklerde bir orman/fidanlık ve bir makilik/çalı müdahalesi
var. Bu kaynak vaka bağlamında kullanılabilir. Tutuşma konumu
ve bağımsız değerlendirme kapsamı açık.
[İzmir müdahale kaydı denetimi](IZMIR_DISPATCH_COVERAGE_2026-11-08.md).

### Aynı gün Anamur UTC pencere denetimi

**8 Kasım Anamur tespitleri iki UTC penceresinde doğrulandı.**
Beş katalog satırı sensör ve dakika toplamında üç taramayla
eşleşti. Üç kayıt 10 Temmuz, iki kayıt 11 Temmuz UTC penceresinde.
İlk ısıl geçişten önce hücredeki son kara destekli taramadan
bu yana yaklaşık 10 saat 40 dakika geçmişti. Başlangıç ve
gözlem yeterliliği açık, etiketler boş.
[Anamur UTC pencere denetimi](ANAMUR_OBSERVATION_WINDOWS_2026-11-08.md).

### Aynı gün Anamur olay sonrası değişim

**8 Kasım Anamur'da olay sonrası spektral değişim karşılaştırıldı.**
Üç Sentinel-2 tarih çiftinde aynı değişim alanı görüldü. Denenen
eşiklere göre en büyük bitişik alan 4,96–6,40 ha. İlk VIIRS
merkezi yamadan 163–172 m uzakta. Özgün başlangıç ve ilk örtü açık.
[Anamur olay sonrası incelemesi](ANAMUR_BURN_SIGNAL_2026-11-08.md).

### Aynı gün Anamur olay öncesi örtüsü

**8 Kasım Anamur olay öncesi örtü incelemesi tamamlandı.**
İki tarihte altı Sentinel-2 kesiti okundu. İlk tespit çevresinde
orman/çalılık ile tarım-doğal örtü mozaiği birlikte görülüyor.
Beş tespit çevresinde eski haritanın orman/çalılık kod payı
%3,7–70,8. Başlangıç noktası ve ilk örtü açık kaldı.
[Anamur örtü denetimi](ANAMUR_PREEVENT_COVER_2026-11-08.md).

### Aynı gün Temmuz 2023 başlangıç bağlamı

**8 Kasım üç Temmuz 2023 vakasının yer ve zaman duyarlılığı ölçüldü.**
Anamur'da ilk katalog kaydı bildirilen yaklaşık saatten üç dakika
sonra ve iki mevki temsil noktasının bulunduğu hücrede. Beş tespit
dokuz ayarda tek keşif kümesinde. Özgün konum ve başlangıç örtüsü
açık. OGM kayıt şeması ile eldeki kamuya açık alanlar ayrıldı.
[Temmuz 2023 vakaları ve kayıt kökeni](JULY_2023_START_CONTEXT_2026-11-08.md).

### Aynı gün açık kaynak kapsamı

**8 Kasım açık yangın kaynaklarının olay ve kayıt kapsamı denetlendi.**
2023'te Muğla ilinde kayda geçen 264 yangının 245'i bir hektardan
küçük. 50 hektar üzerindeki iki Milas vakasının saatleri bulundu.
Bir Anamur vakasında yerel tarih ve UTC günü ayrıldı. İncelenen
kaynaklarda özgün başlangıç noktası ve temsil edici hücre-gün
değerlendirme dayanağı bulunmadı.
[Açık kaynak kapsam denetimi](PUBLIC_FIRE_SOURCE_COVERAGE_2026-11-08.md).

### Aynı gün açık yangın kayıtlarının alım denetimi

**8 Kasım seçili 11 açık yangın kaydının alım denetimi tamamlandı.**
Dört ilin kayıtları ortak şemada karşılaştırıldı. 11 kayıt kaynak
incelemesinde kaldı. Eşleştirme için özgün başlangıç konumu ve zaman
belirsizliği, değerlendirme için de temsil edici olay kapsamı açık.
[Açık yangın kayıtlarının alım denetimi](PUBLIC_START_EVIDENCE_INTAKE_2026-11-08.md).

### Aynı gün üç ilde olay başlangıcı

**8 Kasım İzmir, Muğla ve Mersin başlangıç kayıtları denetlendi.**
Üç olayın zamanı ve altı yaklaşık konum karşılaştırıldı. Tırazlı'da
2 km çevredeki aynı gün sayımı köy ve çalışma alanı konumları için
0 ve 28 çıktı. Üç vaka için özgün başlangıç geometrisi ve hedef
kabulü açık. [Üç ilde olay bağlamı](THREE_PROVINCE_START_CONTEXT_2026-11-08.md).

### Aynı gün Manavgat uydu kümesi çakışması

**8 Kasım Manavgat uydu kümelerinin vaka çakışması ölçüldü.**
Vaka 3 ve 4'ün 1 km içindeki uydu satırları ayrı olmasına rağmen
dokuz keşif ayarında aynı tek kümeye düştü. Açık harita katmanlarında
başlangıç saati ve özgün nokta alanı bulunmadı. Olay kimliği ve etiket
kabulü açık. [Küme çakışması](MANAVGAT_CLUSTER_OVERLAP_2026-11-08.md).

### Aynı gün Manavgat başlangıç saatleri

**8 Kasım Manavgat'ta yedi kayıt temelli başlangıç saati doğrulandı.**
Yaklaşık harita konumlarının altısında 1 km senaryosu birden çok
hücreye dokundu. 2 km içinde tespit olan altı vakanın üçünde daha
eski keşif kümesi bağlamı var. Özgün başlangıç geometrisi ve etiket
kabulü açık. [Manavgat başlangıç denetimi](MANAVGAT_REPORTED_STARTS_2026-11-08.md).

### Aynı gün Antalya açık olay kanıtı

**8 Kasım açık Antalya olay kanıtı incelendi.**
OGM kayıtlarından derlenen 11 tarihli vaka bağlamı bulundu. Kuyucak'ta
aynı yerel günde 5 km içinde katalog satırı yok. 5,90 km'deki NOAA-20
satırının olaya ait olduğu doğrulanamadı. Ana hedef için başlangıç
konumu ve değerlendirme kapsamı açık. [Kaynak incelemesi](OPEN_REFERENCE_ANTALYA_2026-11-08.md).

### Aynı gün araştırma kapsamı kararı

**8 Kasım araştırmacı gerçek yangın riski hedefini korumayı seçti.**
400 satırlık özellik önizlemesi, sözlük, örneklem ve pencere tabloları
tek girişte toplandı. Beş dosyanın makbuzlarıyla eşleştiği doğrulandı.
Bağımsız olay ve değerlendirme kanıtı, nihai veri seti için açık koşuldur.
[İnceleme dosyaları ve devam koşulları](RESEARCH_DATA_HANDOFF_2026-11-08.md).

### Aynı gün 24 saatlik hedef penceresi

**8 Kasım 24 saatlik hedef penceresi denetimi tamamlandı.**
127 inceleme penceresi için 341 nominal gün paketi okundu. Sekiz
pencerede kaynak dizisi eksikti. Bir pencerede sınırı kesen tarama
kesin sayımı değiştirdi. Beş adayın zaman uyumu, bağımsız başlangıç
konumu sağlamadı. Ana hedefin eğitim kabulü için bağımsız olay ve
değerlendirme dayanağı açık. [Zaman ve olay kanıtı](PU_TARGET_WINDOWS_2026-11-08.md).

### Aynı gün PU inceleme örneklemi

**8 Kasım yangın tespitinden bağımsız PU inceleme tabloları hazır.**
96 il-yıl-mevsim örneği ve 31 ayrı tanı satırı doğrulandı. Tam su
kuralı ana seçimde uygulandı. Orman/çalılık payı tanı olarak saklandı.
Sırada hedef ve değerlendirme protokolünün kanıtla sınanması, ardından
parça denetimi ve araştırmacı onayı, son olarak birleştirme var.
[İnceleme örneklemi ve kalan aşamalar](PU_CALENDAR_SAMPLE_2026-11-08.md).

### Aynı gün PU örnekleme takvimi

**8 Kasım tespitten bağımsız PU örnekleme çerçevesi doğrulandı.**
2018–2023 için dört ilde 6.351.709 hücre-gün var. Ürün bulunan
satırların %4,06'sında seçilen nominal kara merkezi sıfır. Pay kışın
%9,13, yazın %1,15. İki ürün günü ertelenmiş durumda. Sıradaki adım,
gözlem ve örtü farklarını koruyan, yangın adaylarından bağımsız bir
inceleme örneklemi kurmak. Hedef zaman uyumu ve etiket kabulü açık.
[Takvim ve sensör denetimi](PU_CALENDAR_OBSERVATION_2026-11-08.md).

### Aynı gün PU olay bağlantısı duyarlılığı

**8 Kasım olay bağlantılarının PU duyarlılığı ölçüldü.**
Kemalpaşa daha dar saat ve mesafe denemesinde kalıyor. Kaş daha
geniş zaman penceresinde eşleşiyor. İki güçlü bağlamın biri yanlış
olsaydı varsayımsal havuzun yarısı etkilenirdi. Sonuçlar gözlem ve
etiket kabulünden ayrı. [PU bağlantı denetimi](PU_LINK_SENSITIVITY_2026-11-08.md).

### Aynı gün örtü pilotunda olay bağlamı

**8 Kasım beş örtü pilotu tespiti olay bağlamıyla karşılaştırıldı.**
Dokuz gruplamada ilk noktalar ve üyelikler sabit kaldı.
20 uydu penceresi FIRMS sayılarıyla uyuştu. Kemalpaşa'da açık
müdahale satırı, Kaş'ta yakın EFFIS sınırı bulundu. Beş tespitte
bağımsız kesin başlangıç konumu ve etiket kabulü açık.
[Olay denetimi](STRATIFIED_EVENT_CANDIDATES_2026-11-08.md).

### Aynı gün örtü pilotunda ikinci tarih

**8 Kasım örtü pilotunda yedi ikinci tarih denetlendi.**
Kalite sorunu olan dört noktanın üçünde seçili işaretler azaldı.
Üç örtü örneğinde açık zemin, ağaçlık veya düzenli parsel görünümü
iki tarihte de izleniyor. Olay ve hedef kabulü açık.
[İkinci tarih karşılaştırmaları](STRATIFIED_COVER_ALTERNATE_DATES_2026-11-08.md).

### Aynı gün eğitim dönemi örtü örneklemi

**8 Kasım eğitim dönemi örtü örneklemi incelendi.**
Dört il ve altı yıl için 24 tespit görüntülere bakılmadan seçildi.
Olay öncesi kesitlerin 24'ü de okundu. Görsel ön incelemede 5
ağaçlık/çalılık, 5 tarımsal, 2 yapılaşma ve 12 karışık/belirsiz
görünüm kaydedildi. 4 noktada yerel görüntü kalite işaretleri
çevrenin yarısından fazlasını kaplıyor. Hedef kabulü açık.
[Pilot ve dört görsel sayfası](STRATIFIED_COVER_PILOT_2026-11-08.md).

### Aynı gün örtü inceleme tablosu

**8 Kasım 71 tespit için örtü inceleme tablosu hazırlandı.**
42 noktada olay öncesi görüntü, pilotta 13 noktada araştırmacı ön
notu bağlandı. Aydıncık'ın üç yönelime duyarlı noktasında iki tarih
da görülebiliyor. 29 açık olay noktası için yerel tam çevre
görüntüsü eksik. Örtü kabulü ve yangın hedefi açık.
[Tablo ve inceleme sonuçları](CANDIDATE_COVER_READINESS_2026-11-08.md).

### Aynı gün merkez ve yaklaşık alan ölçümü

**8 Kasım merkez–yaklaşık alan farkı 71 ilk tespitte ölçüldü.**
Pilot örnekte %50 karşılaştırması merkez ve poligonda aynı toplamı,
ancak farklı iki sonucu verdi. Aydıncık'ta üç nokta yönelime duyarlı.
Urla'nın deniz kodlu merkezi yaklaşık alanda kara ve suyu birlikte
kapsıyor. Tespitler ve belirsizlik korunuyor. Hedef kabulü açık.
[Merkez ve çevre denetimi](CANDIDATE_CENTER_FOOTPRINT_2026-11-08.md).

### Aynı gün Urla kıyı tespiti

**8 Kasım Urla'daki kıyı tespiti yeniden incelendi.**
410 × 450 m katalog boyutlarıyla 180 yönelim denendi. İki harita ve
iki olay öncesi Sentinel-2 görüntüsünde bütün örnek yönelimler kara
ve suyu birlikte kapsadı. Merkez sınıfı eski haritalarda farklı.
Tespit ortak adayda belirsiz kıyı konumu olarak korundu.
Gerçek VIIRS piksel geometrisi ve olay etiketi açık.
[Kıyı denetimi](URLA_COASTAL_DETECTION_2026-11-08.md).

### Aynı gün ilk tespitlerde örtü

**8 Kasım ilk tespit noktalarında örtü bağlamı karşılaştırıldı.**
İki vakada 46 ilk merkezin CORINE sınıfı ve beş temsili merkezin
ikişer olay öncesi Sentinel-2 görüntüsü denetlendi. Aydıncık'ta
bir örneğin çevresi iki tarihte de açık zemin ağırlıklı. Urla'da
bir katalog merkezi eski haritada denize düşüyor. Karışık ve sınır
dışı merkezler korundu. Kesin olay eşleşmesi ve etiket kabulü açık.
[Örtü incelemesi](PUBLIC_EVENT_COVER_2026-11-08.md).

### Aynı gün açık müdahale karşılaştırması

**8 Kasım açık müdahale kaynaklarıyla iki vaka karşılaştırıldı.**
Urla'da 14 Ağustos 2021 orman/fidanlık kaydı 07.28 ekip çıkışı
veriyor. Aydıncık için Valilik yer ve gün bağlamı sağlıyor.
Dokuz ayarda ilk zaman/hücreler korunuyor, üyelik değişiyor.
Aydıncık'ta dört ilk hücrenin biri son sınırla filtrelense kayboluyor.
Kesin konumlu bağımsız eşleşme ve hedef kabulü açık.
[İki vaka ve kaynaklar](PUBLIC_EVENT_CONTEXT_2026-11-08.md).

### Aynı gün toplu aday denetimi

**8 Kasım toplu PU ve açık referans taraması tamamlandı.** 15 tutarlı
vaka, 18 ilk nokta, 48 yerel paket ve 60 pencere. R05'in önceki üç
gününde 19 Type 2 kaydı var. FIRMS ve kompakt sayıları 60/60 pencerede
eşleşti. C'ye bağımsız olay bağlantısı bulunmadı. Bulunan OGM kökenli
envanterin Zenodo kaydı ambargolu ve açık dosya sayısı sıfır.
Etiket ve eğitim kabulü açık.
[Toplu bulgular ve kaynak alım koşulları](PU_BATCH_REFERENCE_2026-11-08.md).

### Aynı gün C adayının tekil denetimi

**8 Kasım C adayının zaman çizelgesi kontrol edildi.** Antalya,
15 Ağustos 2021. Dokuz gruplamada aynı tek S-NPP kaydı ve önceki
72 saatte 2 km içinde sıfır önceki katalog satırı. Aynı hücrenin
12–15 Ağustos pencerelerinde günlük en uzun nominal kara merkezi
zarf boşluğu yaklaşık 11,5 saat. Yerel katalogda devam işareti
bulunmadı. Gerçek olayın yeniliği ve habitat kabulü açık.
[Ölçümler ve kanıt sınırı](PU_C_TIMELINE_2026-11-08.md).

### Aynı gün araştırmacı örtü yorumlarının alınması

**8 Kasım üç araştırmacı örtü yorumu kaydedildi.** R05 yapay yüzey,
R06 tarım, R07 tarım çevresinde karışık ve ayırt edilemeyen örtü.
R05'te eski harita ve görüntü farklı bağlam gösteriyor. İnsan notu
13/25 nokta ve 12/21 hücre-günde mevcut. Dört kaynak kimliği ve
üç vaka bağlantısı doğrulandı. Hedef boş, R07 belirsiz.
[Karşılaştırma ve kayıt](PU_CANDIDATE_REVIEW_2026-11-08.md#araştırmacı-yanıtları-ve-örtü-karşılaştırması--8-kasım-2026).

### Aynı gün inceleme paketinin hazırlanması

**8 Kasım PU aday inceleme paketi hazır.** 21 hücre-gün ve 25 ilk
nokta olay, örtü ve gözlem dayanaklarıyla eşleştirildi. 15 tutarlı,
4 aday varlığı duyarlı, 2 zaman/üyelik duyarlı birim var. Dokuz kaynak,
anahtar, zaman penceresi ve ikinci sayım kontrolleri geçti. İnsan
ön yorumu için R05/R06/R07 seçildi. Hazırlık kaydında yanıt alanları
boştu. Etiket ve eğitim kabulü açık.
[İnceleme ölçütleri ve üç görsel](PU_CANDIDATE_REVIEW_2026-11-08.md).

### Aynı gün ilk uygulanabilirlik kontrolü

**8 Kasım ilk PU kontrolü tamamlandı.** Dört mevcut makbuzun SHA-256
değeri doğrulandı. 12 seçilmiş tarihte 156 hücre-gün dört gruba ayrılıyor:
15 tutarlı ve 6 ayara duyarlı ilk olay adayı, 39 ilk aday olmadan termal
tanık, 96 ilk aday veya yüklü kesin pencere tanığı olmayan birim.
Kayıtlar doğrulanmış pozitif küme, temsilî belirsiz havuz veya sınıf
oranı sağlamıyor. İlk kaynak incelemesiyle birlikte sonuç, gerçek PU
eğitimine geçmek için kanıtın henüz yetersiz olduğu yönünde.
Sıradaki iş, yeni olay ve yerel örtü için ölçütleri önceden belirleyip
sınırlı aday incelemesi tasarlamak. [Karar ve bulgular](LABEL_PROTOCOL_DECISION_2026-11-04.md#araştırmacı-kararı-ve-ilk-pu-uygulanabilirlik-kontrolü--8-kasım-2026).

### 4 Kasım kapsam ve yöntem yönü

**TÜBİTAK başvurusu planlanmıyor.**
Araştırmacı yeni kurumsal talep açmadan pozitif–belirsiz öğrenmeyi inceleme
yönünü seçti. Bitirme araştırmasının bilimsel doğruluk, izlenebilirlik,
kaynak/katkı şeffaflığı ve veri kabul ölçütleri korunuyor. Başvuru hazırlığı
tarihsel kayda alındı; bulut işi veya kurumsal ileti başlatılmayacak.

### Aynı gün yöntem seçimi öncesindeki kayıt

**4 Kasım gözlem/etiket karar hazırlığı tamamlandı.**
Önceki 156 birimlik pilot ve referans alımı 21 güncel dosya/kod kimliğiyle
geri okundu; termal tanık 60/156, tanıksız 96/156 gerçek etiket değildir.
İncelenen sicilde eşleştirmeye hazır bağımsız kayıt yok. NASA ve gerçek
PU öğrenme kaynakları kontrol edildi; PU varsayımları bizim veride kabul
edilmedi. Karar öncesinde A: sınırlı OGM/bağımsız referans yolu ve B:
kurumsal talep olmadan PU varsayım incelemesi sunuldu. Araştırmacı daha
sonra B yönünü seçti; A güncel ilerleme koşulu değildir. Etiket,
eğitim ve nihai birleştirme yok. [Gerekçe ve somut seçenekler](LABEL_PROTOCOL_DECISION_2026-11-04.md).

### Aynı gün önceki teslim planı

**4 Kasım teslim planı netleştirildi: altı açık iş paketi var.**
72 aylık/27 özellikli aday tablo ile kabul edilmiş 0/1 eğitim veri seti
ayrı teslimlerdir. Habitat, yeni olay ve gözlem/negatif protokolleri;
hedef/politika üretimi, taze son denetim/onay ve nihai birleştirme açık.
Kritik engel güvenilir negatif kabulüdür. Kapsam/protokol ve hedef üretimi
süre ölçümü olmadan kesin teslim günü verilmiyor. Habitat için altı
koşullu öneri hazırlandı; üretim kabulü değildir. Yeni işler açık bir
kabul koşulunu çözmeye odaklanacak. [Somut plan ve teslim sınırı](DATASET_COMPLETION_PLAN_2026-11-04.md).

### Aynı gün önceki görsel karşılaştırma

**4 Kasım aynı konumda uydu–CORINE karşılaştırması tamamlandı.**
C/D/E/F ve R03 için yedi görüntü kaydı, beş nokta ve üç görsel sayfa
hazır. C ağaçlık/açık bant, E/F parsel, D/R03 karışık görünüm bağlamıyla
asistan ön incelemesine alındı. 21 kaynak/kod hash'i, üç görsel, görüntü
CRS/boyut/dönüşüm ve alan kapsama kontrolleri geçti. Konum doğruluğu,
olay tarihindeki doğal örtü veya etiket kabulü değildir. İnsan notları
10/25 olarak korunuyor. [Görseller, tarihler ve yöntem sınırı](HABITAT_IMAGE_OVERLAY_2026-11-04.md).

### Aynı gün önceki ortak kanıt tablosu

**4 Kasım habitat kanıt tablosu tamamlandı; kapsam kabulü hâlâ açık.**
25 nokta/21 birimde hücre ve yerel örtü, görüntü zamanı/kalitesi ve
insan/asistan notları ayrı alanlarla bağlandı. İnsan notu 10/25, çok
tarihli görüntü 6/25. On 2018 örneğinde CORINE referans dönemi T'nin
ötesine uzanıyor; diğer 15 örnekte eski. Sekiz kaynak/kod kimliği,
üyelik, tarih ve kapalı kapılar doğrulandı. Olay tarihindeki örtü ve
nihai habitat kabulü 0/25. [Ortak tablo ve açık gereksinimler](HABITAT_EVIDENCE_MATRIX_2026-11-04.md).

### Aynı gün önceki alan kontrolü

**4 Kasım yaklaşık tespit alanlarında CORINE kesişimi tamamlandı.**
25 nokta / 21 birimde 17 çok sınıflı alan; dört merkez–en büyük alan
sınıf farkı var. C'de alanın %77,98'i haritada iğne yapraklı orman,
F'de %100 meyvelik; E'de %100 tarım/doğal mozaik (iç doğal oranı bilinmiyor).
İkinci exactextract algoritması 25 alanı doğruladı; en büyük alan farkı
0,001575 m². Ana hesapta 14, ayrı kontrolde 17 kaynak kimliği; kenar yakınsaması, alan toplamı,
JSON ve lint/format geçti. Altı görsel hazır; insan notları 10/25,
etiket ve nihai birleştirme kapalı. [Bulgular ve karar sınırı](CORINE_SUPPORT_REVIEW_2026-11-04.md).

### Aynı gün önceki merkez kontrolü

**4 Kasım CORINE teslimi ve 25 merkez kontrolü tamamlandı.**
İndirilen özgün CLC2018 v2020_20u1 iki ZIP katmanında CRC/yol kontrolünü
geçti. Ana raster 100 m/int8; eski WKT projeksiyon parametreleri ve 25
koordinatta EPSG:3035 referansı doğrulandı. 25/25 geçerli sınıf, 10/25
karışık 3×3 komşuluk var. F meyvelik, E tarım/doğal örtü mozaiği;
C çayır merkezinde ve orman komşuluğunda, önceki yorumla uyuşmazlık
korunuyor. 11 hash, JSON, DBF/QML, TFW ve örnekleme kontrolleri geçti.
Etiket, habitat kabulü ve birleştirme yok; GCP kullanılmadı.
[Sonuçlar, sınırlar ve sıradaki alan incelemesi](CORINE_DELIVERY_REVIEW_2026-11-04.md).

### Önceki çalışma sınırı ve hazırlık

**27 Ekim çalışma sınırı — kullanıcı bildirimi:** Free Trial süresi
doldu; kullanıcı Google Cloud çalışmasını sonlandırdığını ve kartını
bloke ettiğini belirtti. Yeni GCP işi/VM/ücretli yükseltme yapılmayacak.
Canlı hesap kapanışı ve kaynak temizliği doğrulanmış değildir. Yerel
14 Ekim teslim makbuzu hash'i eşleşti; 17 Ekim manifestindeki 5.198
dosyanın tamamı mevcut (tam içerik denetimi değil). Örtü incelemesi
yerelden sürdürülür. [Kapanış kaydı ve sınırlar](GCP_FINAL_CLEANUP.md).

**27 Ekim CORINE dosya seçimi ve 25 noktalık alım hazırlığı tamamlandı.**
Özgün `v2020_20u1` 100 m GeoTIFF paketi resmî API/katalogdan doğrulandı
(katalog boyutu 125 MB). Hesapla indirme adımı araştırmacıda bekliyor;
veri alınmış veya 25 nokta sınıflandırılmış değildir. 2024'ten geriye
türetilen yeni accounting sürümü kullanılmadı. 25 nokta / 21 birim
kimliği, yedi kaynak/kod/ayar hash'i, koordinat dönüşümü ve JSON kontrolleri
geçti. İnsan ön notları 10/25, etiketler boş, nihai birleştirme kapalı.
[İndirme seçimi, klasör ve dosya sonrası kontroller](CORINE_REVIEW_INTAKE_2026-10-27.md).

### Aynı gün önceki zaman kontrolü

**27 Ekim örtü kanıtının zaman denetimi tamamlandı; ek arazi kullanımı kanıtı açık.**
25 noktada 37 görüntü kaydı / 31 farklı ürün denetlendi. Hepsinin çekimi
T öncesindeki 60 günde; 20 kayıtta ürün sürümü T sonrasında oluşturulmuş.
Geçmiş erişim doğrulaması 0/37. En az bir tarihte bulut/sirüs sayımı
sıfır olan 21 nokta, altı kalite işareti sıfır olan 9 nokta var; bunlar
örtü kabulü değildir. 114 kaynak/kod kimliği ve JSON kontrolü geçti.
CORINE sınıf tanımı arazi kullanımı ayrımı için uygun ek bağlam sağlıyor;
tek nokta erişim kontrolü ve sınırlı tekrar 502/zaman aşımıyla sonuçlandı,
yeni sınıf verisi alınmadı. [Bulgular ve somut devam sırası](HABITAT_TEMPORAL_EVIDENCE_2026-10-27.md).

### Aynı gün önceki mekânsal kontrol

**27 Ekim mekânsal örtü kontrolü ve yöntem kararı tamamlandı.**
25 nokta / 21 hücre-gün / 20 grid üzerinde aynı 2017 haritasının merkez,
yaklaşık tespit alanı ve hücre oranları karşılaştırıldı. 21 birimin
8'inde hücrede orman/çalılık varken hiçbir ilgili tespit alanında kesişim
yok. Araştırmacı hücre uygunluğu ile adayın yerel örtüsünü ayrı kontrol
etmeyi ve belirsizleri korumayı seçti. Yedi kaynak/kod hash'i, bağımsız
alan/sayım uzlaştırması ve JSON geri okuması geçti. Eşik, etiket ve
otomatik dışlama onayı yok; habitat aşaması henüz kapanmadı.
[Ölçümler, somut örnekler ve karar](HABITAT_SPATIAL_REVIEW_2026-10-27.md).

### Aynı gün önceki araştırmacı notları

**27 Ekim ek araştırmacı yorumu: 10/25 noktada insan ön notu var.**
R03 için belirsiz olası ağaçlık/açık alan yorumu, R11 için kuru görünüm,
R15 için ayırt edememe, R16 için R15'e benzerlik kaydedildi. Yeni dört
nokta üç inceleme birimine bağlanıyor; toplam 21 birimin dokuzunda insan
ön notu bulunuyor. Bunlar örtü veya yangın kabulü değildir. 28 kaynak
hash'i ve JSON geri okuması doğrulandı; kalan 15 noktada yalnız asistan
notu var. Habitat kuralı, etiketler ve nihai birleştirme hâlâ açık.
[Yeni yorumlar ve önerilen karar yönü](HABITAT_DECISIONS_2026-10-27.md#araştırmacı-yanıtı-sonrası-ek-kayıt).

### Aynı gün yanıt öncesindeki karar hazırlığı

**27 Ekim habitat karar hazırlığı: mevcut 25 nokta / 21 inceleme birimi.**
Altı noktadaki yedi tarihsel insan notu ve 19 ayrı asistan yorumu kaynaklarıyla
korundu. Üç hücre-gün birimi birden fazla nokta içeriyor; bağımsız olay
sayısı olarak kullanılmıyor. 27 kaynak/kod hash'i ve JSON geri okuması
kontrol edildi. R03/R11/R15/R16 için insan ön yorumu istendi; bu kayıt
hazırlanırken yanıt yok. Kapsam ve belirsizlik kuralı henüz seçilmedi.
[Karar tablosu ve aşama kapanış sınırı](HABITAT_DECISIONS_2026-10-27.md).
Etiket, otomatik dışlama ve nihai birleştirme yapılmadı.

### Önceki 19 noktanın görsel ön incelemesi

**23 Ekim kalan 19 örtü noktasının asistan ön incelemesi tamamlandı.**
Dört görsel sayfa ve mevcut beş alternatif tarih kartı incelendi:
6 yapı/tesis benzeri, 4 parsel, 6 karışık ve 3 seyrek/belirsiz örtü yorumu.
Bunlar amaçlı örneklerin ön yorumlarıdır; kabul/dışlama veya tüm veri
dağılımı değildir. 140 kaynak/6 çıktı hash'i ve notların 10 kanıt bağı
kontrol edildi. İnsan ön notları 6/25 olarak korunuyor; 19 noktada yeni
insan incelemesi yok. Görseller ve açık sorular
[örtü inceleme raporunda](HABITAT_EVIDENCE_REVIEW_2026-10-23.md).
Etiketler boş, gözlem unknown; nihai birleştirme yapılmadı.

### Önceki ortak örtü paketi ve araştırmacı notları

**23 Ekim örtü kanıtları bir araya getirildi: 25 nokta / 21 aday / 207 senaryo ilişkisi.**
Eski harita, yaklaşık piksel alanı, görüntü kalitesi ve üç araştırmacı notu
aynı inceleme paketinde; ilişkiler korunuyor. 4 merkez orman/çalı, 9 başka
merkezde alan içi orman/çalı kesişimi, 12 noktada böyle bir kesişim yok.
Bunlar inceleme sıralarıdır; kabul/dışlama değildir. Haritada orman/çalı
olan D/E/F örnekleri araştırmacı tarafından ön değerlendirmeye alındı:
D ağaçlık içeren karışık alan, E/F tarla benzeri ve doğal orman olduğu
doğrulanmamış alan; C'nin önceki notu yeniden teyit edildi. D için yeni
sayısal örtü ölçümü yapılmadı. Toplam 6/25 ön not var, 19/25 bekliyor.
[Örnekler, taslak inceleme protokolü ve sınırlar](HABITAT_EVIDENCE_REVIEW_2026-10-23.md).
37 ilgili test, 166 girdi/7 çıktı hash denetimi geçti. Etiketler boş,
gözlem unknown; nihai birleştirme yok.

### Önceki farklı tarih kontrolü

**23 Ekim farklı tarih kontrolü tamamlandı: altı belirsiz nokta üçer tarihle karşılaştırıldı.**
12 yeni görüntüden 24 küçük TCI/SCL kesiti ve altı karşılaştırma kartı üretildi.
İki noktada alternatiflerin yerel bulut/sirüs sayımı sıfır; dört noktada
işaret sürüyor. Sıfıra inen bir noktada koyu/gölge payı yaklaşık %34 kaldı;
bu nedenle hiçbirine otomatik kalite/örtü/yangın kabulü verilmedi.
[Ölçümler, görseller ve sonraki adım](PREEVENT_DATE_COMPARISON_2026-10-23.md).
65 ilgili test, 143 girdi/45 çıktı hash kontrolü ve 18 görüntüde diskten
yeniden sayım geçti. A/B/C araştırmacı ön notları korunuyor; yeni insan
teyidi yok. Sonraki iş örtü ve olay bağlamını somut kabul/inceleme
protokolünde bir araya getirmek; nihai etiketli birleştirme değildir.

### Önceki ilk görüntü incelemesi

**23 Ekim görüntü kesitleri tamamlandı: 25 nokta artık görsel olarak incelenebilir.**
25 TCI/25 SCL kesiti, 25 karşılaştırma kartı ve A/B/C örnek sayfası hazır.
Yaklaşık alanlarda SCL bulut/sirüs işareti 6/25, bulut gölgesi 4/25 noktada
var; bir örnekte sahne bulutu %0,17 iken yerel SCL oranı %13,10. Otomatik
kalite sınıfları bağımsız doğruluk veya habitat/yangın etiketi sayılmadı.
[A/B/C örnekleri, ölçümler ve beklenen araştırmacı incelemesi](PREEVENT_IMAGE_REVIEW_2026-10-23.md).
51 ilgili test, 110 girdi/77 kesit çıktısı hash kontrolü geçti. Araştırmacı
A belirsiz, B tarım, C orman/çalılık ön notlarını görsel sürümüne bağlı
ayrı kayıtta onayladı; kalan 22 örnekte araştırmacı incelemesi yok.
Sıradaki iş belirsiz örneklerde diğer tarihlerle kontrol.
2024/2025, etiket kabulü, eğitim ve nihai birleştirme kapalı kaldı.

### Önceki görüntü envanteri

**23 Ekim görüntü envanteri tamamlandı: 25/25 noktada tahmin öncesi aday var.**
Aynı eğitim noktalarının önceki 60 gününde 523 nokta–görüntü kaydı /
432 farklı Sentinel-2 kimliği bulundu; her noktada son 30 günde de aday var.
İlk inceleme adaylarının 13/25'inde işlenmiş ürün T sonrasında üretilmiş;
bunlar geçmişte erişilebilir model girdisi olarak kabul edilmedi.
Görüntü pikselleri henüz okunmadı; sahne bulut oranı yerel kalite değildir.
[Sorgu, somut örnekler, kontroller ve sınırlar](PREEVENT_IMAGERY_INVENTORY_2026-10-23.md).
53 ilgili test; 56 girdi/54 çıktı hash kontrolü geçti. Sonraki iş küçük
görüntü pencerelerinde yerel kalite ve görsel örtü incelemesidir.
Etiket/gözlem kabulü ve nihai birleştirme kapalı; yeni bulut işi yok.

### Önceki native piksel kontrolü

**23 Ekim sonraki kontrol tamamlandı: 25 ilk tespit kaynak piksellerine bağlandı.**
18 yerel dosya çiftinde bütün noktaların tekil koordinat/güven sınıfı eşleşmesi
doğrulandı; komşu native merkezlerden yaklaşık alan çıkarılıp 2017 haritasıyla
kesiştirildi. 25 alanın 21'i karışık örtülüdür. Merkezi orman/çalı olmayan
21 noktanın dokuzunda yaklaşık alan içinde orman/çalı kesişimi vardır.
Bir residual bowtie bayrağı ayrı incelemede tutuldu; kayıt silinmedi.
[Somut örnekler, görsel ve yöntem sınırı](NATIVE_COVER_CONTEXT_2026-10-23.md).

Bu, bu 25 noktanın kaynak/konum bağını ilerletir; 2017 haritasının tespit
yılındaki örtüyü temsil ettiğini doğrulamaz. Harita yaşı 10 noktada bir,
dokuz noktada dört, altı noktada altı takvim yılıdır. Sıradaki iş aynı
örneklerde olay/tahmin öncesi tarihli örtü kanıtını araştırmaktır.
47 ilgili test, dört dosyada lint/format, 243 girdi ve üç çıktı hash kontrolü
geçti. Readback SHA-256 `65443618bddc95f01a453f0186473891112d9712b50289e3c4613ac71470568b`.
Etiket ve nihai birleştirme açık değildir; yeni bulut işi başlatılmadı.

### 23 Ekim kapsam kararı ve ilk çevre tanısı

**23 Ekim kapsam kararı: ana araştırma orman ve çalılığı birlikte ele alacak.**
Araştırmacı önerilen yönü açıkça seçti. Tarım/yerleşim kayıtları ayrı
incelemede korunuyor; asgari örtü oranı veya çevre mesafesi seçilmedi ve
otomatik dışlama yapılmadı. Yeni yön kaydı `configs/habitat_scope_direction_v1.json`.
[Karar, komşu örtü incelemesi ve sınırlar](HABITAT_SCOPE_DIRECTION_2026-10-23.md).

Aynı 25 ilk noktanın merkezi orman/çalı olmayan 21'inden, 100/250/500 metre
keşif çevrelerinde sırasıyla 1/8/9'unda referans haritada komşu orman/çalı
merkezleri var. Mesafeler hata sınırı veya kabul kuralı değildir. Tek merkez
sınıfıyla silme ya da komşu ormanla etiket verme yapılmadı. Dokuz yeni vaka
dahil 44 ilgili test, lint/format, dokuz girdi/üç çıktı ve tam CSV geri okuması geçti.
Readback SHA-256 `e73cd495e5d4b575693b0ca0a9490f7f5de64774495960d98757c19d661504f4`.
Sonraki iş kapsam yönünü konum/piksel desteği ve olay kanıtıyla gerekçeli
habitat protokolüne dönüştürmek. Gözlem unknown; gerçek etiket ve birleştirme yok.

### 23 Ekim örtü bağlamı incelemesi

**23 Ekim: 21 eşleşen adayın örtü ve mevcut olay bağlamı incelendi.**
Dokuz senaryodan çıkarılan 25 farklı ilk tespit merkezi, yerel 2017 haritasında
11 tarım, altı yerleşim, üç orman, bir çalı, üç otsu ve bir otsu sulak alan
sınıfına düşüyor. Bu, yangın türü doğrulaması değildir; kaynak konum ve
harita belirsizliği nedeniyle otomatik silme/etiket yapılmadı.
[Yöntem, somut örnekler ve açık kapsam kararı](CANDIDATE_COVER_CONTEXT_2026-10-23.md).

Korunan 12 kurumsal bağlamın başlangıç tarihleriyle eşleşme yok. Üç il/tarih
birleşimindeki altı sınırlı web sorgusu yeni kesin olay eşleşmesi sağlamadı;
bu sistematik arama veya yangın yokluğu kanıtı değildir. Ana kapsam için
orman+çalılık önerisi ve alternatifler araştırmacıya sunuldu; yanıt bekleniyor.
Yedi yeni vaka dahil 35 ilgili test, lint/format, 24 girdi/dört çıktı ve tam
CSV/piksel geri okuması geçti. Readback SHA-256
`58363f7e1640af945195ecf9d13144a5ec4951fb259a30816274c12956710de8`.
Kaynaklar ve etiket kapıları korundu; yeni büyük kuyruk/nihai birleştirme yok.

### 22 Ekim olay–gözlem eşleştirmesi

**22 Ekim sonraki adım tamamlandı: olay adayları ayrıntılı gözlem pilotuyla
eşleştirildi.** 156 amaçlı pilot biriminin 21'i ilk-gün adayına bağlandı:
15 ayarlar arasında eşit, altısı duyarlı. Adaya bağlanmayan 135 birimin
39'unda yüklü kesin pencere içinde termal merkez var; ilk aday yokluğu
yangın/termal yokluğu sayılmadı. Diğer 96 birim de negatif kabul edilmedi.

7.610 adayın 7.589'u bu ayrıntılı pilot dışında; bu, ham uydu verisi eksikliği
değildir. Pilot dışı gözlem alanları eksik korundu. Eşleşen 21 birimde günlük/
12 saat tekrar/dört dilim %95 tanılarını sırasıyla 20/18/1 birim geçiyor;
hiçbiri kabul kuralı olarak seçilmedi. [Eşleştirme, somut örnek ve sınır](EVENT_OBSERVATION_LINK_2026-10-22.md).
15 yeni vaka dahil 43 ilgili test, lint/format, tam CSV geri okuması ve
18 girdi/beş çıktı kapanışı geçti. Readback SHA-256
`9b4be7d301436840819d3a9d90ece3a5ede5f6bd257c364ef7d5cc9cc08cf6bf`.
Sonraki sınırlı iş 21 eşleşen örneğin olay/örtü ve açık referans incelemesi;
yeni büyük gözlem kuyruğu başlatılmadı. Etiketler ve nihai birleştirme kapalı.

### 22 Ekim tam katalog duyarlılığı

**22 Ekim: tam eğitim kataloğunun ilk-gün aday duyarlılığı çıkarıldı.**
OGM üniversite talebi araştırmacının şimdiki planında yok; kanal zorunlu
ilerleme koşulu yapılmadan mevcut kanıtlarla devam ediliyor. Bu, bilimsel
hedef veya etiket kabulü değişikliği değildir.

Dokuz katalogda 7.610 farklı aday hücre-gün bulundu: 5.214'ünde aday varlığı,
ilk zaman ve üyelik eşit; 977'sinde aday var ama zaman/üyelik farklı;
1.419'unda aday varlığı ayara bağlı. Bunlar bağımsız yangın sayısı değildir.
Eşit grupta 311 katalog işaretli vaka var; işaretsiz 4.903 aday da doğrudan
etiket sayılmaz. Bütün gruplar hedefleri boş korunuyor, ayar seçilmedi.
[Tam kapsam, somut örnekler ve sınırlar](EVENT_SENSITIVITY_2026-10-22.md).

13 yeni vaka dahil 41 ilgili test, lint/format, 17 girdi/altı çıktı kapanışı
ve ayrı CSV içerik hesabı geçti. Ana readback SHA-256
`40818450ec28a2597eca1155bb6bb5896ce41fc65ec5fad2db6f1314d7229a86`.
Sonraki sınırlı iş adayların mevcut gözlem pilotuyla kesişimi ve açık
referansların kanıt yeterliliğidir. Gözlem unknown; pozitif/negatif izinleri
kapalı. 2024/2025, yeni bulut işi ve nihai birleştirme açılmadı.

### 21 Ekim kaynak teslim karşılaştırması

**21 Ekim yeni teslim karşılaştırması tamamlandı: eski ve yeni FIRMS eğitim
kayıtları aynı; yalnız sıraları farklı.** Araştırmacının aktardığı ZIP'lerde
S-NPP 230.286, NOAA-20 232.892 Türkiye tespiti karşılaştırıldı; toplam
463.178 kayıtta ekleme/silme, Type/güven/zaman/konum veya diğer alan değişimi yok.
İki ayrı hesap yöntemi aynı sonucu verdi. Bu fark denetimi nedeniyle büyük
uydu kuyruğunu yeniden çalıştırma gereksinimi bulunmadı. 14 davranış testi,
lint/format ve sekiz girdi/üç çıktı kapanışı geçti; etiket kabulü değildir.
[Sonuç, kapsam ve kanıt](research/FIRMS_REFRESH_COMPARISON_2026-10-21.md).
Readback SHA-256 `7809413ec37b9a104b6cea36f060f0895e4d6908260a0cdd576ae1e4fa6fc5a7`.
Aylık VV alanı olmadığı için doğrudan v4 metadata teyidi açık; eski üretim
ve ham dosyalar korundu. OGM olay verisi/gözlem protokolü ve nihai etiket
kabulleri hâlâ açık. Aşağıdaki yanıt incelemesi günün önceki aşamasıdır.

**NASA/FIRMS teknik yanıtı paylaşıldı: CSV version=2'nin Collection 2 olduğu
teyit edildi; yerel teslimlerin aylık üretim sürümü henüz doğrulanmadı.**
Kaynak araştırmacının ekran görüntüsüdür. Destek ekibi yanıt anındaki VIIRS
verisini v4, MODIS'i v3 olarak bildiriyor; indirme zamanımızı bilmediği için
önceki dosyalarımızı teyit edemediğini belirtiyor. Ticket durumunun çözülmüş
olması veri/etiket kabulü değildir. [Yanıt, kamu kaynağı kontrolü ve sonraki plan](research/NASA_FIRMS_REPLY_2026-10-21.md).

İki yerel arşivin byte hash'leri eski denetimlerle eşleşti; başlıklarda aylık
üretim sürümü alanı yok. Veriler yeniden analiz edilmedi. Önerilen sonraki
adım, yeni standart FIRMS eğitim CSV teslimiyle sınırlı üyelik/Type/güven/
zaman/konum karşılaştırmasıdır; henüz yeni indirme veya VM işi başlatılmadı.
Salt okunur readback SHA-256
`fda123c71c1e80a0861ba6340cde72f72617518100031e4376e4a8652c0629b1`.
Kaynak Type üretiminin yerel dosyalara bağlanması, bağımsız olay ve gözlem
kabulleri açık. `daily_observation_status=unknown`, etiket izinleri kapalı.

### 19 Ekim CİMER yanıtı

**CİMER yanıtı paylaşıldı; ayrıntılı olay verisi için üniversite üzerinden
resmî yazı yolu belirtildi.** Kaynak, araştırmacının 19 Ekim'de paylaştığı
ekran görüntüsüdür; portal/e-posta kimliği bağımsız doğrulanmadı. Yanıt
olay dosyası veya konum/zaman/kapsam açıklaması içermiyor; etiket kabulü yok.
Dört il talebi için yanıtta belirtilen Orman Yangınlarıyla Mücadele Dairesi
Başkanlığına üniversite üzerinden başvuru öneriliyor. Araştırmacının sıradaki
idari işi, danışmanına/bölümüne yanıtı ileterek uygun yazışma/imza sürecini
öğrenmek. [Yanıt değerlendirmesi ve iletilebilecek açıklama](research/OGM_UNIVERSITY_ROUTE_2026-10-19.md).
Yeni yazı gönderilmedi; veri paylaşımı garanti değil. NASA/FIRMS yanıtı
hakkında yeni bilgi paylaşılmadı. Kişisel bilgiler ve başvuru numarası kayda alınmadı.

### 17 Ekim hazırlık kapanışı

**Kurum yanıtları öncesindeki üç sınırlı hazırlık tamamlandı; mevcut kanıtla
bekleme noktasına gelindi.** [Hazırlık, karar matrisi ve sınırlar](RESPONSE_WAITING_PREPARATION_2026-10-17.md).
Bu, etiketli eğitim veri setinin veya bütün araştırmanın tamamlanması değildir.

- Özellik içerikleri 17 Ekim'de yeniden okundu: 72 ay/2.191 gün/6.351.709 aday
  satır, 4.382 günlük CSV/9.667.531.505 bayt ve 5.198 kaynak/yöntem kimliği.
  Anahtar/şema, kayıtlı eksiklikler, statik değerler ve geçmiş edinim pencereleri
  geçti. Yayın erişilebilirliği bilinmiyor; gerçek zamanlı kullanım kabulü yok.
- Yeni ortak eksiklik hesabında 5.527.421 adayın 27 özelliği dolu, 824.288 adayda
  en az bir özellik eksik. Habitat/gözlem/etiket kabulü uygulanmadı; bunlar
  kullanılabilir eğitim örneği veya yangın sayısı değildir. NaN'lar korundu.
- NASA/OGM yanıtlarının dokuz konuya etkisi, kapsam sınırları ve somut insan
  incelemesi mevcut raporlara bağlandı. Yeni yanıt veya özel posta kutusu okunmadı;
  yanıtların etkileyebileceği yöntem kararları verilmedi.
- Beş manifestin güncel byte/ortak protokol/tarih denetimi ve kapalı üretim ön
  kontrolü hazır. Gerçek etiket üreticisi ve son yazıcı kabul edilmiş hedef
  sözleşmesi sonrasında uygulanacak. Makul görünen JSON dahi bugünkü kapalı
  etiket sürümünü açamaz; gerçek onay makbuzu ve birleştirme üretilmedi.

26 yeni vaka dahil **154 ilgili test** ve yedi Python dosyasında lint/format
geçti; bütün depo testleri veya bağımsız olay doğrulaması değildir.
Birleşik kapanış 39 doğrudan girdi/üç çıktı kimliğiyle geri kontrol edildi.
Çıktı `outputs/reports/dataset/waiting_preparation_v1/20261017T012335Z_0ef60e03/`;
readback SHA-256 `a6e3e123319346a2a4ccbb6dd187be8f131f2df796413204afd270ec97e93d82`.

Sonraki iş, araştırmacının paylaşacağı yanıtı kaynak/zaman/konum/kapsam/kullanım
koşullarıyla incelemek ve kanıtla desteklenen seçenekleri araştırmacıya sunmaktır.
Sırf bekleme süresini doldurmak için yeni veri kuyruğu/tanı/model hazırlığı
başlatılmayacak. Yeni hata veya somut kabul eksikliği ayrı değerlendirilir.
`daily_observation_status=unknown`, `negative_label_permitted=false` korunur;
2025 kapalıdır. Nihai beş parça kontrolü ve açık birleştirme onayı henüz yoktur.

### 16 Ekim ve önceki hazırlık kayıtları

[Başlangıç/devam/birleşme geçmişi tanısı tamamlandı](EVENT_LINEAGE_2026-10-16.md):
181 senaryoya özgü bileşenin 11'inde birden fazla başlangıç adayı sonradan
birleşiyor. 904 başlangıç kaydı, 128 birleşme ve 723 bileşen azaltımı
ayrı tutuldu; bunlar bağımsız yangın sayısı değildir. 1.032 geçmiş durumu
ve 38.639 tespit-durum bağı geri kontrol edildi. Üç farklı örnek tespiti,
iki hücre-günde toplam 18 tespit×senaryo satırında çok başlangıçlı geçmiş
taşıyor; 171 örnek×ayar aday eşleşmesi değişmedi. 12 girdi/sekiz çıktı,
15 yeni vaka dahil 110 ilgili test ve lint/format geçti. Bu tanı aynı
grafiğin geçmişidir; fiziksel bölünme/FEDS uygulaması veya etiket kabulü
değildir. Öncelik iki somut örneğin uygun dış olay kanıtıyla incelenmesidir.

[Gruplama yöntemi ve gün sonrası bağlam tanısı tamamlandı](EVENT_GROUPING_CONTEXT_2026-10-16.md):
19 amaçlı duyarlı örneğin 171 örnek×ayar karşılaştırmasında, hedef gün
sonrasındaki tespitler çıkarıldığında ilk zaman/hücre veya aday varlığı
değişmedi. 181 bağlamın 174'ü doğrulanan yollarla, şüpheli yedisi tam
kesilmiş grafikle kontrol edildi; bu sonuç tüm katalog için güvence veya
eşik kabulü değildir. FEDS/Mesogeos/Cardíl yöntemlerinin ilgili birincil
metinleri ve aktarım sınırları kaydedildi. 16 girdi/beş çıktı kapanışı,
8 yeni vaka dahil 95 ilgili test ve lint/format geçti. Sıradaki hazırlık
başlangıç/devam/birleşme izini ayrı karşılaştırmaktır; gruplama eşiği,
bağımsız olay kimliği ve gözlem/negatif kabulü açık kalır.

[İlk hücre karar seçenekleri somut örneklerle hazır](EVENT_FIRST_CELL_OPTIONS_2026-10-16.md):
19 duyarlı birim/dokuz senaryoda 181 bileşen bağlamının üye/ilk hücre
kaydı tekrar kontrol edildi. Beş birim çok ilk hücreli bağlama dokunuyor;
yalnız tek ilk hücreli adayları kullanma yönü, dört birimde toplam 27
birim×senaryo aday eşleşmesini kaybettiriyor. Öneri bütün kayıtlı ilk
hücreleri ortak aday kimliğiyle korumak; araştırmacı **A yönünü seçti**.
Sürümlü aday kuralı 181 bağlamı ortak kimlikleri korunan 232 hücre-adayı
satırına açtı; bunlar fiziksel olay veya etiket sayısı değildir.
13 girdi/beş çıktı kapanışı, CSV/JSON geri okuması, 18 yeni vaka dahil
67 ilgili test ve lint/format geçti. Eski grafik kenarları yeniden
kurulmadı. Gruplama eşiği, fiziksel olay kimliği ve etiket kabulü açık;
gerçek eğitim ve nihai birleştirme yapılmadı.

[Güncel hazırlık envanteri tamamlandı](PREPARATION_INVENTORY_2026-10-16.md):
72 aylık aday takvim mevcut; 4.382 günlük feature/provenance dosyasının
varlığı/boyutu manifestlerle eşleşti. 27 sütunun manifest eksik sayıları
eski kalite profiliyle uzlaştı; büyük günlük içerikler yeniden hash'lenmedi.
303 metadata/kanıt dosyası ve beş çıktı kapanışı, betikte lint/format ve
28 ilgili kabul kapısı testi geçti. 400 inceleme hedefi boş; nihai hedef
parçası yok. 15 açık iş bağımlılıklarla listelendi, bitiş yüzdesi atanmadı.
Kurum yanıtı tek başına bilimsel kabul değil; mevcut protokol ve gerçek
etiket/son kontrol/onay kapıları açık. Sonraki öncelik olay/ilk hücre
seçeneklerini mevcut somut vakalar üzerinden karara hazırlamaktır.

[Hata analizi rapor şeması hazırlandı](SUBGROUP_REPORT_2026-10-16.md):
il/mevsim/nominal destek ve il×mevsimde 28 satırlı rapor; boş gruplar,
bilinmeyen hedefler ve eksik tahminler açık sayılıyor. Gerçek 156 amaçlı
birimin tamamı etiketsiz kaldı: nominal destek 7 birimde sıfır, 149'unda
pozitif; gerçek başarı skoru sıfır. Ayrı sekiz sentetik birimde hesap ve
eksik grup korumaları sınandı. 35 yeni vaka dahil 253 ilgili test, üç
dosyada lint/format ve 63 girdi/dört çıktı kapanışı geçti. Olay sayısı ve
güven aralıkları hesaplanmadı; gerçek eğitim/etiket ve nihai birleştirme yok.
Açık veri kabul bağımlılıkları yukarıdaki güncel envanterde ayrıldı.

[Sınıf ağırlığı ve kalibrasyon karşılaştırma taslağı hazır](IMBALANCE_CALIBRATION_PLAN_2026-10-16.md):
iki ağırlık × üç çıktı yöntemi için altı aday kol yazıldı; gerçek deney
çalıştırılmadı. Araştırmacı 2023 kalibrasyon/2024 karşılaştırma yönünü
hazırlamayı seçti; etiket/olay desteği uygunluğu açık. Gerçek sınıf oranı/kalibrasyon
yöntemi seçilmedi. Altı sentetik ağırlık hesabı ve beş hatalı rol senaryosu
kontrol edildi; mevcut 193 ilgili test yeniden geçti. Yeni betikte lint/
format ve 52 girdi/beş çıktı kapanışı geçti. Gerçek eğitim/kalibrasyon,
etiket, 2024/2025 veri erişimi ve nihai birleştirme yok. Hata analizi
rapor şeması yukarıdaki sonraki hazırlıkta sınandı.

[Deney hazırlık kaydı eklendi](EXPERIMENT_RECORD_2026-10-16.md):
dosya/kod/ayar hash'leri, kapalı etiket protokolü ve ayrı sentetik fold
kayıtları aynı kimliğe bağlanıyor. Mevcut hazırlık ve dört oyuncak ayrım
iki ayrı kayıtta saklandı; diske yazma/geri okuma ve oynanmış izin alanının
reddi geçti. 35 yeni vaka dahil 193 ilgili test, üç dosyada lint/format ve
44 girdi/dört çıktı kapanışı başarılı. Gerçek model/ayar/etiket/onay alanları
beklemede; gerçek eğitim ve nihai birleştirme yok. Sınıf ağırlıkları ve
kalibrasyon veri rollerinin karşılaştırma taslağı yukarıdaki hazırlıkta yazıldı.

[Fold eğitiminden öğrenilen ön işleme hazırlandı](FOLD_PREPROCESSING_2026-10-16.md):
medyan doldurma ve isteğe bağlı ölçekleme yalnız ayrımın eğitim kısmından
öğreniliyor; tamamen boş sütun için durdur/çıkar açık seçimi gerekiyor.
45 yeni vaka dahil 158 ilgili test ve üç dosyada lint/format geçti.
40 sentetik örnek bağımsız NumPy hesabıyla 1e-12 toleransta uzlaştı;
33 girdi/dört çıktı kapanışı korundu. Gerçek özelliklere fit/dönüşüm,
etiket veya model kabulü yok; gerçek ön işleme politikaları seçilmedi.
2024/2025 ve nihai birleştirme kapısı kapalı. Ön işleme/fold anahtarları ve
kabul koşulları yukarıdaki sonraki hazırlık kaydında ayrıca bağlandı.

[Değerlendirme çekirdeği hazırlandı](EVALUATION_CORE_2026-10-16.md):
araştırmacının 16 Ekim kararıyla AP ana, trapez PR-AUC yardımcı ölçüttür.
Hesaplar, aynı anahtar/hedefli karşılaştırma, eğitim içi zaman/olay/blok
ayrımı ve günlük belirsiz uyarı muhasebesi hazır. 67 yeni vaka dahil 113
ilgili test, beş Python dosyasında lint/format ve 55 sentetik örnekte
scikit-learn karşılaştırması geçti. 17 girdi/dokuz çıktı kapanışı korundu.
Gerçek pilotun 156 boş hedefini skorlama reddedildi; gerçek skor/model yok.
2024/2025 kapalı, etiket ve nihai birleştirme kapıları değişmedi. Gerçek
K/embargo/blok/olay politikası seçilmedi. Ön işlemenin eğitimden öğrenilmesi
yukarıdaki sonraki hazırlıkta sentetik olarak sınandı; gerçek fit yapılmadı.

[Kurumsal olay verisi alım kontrolü hazır](REFERENCE_INTAKE_2026-10-15.md):
19 alanlı normalleştirilmiş şemada kimlik tekrarları, tarih/UTC, CRS/konum,
belge hash'i ve kaynak/kullanım incelemesi kontrol ediliyor. Yeni katman
sağlayıcı alanlarını otomatik eşlemez veya hedef atamaz. Gerçek 12 kamu
bağlam kaydının tamamı beklemede kaldı; boş olay şablonu sıfır etiket verdi.
25 girdi/beş çıktı kapanışı, 40 yeni vaka dahil 85 ilgili test ve üç dosyada
lint/format geçti. Kurumsal yanıt bekleniyor; yeni ağ/bulut işi yok.

15 Ekim gece güncellemesi: araştırmacı CİMER başvurusunu tamamladığını
bildirdi; teknik yanıt bekleniyor. Kaynak kullanıcı bildirimi, başvuru
makbuzu bağımsız okunmadı; kişisel bilgi/başvuru numarası toplanmadı.
Bu bildirim veri paylaşımı veya etiket kabulü değildir; yanıt tarihi bilinmiyor.

[Gözlem koşullarının alt grup etkisi incelendi](PROTOCOL_SELECTION_REVIEW_2026-10-15.md):
aynı 156 amaçlı birimde beş açıklayıcı alan kesimi, il/mevsim/örtü/yıl ve
termal grup paydalarıyla karşılaştırıldı. %95 kesiminde dört zaman dilimi
koşulunu geçen 14 birimin 13'ü yazdadır; bütün döneme genellenmez.
780 birim/kesim, 420 grup/koşul ve 420 eşlenik karşılaştırma satırı hazır;
önceki yayımlanmış sayılar birebir uzlaştı. 11 girdi/beş çıktı kapanışı,
25 yeni vaka dahil 53 ilgili test ve üç dosyada lint/format geçti.
Yeni etiket kuralı seçilmedi; unknown/negative=false ve boş hedefler korundu.
Aşağıdaki hazırlık kayıtları kendi aşamalarındaki durumu yansıtır.

[Bağımsız referans erişimi ve veri alım hazırlığı tamamlandı](INDEPENDENT_REFERENCE_PLAN_2026-10-15.md):
OGM Muğla 2023 raporu ve EFFIS erişim/şema kaynakları gerçekten alındı.
11 büyük yangın satırı + bir anlatım, 12 bağlam kaydı olarak kontrol edildi;
koordinat/zaman/köken eksikleri nedeniyle kesin hücre-gün etiketine uygun değiller.
Bu başlangıç tarihleri sabit pilotun 12 hedef gününe denk gelmiyor;
eşleşme yokluğu negatif kanıt sayılmadı. Olay/kapsam şablonları ve
gönderilmemiş anonim veri talebi hazır. 15 girdi/altı çıktı kapanışı,
17 yeni vaka dahil 45 ilgili test ve dört dosyada lint/format geçti.
Yeni etiket veya bulut işi yok. Araştırmacı kurumsal veri talebi yolunu da
kullanmayı seçti; taslağı kendisi gönderecek. OGM'nin e-Devlet sayfasından
CİMER kanalı doğrulandı; [gönderim rehberi](research/OGM_SUBMISSION_GUIDE_2026-10-15.md)
hazır. Başvuru gönderildiğine ilişkin bildirim henüz yok.
Yalnız beş kişisel/üniversite alanı doldurulacak bir sayfalık Word kopyası
da hazırlandı ve sayfanın tamamı görsel olarak kontrol edildi; Git dışında.

[Gözlem protokolünün saat/kalite kanıtı hazır](OBSERVATION_PROTOCOL_EVIDENCE_2026-10-15.md):
Aynı 156 birimde 624 adet altı saatlik dilim ve 747 birim/yörünge tanığı
üretildi. Hücrenin herhangi bir kısmındaki nominal kara tarama zarfları
arasındaki en uzun boşluğun medyanı 11,50 saat; her noktanın kesin
gözlemsiz süresi değildir.
Kesin hedef penceresinde 60/96 termal tanı ayrımı korundu; etiket kabulü değil.
Günlük/12 saat tekrar/dört dilim alan kesimleri farklı kapsamlar veriyor;
yeni eşik seçilmedi. Beş örneğin saat grafiği ve 562 girdi kapanışı hazır.
11 yeni vaka dahil 53 ilgili test, üç dosyada lint/format geçti.
Yeni ağ/bulut işi yok; unknown/negative=false ve boş hedefler korunur.
Sıradaki araştırma hazırlığı, aday protokollerin bağımsız referansla nasıl
sınanacağını belirlemektir; yöntem kararı gerektiğinde kullanıcıya sunulacak.

[Sabit gözlem yöntem pilotu tamamlandı ve yerelde geri kontrol edildi](OBSERVATION_PILOT_RESULTS_2026-10-15.md):
12 eğitim günündeki 156 amaçlı hücre-gün için gerekli **98/98 çift** ve
196 ham dosya tamamlandı. Tam boyut/hash/checksum ve 98 çiftin çıktı
makbuzları tekrar geçti; 1.531 girdi kapanışı korundu. Saklanmış tarama
geometrilerinden tekrar üretilen özet aynı CSV hash'ini verdi. Bu pilotta
7 birimde nominal kara desteği, 17 birimde 12 saat ayrımlı tekrar alanı
sıfırdır; kaynak tamamlığı günlük gözlem/negatif etiket kabulü değildir.
Beş somut inceleme örneği, tanısal alan kesimleri ve grafik hazır.
12 yeni vaka dahil 59 ilgili test; iki yeni dosyada lint/format geçti.
Denetim yeni ağ/bulut işi başlatmadı; hedefler boş ve nihai birleştirme
kapısı kapalı. Sıradaki iş gözlem protokolünün kanıt/sınırlama incelemesidir.
Aşağıdaki kayıtlar önceki aşamalarda bilinen durumu korur.

[Gerçek pilot aktarım kesintisi ve korunan devam noktası](OBSERVATION_PILOT_QUEUE_2026-10-15.md#gerçek-aktarım-kesintisi-ve-korunan-devam-noktası):
15 Ekim özel girişli çalışmada gerekli 98 çiftin 86'sı tamamlandı;
sonraki konum dosyası HTTP 200 sonrası ConnectionError ile kesildi.
Yerel ağ/uzak sunucu ayrımı kesinleşmedi. 86 çiftin 172 ham kaynağı
(15.782.215.707 bayt) boyut/hash ve varsa sağlayıcı checksum'u ile
yeniden doğrulandı. 40.894.464 baytlık yarım dosya silinmeden, aynı
hash ile ayrı teşhis dizinine taşındı. Plan ve bilimsel kod değişmedi;
kalan 12 çift için aynı kuyruğun özel girişli devamı gerekiyor.
Gerçek kimliksiz devam kontrolü 86 çifti yeniden kullanarak hatasız
tamamlandı; ağ baytı sıfır, 12 eksik çift. Aktarım şu anda çalışmıyor.
Etiket/model/nihai birleştirme kabulü yapılmadı. Aşağıdaki kayıtlar
önceki aşamalarda bilinen durumu korur.

[Otomatik yerel pilot kuyruğu ve zamanla aktarım azaltma hazır](OBSERVATION_PILOT_QUEUE_2026-10-15.md):
İlk kaynak sekiz seçilmiş hücrede 1.624 tarama/geometri satırında doğrulandı;
checkpoint'ten tekrar aynı rapor/CSV hash'i üretildi. 292 çiftin tam native
zaman tanığı kontrol edildi: 194 çift bütünüyle pencere dışında, 98 çift
ham geometri için gerekli. Kayıtlı yük 53,52 GB'tan 18,00 GB'a iner
(%66,37 bayt azalması; hız ölçümü değil). Aynı 12 gün/156 birim korunur.
V2'nin 156 bağlı girdisi ve kimliksiz gerçek çalışması geçti; gerekli
98 çift için yeni özel giriş bekleniyor, aktarım çalışmıyor. 36 yeni vaka
dahil 197 ilgili test ve on dosyada lint/format geçti. Bulut işi, ham
silme, etiket/model veya nihai birleştirme yapılmadı.

[İlk yeni çiftin mekânsal/zaman tanısı tamamlandı](OBSERVATION_CORE_SPATIAL_2026-10-15.md):
14 Şubat 2018'de tek altı dakikalık SNPP geçişinde 335.099 AOI merkezi,
203 tarama ve 4.066 tarama/hücre satırı uzlaştırıldı; 2.899 hücre korundu.
61 seyrek termal kaydın tamamı native yönelim kontrolünde eşleşti;
bağımsız yangın sayısı değildir. Yaklaşık alan, CSV/GPKG ve 132 giriş/
11 çıktı kapanışı geçti. Dokuz yeni vaka dahil 73 ilgili test, üç dosyada
lint/format geçti. Çevrimdışı alt süreç 113,266 saniye sürdü; geniş pilot
süre tahmini değildir. Açıklamalı üç panelli görsel hazır. Yeni ağ/bulut
işi yok; geniş pilot, güvenilir negatif ve etiket/model kabulü açık.

[İlk çiftin gerçek otomatik aktarımı ve yerel geri kontrolü geçti](OBSERVATION_CORE_CDN_2026-10-15.md#ilk-gerçek-otomatik-aktarımın-yerel-kabulü):
SNPP:2018045.0000 için iki dosyada toplam 191.244.528 yeni ağ baytı
kaydedildi; önbellek kullanımı yok. Tam boyut/tarihsel SHA ve konum
sağlayıcı checksum'u yeniden doğrulandı. Gerçek girdi bağı, zaman/CMR,
6.496×6.400 boyut/tür ve SNPP:32640 yörünge kontrolü tekrar geçti.
Makbuz/plan kapanışı, 117 plan girdisi ve 22 donmuş üretim girdisi korundu.
Bu sonuç tek çiftin erişim ve native başlık kabulüdür. Mekânsal dizi
değerlerinin denetimi ve geniş pilot açık; etiket/model kabulü yok.
Aşağıdaki kayıtlar önceki aşamalarda bilinen durumu korur.

[Ek sağlayıcı alanı reddi doğrulandı; sorgu uyumluluğu hazır](OBSERVATION_CORE_CDN_2026-10-15.md#ek-sağlayıcı-alanlarının-gerçek-reddi-ve-düzeltme):
Son canned isteğinde tekil/dolu değerler geçti; sabit ad listesi
cdn_query_fields ile durdurdu. Ek alan adı/değeri kayıtlı değil. AWS'nin
belgelenmiş ek sorgu sözleşmesine uygun opak/değiştirilmeden korunan
alanlar; biçim/boyut, ayrılmış imza ve sürüm/kısım seçicisi kontrolleri
eklendi. 13 yeni vaka dahil 203 ilgili test, dört dosyada lint/format ve
yeni 117 giriş/iki çıktı/22 donmuş girdi planı geçti. Eski çift korunuyor;
aynı tek çiftin yeni gerçek aktarımı ve etiket/model kabulü henüz yok.

[Son tekrar imza parametresinde durdu; çift CDN imza desteği hazır](OBSERVATION_CORE_CDN_2026-10-15.md#sonraki-gerçek-hata-ve-iki-cdn-imza-biçimi):
Gerçek yangın isteği 303/CloudFront sonrası `cloudfront_parameters` ile
durdu; yeni ham dosya yok. İlk destek canned biçimiyle sınırlıydı;
belgelenmiş SigV4 taşıyan CDN biçimi de ayrı guard'larla eklendi.
Hangi eski alt koşulun durdurduğu kesinleştirilmedi; yeni kod alan/değer
göstermeden biçim/izin listesi/tekillik tanısı ve ayrı hata kodları verir.
11 ek vaka dahil 190 ilgili test; son mesaj değişikliğinden sonra 75
etkilenen test ve beş dosyada lint/format geçti. Yeni 117 giriş/iki çıktı/
22 donmuş girdi planı hazır; aynı tek çiftin gerçek aktarımı bekleniyor.

[Gerçek başlık teşhisi alındı; CloudFront uyumluluğu hazır](OBSERVATION_CORE_CDN_2026-10-15.md):
İki kaynak 303/sorgulu aynı dosya adıyla farklı hedef verdi; otomatik
indirme kabulü yok. Tarayıcı konum dosyasının kaynak metadatası CloudFront
rota/tam CMR bucket-key biçimini doğruladı. Yalnız aynı nesneye tek,
kimliksiz S3/CloudFront adımı eklendi; boyut/SHA/checksum kapıları korundu.
11 yeni vaka dahil 179 ilgili test ve beş dosyada lint/format geçti.
117 giriş/iki çıktı, 22 donmuş girdi ve eski iki ham dosya doğrulandı.
Yeni planın cache'i boş; özel girişle aynı tek çiftin gerçek aktarımı
bekleniyor. Eski dosyalar korunuyor; etiket/model/bulut işi yok.

[Kota kesintisi sonrası devam kontrolü ve ayrı erişim teşhisi hazır](OBSERVATION_CORE_ACCESS_PROBE_2026-10-15.md):
Önceki tek çift kontrolü yarım kalmamış; makbuz, 117 plan girdisi,
22 donmuş girdi ve iki ham dosyanın 191.244.528 baytı yeniden doğrulandı.
Normal komutun cache üzerinden geçmesi uzak erişim kanıtı olmayacağı için
ilk çiftin yalnız iki HTTP başlığını sorgulayan, gövde/yönlendirme
okumayan, 120 saniye sınırında ayrı özel giriş teşhisi hazırlandı.
Dokuz yeni test dahil 168 ilgili test ve iki dosyada lint/format geçti;
Requests'in gizli yönlendirme gövdesi okuması da özel oturumda engellendi.
Gerçek girişli sonuç bekleniyor; otomatik erişim çözülmüş sayılmadı.

[İlk yeni çiftin bayt/native başlık kontrolü geçti](OBSERVATION_CORE_DIAGNOSTICS_2026-10-15.md#ilk-yeni-çiftin-çevrimdışı-bayt-ve-native-başlık-kontrolü):
Tarayıcıdan alınan `SNPP:2018045.0000` çiftinin toplam 191.244.528 baytı,
tarihsel SHA'ları ve konum dosyasının sağlayıcı checksum'u doğrulandı.
Gerçek girdi bağı, zaman/CMR, 6.496×6.400 boyut, fire/QA türü ve konum
yörünge kimliği SNPP:32640 kontrolü geçti. 117 plan girdisi korundu;
makbuz geri okundu. Bu çevrimdışı tek çift kontrolüdür; otomatik indirme
sorunu ve 156 hücre-günlük mekânsal pilot açık. Etiket/model kabulü yok.

[Tarayıcıdan alınan ilk yangın dosyasının baytları doğrulandı](OBSERVATION_CORE_DIAGNOSTICS_2026-10-15.md#tarayıcıdan-alınan-ilk-yangın-dosyasının-bayt-doğrulaması):
`SNPP:2018045.0000` yangın dosyası tam ad/1.087.180 bayt/tarihsel SHA ile
eşleşti ve aslı korunarak plan önbelleğine doğrulanmış kopyası alındı.
Giriş kapanışı, tek yazıcı ve disk/önbellek koşulları korundu. 190.157.348
baytlık eş konum dosyası ve native çift kontrolü bekleniyor. Otomatik
indirme yönlendirmesi çözülmüş sayılmadı; etiket/model kabulü yok.

[Son gerçek denemede S3 dışı 303 hedefi](OBSERVATION_CORE_DIAGNOSTICS_2026-10-15.md#sonraki-gerçek-deneme-s3-dışı-303-hedefi):
Giriş/token aşaması geçildi; ilk yangın dosyası `signed_endpoint_or_key`
kontrolünde durdu. Güvenli kayıt 303/other ve eksik S3 imza alanları gösteriyor;
hedef izlenmedi, ham önbellek boş. Ayrı anonim başlık kontrolü 302/giriş
verdi; giriş yapılmış hedefin nedenini açıklamaz. Kullanıcıdan tam NASA
dosya bağlantısında tarayıcı sonucu isteniyor. Kod/plan ve bilimsel kabul
koşulları değişmedi; yeni indirme başarısı veya test iddiası yok.

[İki tekrarın ValueError kaydı ve güvenli teşhis sürümü hazır](OBSERVATION_CORE_DIAGNOSTICS_2026-10-15.md):
Son iki gerçek deneme veri aktarımında ValueError ile durdu; önbellek boş.
Önceki hata kaydı guard'ı tutmadığından kesin neden bilinmiyor. Sabit izin
listeli kontrol kodları ve gizli değer içermeyen yapısal tanılar eklendi.
Bağımsız testte URI normalizasyonunun metin eşitliğinde yanlış redde yol
açabildiği saptanıp düzeltildi; gerçek hataların nedeni ilan edilmedi.
Yedi yeni test dahil 44 aktarım/159 ilgili test, dört dosyada lint/format,
117 giriş/iki çıktı ve 22 donmuş girdi kapanışı geçti. `--latest-plan` ile
kısa özel giriş komutu hazır; gerçek yeni sonucun doğrulanması bekleniyor.
Tek çift ve disk/süre/SHA/etiket sınırları korunur.

[İlk tek çift denemesinin HTTP 303 nedeni ve düzeltmesi hazır](OBSERVATION_CORE_REDIRECT_FIX_2026-10-15.md):
Yerel güvenli hata raporu veri yanıtında 303 gösterdi; ilgili ham önbellekte
dosya yok. İlk kod bütün yönlendirmeleri fazla katı reddediyordu. Yeni sürüm
yalnız CMR'deki aynı S3 nesnesine tek yönlendirmeyi, Earthdata tokenı/çerezi
taşımayan ayrı oturumla kabul eder. Gerçek ilk 303 hedefi saklanmadığından
kesin S3 hedefi iddiası yok; yeni istekte hedef doğrulanacak. 15 yeni vaka
dahil 37 aktarım/152 ilgili test, dört dosyada lint/format, 117 giriş/iki
çıktı ve 22 donmuş girdi kapanışı geçti. Yeni plan/özel giriş komutu raporda;
gerçek yeniden deneme henüz yapılmadı. Tek çift, 191,24 MB, 900 saniye ve
disk korumaları değişmedi. Model/etiket/bulut/holdout işi yok.

[Sınırlı ham kaynak denemesi hazır; özel Earthdata girişi bekliyor](OBSERVATION_CORE_TRANSFER_2026-10-15.md):
584 dosya/292 çift envanteri korunarak yalnız ilk kronolojik çift
`SNPP:2018045.0000` için 191,24 MB'lık yerel erişim/içerik komutu hazırlandı.
Tek işçi, plan başına 2 GB önbellek, 20 GB boş disk ve 900 saniyelik alt
süreç sınırı var. Tam dosya SHA ile yeniden kullanılır; yarım/bozuk dosya
korunur. Yeni okuyucu eski kabul edilmiş `SNPP:2019014.0042` çiftinde
girdi bağı/6.464×6.400 boyut/yörünge kontrolünü geçti; yeni çekirdeğin
indirme başarısı değildir. 22 yeni test dahil 137 ilgili test, dört dosyada
lint/format, kilit tutarlılığı, 117 giriş/iki çıktı ve 22 donmuş girdi
kontrolü geçti. Kullanıcı özel terminalde giriş komutunu çalıştırmalı;
kimlik bilgileri paylaşılmaz/kaydedilmez. Yeni indirme/bulut işi/model/
etiket veya eğitim dışı veri erişimi yok. Sonraki adım tek çiftin sonucu.

[Çekirdeğin güncel NASA katalog kontrolü tamamlandı](OBSERVATION_CORE_CATALOGUE_2026-10-15.md):
584 dosyanın tamamı aynı ad/sürüm, koleksiyon, nominal zaman ve kayıtlı
boyutla eşleşti; 38 sorgu yaklaşık 2,03 MB metadata okudu. Veri uç noktası,
ham içerik/lineage ve etiket kabulü henüz yok. 30 yeni test dahil 135 ilgili
test, üç dosyada lint/format, 29 giriş/79 çıktı ve 22 donmuş girdi kontrolü
geçti. Sonraki iş sınırlı ham pilotun disk/süre/checkpoint ve veri erişimi
düzenini hazırlamak. Ayrı resmî duyuru: S-NPP'nin yeni veri dağıtımı 2 Kasım
2026'da bitecek şekilde planlanıyor; NASA tarihsel arşivin kalacağını belirtiyor.
Geçmiş eğitim kapsamı korunur; canlı üründe NOAA-20/21 sürekliliği ve sensör
uyumu değerlendirilmelidir. Kullanıcıya bildirildi; acil kullanıcı işlemi yok.

[İl/mevsim çeşitliliği ve kaynak iş yükü planı hazır](OBSERVATION_EXPANSION_2026-10-15.md):
Aynı GAUL kaynağının dört il geometrisi salt okunur alındı; mevcut AOI
korundu, 42 çok illi hücre ayrı kaydedildi. Sonuçlara göre değiştirilmeden
seçilen 12 eğitim gününde 34.788 adaydan 156 hücre-gün seçildi; 36 boş
kontenjan korundu. Çekirdeğin bölgesel kaynak referansı 292 çift/584 dosya,
53,52 GB; 400 kayıt referansında 1.380,16 GB. Örneklem kapsamları farklı;
bu bir hız veya TL ölçümü değil. Ayrı 48 zor vaka korunur. 105 ilgili test,
dört dosyada lint/format, 13 çıktı/175 giriş ve 22 donmuş girdi kontrolü
geçti. Ham dosyaların güncel uzak erişimi henüz doğrulanmadı; yeni indirme,
geniş ham işlem, etiket/model/bulut işi yok. Sonraki iş çekirdeğin 584
dosyasının arşiv kimlik/sürüm kontrolüdür. Ana 72 aylık takvim korunur.

[Tarama alanı/zamanı/kalitesi kaynak pilotu tamamlandı](SCAN_AREA_TIME_2026-10-15.md):
14 Ocak 2019'daki üç önceden seçilmiş hücre, 16 yerel ham dosyayla
4.851 tarama/hücre kaydına bağlandı. Sekiz granülün yedi sensör/yörünge
kimliği doğrulandı; 72 geometri karşılaştırması geçti. Bir tanık hücrede
günlük nominal kara birleşimi %94,45, en az 12 saat arayla ortak kara
desteği %43,25. Bu kesim her 12 saatte bir gözlem veya negatif kabulü
değildir; üç amaçlı hücreden hata oranı genellenmez. 92 ilgili test,
üç dosyada lint/format, 10 çıktı/93 giriş kapanışı ve 22 donmuş girdi
kontrolü geçti; grafik görsel olarak incelendi. Etiketler/model/nihai
birleştirme henüz yok. Sonraki iş bu yöntemin il/mevsim/habitat ve
referans olay kapsamı önceden belirlenmiş pilotta genişletilmesi için
kaynak gereksinimini ve seçim düzenini hazırlamak.

[Gözlem desteğinin mekânsal yorumu incelendi](OBSERVATION_SUPPORT_2026-10-15.md):
14 Ocak 2019'un sekiz saklanmış yaklaşık geçiş geometrisinde 2.899
hücre incelendi. Günlük nominal kara payı 0,90'ı geçen 1.151 hücrenin
114'ünde hiçbir tek granül aynı paya ulaşmıyor. Bu hata/eleme oranı
değildir; granül sayısı bağımsız geçiş sayısı değildir. Günlük kara/bulut
çakışması da otomatik hata veya negatif eleme gerekçesi sayılmadı.
Önerilen sonraki araştırma, zamanı/kaliteyi koruyan geçiş desteğini
sınırlı pilotta kurmak ve aday kapsamı/hata kanıtını birlikte sınamaktır.
Tek günlük örnekten alan eşiği seçilmedi; 0/1 hedef ve nihai birleştirme
henüz yok. 14 Ekim'deki denetlenmiş özellik inceleme teslimi geçerlidir.
82 ilgili test, üç dosyada lint/format, altı çıktı/72 giriş kapanışı ve
22 donmuş girdi kontrolü geçti; grafik görsel olarak incelendi.

[Denetlenmiş eğitim adayı inceleme sürümü hazır](DATASET_INSPECTION_RELEASE_2026-10-14.md):
72 ay/6.351.709 özellik satırı yeni tam takvim denetiminden geçti; 72
gözlem CSV'si de yeniden okundu. 2.191 günlük parça dizini, 27 özellikli
400 satır önizleme ve sözlük hazır. 181 arka plan adayında örnek alan/
sensör/zaman kesimleri negatif kabul edilmedi: en dar örnek kesimde 132
satırın 70'inde kara/bulut birleşimi çakışması var. 119 ilgili test,
üç dosyada lint/format ve dokuz çıktı/9.772 giriş kapanışı geçti;
22 donmuş bulut girdisi aynı. Kullanıcı ana hedefin korunmasını seçti,
süre için kalite koşullarının gevşetilmemesini ayrıca istedi. Etiketli
eğitim veri seti henüz hazır değil; unknown/kapalı hedefler ve nihai onay
kapısı korunur. Sonraki iş gözlem yeterliliği, olay/ilk hücre, kaynak ve
kapsam kararlarını gerekçeli protokolle kapatmak; 2024/2025 CSV erişimi,
model veya yeni bulut işi yok.

[Senaryoya duyarlı 19 örneğin kaynak/zincir incelemesi tamamlandı](SENSITIVE_PILOT_TRACE_2026-10-14.md):
35 kaynak noktası dokuz senaryoda 181 bağlı küme bağlamına izlendi;
138 ilk eşleşme önceki raporu birebir tekrarladı. Diğer 43 bağlamın ilk
zamanı daha önceki güne gidiyor; 12'sinde ilk hücre de değişiyor. Kaynak
kayıpları veya negatifler değiller. En büyük küme 5.304 tespit, en uzun
küme 33,97 gün; bunlar yangın sayısı/süresi kabulü değil. 94 ilgili test,
üç dosyada lint/format, beş çıktı/57 giriş ve 22 donmuş girdi kapanışı geçti.
Olay/etiket kabulü, insan incelemesi, nihai birleştirme ve 2024/2025 erişimi
yok. Sonraki iş bu ölçümler ve 181 arka plan adayının gözlem kanıtıyla
karar verilebilir olay/gözlem kabul seçeneklerini hazırlamak.

[Olay/etiket protokolü için ölçülmüş inceleme paketi hazır](LABEL_PROTOCOL_REVIEW_2026-10-14.md):
400 örnek/dokuz katalogda 3.600 eşleşme kaydı; 77 örnekte aynı üyelik,
19 örnekte senaryo duyarlılığı var. 304 örnekte ilk hücre/gün eşleşmesi
yok; bunların 96'sı termal merkezli olduğu için yokluk negatif sayılmadı.
181 arka plan örneği yalnız inceleme adayıdır. Politika veya hedef seçilmedi.
Kullanıcının nihai birleştirmeden önce parça son kontrolü ve açık onay
isteği kurala eklendi; yeni programlama denetimi eksik/eski onayı reddediyor.
Gerçek son kontrol/onay ve nihai birleştirme henüz yok. 97 ilgili test,
beş dosyada lint/format, dört çıktı/46 giriş ve 22 donmuş girdi kapanışı
geçti. Sonraki iş 19 duyarlı örneğin kaynak/zincir incelemesi; bulut,
model veya 2024/2025 veri erişimi yok.

[Sabit 400 örnekli pilotun komşu gün denetimi tamamlandı](WINDOW_PILOT_2026-10-14.md):
200 tabaka/ağırlık korunarak 72 aydaki 883 günlük kaynak kontrol edildi.
16 örnekte paket eksikliği, iki örnekte sınır taraması, bunların birinde
termal merkez var. Önceki günün paketinden gelen yeni kara sınır taraması
bulundu; kesin güne atanmadı. 191 örnekte kesin içeride termal merkez
var; bu olay veya pozitif etiket sayısı değildir. Önceki altı amaçlı sonuç
birebir tekrar üretildi. 79 ilgili test/lint/format ve beş çıktı/210 giriş
kapanışı geçti; 22 donmuş girdi ve 453 form aynı. Bütün eğitim takviminin
pencere kabulü değil. Sonraki iş olay/ilk hücre ve gözlem yeterliliği için
gerekçeli protokol seçenekleri; etiket/model/holdout/bulut işi yok.

[Komşu günlerle hedef pencere kontrolü tamamlandı](OBSERVATION_WINDOWS_2026-10-14.md):
11 amaçlı pencerede 23 farklı eğitim günü kaynak paketi okundu. Altı
pencerede üç nominal paket var, beşinde eksik kaynak/dönem sınırı açık.
İki pencerenin sınırdaki termal kaydı aynı taramadaki aynı merkezdir;
iki yangın/pozitif sayılmadı, kesin güne atanmadı. 65 ilgili test/lint/format,
üç çıktı/58 giriş kapanışı geçti; 22 donmuş girdi aynı. Bu sonuç 400
örneğin veya bütün eğitimin pencere kabulü değildir. Sonraki iş aynı
denetimi sabit pilotun tamamına ölçeklemektir. Alan birleşimi, piksel
zamanı ve gözlem yeterliliği açık; etiket, model, holdout erişimi ve bulut işi yok.

[Araştırmacının A seçeneği uygulandı: tamamen harita suyu kapsam dışında](WATER_SCOPE_2026-10-14.md).
2017 ayrık sınıflarında su dışı bütün payları sıfır olan 10/2.899 hücre
ayrı kapsam tablosunda dışlandı; 727 karışık hücre korunuyor. 2.889 hücre
yalnız bu kuralı geçer, nihai habitat/etiket kabulü değildir. 2018–2023
tam takvim kapsamı 6.329.799 hücre-gün; 30.295 aday eğitim tespitinden
etkilenen yok. Kaynak tablolar silinmedi; sonraki okuyucu sürümlü filtreyi
uygulamalıdır. 58 ilgili test/lint/format ve beş çıktı kapanışı geçti;
22 donmuş girdi aynı. Karışık hücre eşiği, gözlem yeterliliği ve olay
kabulü açık; etiket/model, 2024/2025 erişimi ve bulut işi yok.

14 Ekim karar akışı güncellemesi: seçenek ve gerekçeli önerileri asistan
hazırlar, nihai proje kararını araştırmacı verir. Danışmanın tek tek yöntem
incelemesi ilerleme koşulu değildir. Aşağıdaki danışmanla değerlendirme
önerileri ek destek seçeneği olarak okunur; bilimsel kanıt gereksinimleri
ve önceki deney/insan inceleme durumları değişmez.

[400 hücre-günde gözlem kanıtı incelendi](OBSERVATION_PILOT_REVIEW_2026-10-14.md):
200 tabakada 384 ürünlü/16 eksik örnek; 192 termal/192 seçilmiş termalsiz
tanı ayrı korundu. 202 örnekte kara/bulut alan birleşimleri çakışıyor;
11 ürünlü örnekte nominal kara merkezi yok. Tek gece yarısı tanığı kaynak
taramadan doğrulandı; kesin piksel günü atanmadı. Altı görsel örnek ve
[insan değerlendirme rehberi](OBSERVATION_HUMAN_REVIEW_2026-10-14.md) hazır.
Araştırmacının özellikle küçük su parçasının kapsamını; danışmanla gözlem
kriteri ve bağımsız referans seçimini değerlendirmesi öneriliyor. İnsan
incelemesi henüz yok. 68 ilgili test/lint/format ve yedi çıktı/34 giriş
kapanışı geçti; 22 donmuş girdi aynı. 0/1 hedef, model, 2024/2025 ve bulut
işi yok. Pencere hizalaması ve bilimsel kabul koşulları açık kalıyor.

[Öncelikli dokuz vakanın bağlantı/kaynak incelemesi tamamlandı](PRIORITY_EVENT_TRACE_2026-10-14.md):
Üç gruptaki dokuz varyant/100 farklı tespitte kayıtlı graf bağlantıları
ve ilk zaman/hücreler doğrulandı. 72 saat kenar sınırı toplam süreyi
sınırlamıyor; üç varyant 38,03–51,51 gün sürüyor. Bu yangın süresi kabulü
değildir. 98 farklı tespitte önceki yakın Type=2 bağlamı var; eleme veya
endüstriyel köken kararı yapılmadı. Altı varyantın takvim çevresinde
31 Aralık kaynak eksikliği ve dönem sonu açık. 57 ilgili test/lint/format,
beş çıktı/34 giriş kapanışı geçti; 22 donmuş girdi aynı. Etiketler boş;
insan incelemesi/kabul yok. Sıradaki teknik iş 400 tabakalı hücre-günde
gözlem/negatif politikası için pencere hizalaması ve eksik kaynak sınırı.
2024/2025 erişimi, yeni bulut işi ve model eğitimi yok.

[Olay/ilk hücre karar duyarlılığı ölçüldü; kabul taslağı hazır](EVENT_DECISION_PROTOCOL_2026-10-14.md):
53 amaçlı senaryo vakası/28 üyelik örüntüsü ortak tespitlerle 11 inceleme
grubuna ayrıldı; bunlar bağımsız yangın değildir. Dört grupta ilk zaman,
üçünde ilk hücre kümesi, üçünde aday hedef günü değişiyor. Hedef günü
değişen dokuz varyant önceliklendirildi; diğer 44 vaka korunur. Altı
kabul başlığının kanıt gereksinimleri JSON olarak çıkarıldı; hepsi açık.
51 ilgili test/lint/format ve üç çıktı/40 giriş kapanışı geçti; 22 donmuş
girdi aynı. 453 insan formu hâlâ not_reviewed; 0/1 etiket/model kabulü yok.
Sonraki iş öncelikli vakaların kaynak/zaman bağlamıyla değerlendirilmesi,
ardından tabakalı pilotta gözlem/negatif politikasının gerekçelendirilmesi.
2024/2025 erişimi ve yeni bulut işi yok. Aşağıdaki kayıtlar önceki aşamalardır.

[Yangın sınırlarıyla ilk coğrafi karşılaştırma tamamlandı](PERIMETER_REFERENCE_REVIEW_2026-10-14.md):
2021 yazına filtreli EFFIS sorgusunun 84 kaydı/433.192 baytı alındı;
42 geçerli sınır pilot AOI'yle kesişiyor. 21 küme-senaryo varyantı için
24 coğrafi bağlantı bulundu. Bir ilk nokta ilgili son sınırdan yaklaşık
174 m dışarıda; yanlış tespit sayılmadı. Üç varyanttaki ek sınır başka
tarihe ait; takvim kontrolünden sonra çoklu eşleşme kalmıyor. EFFIS
aynı sensör ailesini kullandığından bağımsız doğruluk kabulü değildir.
MedEU dosyası gerçek AOI'yle kesişmediği için dışlandı. 53 ilgili test/
lint/format geçti; beş çıktı/35 giriş ve 22 donmuş girdi kontrol edildi.
453 insan formu hâlâ not_reviewed; 0/1 etiket yok, 2024/2025 kapalı.
Sonraki adım olay/ilk hücre ve gözlem kabul protokolünü bu somut sınır/
zaman uyuşmazlıklarıyla değerlendirmek; altı yıllık referans henüz yok.

[Kurumsal kayıtlarla ilk vaka incelemesi yapıldı](REFERENCE_CONTEXT_REVIEW_2026-10-14.md):
Valilik ve OGM'nin iki resmî sayfası canlı alınıp 497.044 bayt hash ile
korundu. Seçkideki 10 küme adayı/sekiz üyelik örüntüsüne yalnız bölgesel
bağlam bağlandı. Manavgat'ta birden fazla başlangıç bildirimi, tek küme
eşittir tek tutuşma varsayımını ayrıca inceleme gerekçesidir; yanlış
birleşme kanıtı veya dört yönlü otomatik bölme değildir. Coğrafi olay
kimliği doğrulanmadı, ilk tespit tutuşma yapılmadı. Önceki 453 form hâlâ
not_reviewed; 55 ilgili test/lint/format geçti. Altı eski çıktı ve 22
donmuş girdi aynı. Sıradaki ihtiyaç olay koordinatı/sınırı ve zamanlı
referansla eşleşme; 0/1 hedef yok, 2024/2025 açılmadı, bulut işi yok.

[Etiket kanıtı inceleme paketi hazır](LABEL_EVIDENCE_REVIEW_2026-10-14.md):
6.351.709 eğitim hücre-gününden 200 tabakada 400 pilot örnek seçildi;
53 amaçlı olay-senaryo vakasıyla birlikte 453 boş inceleme birimi hazır.
Bütün ilk hücreler korundu; 208 tarih rolü bağlantısı kuruldu. Eksik
kaynağa denk gelen 18 bağlantı aynı hücre-günün senaryo/rol tekrarları;
negatif yapılmadı. Sektörler grid sütununa dayanır, il sınırı değildir.
51 ilgili test/lint/format geçti. İnsan incelemesi, bağımsız kanıt ve
etiket politikası kabulü henüz yok; 0/1 hedef ve hata oranı üretilmedi.
Sıradaki iş bu örneklerin bağımsız kanıtlarla değerlendirilmesi ve
olay/ilk hücre, habitat, gözlem ve dönem kenarı kurallarının kesinleşmesi.
2024 açılmadı, 2025 kapalı; model_ready false. Yeni bulut işi yok.

[72 aylık uydu gözlem denetim tabloları hazır](OBSERVATION_TABLES_2026-10-14.md):
6.351.709 hücre-günde ayrı gözlem tablosu üretildi; 6.345.911 ürünlü,
5.798 eksik kaynak hücre-günü. İki günün sayısal/zamansal alanları boş
korundu; gerçek ölçülmüş sıfırlarla karıştırılmadı. 72 tablo dosyadan
geri okundu; son kapanış hash/kapsam kontrolü geçti. 52 ilgili test ve
lint/format geçti; 22 donmuş bulut girdisi aynı. İş yerelde bitti;
yeni bulut işi/ham kaynak/geometri hesabı yok. Gözlem ölçüleri modele
girdi veya ikili hedef yapılmadı; unknown/negative=false korunur.
Sıradaki iş olay/zor vaka bağlamında gözlem yeterliliğini incelemek.
2024 ayrı hazırlanmalı, 2025 kapalıdır.

[72 aylık aday özellik takvimi tamamlandı; kalite özeti hazır](DATASET_QUALITY_REVIEW_2026-10-14.md):
6.351.709 hücre-gün/27 özellik; 70 yeni ve iki yeniden kullanılan ay.
17:24'te birleştirme, 17:32'de tam takvim audit'i geçti; hata/stderr yok,
yerel işler bitti. Aylık hash bağlı raporların kalite özeti sütun başına
meteorolojide %6,52; 30/60 günlük bitki örtüsünde %6,92/%1,87 eksik
gösterdi. Değerler doldurulmadı; uygun etiketli örneklem sayısı değildir.
İki uydu günü ve sağdan dahil hedef penceresi için dört tarih yalnız
inceleme listesinde; otomatik dışlama/negatif üretilmedi. 58 test ve
lint/format geçti. Altı bilimsel kabul kararı açık; 2024 ayrı, 2025 kapalı.
Başvuru/destek veya model başarısı iddiası yok. Aşağıdaki kayıtlar önceki
kontrol anlarını korur.

[Yerel uydu denetimi tamamlandı; eğitim özellikleri birleştiriliyor](DATASET_TRAINING_JOIN_2026-10-14.md):
Native final 14 Ekim 16:05:57 Türkiye'de 71 ay/2.158 gün/18.423 kaynak
çiftinde geçti; 59 dakika 41 saniye, stderr boş. Ayrı Temmuz referansıyla
2.189/2.191 eğitim takvim günü mevcut; iki eksik gün negatif yapılmaz.
72 bitki örtüsü kaynağıyla yeni plan hazır; 16:32'de ağ engelli, tek
yazıcılı, iki saat sınırına sahip yerel aday birleştirme başladı.
Hedef 27 özellik/6.351.709 hücre-gün; henüz tamamlanmadı. İki eski aday
ay korunur; 41 hazırlık testi geçti. Uydu raw/geometri tekrar işlenmedi,
VM açılmadı; etiket/model kabulü ve 2024 hazırlığı ayrı, 2025 kapalıdır.
Aşağıdaki sürüyor ifadeleri önceki kontrol anlarını gösterir.

[Uydu ürün teslimi tamamlandı, ayrıntılı yerel denetim sürüyor](GCP_PRODUCT_DELIVERY_2026-10-14.md):
Drive'da beklenen 199 kayıt bulundu; 71 metadata/69 tam ay/59 günlük
paketin 1.278.737.639 baytı yerelde completion boyut/SHA ile doğrulandı.
Temmuz 2023 ayrı kabul edilmiş referanstır. Ocak 2018'in 31 gün/139
çift native kompakt kontrolü geçti. 71 ayın 2.158 uygun günü için dört
yerel süreç, iki saat sınırıyla 15:06 Türkiye'de başladı; tam kabul
henüz yok; ilk dört ay/120 gün geçti, bilgisayar açık kalmalı. VM Stop
teyitli, yeni bulut işi yok.
53 test/lint/format geçti. Sekiz exact eski geolocation CMR'de hâlâ
sıfır hit; alternatif fire sorgularında yeni sürüm yok. İki kaynak günü
eksik kalıyor; raw/geometri birleşimi ve nihai etiket kabulü ayrıdır.

[V7 final arşivi yerelde doğrulandı](GCP_V7_PROGRESS_2026-10-14.md#yerel-final-arşivi-ve-katalog-geri-okuması):
318.086 baytlık arşivde eşit üç final, exact 70 eğitim ayı ve 210 çağrı
günü doğrulandı; 29 Haziran + 30 Aralık uygun günü dahil. Beş yeni ay
Ocak–Mayıs 2018. Katalogla 862 yeni/6 yeniden kullanılan çift, 171 gün
kapanışı ve 64 yeniden kullanılan ay eşleşti. 22 donmuş girdi aynı
hash'te; kaynak örneklerinde rezerv ihlali yok. 36 test/lint/format geçti;
ağ engelli yerel audit geçti. VM Stop kullanıcı teyitli. Bu log/katalog
kabulüdür; bilimsel payload baytları ve canlı Drive geri okuması ayrı.
Asıl 72 ay için iki kaynak günü açık; yeni uzun üretim başlatılmıyor.

[V7 uzak finali: 70 tam ay ve 59 uygun kısmi gün](GCP_V7_PROGRESS_2026-10-14.md#uzak-final-bildirimi-işlenebilir-kapsam-tamamlandı):
kullanıcı beklenen processable_months_verified_source_resolution_pending
durumunu, 70 ay/29 Haziran günü/30 Aralık günü, 862 çift, None hata
alanları ve eşit üç final kaydı bildirdi. Ocak kapanmış; guest poweroff
istenmiş, Cloud Shell duruşu 14 Ekim 04:18 Türkiye. Süre yaklaşık 5:43,
18 saat sınırından önce. Asıl hedef 72 ay; iki eksik kaynak günü nedeniyle
full_training_complete false. Yeni uzun çağrı gerekmez; public final
arşivinin yerel geri okuması bekleniyor. Bu uzak kullanıcı bildirimidir;
tam ay kimlikleri ve bilimsel ürün baytları henüz yerelde kabul edilmedi.

[V7 uzak ilerlemesi: 69/72 tam ay](GCP_V7_PROGRESS_2026-10-14.md#sonraki-uzak-bildirim-69-tam-ay):
kullanıcı running/remaining_months, doğru V7 hash'i, aynı STOP sınırı,
None hata alanları ve 840 çift bildiriyor. Ocak 2018 üretimde; 23 ve
24 Ocak kapanışları görünür. Önceki 67 aylık bildirime göre iki ay/
311 çift artışı. Asıl hedef 72 ay; 70 tam ay mevcut kaynak sorunlarıyla
erişilebilir ara hedeftir ve buna bir ay kalır. İki ertelenen ayın
eksik günleri ayrı çözülmelidir. Bu uzak kullanıcı çıktısıdır; final
59 uygun kısmi gün ve yerel bilimsel ürün kabulü henüz doğrulanmadı.

[V7 uzak ilerlemesi: 67 tam ay](GCP_V7_PROGRESS_2026-10-14.md#sonraki-uzak-bildirim-67-tam-ay):
kullanıcı running/remaining_months, aynı V7 kimliği/süre sınırı, None
hata alanları ve 529 çift bildiriyor. Mart 2018 üretimde; görünür gün
kapanışları 7, 11, 12, 13 Mart. Önceki snapshot'a göre bir ay/165 çift
artışı; 67/72 nominal ay (%93,1), işlenebilir 70 tam ay hedefine üç ay
kalır. İki ertelenen ay ve yerel bilimsel ürün/final kabulü ayrı kalır.
Gözlem saati olmadığı için hız/bitiş hesabı yapılmadı.

[V7 uzak ilerlemesi: 66 tam ay](GCP_V7_PROGRESS_2026-10-14.md):
kullanıcı running/remaining_months, doğru V7 kimliği, boş hata alanları
ve 364 işlenmiş çift bildiriyor. Nisan 2018 üretimde; 5 ve 6 Nisan
gün kapanışları görünüyor. Önceki 65 aylık uzak kapsamdan bir ay artış
var; eklenen ay kimliği seçilmiş çıktıda yok. 66/72 nominal ay (%91,7),
70 tam aylık işlenebilir hedefe dört ay kalır; iki ertelenen ay ayrı.
STOP sınırı bugün 16:35 Türkiye. Bu kullanıcı uzak çıktısıdır; yeni
yerel bilimsel ürün kabulü veya tam eğitim tamamlanması değildir.

[OAuth kurtarma sonrası V7 uzak başlangıç kontrolü geçti](GCP_DRIVE_AUTH_RECOVERY_2026-10-13.md#oauth-kurtarma-sonrası-uzak-üretim-ilerlemesi):
kullanıcı progress running/june_safe_days, doğru V7 hash'i ve güncel
14 Ekim 13:35:01.727602 UTC sınırı bildirdi. Hata alanları None; bu çağrıda
16 çift kaydedilip doğrulanmış. Aralık aşamasından Haziran uygun günlerine
geçilmiş. Beş tam ay bu çağrının geri okuma sayacıdır; önceki 65 aylık
kabul silinmedi, yeni tam ay kabulü yok. Bu uzak kullanıcı çıktısıdır;
yerel bilimsel ürün kabulü veya tam eğitim tamamlanması değildir.

[OAuth kurtarma sonrası V7 devam sınırı doğrulandı](GCP_DRIVE_AUTH_RECOVERY_2026-10-13.md#oauth-kurtarma-sonrası-güncel-oturum-sınırı):
kullanıcı Cloud Shell çıktısı RUNNING, 64800 saniye, STOP ve
automaticRestart=false gösteriyor. Yeni sınır 14 Ekim 13:35:01.727602 UTC
/ 16:35 Türkiye. V7 ve registry yerel hash'leri aynı. Bu kullanıcı
ayar bildirimi ve başlatma hazırlığıdır; üretimin gerçekten başladığı
henüz doğrulanmadı, 65 aylık önceki kabul kapsamı değişmedi.

[VM özel Drive bağlantısı kurulum çıktısı geçti](GCP_DRIVE_AUTH_RECOVERY_2026-10-13.md#vm-kurulum-çıktısının-geri-okuması):
kullanıcı pinned installer için SHA-256 OK ve üç PASS bildirdi: aynı
client/scope/folder, yeni token ile folder erişimi ve private config kurulumu.
Bu uzak SSH çıktısıdır; bağımsız VM sorgusu yapılmadı. Üretim henüz
başlatılmadı; mevcut Start'ın 18 saat/STOP/automaticRestart=false ve yeni
terminationTimestamp bilgisi bekleniyor. Yerel V7/registry/installer hash'leri
aynı; bilimsel kabul 65 tam aylık önceki kapsamda kaldı.

[Yerel Drive bağlantısı doğrulandı](GCP_DRIVE_AUTH_RECOVERY_2026-10-13.md#terminal-kapanması-sonrası-yerel-canlı-doğrulama):
kullanıcı Google callback mesajından sonra terminali kapattığını bildirdi.
Özel dosya 13 Ekim 14:17:33 UTC'de değişmiş; yeni bağlantıyla canlı OAuth
refresh, mevcut folder erişimi/yazabilme yetkisi ve kontrol sırasında dosya
bütünlüğü geçti. Credential değerleri kayda alınmadı; Drive nesnesi yazılmadı.
VM'deki eski istemci/klasör ile eşitlik ve özel config kurulumu sonraki
installer adımında doğrulanacak. VM Stop kullanıcı teyitli; üretim henüz
yeniden başlamadı ve 65 aylık önceki kabul kapsamı değişmedi.

[V7 OAuth hatası ve özel bağlantı kurtarma hazırlığı](GCP_DRIVE_AUTH_RECOVERY_2026-10-13.md):
kullanıcı launcher'ı OAUTH 400 / parent GOOGLE_HTTP_400 / poweroff gösteriyor;
18 çocuk ve 22 ZIP arşiv geçişi geçmiş, yeni state yazılmadan durmuş.
Progress eski V6 Haziran hatasıdır; Python süreci yok ve VM Stop teyitli.
Kesin OAuth alt nedeni UNCLASSIFIED; Testing 7 günlük token koşulu olası,
canlı consent/issue zamanı kanıtı değil. Yerel yenileme ilk tarayıcı
denemesinde başarısız; özel dosya hâlâ 6 Ekim mtime'ında. Aynı istemci/
scope/folder ve token/folder erişimi doğrulanmadan değiştirmeyen renewal
ve VM private installer hazır; 61 test/lint/format geçti. 22 donmuş dosya
ve V7 aynı hash'te. Google insan izin adımı, başarılı aktarım ve üretim
devamı bekleniyor; yeni ay/ürün kabulü yok, önceki 65 ay korunur.

[V7 giriş sonrası poweroff bildirimi](GCP_SOURCE_RESUME_V7_2026-10-13.md#giriş-sonrası-erken-poweroff-bildirimi--13-ekim):
kullanıcı 13 Ekim 16:49:33 Türkiye SSH kapanma isteği bildirdi; gizli
Earthdata istemlerinden sonra gelmiş. Kesin neden, gerçek VM duruşu ve
wrapper/progress kimliği için launcher bekleniyor. Kodda supervisor
hata yolunda da poweroff ister; parola veya tamamlanma sonucu çıkarılmadı.
65 aylık önceki günlük/katalog kabulü aynı. Yeni üretim tekrarı verilmedi;
kısa Start sonrası salt okunur günlük/progress/süreç kontrolü istendi.
Aşağıdaki V7 hazırlık kaydı bu kullanıcı bildiriminin öncesindedir.

[V6 ikinci tanı kabulü ve V7 devam hazırlığı](GCP_SOURCE_RESUME_V7_2026-10-13.md):
15.843 baytlık public snapshot katalogla eşleşti: altı kaynak hatası,
12 iptal, tek parent ve 22 hazır ZIP / 65.888.711 bayt. 65 tam aylık
günlük/katalog kabulü korunur; ZIP baytları yerelde/native kabul edilmedi.
Ayrı V7, 13 Haziran 2018 ve 31 Aralık 2023 günlerini eksik tutar; üç
aşamayla diğer gün/aylara devam eder. Exact tanı/final/22 ZIP hash geçişi,
27 kanıt dosyasının korunması, bilinmeyen hata reddi ve 18 saat/poweroff
aynı; kaynak eşleşme ve negatif etiket kapıları korunur. 156 birleşik
test/lint/format geçti; 22 donmuş dosya aynı hash'te. Yeni paket hazır,
VM Stop kullanıcı teyitli; V7 henüz çalıştırılmadı. İşlenebilir sonuç
70 tam ay ve iki kısmi ayın 59 uygun günüdür; eğitim tamamlandı sayılmaz.

[V6 kaynak adları ve NASA metadata kontrolü](GCP_V6_FAILURE_2026-10-13.md#kaynak-tanısının-yerel-geri-okuması):
altı NOAA-20 çiftinde bildirilen geolocation 2021, seçilen sürüm 2024
üretimli; granül/021 alanları aynı. Exact public snapshot geri okuması
geçti; raw boyutlar planla eşleşiyor, checksum eşdeğerliği kanıtlanmadı.
Anonim CMR'de altı eski ad sıfır, altı yeni ad bir hit; eski metadata
revizyonları 404. Bu tüm NASA arşivlerinden yokluk kanıtı değil.
13 Haziran'ı eksik tutup diğer günleri ilerletme hazırlığı için 12 iptal
tanısı ve hazır ZIP hash envanteri toplayan yeni betik hazır; 14 birleşik
test/lint geçti. Yeni erteleme ve devam henüz uygulanmadı; kaynak/negatif
kontrolü korunur, 65 aylık kabul kapsamı değişmedi. VM Stop kullanıcı teyidi var.

[V6 Haziran 2018 kaynak eşleşme hatası](GCP_V6_FAILURE_2026-10-13.md):
yerel arşiv denetimi üç eşit failed final, 65 tam ay ve yedi yeni ay
kapanışı gösterdi. 13 Haziran'ın altı NOAA-20 çiftinde actual geolocation
girdi kontrolü başarısız; hata sonrası poweroff istenmiş. Haziran 1–9
kapalı; Ocak–Haziran 2018 ve Aralık 2023 toplam yedi ay tam kapanmamış.
Kaynak örneklerinde RAM/disk rezerv ihlali yok. Exact final bağlı salt
okunur tanı betiği hazır, sekiz test/lint geçti; VM'de henüz çalıştırılmadı.
Sonraki adım altı görevin bildirilen/seçilen dosya adlarını almaktır.
Kullanıcı indirme sonrası VM Stop teyidi verdi. Yeni üretim/etiket veya
bilimsel ürün bayt kabulü yok; aşağıdaki erken duruş belirsizliği tarihlidir.

[V6 yeni oturum VM duruşu](GCP_DRIVE_RESUME_V6_2026-10-12.md#yeni-oturumun-vm-duruş-bildirimi--13-ekim):
kullanıcı TERMINATED/18 saat/STOP ve otomatik yeniden başlatma kapalı
bildirdi. 13 Ekim 06:00:30 Türkiye duruşu; oturum 8:24:20 sürdü,
18 saatlik sınıra ulaşmadı. Kesin kapanış nedeni ve yeni tam-ay sayısı
bilinmiyor; final arşiv bekleniyor. Aşağıdaki 61 aylık snapshot önceki
ilerlemedir, yeni kapanış sonucu olarak genişletilmedi.

[V6 uzak ilerleme: 61 ay](GCP_DRIVE_RESUME_V6_2026-10-12.md#61-aylık-uzak-ilerleme-bildirimi--13-ekim):
kullanıcı running/remaining_months ve boş hata alanları bildiriyor.
61/72 ay (%84,7); 715 işlenmiş çift, Ekim 2018 son kapanış 1 Ekim.
Önceki snapshot'a göre iki ay/413 çift artış; gözlem zamanları olmadığından
hız hesabı yok. 11 ay tam kapanmamış; yeni yerel ürün kabulü yapılmadı.
Aşağıdaki 59 aylık kayıt önceki bildirimi korur.

[V6 uzak ilerleme: 59 ay](GCP_DRIVE_RESUME_V6_2026-10-12.md#59-aylık-uzak-ilerleme-bildirimi--13-ekim):
kullanıcı SSH running/remaining_months ve boş hata alanları bildiriyor.
59/72 ay (%81,9); 302 yeni çift, Aralık 2018 son kapanış 17 Aralık.
Ay isim listesi/süreç/hash yok; yeni ürün bayt kabulü yapılmadı.
13 ay tam kapanmamış; üst sınır 13 Ekim 15:36:04 Türkiye.
Aşağıdaki 12 Ekim kayıtları önceki snapshot'lardır.

[V6 yeni oturum başlangıcı](GCP_DRIVE_RESUME_V6_2026-10-12.md#yeni-oturum-başlangıç-bildirimi--12-ekim):
kullanıcı SSH çıktısında running/december_safe_days, yeni deadline ve boş
hata alanları var. Dört ay bu çağrıda geri okunmuş; yeni çift sıfır.
Önceki 58 aylık yerel kabul korunur. Eski poweroff satırı yeni phase
satırından öncedir. Süreç/hash snapshot'ı yok; canlı API sorgusu yapılmadı.

[V6 yeni oturum ayarı](GCP_DRIVE_RESUME_V6_2026-10-12.md#sonraki-18-saatlik-oturum-için-scheduling-bildirimi--12-ekim):
kullanıcı RUNNING/18 saat/STOP/automaticRestart=false bildirdi. Yeni üst
sınır 13 Ekim 15:36:04 Türkiye. Aynı V6 devam komutu hazır; üretim başlangıcı
henüz doğrulanmadı. Aşağıdaki kayıt önceki oturumun yerel kapanış denetimidir.

[V6 kapanış arşivinin yerel denetimi](GCP_DRIVE_RESUME_V6_2026-10-12.md#kapanış-arşivinin-yerel-denetimi--12-ekim):
beş dosya sınırı, üç eşit final, donmuş paket/katalog, 4.829 çift satırı
ve 58 tam-ay listesi geçti. Bu oturum 18 yeni ay kapatmış; 541 günlük
kapanış satırı, 588 progress günü içinde 47 önceki günle birlikte tutuluyor.
Ocak 2019 1–11 günleri kapanmış; 12–15 günlerinde 33 çift hazır, günlük
kapanış bekliyor. Aynı V6 ile devam kimliği uygun; yeni dosya yüklemesi
gerekmiyor. 29.146 kaynak örneğinde disk/RAM rezerv ihlali yok; tek negatif
iowait örneği CPU özetinden dışlanıp açık kaydedildi. Yerel kabul günlük/
katalog kapsamındadır; bilimsel ürün baytları ve canlı Drive denetlenmedi.
Kullanıcı indirme sonrası VM Stop teyidi verdi. Yeni 18 saatlik devam
için Start sonrası gerçek deadline/STOP ayarı kontrolü bekleniyor.

[V6 kontrollü oturum kapanışı: 58 ay](GCP_DRIVE_RESUME_V6_2026-10-12.md#kontrollü-oturum-kapanışı-58-ay--12-ekim):
kullanıcı SSH çıktısı paused_at_runtime_reserve, doğru V6 hash'i ve
Guest poweroff requested=True gösteriyor; hata/failed alanları None.
Üretici 2019-02–2023-11 arasında 58 tam ay bildiriyor: 72 eğitim ayının
%80,6'sı. Bu çağrıda 4.829 işlenmiş/beş yeniden kullanılan çift var.
Tam kapanmamış 14 ay: 2018'in 12 ayı, kısmi Ocak 2019 ve 31 Aralık
ertelenmiş Aralık 2023. Son görünen günlük kapanış 11 Ocak 2019;
sonraki günlere ait kaydedilmiş çiftler günlük kapanış sayılmaz.
Kapanış arşivinin yerel denetimi bekleniyor; yeni ürün bayt kabulü veya
üretim başlatması yapılmadı. Önceki duruş/ilerleme kayıtları tarihlidir.

[Literatür kaynaklarının ikinci kontrolü](research/LITERATURE_IDENTITY_AUDIT_2026-10-12.md):
34 kaydın tamamında gerçek yayın/ön baskı/veri/kurum kaydı ve yazar atfı
bulundu; 30 kayıt DOI siciliyle de eşleşti. Uydurma başlık/yazar uyuşmazlığı
saptanmadı. R18/R32'nin önceden doğrulanmamış hakemli yayın durumları
güncellendi; üç DOI tamamlandı, R30 kabul beyanının kanıt düzeyi ayrıldı.
Bu yayın kimliği denetimidir; bağımsız deney, bütün başarı iddiaları veya
özgünlük doğrulaması değildir. Önceki inceleme tarihli düzeltme notuyla korunur.

[Literatür incelemesi ve önerilen makale yönü](research/LITERATURE_REVIEW_2026-10-12.md):
12 Ekim'de 34 seçilmiş kaynak/ürün kaydı, erişim düzeyleri, arama sınırları,
danışman özeti ve hipotez/deney protokolü hazırlandı. Türkiye'de ve Akdeniz'de
yakın 24 saatlik çalışmalar mevcut; genel fikrin ilk kullanımını iddia
etmiyoruz. Olay/gözlem politikasının başarı, kapsam ve uyarı yüküne etkisi
olası araştırma katkısıdır; henüz deney sonucu veya özgünlük ispatı değildir.
Etiket/bağımsız referans kapısı açık, 2025 kapalı; canlı kod/paket/kuyruklar
bu çalışma nedeniyle değiştirilmedi. Aşağıdaki ilerlemeler kendi tarihli
yerel/uzak kanıt kapsamlarını korur.

[V6 uzak ilerleme: 50 ay](GCP_DRIVE_RESUME_V6_2026-10-12.md#50-aylık-uzak-ilerleme-bildirimi--12-ekim):
kullanıcı SSH çıktısında running/doğru hash ve None hata alanları var.
Tam ay sayacı 50/72, yaklaşık %69,4; Eylül 2019 işleniyor, görünen son
kapanış 18 Eylül. Önceki bildirime göre iki tam ay/612 çift ilerleme;
bu çağrıda 2.727 işlenmiş/beş yeniden kullanılan çift. Süreçler aktif,
üst sınır yine 21:13:37 Türkiye. Uzak günlük/katalog kanıtı; yeni yerel
ürün kabulü değil. Aşağıdaki 48 aylık bildirim önceki snapshot'tır.

[V6 uzak ilerleme: 48 ay](GCP_DRIVE_RESUME_V6_2026-10-12.md#48-aylık-uzak-ilerleme-bildirimi--12-ekim):
kullanıcının SSH çıktısında running/doğru V6 hash'i ve hata alanları None.
Tam ay sayacı 48/72; Kasım 2019 işleniyor, görünen son kapanış 11 Kasım.
Bu çağrıda 2.115 yeni/beş yeniden kullanılan çift, aktif supervisor ve
çocuklar var. Üst sınır 12 Ekim 21:13:37 Türkiye; Aralık 31 ertelemesi
korunur. Uzak günlük/katalog kanıtıdır; yeni yerel ürün bayt kabulü değil.

[Eğitim bitki örtüsü kuyruğu tamamlandı](VEGETATION_TRAINING_COMPLETE_2026-10-12.md):
12 Ekim 09:49:26 Türkiye'de selected_training_range_verified; 2018–2023
72 ayın tamamı hazır. Son çağrıda 62 eski ay geri okundu, kalan 10 ay
hazırlandı. Final kayıtlara göre 229 dosya hash'i aynı; gerçek süreçler ve
iki kilit yok, hata/stderr yok. 2.191 gün/2.899 hücre/iki pencere için
12.703.418 aday hücre-gün-pencere satırı. Bu bitki örtüsü kabulüdür;
2024, uydu kuyruğu ve nihai etiket/model kabulü ayrı ve açık kalır.
Aşağıdaki başlangıç ve duruş kayıtları tamamlanmadan önceki durumlardır.

[VPN molası sonrası yerel devam](VEGETATION_VPN_RESUME_2026-10-12.md):
12 Ekim 06:03:08 Türkiye'de yeni iş running; gerçek launcher/supervisor
ve çocuk süreçler canlı, stderr boş. Önceki 62 ay/199 dosya ile Mart'ın
169 kısmi JSON'u aynı hash'lerde; ISO proof/paket ve scalar bağlantı geçti.
Eski aylar yeniden doğrulanıyor; yeni tam ay veya model kabulü yok.
13 Ekim 17:53:22 son sınırı/beş dakika rezerv korunur. VM değiştirilmedi.

[VPN için yerel bitki örtüsü duruşu](VEGETATION_VPN_PAUSE_2026-10-12.md):
12 Ekim 05:30:39 Türkiye'de interrupted_checkpoints_retained; gerçek süreç
ağacı kapandı ve iki kilit temizlendi. 62 ay (Ocak 2018–Şubat 2023) için
199 veri/runtime dosyası hash'i aynı. Mart'ın 169 ham JSON kaydı kısmi;
tam ay kabulü değil. Ctrl+C ardından kapanmayan tek istek alt süreci
kimliği doğrulanarak sonlandırıldı. Kullanıcı istemeden yeniden başlatılmaz;
VM değiştirilmedi. Aşağıdaki 61 referanslı hazırlık snapshot'ı tarihsel olarak korunur.

[Veri setine geçiş hazırlığı](DATASET_PREPARATION_RUNBOOK_2026-10-12.md):
veri sözlüğü, 72 aylık kaynak/teslim envanteri, hash bağlı toplu yeniden
kullanım, nullable hedef eşleştirme ve son aday denetimi hazır. Snapshot'ta
61 bitki örtüsü kaynak referansı, iki aday ay ve son kayıtlı 40 uydu
günlük/katalog ayı ayrı tutuluyor; canlı V6 ilerlemesi değildir. İki gerçek
ay/179.738 hücre-gün yeniden üretilmeden geri okundu; 107 test ve 165
değişmeyen kaynak/yöntem hash'i geçti. Tüm dönem batch'i başlatılmadı.
Bilimsel etiket kapıları, 2024 hazırlığı ve model_ready false korunur.

[Tam aylık aday özellik geri okuması](FEATURE_MONTH_READBACK_2026-10-12.md):
hazır Ocak/Ağustos 2018 kaynaklarıyla 62 gün, 179.738 hücre-gün ve 27 aday
özellik ayrı günlük parçalar halinde doğrulandı. 165 kaynak/yöntem hash'i
aynı; 66 test, lint/format geçti. Eksikler korunuyor, etiket/nihai model
kabulü yok. Yeni ağ/bulut işi açılmadı; çalışan kuyruklar değiştirilmedi.
Bu çalışma tam dönem birleştirmesine hazırlıktır; nihai bilimsel kapılar açık.

[Sonraki V6 süreç/progress bildirimi](GCP_DRIVE_RESUME_V6_2026-10-12.md#sonraki-süreç-ve-progress-bildirimi--12-ekim):
kullanıcının SSH çıktısında doğru V6 hash'i, running ve 53:52 süredir aktif
PID 1683 var; 26 eski ay geri okunmuş, yeni çift sıfır ve hata alanları None.
Progress son sınırı 12 Ekim 21:13:37 Türkiye. Önceki 40 aylık günlük/katalog
kabulü korunur; bağımsız canlı API/Drive veya yeni ürün kabulü yapılmadı.
Aşağıdaki ilk başlangıç kaydı bu yeni bildirimin öncesindedir.

[İlk V6 uzak başlangıç bildirimi](GCP_DRIVE_RESUME_V6_2026-10-12.md#ilk-uzak-başlangıç-bildirimi--12-ekim):
kullanıcı launcher çıktısında V5 kanıtları/31 retained pair korunmuş ve eski
altı ay verified/reused. Son phase remaining_months, görünen hata veya yeni
pair/day satırı yok. Önceki 40 aylık kabul korunur; yeni ürün/ay kabulü yok.
Canlı süreç, uzak progress kod hash'i ve yeni deadline bu çıktıyla doğrulanmadı;
sıradaki adım salt okunur progress/süreç kontrolü. Aşağıdaki V6 hazırlık kaydı
bu uzak başlangıç bildiriminden önceki durumu anlatır.

[Drive tanı geri okuması ve V6 devam hazırlığı](GCP_DRIVE_RESUME_V6_2026-10-12.md):
tanıda OAuth/klasör/listing başarılı, 361,60 GB boş hesap alanı ve protected
hash'ler aynı. 31 hazır ZIP: 30 yayımlanmamış / bir payload completion olmadan
mevcut; Temmuz 18–21. Çocuk hatası yok. Tarihsel 404'ün kesin dosya/nedeni
açık; yeni bilimsel ürün kabulü yok. V6 exact final/tanı/31 ZIP'i kontrol
ederek geçiş yapar, yalnız aynı metadata GET 404'e en çok üç ek deneme ekler;
upload/create tekrarı yok. 97 test ve 25 donmuş dosya hash'i geçti. VM Stop
teyitli; yeni V6 uzak üretimi başlatılmadı. 18 saat/rezerv/poweroff, önceki
40 ay ve Aralık 31 ertelemesi korunur. Aşağıdaki tanı hazırlığı bu yeni
geri okumadan önceydi.

[V5 gerçek arşiv kabulü ve Drive tanısı hazırlığı](GCP_V5_EARLY_STOP_2026-10-12.md#gerçek-arşiv-kontrolü-ve-salt-okunur-tanı-hazırlığı):
beş üyeli arşiv/üç aynı final/V5 ve donmuş paket kimlikleri doğrulandı.
40 tam ay, Temmuz 1–17 kapanışı, 156 yeni çift ve 18 Temmuz'da 5/8 çift
günlük/katalog düzeyinde tutarlı. 2.696 kaynak örneğinde RAM/disk rezerv
ihlali yok. Ürün/Drive baytları arşivde yok; etkilenen dosya ve 404 nedeni açık.
Salt okunur, sınırlandırılmış tanı hazır; 25 yeni + 36 Drive + 51 ilgili
manifest/controller testi geçti (tam eski ay bilimsel testi seçilmedi).
Kullanıcı VM Stop teyidi verdi. Yeni uzak üretim başlatılmadı, bilimsel kod ve
etiket koşulları değiştirilmedi. Aşağıdaki SSH yorumu gerçek arşivden önceydi.

[V5 kapanışının sonraki SSH bildirimi](GCP_V5_EARLY_STOP_2026-10-12.md#sonraki-ssh-bildirimi--drive-metadata-hatası):
Temmuz 2020 pair_publication sırasında Drive FILE_METADATA 404 notFound;
parent hata ve poweroff isteği var. Süre sınırı kaynaklı duruş değil.
156 yeni çift ve son görünen 17 Temmuz gün commit'i uzak günlük bildirimi;
40 tam ay korunur, Temmuz tam değil. Yerel ürün kabulü yapılmadı.
Hangi dosya/erişim yolunun etkilendiği henüz bilinmiyor; sıradaki adım
tam oturum günlüğü/özet arşivi, VM Stop ve salt okunur tanı. Kod/paket
ve bulut ayarları değiştirilmedi. Aşağıdaki ön inceleme bu yeni günlükten önceydi.

[V5 erken kapanış ön incelemesi](GCP_V5_EARLY_STOP_2026-10-12.md):
kullanıcı Cloud Shell çıktısında TERMINATED ve 64800 saniye/18 saat doğru.
Gerçekleşen çalışma 1:56:55,696; duruş 12 Ekim 00:52:49 Türkiye, kayıtlı
16:55:48 sınırından yaklaşık 16 saat önce. Normal süre rezervi değil;
kapanış nedeni günlük alınmadan bilinmiyor. Önceki 40 aylık günlük/katalog
kabulü korunur; yeni üretim/ürün kabulü yok. Sıradaki adım kısa günlük
toplama, ardından VM Stop; üretim yeniden başlatılmadı. Aşağıdaki V5
running bildirimleri bu duruştan önceki tarihsel durumlardır.

[V5 uzak başlangıç bildirimi](GCP_EIGHTEEN_HOUR_CONTINUATION_2026-10-11.md#ilk-v5-uzak-başlangıç-geri-bildirimi):
kullanıcı SSH çıktısında doğru V5 hash'i, running/remaining_months, PID 1681
ve hata None. 24 eski tanı korunmuş; ilk dört ay yeniden kullanılmış.
Ay sayısı beş, bu çağrının geri okunan listesi; önceki 40 ayın kaybı değildir.
Yeni çift sıfır; önceki yerel günlük/katalog kabulü 40 ay olarak korunur.
Kaydedilmiş son sınır 12 Ekim 16:55:48 Türkiye; bağımsız canlı API/Drive
veya yeni bilimsel ürün kabulü yapılmadı. Aşağıdaki V5 hazırlığı bu uzak
başlangıçtan önceki durumu anlatır.

[Bakım sonrası bitki örtüsü devamı](VEGETATION_MAINTENANCE_RESUME_2026-10-11.md)
kullanıcının açık başlat isteğiyle 22:56:57 Türkiye'de başladı. Eski süreç/
kilit yok; 148 kabul edilmiş dosya, 276 Ekim ham kaydı ve ISO proof aynı.
115,45 GiB boş disk/küçük EE bağlantısı geçti; kota kısıt uyarısı yok.
Yeni job `training_iso_v2_maintenance_resume_20261011_bd22517d`, PID 7036
ve çocukları canlı, running/hata yok. İlk iki eski ay geri okunmuş;
45 eski ay korunur, yeni tam ay kabulü henüz yok. Önceki 13 Ekim 17:53
son sınırı korunarak beş dakika rezervli yaklaşık 42,86 saatlik devam açıldı.
Aşağıdaki bakım duruşu kaydı bu yeni çağrıdan önceki durumu anlatır.

[Bilgisayar bakımı için bitki örtüsü duruşu](VEGETATION_MAINTENANCE_PAUSE_2026-10-11.md):
kullanıcı isteğiyle 21:26:43 Türkiye'de kontrollü durdu; üst/çocuk süreçler ve
iki yazıcı kilidi yok. Final `interrupted_checkpoints_retained`, hata yok;
45 ay (Ocak 2018–Eylül 2021) ve 13 runtime pin'i, toplam 148 dosya aynı.
Ekim 2021 kısmi kayıtları korundu. Otomatik devam yok; kullanıcının açık
"başlat" isteği beklenir. Aşağıdaki yerel running kayıtları bu duruştan öncedir.

[V4 hata denetimi ve 18 saatlik V5 hazırlığı](GCP_EIGHTEEN_HOUR_CONTINUATION_2026-10-11.md)
tamamlandı. Gerçek tanı arşivi/katalog geri okumasında 40 tam ay
(Ağustos 2020–Kasım 2023), 3.020 yeni/45 yeniden kullanılan çift tutarlı.
Temmuz 2020 başlangıcında 5 ReadTimeout ve ardından 19 iptal çıkışı var;
örneklenmiş RAM/disk rezerv ihlali yok. V5 yalnız bu zaman aşımını en fazla
iki ek denemeyle karşılar ve 18 saat/STOP için hazırdır. 32 V5/20 V4 + 73
eski regresyon testi, lint/format geçti. Yeni uzak oturum başlatılmadı;
kullanıcı VM Stop teyidi verdi. Ürün ZIP/Drive baytları bu arşivde yeniden
kabul edilmedi. 31 Aralık ertelemesi/unknown/negatif false korunur.
Aşağıdaki V4 başlangıç kayıtları tarihsel durumu anlatır.

[Kesinti sonrası bitki örtüsü devamı](VEGETATION_POWER_RESUME_2026-10-11.md)
yeni kullanıcı isteğiyle 17:53 Türkiye'de başladı. Eski süreç/kilit yok;
121 korunan dosya, ISO proof ve Ocak 2021'in 368 ham grubu kontrol edildi.
116 GiB civarı boş disk; küçük EE isteği geçti, kısıtlı kota uyarısı yok.
Yeni job `training_iso_v2_power_resume_20261011_bb85a275`, PID 33832;
başlangıçta üst/çocuklar canlı, `running`, hata dosyası boş. Son snapshot
16 eski ayı yeniden doğruluyor; kabul edilmiş 36 ay korunur. Aynı V2/iki
istek/10 GiB rezerv, 48 saatlik güvenlik sınırı ve seçilmiş aylar tamamlanınca
duruş kullanılır. Önceki 14:45 sınırı doldu; kullanıcı yeni devamı yetkilendirdi.
Aşağıdaki VPN molası kaydı bu yeni çağrıdan önceki durumu anlatır.
15:09:55 UTC sonraki progress geri okumasında 37 ay doğrulanmış ve
Şubat 2021'de running/hata yok; Ocak 2021 bu yeni devamda kapanmıştır.
15:23:41 UTC kaynak zamanlı sonraki snapshot 38 ay/Mart 2021; 18:26 Türkiye
gerçek Windows sorgusunda üst/çocuklar canlı, stderr boş. Ocak/Şubat
manifest, tablo ve aylık readback hash'leri aynı bulundu.

[VPN molası için yerel kuyruk duruşu](VEGETATION_VPN_PAUSE_2026-10-11.md):
kullanıcı isteğiyle 03:22 Türkiye'de kontrollü Ctrl+C;
`interrupted_checkpoints_retained`, eski süreçler ve iki yazıcı kilidi yok.
36 ay (2018–2020) ve runtime pinleri toplam 121 dosya hash'iyle aynı bulundu.
Ocak 2021 kısmi; kullanıcı VPN kapalı bildirimi sonrası kontrollü devam
bekleniyor. Otomatik yeniden başlatma yok; eski 11 Ekim 14:45 Türkiye
süre sınırı korunur. Uydu VM işi bu yerel duruştan etkilenmedi.
Aşağıdaki yerel `running` kayıtları bu kontrollü duruştan önceki durumlardır.

[V4 uzak başlangıç geri bildirimi](GCP_THIRTEEN_HOUR_CONTINUATION_2026-10-10.md#ilk-uzak-çalışma-geri-bildirimi):
kullanıcının 20:39:26 UTC SSH çıktısında doğru V4 hash'iyle `running`,
`remaining_months`, canlı PID 1733 ve hata alanı `None`. Eski aylar geri
okunarak kullanılıyor; yeni çift sıfır ve son kabul edilmiş toplam 28 ay
değişmedi. Yeni son zaman 11 Ekim 12:16:26 Türkiye olarak kaydedilmiş;
normal rezerv kapanışı yaklaşık 11:51–11:56 beklenir. Önceki Cloud Shell
geri okumasında 46.800 saniye/STOP/automaticRestart false doğruydu.
Kaynak kullanıcı çıktısıdır; bağımsız canlı VM/API veya ürün kabulü yapılmadı.
Aşağıdaki hazırlık kaydı bu yeni uzak başlangıçtan önceki durumu anlatır.

[13 saatlik V4 devam hazırlığı](GCP_THIRTEEN_HOUR_CONTINUATION_2026-10-10.md)
kullanıcı isteğiyle tamamlandı. V3/controller'ın sekiz saatlik deadline kapısı
ayrı V4 girişinde 13 saatle sınırlandı; 5 dakika supervisor/20 dakika pipeline
rezervi korunur. İlk geçiş yalnız kabul edilmiş üç V3 finalinin tam hash'ine
izin verir. 20 V4 ve 46 eski regresyon testi, lint/format geçti; V3, 19 donmuş
paket üyesi ve canlı bitki örtüsü kod kimlikleri aynı. VM ayarı değiştirilmedi
ve VM başlatılmadı. Sonuç sayımı hâlâ 28 tam ay; 13 saatlik uzak sonuç yok.

[İkinci V3 oturum arşivi](GCP_SOURCE_AWARE_V3_2026-10-10.md#ikinci-oturumun-kapanışı-ve-gerçek-arşiv-kontrolü)
gerçek baytlarla ağ kapalı kabul edildi: normal süre rezervi duruşu,
başarılı poweroff kaydı; hata alanı yok. Tam ay listesi 21'den 28'e
çıktı (Ağustos 2021–Kasım 2023); Temmuz 2021 1–20 ve Aralık 2023 1–30
kısmi. 1.863 yeni/18 yeniden kullanılan çift, 206 commit ve 262 gün
katalogla tutarlı. Temmuz 21–25'in 45 nominal çift logu günlük kapanış
sayılmadı. Kaydedilmiş disk/RAM rezerv ihlali yok. Kullanıcı indirme
sonrası VM'yi tekrar Stop yaptığını teyit etti. Bu günlük/katalog kabulü;
yeni bilimsel ürün ZIP'leri/Drive baytları ayrıca geri okunmadı. Gözlem
unknown/negatif false ve 31 Aralık ertelemesi korunur; yeni VM işi yok.

Kullanıcının Contributor güncellemesi sonrası [yerel bitki örtüsü devamı](VEGETATION_QUOTA_CHECK_2026-10-10.md#contributor-güncellemesi-sonrası-devam)
başladı: `training_iso_v2_contributor_resume_20261010_5c811bc3`;
19:02:11 UTC üst kayıt `running`, PID 22500 ve geri okuma çocukları canlı.
19:00 prelaunch'ta 265 dosya aynı, küçük EE isteğinde kısıtlı mod uyarısı yok.
İlk ay yeniden doğrulanmış; eski 22 ay korunur. Aynı V2/2018–2023 kapsamı,
iki EE isteği ve 10 GiB rezervle, önceki 24 saat sınırı uzatılmadan
16,631552 saatlik çağrı açıldı; hedef bitiş yaklaşık 11 Ekim 14:40 Türkiye.
Kalan bütün ayların Contributor kotasına sığacağı henüz ölçülmedi.
Aşağıdaki duruş kaydı bu yeni çağrıdan önceki durumdur.

[Bitki örtüsü kota kontrolü](VEGETATION_QUOTA_CHECK_2026-10-10.md): önceki
yerel V2 iş 15:06:30 UTC'de Kasım 2019 hazırlanırken `EEException` ile
durmuş; eski üst/çocuk süreçler yok. 22 tam ay ve son kesimin 91/92 grubu
korunmuş; 265 dosya ve checkpoint sözleşmeleri kontrol boyunca aynı.
Kimlikle küçük hizmet isteği geçti, fakat SDK güncel noncommercial kota
aşımı/kısıtlı mod bildiriyor. Önceki hatanın kesin nedeni bilinmiyor;
internet kesintisi kanıtlanmadı. Tier bilinmiyor; kuyruk yeniden başlamadı,
billing/commercial kayıt değişmedi. Önceki `running` kayıtları tarihseldir.

[Parçalı özellik kaydı ve okuyucu](FEATURE_PARTITION_PILOT_2026-10-10.md)
dört kabul edilmiş eğitim gününde 11.596 hücre-günü aynen geri okudu.
Günlük feature/kalite parçaları ayrı, hash ve anahtar envanteri kayıtlı;
okuyucu bir gün alıyor ve yanlış dönem/bozulmuş dosyayı reddediyor.
47 ilgili test ve ağ kapalı gerçek deneme geçti. 44 girdi değişmedi;
etiket/imputasyon/model veya bütün ay kabulü yok. Bitki örtüsü son yerel
progress kaydı 13:47:37 UTC'de 20 doğrulanmış ay ve Eylül 2019'da
`running` gösteriyor; 136 eski baseline ve iki canlı kod hash'i aynı.

[Habitat–meteoroloji destek ve zor vaka paketi](DECISION_REVIEW_2026-10-10.md)
tamamlandı: 189 desteksiz, 310 kısmi ve 2.400 tam meteoroloji destekli
hücre; 33 habitat/53 olay-senaryo örneği kaynaklarına bağlandı. Uzman
inceleme formu boş, olay/habitat kararı verilmedi. Ağ engellenmiş gerçek
geri okuma ve 39 ilgili test geçti. [Veri seti kabul taslağı](DATASET_ACCEPTANCE_CONTRACT_2026-10-10.md)
eksik değer, dönem kenarı, etiket kanıtı ve son freeze koşullarını ayırır.
12:35:46 UTC yerel progress kaydı 17 doğrulanmış ay ve Haziran 2019
hazırlığında `running` gösteriyor; eski 136 baseline dosyası değişmedi.

[Gün geçişleri ve hedef kabul hazırlığı](TARGET_ADMISSION_REVIEW_2026-10-10.md)
yerelde geçti. Birleştirme artık dört eğitim gününde 11.596 hücre-günü
kapsıyor; kesim/taşıma yaşları ve ayrı pencere eksikleri korundu. Dokuz
eski keşif kataloğunun hedef pencereleri/boş hedefleri geri okundu; 0/1
etiket üretilmedi. 54 ilgili test geçti. Mevcut etiket kabul kapısı kapalı;
olay, ilk hücre, habitat ve negatif gözlem kararları açık.

Veri hazırlıkları sürerken [özellik birleştirme denemesi](FEATURE_JOIN_PILOT_2026-10-10.md)
tamamlandı: 1 Ağustos 2018'in 2.899 hücresinde 27 aday özellik; kaynak
değerleri ve eksikler CSV geri okumasında korundu. Kalite/provenance ayrı,
etiket veya model yok. Ağ engellenmiş gerçek kabul ve 42 ilgili test geçti.
Son yerel bitki örtüsü progress kaydı (10 Ekim 11:53:32 UTC), Mart 2019
dahil 15 ayın doğrulandığını ve Nisan 2019 hazırlığının `running` olduğunu
gösteriyor. 136 eski baseline dosyası ve iki canlı kod hash'i değişmedi.

Kullanıcının yeni VM ps/log/progress çıktısında V3 `running`; PID 1669,
çalışma 9 dakika 20 saniye. Wrapper kimliği doğru, mevcut Ağustos–Ekim
2023 aylarını yeniden kullanma satırları var. Yeni Google sınırı
10 Ekim 19:28:19,420127 UTC (**22:28:19 Türkiye**). İlk kontrol eski
progress/deadline'ı göstermişti; başlangıç geri okumasından sonra yenisi
yazıldı. Bu yeni uzak çalışma kaydıdır; ikinci oturum bitiş kabulü değil.

Yerel bitki örtüsü duruşunun nedeni gerçek dosyalarla yeniden üretildi:
22 Mart 2019'un 20 ham grubunda karışık saniye hassasiyeti varsayılan Pandas
parser'ında hata veriyor. Açık ISO dönüşümü 868 zamanı scalar ile eşleştirdi;
aynı 5.798 satır özgün bilimsel denetimden geçti. 94 girdi ve 11 kaynak
pinleri değişmedi. [Sınırlı düzeltme ve V2 devam](VEGETATION_ISO_RESUME_2026-10-10.md)
hazırlandı; 105 ilgili test ve gerçek eski Ağustos ayı ağ kapalı geri okuması
geçti. Yeni manifest/raporlarda runtime parser kimliği açık tutuluyor.

Yerel V2 iş `training_iso_v2_2018_2023_20261010_50d439a4`, 10 Ekim yaklaşık
14:45 Türkiye saatinde başlatıldı. Gerçek süreç sorgusunda PID 22892 ve
readback çocukları canlı. Son yerel kontrolde üst kayıt `running`, eski
14 ay yeniden doğrulanmış ve Mart 2019'un eksik kesimine geçilmiştir.
Eski 14 ay korunmuş, 136 baseline dosyasının hash'i başlangıç sonrasında aynı.
Yeni çağrı 24 saatle sınırlı; 11 Ekim yaklaşık 14:45'te bütün aylar bitmeden
durabilir. Bilgisayar açık ve uyanık kalmalıdır. Eski süreç veya kilit silinmedi.

Önceki kapanış ve teşhis kayıtları:

İndirilen V3 günlük arşivinin yerel sınır/hash, üç final durumun eşitliği,
dondurulmuş paket kimliği ve katalog/sayaç denetimi geçti. 496.892 bayt,
SHA-256 `19b177afebe1724770307f9e911e103b538ee7a347a283cd294f000cdb5482c7`.
21 tam ay bildirimi ve 2.032 tekil yeni çift satırı katalogla tutarlı.
235 günlük commit satırı var; final listede ayrıca 35 yeniden kullanıldığı
anlaşılan gün bulunuyor. Şubat 2022 27 ve 28 günlerinin her birinde 9/9
yeni çift satırı mevcut, fakat günlük kapanış yok. Ölçümlerde en az 12,46
GiB boş disk/111,47 GiB kullanılabilir RAM; rezerv ihlali kaydı yok.
[Geri okuma ve devam](GCP_SOURCE_AWARE_V3_2026-10-10.md). Bu yalnız
günlük/katalog tutarlılığıdır; bilimsel ürün ZIP'leri ve canlı Drive bu
arşivde ayrıca denetlenmedi. Kullanıcı indirme sonrasında VM'yi tekrar
Stop yaptığını teyit etti. Aynı V3'nin normal rezervden devam koşulu sağlanır;
yeni başlangıç için yeni Google deadline'ı gerekir.

Teşhis öncesindeki bağımsız yerel bitki örtüsü üst raporu `failed_checkpoints_retained`:
14 ay doğrulanmış, Mart 2019 hazırlığı durmuştur. Alt kuyruk RuntimeError,
aylık çocuk logunun güvenli son satırı ValueError bildirir; kök neden henüz
belirlenmedi. Son üst rapor zamanı 10 Ekim 03:14:45,502942 UTC. 11 kaynak
hash'i ilk başlatılan sürümle aynı; bu bulut denetiminde değişmedi. Yeni
yerel kuyruk başlatılmadı, eski kayıtlar silinmedi. Önceki canlı durumlar
aşağıda ölçüm anlarıyla korunur.

İlk uzak kapanış bildirimi:

Son paylaşılan V3 kapanış kaydı `paused_at_runtime_reserve` ve
`Guest poweroff requested: True` bildiriyor. Kullanıcının Cloud Shell
çıktısında VM `TERMINATED`; 10 Ekim 01:58:42,563–09:36:35,528 UTC arasında
7 saat 37 dakika 52,965 saniye çalışmış. Google sınırından 22 dakika önceki
duruş, süre rezervi ve kalan işlerin kapanmasıyla uyumlu. Bu oturum hata
durumu bildirmiyor; bütün eğitim dönemi bitmiş değil.

Uzak listede Mart 2022–Kasım 2023 arasında **21 tam ay** var; önceki 14 aya
Mart–Eylül 2022 yedi ay eklenmiş. Şubat 2022'nin 1–26 günleri ve Aralık
2023'ün 1–30 günleri doğrulanan gün listesinde. Oturum sayacı 2.032 yeni/9
yeniden kullanılan çift; 270 doğrulanan gün yeniden kullanım da içerir.
Şubat'ın kalan günlerindeki çift logları günlük/aylık tamamlanma sayılmaz.
V3/adapter/proof kimlikleri beklenenlerle eşleşiyor. Gözlem unknown, negatif
izin false ve 31 Aralık ertelemesi korunuyor. Bu kullanıcı tarafından
paylaşılan uzak kayıttır; yeni sonuç arşivi henüz indirilip yerelde kabul
edilmedi. [Kapanış kaydı ve günlük toplama](GCP_SOURCE_AWARE_V3_2026-10-10.md).

Önceki başlangıç kaydı:

Kullanıcının son VM ps/log/progress çıktısında V3 üst süreci canlı
(PID 1677, çalışma 2 dakika 14 saniye), durum `running`. Wrapper
`792d774f53c2a7249a10f4111f2f785e08d5bd2a8153e1151c73efe493b5942e`
ve adapter kimliği hazırlanmış sürümle eşleşiyor. Günlük 15 V2 tanısının
korunduğunu ve `december_safe_days` aşamasına girildiğini bildiriyor.
Uygulamanın yeni durma kaydı 10 Ekim 09:58:35,730711 UTC
(12:58:35 Türkiye). Bu kullanıcı tarafından paylaşılan uzak başlangıç
kaydıdır; canlı API sorgusu, yeni raw kaynak başarısı veya oturum sonu
kabulü değildir. İlk kontrol, önceki V2 progress dosyasını göstermişti;
Drive başlangıç kontrollerinden sonra V3 durumu yazılmıştır.

Başlangıçtan önceki hazırlık:

Son indirilen 3.233 bayt gerçek kaynak adapter kontrolü kabul edildi:
203 tarama/1.889 scan–grid satırı, native hücre sayımları ve üç UTC sütununun
nanosaniyeleri eşleşti; girdi hash'leri aynı ve isim alanı geri yüklendi.
[V3 devam sürümü](GCP_SOURCE_AWARE_V3_2026-10-10.md) hazır. Yeni ürünlerin
yöntem/progress kaydında adapter kimliği açık tutuluyor; eski 15 V2 tanısı
baytları korunarak merkezi arşive taşınacak. Eski başarılı checkpoint'ler
yeniden hesaplanmadan doğrulanıyor. 94 ilgili test, gerçek eski checkpoint'in
ağ kapalı V3 tekrar kullanımı ve ayrı fixture provenance biçim kontrolü geçti.
Yeni uzun oturum henüz başlamadı. Kullanıcı son indirme sonrası VM'nin
Stopped olduğunu teyit etti. Negatif etiket yasağı, 31 Aralık 2023 ertelemesi
ve 2025 kapalı test sınırı korunuyor.

Önceki teşhis aşamaları:

Son paylaşılan Cloud Shell sorgusunda VM `TERMINATED`; 9 Ekim
20:43:22–23:10:27 UTC arasında yaklaşık 2 saat 27 dakika çalışmış.
Planlı 10 Ekim 04:43 UTC sınırından önce durmuş. V2 günlükte ilk hata
`SNPP:2022252.2230 ValueError CLASS_ONLY`, ardından çocuk `-9` kodları ve
otomatik poweroff isteği var. Uzak progress Ekim 2022–Kasım 2023 için 14
tam ay, Eylül 1–5 günlerini; 510 yeni/15 yeniden kullanılan çift bildiriyor.
Yeni tam aylık sonuçların yerel kabulü yapılmadı. İlk kaynak hatası için
[ayrı V2 teşhis aracı ve toplama rehberi](GCP_V2_FAILURE_2026-10-10.md) kullanıldı.
Kullanıcı son log alımından sonra VM'yi tekrar Stop yaptığını teyit etti.
İndirilen 8.794 bayt snapshot'ın V2/plan kimlik geri okuması geçti. 3.511
ölçümde en düşük boş disk 13,05 GiB, kullanılabilir RAM 112,08 GiB; ölçümlerde
rezerv tükenmesi görünmüyor. İki kaynak dosyasının boyutu eşleşiyor; alan
çıktıları mevcut, scan çıktıları eksik. Karışık saniye hassasiyetinin Pandas
çözümlemesinde hata üretebilmesi sentetik olarak gösterildi; gerçek kaynağın
kök nedeni bu ilk snapshot aşamasında henüz kanıtlanmadı. Ağ kapalı, tek
kaynakta özgün scan fonksiyonunu
yeniden çalıştıran ayrı araç hazır; 60 ilgili test ve gerçek paket import
kontrolü geçti. Üretim kodu değiştirilmedi, kuyruk yeniden başlatılmadı.
Snapshot indirildikten sonra da VM'nin Stopped olduğu kullanıcıca teyit edildi.

Sonraki 2.824 bayt gerçek kaynak replay JSON'u 184. satırdaki tarih
çözümleme ValueError'ını yeniden üretti. 203 başlangıç zamanından 202'si
kesirli, biri tam saniye; açık ISO çözümleme üç zaman sütununda özgün ham
TAI93 dönüşümüyle nanosaniyesine kadar eşleşti. Girdi hash'leri değişmedi.
[Dar parser düzeltmesi ve son kısa kabul kontrolü](GCP_SCAN_TIME_FIX_2026-10-10.md)
hazır: çalışma anında yalnız özgün scan modülündeki üç UTC çağrısı sarılıyor;
ham zaman ve hücre eşitlik guard'ları korunuyor. 76 ilgili yerel test geçti.
Gerçek kaynakta adapter altında bütün hücre sayımı henüz denenmedi; üretim
başlatılmadı. Kullanıcı son JSON alımından sonra VM'yi Stop yaptığını teyit etti.

Önceki uzak ilerleme kaydı aşağıda zamanıyla korunmuştur:

10 Ekim'de paylaşılan uzak log/progress, V2 devam oturumunun `running` ve
`remaining_months` aşamasında olduğunu gösteriyor. Bu oturumda Mayıs–Kasım
2023 yedi ay doğrulanmış/yeniden kullanılmış; Aralık 2023 1–30 günleri
doğrulanmış gün listesinde. Yeni çift sayacı bu çıktı anında sıfır; önceki
kayıtlar yeniden hesaplanmadan kontrol ediliyor. Liste doğrulama ilerledikçe
genişliyor; önceki ayların silindiği veya bütün sonuçların yerel kabul aldığı
anlamına gelmez. Durma sınırı 10 Ekim 2026 04:43:15 UTC (07:43:15 Türkiye).
Bu bilgi kullanıcı tarafından paylaşılan uzak çıktıdır; canlı API sorgusu değildir.

VM çalışırken bağımsız yerel özellik hazırlığı sürüyor. [Veri setine geçiş
planı](DATASET_READINESS_2026-10-10.md), hazır parçaları, bitki örtüsü ölçeklemesini
ve olay/etiket/birleştirme kabul adımlarını ayırır. Son yerel kabul kaydında
Ocak–Nisan ve Ağustos 2018 beş ay, toplam 875.498 günlük aday satır mevcut.
2.899 hücrede ayrı 30/60 günlük pencereler kullanılıyor. [Kış–yaz incelemesi](VEGETATION_TRAINING_SUPPORT_2026-10-10.md)
Şubat kısa penceresinde %13,845 destek eksikliği gösterdi; eksikler korundu.
72 eğitim ayının beşi hazırdır. [Sınırlı kuyruk](VEGETATION_PERIOD_QUEUE_2026-10-10.md)
doğrulanmış yeniden kullanım, süre ve disk denetimleriyle hazır. Sonrasında
[otomatik toplu hazırlık](VEGETATION_TRAINING_AUTORUN_2026-10-10.md) başladı:
2018–2023 seçili, dört saatlik alt kuyruklar, toplam 24 saat sınırı ve
10 GiB disk rezervi. 10 Ekim 02:45 Türkiye saati civarındaki yerel süreç/log
ve kabul kontrolünde `running`, Mayıs 2018 hazırlanıyor. Yeni çağrıda Ocak–Nisan
doğrulanmış; Şubat yeniden kullanılmış, önceki Ağustos kabulü korunuyor.
Kalan 67 ay dahil aktif ay için iki yeni ay ölçümünden yaklaşık 24–28 saat
ek süre öngörülüyor; kaynak değişimi ve tekrar geri okuma nedeniyle garanti değil.
24 saatlik çağrı sınırı 11 Ekim 01:38 civarı; bütün aylar bitmeden durabilir.
Bütün dönem seri ve tarihsel erişim doğrulaması tamamlanmadı.

Bitki örtüsü kuyruğu sürerken [habitat kapsamı ön incelemesi](HABITAT_REVIEW_2026-10-10.md)
tamamlandı. Statik 2.899 hücrenin tamamı korundu; 15 keşif eşiği karşılaştırıldı.
2017 haritasında 10 tamamen su sınıfı hücre ve önceki 17 küçük arazi destek
işareti görüldü. 28 ilgili test ve ayrı sınıf-formülü geri okuması geçti.
Habitat uygunluğu seçilmedi, etiket üretilmedi. 02:52 Türkiye saati sorgusunda
arka plan üst süreci canlı, Mayıs hazırlanıyor; üretim kaynak hash'leri değişmedi.

[Olay gruplaması geri okuması](EVENT_GROUPING_REVIEW_2026-10-10.md) eğitimdeki
30.295 adayın dokuz eski gruplama senaryosunu ayrı kodla eşleştirdi. Uzun
zincirler, ilk anda çok hücreli gruplar ve dönem kenarları inceleme işaretleriyle
korundu; nihai olay veya etiket ilan edilmedi. 56 ilgili test geçti.
03:14 Türkiye saati süreç sorgusunda bitki örtüsü işi canlı, Mayıs kabul edilmiş
ve Haziran hazırlanıyor; önceki Ağustos dahil altı ay/1.055.236 aday satır kayıtlı.
Kalan 66 eğitim ayı aktif Haziran'ı içerir; tüm dönem tamamlanmış değildir.

## Önceki oturumun kapanış incelemesi — 9 Ekim

Kaynak uyuşmazlığına duyarlı devam oturumu kapandı. Paylaşılan Cloud Shell
instance sorgusunda VM `TERMINATED`; 9 Ekim 2026 10:39:32–18:13:05 UTC arasında
yaklaşık 7 saat 33 dakika çalışmış. Son launcher/progress normal rezerv
duruşu yerine `failed_checkpoints_retained`, `RuntimeError` bildiriyor;
başarısız ay Kasım 2022, kaydedilen son aşama `pair_publication`.
Kapatma isteği başarılı görünmüş; temel hata nedeni henüz doğrulanmadı.
İndirilen teşhis arşivinde Kasım planı ve kalan 19 tam çift ZIP'in bilimsel
geri okuması geçti; 10 görev tamamlanmamış. Kaydedilmiş disk/RAM rezerv
ihlali yok. Arşivde çocuk hata ayrıntısı bulunmadı. İndirilen salt okunur Drive
teşhisi geçti: Kasım manifesti eşleşiyor, kota yeterli; 19 yerel çift henüz
uzak payload/completion olarak yayımlanmamış. Teşhis bytes/hash'leri yerel
arşivle eşleştirildi. Geçmiş hata nedeni açık; tekrar hatada güvenli tanı
kaydeden ayrı V2 devam sürümü hazırlandı. 9 Ekim'deki yerel hazırlık sırasında
gerçek yeni oturum henüz başlamamıştı; sonraki uzak durum yukarıda ayrı kaydedildi.
Son uzak progress Aralık 2022–Kasım 2023 on iki tam ay listeliyor;
Kasım 2022 1–8 ve Aralık 2023 1–30 günleri de kayıtlı. Bu yeni oturumun
tam aylık çıktıları henüz yerelde ayrıca kabul edilmedi.

Son paylaşılan oturum sayacı 1.989 yeni çift ve 10 yeniden kullanılan çift;
250 gün bu oturumun doğrulanan gün listesinde. Önceki tam aylara ait günler
bu oturum sayacında ayrıca yer almıyor.
Uzak ilerleme kaydındaki durma zamanı 9 Ekim 2026 18:39:24 UTC
(21:39:24 Türkiye saati). Sekiz saatlik sınır, bütün veri setinin bitiş tahmini değildir.
[Çalışma ve kaynak erteleme rehberi](GCP_SOURCE_AWARE_CONTINUATION_2026-10-09.md).
[Kapanma incelemesi ve dosya toplama adımları](GCP_CONTINUATION_FAILURE_2026-10-09.md).
[V2 devam adımları ve karar sınırı](GCP_SOURCE_AWARE_V2_2026-10-09.md).

31 Aralık 2023'te `SNPP:2023365.0106` ve `SNPP:2023365.1048` için gerçek
geolocation işleme sürümü uyuşmazlığı açık. Gün ertelendi; Aralık tam ay
sayılmıyor ve `full_training_complete=false` korunuyor. NASA FIRMS Type
yazışması ayrı bir konudur; inceleme bildirimi teknik teyit değildir.

## Tamamlanmış altyapı ve kanıtlar

16 Ekim özet düzeltmesi: aşağıdaki aday üretim durumu kayıtlı 14 Ekim
tamamlanmalarıyla uzlaştırıldı. Eski altı ay/66 kalan ay başlangıç bilgisi
tarihsel raporlarda korunur; güncel bitki örtüsü kuyruğu durumu değildir.
Bu özet geçmiş içerik denetimlerini bugün yeniden yapılmış saymaz.

| Alan | Durum | Sınır |
|---|---|---|
| Coğrafi altyapı | Dört il ve 2.899 hücre hazır | Model için bitki örtüsü uygunluk seçimi açık |
| Meteoroloji | 2018–2024; 2.557 gün, 7.412.743 hücre-gün denetlendi | Eğitim 6.351.709; doğrulama 1.061.034; gerçek zaman erişimi doğrulanmadı |
| Örtü ve arazi | 2.899 statik hücrede yedi örtü/beş topografya sütunu aday takvime bağlı | Tam su dışlaması ayrı; kalan 2.889 hücre nihai habitat kabulü değil; tarihsel erişim sınırı açık |
| Bitki örtüsü | 72 eğitim ayı; 30/60 günlük NDVI/NDMI dört aday sütun olarak hazır | NaN'lar korunur; görüntü yaşı/destek ve gerçek doldurma yöntemi ayrı değerlendirilir |
| FIRMS | İki sensörden 33.255 aday tespit | Bağımsız yangın sayısı veya nihai etiket değil |
| Olay ön incelemesi | 30.295 eğitim adayının dokuz gruplama grafiği geri okundu; ilk zaman/hücre/pencere ayrı denetlendi | Zincirleme ve kaynak belirsizlikleri açık; nihai olay kimliği ve etiket yok |
| Gözlem alanı | 72 aylık tablo ve tam eğitim takviminin önceki denetimi; 156 birimde alan/zaman pilotu | İki kaynak günü açık; yaklaşık geometri ve unknown; negatif etiket izni yok |
| Hızlandırma | Aynı VM baz ortalamasına karşı 1,4655 kat throughput | Üç günlük deney; tüm dönem veya donanım etkisi garantisi değil |
| Model | Henüz eğitilmedi | Başarı yüzdesi veya operasyonel kullanım iddiası yok |

Birincil rapor bağlantıları [kanıt dizininde](research/EVIDENCE_REGISTER.md).
[Arazi hazırlığı ve bitki örtüsü örneği](LANDSCAPE_PREPARATION_2026-10-09.md)
yerelde tamamlandı; VM'deki yangın gözlem üretiminden bağımsızdır.
[Mevsim ve görüntü yaşı karşılaştırması](VEGETATION_WINDOW_REVIEW_2026-10-09.md)
da yerelde denetlendi. 30 ve 60 günlük ayrı aday özelliklerin iki eğitim
ayındaki günlük eşleştirme ve destek/yaş incelemesi 10 Ekim'de geçti. Bu başlangıç
denemesi tek başına bütün dönem kabulü sayılmadı; 14 Ekim'de 72 aylık aday
özellik takvimi tamamlandı. 16 Ekim envanterinde günlük dosya varlığı/boyutu
ve bağlı metadata tekrar kontrol edildi; etiket veya operasyonel kullanım kabulü yok.
Üretim boyunca `daily_observation_status=unknown` ve
`negative_label_permitted=false` geçerli. 2025 final testi kapalıdır.

## Sonraki aşamalar

1. Kaynak semantiği, olay/ilk hücre/habitat, gözlem-negatif ve dönem kenarı
   protokolünü somut kanıtlarla sonuçlandırmak; yeni kurum yanıtını varsa incelemek.
2. İki eksik kaynak gününü/pencere etkisini ayrı tutarak kabul edilen protokolle
   hedef parçalarını oluşturmak; 72 aylık özellik kuyruğunu yeniden açmamak.
3. Beş parçanın güncel son kontrolünü yapmak ve rapor hash'ine bağlı açık
   araştırmacı onayından sonra nihai birleştirmeyi çalıştırmak.
4. Gerçek eğitim/kalibrasyon girişini ve ayrıca 2024 doğrulama hazırlığını
   kabul edilmiş parçalara bağlamak; mevcut teknik provaları gerçek deney saymamak.
5. Dondurulmuş model/protokolle 2025 final değerlendirmesi ve sonraki ürün aşamasına geçmek.

## Başvuru ve kaynak yönetimi

2209-A başvurusunun bitirme danışmanıyla hazırlanması; başvuru metnine yaklaşık
1–2 hafta sonra başlanması planlanıyor. Şu anda başvuru yapılmış veya danışman
onayı alınmış değil. [Hazırlık planı](research/2209A_PREPARATION.md).

Free Trial dışına çıkılmaması ve kişisel ödeme oluşmaması sınırı korunuyor.
VM Stop, disk ve diğer kaynakların silindiği anlamına gelmez. Kalıcı sonuçlar
doğrulandıktan sonra [tam kaynak temizliği](GCP_FINAL_CLEANUP.md) uygulanacak.

## Önceki kayıtlar

Güncel rapor sadeleştirilirken önceki ayrıntılı kayıtlar
[tarihsel durum dosyasında](STATUS_HISTORY_2026-10-09.md) korunmuştur.
Günlük çalışma ayrıntıları [araştırma günlüğündedir](../Diary/README.md).

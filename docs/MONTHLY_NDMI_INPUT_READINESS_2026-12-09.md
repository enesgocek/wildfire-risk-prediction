# Eğitilmiş aylık modelin kullanım girdileri

9 Aralık 2026. Eğitim veri seti ve seçilmiş model korunmuştur. Bu iş,
modeli yeni bilgiyle kullanmadan önce aynı 28 girdiyi aynı anlamla
hazırlama kontrolüdür. Yeni eğitim veya nihai veri birleştirmesi yapılmadı.

## Gerçekleştirilen kontrol

`monthly_ndmi_inference.py` sunucu içinde hazırlanmış girdi paketini
kontrol eder. Genel kullanıcının gönderdiği keyfî sayılar veya yöntem
adları doğrulanmış kaynak kabul edilmez; kaynak dosya/kimlik denetimi
ayrı gerekliliktir. Bu modül henüz herkese açık servis değildir.

| Girdi grubu | Sayı | Korunması gereken anlam |
|---|---:|---|
| Meteoroloji | 11 | ERA5-Land yerel pikselleri, AOI alan ağırlığı, aynı saat aralıkları ve tam destek |
| Arazi/örtü | 12 | Kabul edilen sabit 2017 referansı ve arazi yöntemi; güncel orman haritası iddiası yok |
| Uydu | 4 | Landsat 8 C2 T1 L2, önceki 30/60 günün NDVI ve NDMI özetleri |
| Bilinen takvim | 1 | Aylık yeniden başlayan haftalık kesimlerden hesaplanan hedef sonuna uzaklık |

Sıcaklık Celsius, rüzgâr m/s, yağış mm olmalıdır. Önceki 24 saatin son
örneği kesimden bir saat öncedir. Yağış saat etiketi önceki saatlik
birikime ait olduğundan birikim aralığı ayrıca kontrol edilir. Rüzgârın
saatlik maksimum hızı rüzgâr hamlesi/gust değildir. Uydu QA maskesi,
ölçekleme, pikselde zamansal medyan ve alan ağırlığı değiştirilemez.

Önceki iki uydu penceresinin desteği en az 0,80 olmalıdır. Yaklaşık
destek oranı 1'i aşıyorsa işaret korunur, yapay olarak 1'e kesilmez.
Eksik, yanlış birimli, gelecek görüntülü veya farklı kaynak yöntemli
paket model çalışmadan reddedilir. Tahminde gelecek hedef değeri veya
gelecek gözlem kalitesi istenmez: bunlar kullanım anında bilinemez.

16 sentetik davranış testi geçti. Sahte model kullanan ret testleri,
reddedilmiş girdinin tahmin fonksiyonuna ulaşmadığını denetledi.
Tarih takvimi, kapalı 2025 referansı, çıktı değişiminin NDMI'ye geri
eklenmesi ve gerçek sıfır yağışın korunması da kontrol edildi.

## Kabul edilmiş ayrı parçalardan gerçek geçmiş prova

1 Haziran ve 1 Eylül 2022 için dört ilde birer referans konuma yakın
hücre istendi. Hava, uydu girdisi ve statik bağlam kabul edilmiş ayrı
parçalardan okundu; yalnız girdi ve anahtar sütunları kullanıldı.
Yeni birleşik eğitim veri seti oluşturulmadı. Hedef dosyası ve gelecek
kalite sütunları okunmadı. 2023 ve 2025 değerleri açılmadı.

Antalya, Muğla ve Mersin'de toplam altı hücre–tarih anahtarı provaya
girdi. **168 girdi karşılaştırmasında en büyük fark 0**; seçili sabit
modelin altı tahmini de kayıtlı 2022 tahminleriyle **0 fark** verdi.
İzmir'deki seçilmiş `C522/R908` hücresinin iki günü kabul edilmiş ana
2022 satırları arasında bulunmadığından atlandı; başka örnek seçilerek
bu eksiklik gizlenmedi. Sonuç bütün konumların canlı uyumu değildir.

Prova: `outputs/reports/dataset/monthly_ndmi_inference_replay_v1/20261209T153106Z_0e05606a/readback.json`.
Ayrı geri okuma: aynı klasörde `audit.json`; 16 bağlı dosya/kimlik ve
kayıt aritmetiği doğrulandı. Güncel küçük kayıt:
`configs/monthly_ndmi_inference_readiness_v1.json`.

## Güncel kaynakta ölçülen durum

Muğla `E6933_5K_V1_C546_R883` çevresinde anonim üç küçük HTTP isteği
yapıldı: Landsat koleksiyonu, yakın tarihli katalog araması ve
ERA5-Land seçili açık meteoroloji aynası. Toplam yaklaşık bir saniye;
uydu rasteri indirilmedi ve güncel girdiyle model çalıştırılmadı.

| 21 Kasım–4 Aralık 2026 hava yanıtı | Dolu / beklenen saat |
|---|---:|
| Sıcaklık | 312 / 336 |
| Çiy noktası | 312 / 336 |
| Toprak suyu, 0–7 cm | 312 / 336 |
| Rüzgâr | 0 / 336 |
| Yağış | 0 / 336 |

Yanıtın koordinatı 37,1°K / yaklaşık 28,3°D, saat dilimi UTC; yükseklik
düzeltmesi kapalı istendi. Son gün üç değişkende de boştu. Bu yanıt,
aynı başlıklı sütunları doğrudan model girdisi yapmaya yeterli değildir.
Boş alanlar sıfıra çevrilmedi, farklı model/sağlayıcıyla doldurulmadı.

Landsat 8/T1 araması beş sahne döndürdü; en yeni edinim 16 Kasım 2026,
katalog oluşturulma alanı 28 Kasım. Tarihsel edinim zamanı ile dosyanın
gerçekten kullanılabilir olduğu zaman ayrıdır. Bu bir ayna ve tek
konum sorgusudur; başka yerde daha yeni görüntü olmadığını kanıtlamaz.
Bulut oranı sahne metadata'sıdır, yerel 0,80 destek kabulü değildir.

Resmî USGS kataloğundaki ikinci küçük kontrol ilk 200-dışı yanıtta
tekrar denemeden durdu. Kaydedilmemiş HTTP kodu veya erişim nedeni
uydurulmadı. Ücret yansıtabilecek Requester Pays varlığı indirilmedi.

Ham sonuçlar: `monthly_ndmi_current_sources_v1/20261209T151820Z_3ab43e2f`
ve `official_landsat_freshness_v1/20261209T152114Z_d929dcc3`.
Dosya hash'leri ayrı geri okumada doğrulandı.

## Sıradaki gerçek bağımlılık

Resmî CDS ERA5-Land zaman serisinde önce aynı yerel pikselin 2022
14 günlük parçası, ardından 2026 yakın tarih parçası hazırlanmıştır.
İkişer tarihli toplam iki küçük istek; altı ham değişken, bölüm başına
336 saat. Kullanıcı hesabıyla giriş gerekiyor; yerelde CDS ayar dosyası
bulunmadığı yalnız dosyanın varlığına bakılarak kontrol edildi,
kimlik bilgisi okunmadı. Henüz istek gönderilmedi.
[Somut seçimler ve klasör](ERA5_LAND_SMALL_DOWNLOAD_2026-12-09.md).

ERA5-Land geciken yeniden analizdir; ARCO ürünü saatlik yağış artışını
hazır verir. Bu nedenle ikinci kez fark alınmaz ve bugünün ileri hava
tahmini sayılmaz. [Resmî güncel yöntem ve erişim rehberi](https://confluence.ecmwf.int/spaces/CKB/pages/536218894/ERA5-Land%2Bhourly%2BAnalysis%2BReady%2BCloud%2BOptimised%2BARCO%2Bdata%2Bon%2Bsingle%2Blevels%2Bfrom%2B1950%2Bto%2Bpresent%2BProduct%2BUser%2BGuide%2BPUG).

Yakın tarihli parçanın gelmesi tek başına aylık modelin canlı kabulünü
sağlamaz. Kaynak gecikmesi nedeniyle başlangıcı geçmişte kalabilen
hedef penceresi açıkça gösterilir; tam gelecek ay tahmini diye
etiketlenmez. Günlük ileri hava tehlikesi ayrı EFFIS yolunda kalır.
Yeni veri kaynağına geçme veya yeni gecikmeli hedef tasarlama sessiz
yöntem değişikliği olarak uygulanmaz. Web geliştirmesine başlanmadı.


## Aynı oturumdaki sonraki gelişme: resmî dosya alındı

Kullanıcı CDS hesabına girebildiğini bildirdi ve tarayıcıyı kısa süre
kullanıma bıraktı. Asistan formu hazırladı; takvim kutularının görsel
değeriyle gerçek istek kodunun farklı kaldığını fark ederek geniş
varsayılan isteği göndermedi. Gerçek klavye girdisi ve istek özetiyle
altı değişken, 37,1/28,3 ve iki haftalık aralık doğrulandı.

18–31 Mayıs 2022 isteği CDS'de başarılı oldu; **86.749 baytlık ZIP**
indirildi, proje ham klasörüne kopyalandı. Dört NetCDF içindeki altı
ham değişkenin her birinde **336 sonlu ve tekil UTC saat**, doğru yerel
koordinat ve beklenen birim bulundu. Okuyucu yalnız h5py 3.15.1 paketini
PyPI'dan mevcut ortama ekledi; model paketleri değiştirilmedi.

Aynı hücrenin kabul edilmiş eski hava parçasıyla 11 özet karşılaştırıldı.
En büyük sıcaklık mutlak farkı yaklaşık **0,00001564 °C**; rüzgârda
**0,000000052 m/s'den**, yağışta **0,000000206 mm'den** küçük; toprak
suyunda sıfır. Bunlar bu tek hücre/tarihte gözlenen farklardır; genel
kaynak eşdeğerliği veya üretim kabulü eşiği ilan edilmedi. Yeni kaynaktan
model tahmini üretilmedi. Yağışa ikinci fark alma uygulanmadı.

15–28 Kasım 2026 isteği de gönderildi; son görülen durum **Accepted**.
Ardından kullanıcı Escape ile tarayıcı denetimini durdurdu. Daha fazla
UI işlemi yapılmadı; ikinci isteğin tamamlanması veya ikinci dosyanın
inmesi doğrulanmış değildir. API anahtarı alınmadı, yeni lisans kabulü
yapılmadı; sayfada lisans zaten Accepted görünüyordu.

Yerel sonuç: `outputs/reports/dataset/era5_land_source_pilot_v1/20261209T155027Z_e50f7d14/readback.json`.
Sonraki adım ikinci küçük dosyanın alınması ve aynı teknik kontroldür;
eğitim veri seti ve seçilen model değişmemiştir. Uydu güncelliği/destek
ve gecikmeli model girdisinin ürün yorumu ayrıca açık kalır.

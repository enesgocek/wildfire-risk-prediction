# Orman Atlası arazi, yağış ve FWI kaynak kontrolü

## Yerel uygulama

Tarih seçimiyle sıcaklık, bağıl nem ve rüzgârın yanında toplam yağış da
gösterilir. Open-Meteo her yağış değerini önceki saatin toplamı olarak
döndürür. 00.00 değeri bu nedenle bir önceki güne yazılır. Eksik bir
saat veya yanlış birim varsa yağış alanı boş durumunu korur. Dört il
örneğinde 10–16 Aralık için 28 tam günlük toplam okundu. Muğla örneğinde
10 Aralık 3,4 mm, 11 Aralık 21,8 mm tahmin edildi.
[Saatlik veri tanımı](https://open-meteo.com/en/docs/ecmwf-api)

Arazi kartı, haritada seçilen tek çalışma hücresinin kapsanan bölümü
için 2017 Copernicus orman/çalılık, tarım ve yapılaşma paylarını; SRTM
ortalama yükselti ve eğimini sunar. 2.889 hücrenin örtü tablosu
kullanıldı. Mevcut alan yakınlık kontrolünde işaretli 14 hücrede
yükselti ve eğim gizlenir. Sınır noktasında komşu hücre seçilmez.
Muğla örneğinin 25 km² alanında 2017 orman/çalılık payı %66,3,
ortalama yükselti 713,1 m, ortalama eğim 8,8°.
[Örtü ve arazi hesapları](LANDSCAPE_PREPARATION_2026-10-09.md)

69 ilgili Python testi geçti. 320/390/1440 piksel tarayıcı
kontrollerinde yatay taşma görülmedi. Muğla'da gün değişimi yağış
değerini, Mersin'e geçiş örtü ve arazi kartını güncelledi. Örnek
senaryoda canlı hava ve arazi kartları gizlendi. Deniz kontrolünde
hava isteği ve arazi özeti oluşmadı.

## NASA'nın tarihli FWI kaynağı

NASA NCCS dizininin kontrol anındaki son listelenen koşusu 7 Aralık
2026 00.00 UTC idi. Sağlayıcı dosya adı kılavuzu koşu başlangıcı ile
tahmin tarihini ayrı tanımlıyor. Bu koşu için 8–15 Aralık dosyaları
listelendi. 10, 11 ve 15 Aralık NetCDF dosyaları yerelde okundu.
Üç dosya 51.630.720 bayt tuttu. Küçük kısmi okuma denemesi 206 döndü.
NetCDF içindeki `time` alanı mutlak takvim başlangıcı taşımıyor.
Dosya `History` saatinin zaman dilimi belirtilmemiş. HTTP
`Last-Modified` alanı, yayımlanma zamanının doğrulaması olarak kullanılmadı.
[NASA veri erişimi](https://data.giss.nasa.gov/impacts/gfwed/)
[Dosya adı kılavuzu](https://portal.nccs.nasa.gov/datashare/GlobalFWI/v2.0/20181216.README.txt)

| Tahmin tarihi | Koşudan itibaren | 2.889 hücre temsil noktasında FWI var | Mersin örneği |
|---|---:|---:|---|
| 10 Aralık | 3 gün | 1.440 (%49,8) | Eksik |
| 11 Aralık | 4 gün | 1.649 (%57,1) | Eksik |
| 15 Aralık | 8 gün | 1.250 (%43,3) | Eksik |

Antalya, İzmir ve Muğla'nın seçili noktalarında üç dosyada da sayı
bulundu. Karşılaştırma, 0,3125° boylam ve 0,25° enlem aralıklı
NASA ızgarasındaki en yakın açısal merkeze göre yapıldı. Tekrarlanan
NASA hücreleri mümkün olduğundan kapsama sayısı farklı NASA piksel
sayısı olarak yorumlanmaz. Eksik değere komşudan sayı taşınmadı.
Örneklem, düşük kapsama ve eski model başlangıcı nedeniyle NASA'yı
ana kaynak olarak desteklemiyor. Bu bir kış koşusudur.

Teknik kayıt
`outputs/reports/dataset/atlas_nasa_fwi_probe_v1/20261209T224521Z_65d25269/readback.json`.
Dosya kimlikleri ve nokta sonuçları kayıtlı. UTC klasör tarihi
9 Aralık, Türkiye saatiyle çalışma günü 10 Aralık'tır.

## Günlük sınıf için diğer yollar

MGM, MEUS sisteminde 4,5 km çözünürlükte üç günlük tahmin ürettiğini
ve OGM ile paylaştığını belgeliyor. Açık sayısal ürün ve kullanım
koşulu doğrulanmadı. KTÜ/OGM TOYTOS uygulamasının duyurusunda
ilçelere göre tahmin belirtiliyor. Kamuya açık sunucu bu kontrol
sırasında zaman aşımına uğradı. Kaynak değişimi için sayı değişkeni,
başlangıç ve geçerlilik saatleri, kapsama ve kullanım koşulu gerekir.
[MGM raporu](https://www.mgm.gov.tr/FILES/genel/raporlar/2024%20MetAfet%20Degerlendirme%20Raporu_V1.pdf#page=104)
[KTÜ duyurusu](https://www.ktu.edu.tr/ormankoruma/duyuru/prototip-guncel-meteorolojik-yangin-risk-ve-tehlike-potansiyeli-sunucusu-kullanima-acilmistir)

Standart FWI hesabı önceki günün yakıt nemi kodlarını taşır. Saatlik
hava tahmini tek başına bu başlangıç durumunu sağlamaz. Yerel bir
hesap doğrulaması için kesintisiz havanın, önceki durumun, kış
kurallarının ve aynı gün/konumdaki referansın birlikte sınanması
gerekir. Ürün takviminde EFFIS sınıfı hâlâ kaynak doğrulamasını
bekliyor. [FWI yöntemi ve değerlendirmesi](https://nhess.copernicus.org/articles/20/1123/2020/)

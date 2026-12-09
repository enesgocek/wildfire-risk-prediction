# Aylık bitki örtüsü modeli: ilk eğitim ve ayrı yıl sonucu

9 Aralık 2026. Araştırmacı model eğitimlerini ve değerlendirmeyi kendi
terminalinde çalıştırdı. Asistan kod/yönerge hazırladı, kayıtları ve
dosya kimliklerini kontrol etti. Bu raporda yeni eğitim, tahmin veya ham
tahminlerden hata hesabı yapılmadı. Kapsam geriye dönük gözlenen NDMI'dır.

## Tamamlanan çalışma

2018–2021'in 357.962 ana kaydı ve 28 girdisiyle iki XGBoost denemesi
yapıldı. İlk denemede en fazla 300, ikincide 600 ağaç vardı; diğer
ayarlar aynıydı. 2022'nin 86.655 ayar kaydında önceden belirlenen düşük
MAE kuralıyla 600 ağaçlı model seçildi. Seçim 2023 puanlamasından önce
`configs/monthly_ndmi_frozen_selection_v1.json` içinde hash ile sabitlendi.
600 ağaç üst sınırdır; daha fazla ağacın faydasız olduğu kanıtlanmadı.
Bu rapor sonrası 2023 sonucuna bakarak ayar değiştirilmedi.

| Rol / yöntem | Satır | MAE | RMSE | Aynı roldeki basit yönteme göre MAE hata azalması |
|---|---:|---:|---:|---:|
| 2022 ayar / geçmiş NDMI sabit | 86.655 | 0,024526 | 0,034230 | — |
| 2022 ayar / 300 ağaçlı XGBoost | 86.655 | 0,020215 | 0,028281 | %17,58 |
| 2022 ayar / 600 ağaçlı XGBoost | 86.655 | 0,019576 | 0,027430 | %20,18 |
| 2023 ayrı değerlendirme / geçmiş NDMI sabit | 86.498 | 0,027258 | 0,038752 | — |
| 2023 ayrı değerlendirme / sabit 600 ağaçlı XGBoost | 86.498 | 0,021642 | 0,031138 | %20,60 |

MAE ve RMSE NDMI indeks birimidir; küçük değer daha iyidir. 2023'teki
RMSE hata azalması %19,65'tir. Model bu adımda yeniden eğitilmedi;
karşılaştırma her iki yöntem için aynı 2023 kayıtlarını kullanır.

## Aylık bulgu ve gerçek kapsam

Değerlendirme kesimleri **1 Ocak–29 Kasım 2023**, 2.385 farklı araştırma
hücresi ve 11 aydır. Hedef döneminin rol sınırını aşmaması ve mevcut
kaynak takvimi nedeniyle Aralık kesimleri yoktur. Sonuç bütün 12 ayın,
2.889 havuz hücresinin veya eksik/kalite nedeniyle ayrılmış örneklerin
tamamını temsil eder diye sunulmaz. Aylar kesim tarihinin UTC ayıdır;
hedef tek günlük görüntü değil gelecekteki 30 günlük NDMI özetidir.

| Kesim ayı | Satır | Model MAE | Basit yöntem MAE | MAE hata azalması |
|---|---:|---:|---:|---:|
| Ocak | 7.396 | 0,023627 | 0,025648 | %7,88 |
| Şubat | 4.417 | 0,026837 | 0,032737 | %18,02 |
| Mart | 5.084 | 0,036586 | 0,039084 | %6,39 |
| Nisan | 5.310 | 0,029560 | 0,034090 | %13,29 |
| Mayıs | 4.787 | 0,035824 | 0,046115 | %22,32 |
| Haziran | 6.521 | 0,026241 | 0,036140 | %27,39 |
| Temmuz | 10.896 | 0,015045 | 0,021863 | %31,19 |
| Ağustos | 11.669 | 0,011499 | 0,017245 | %33,32 |
| Eylül | 11.200 | 0,014545 | 0,018254 | %20,32 |
| Ekim | 10.312 | 0,017596 | 0,023681 | %25,70 |
| Kasım | 8.906 | 0,028141 | 0,033599 | %16,24 |

Mevcut 11 ayın her birinde hem MAE hem RMSE daha düşüktür. En yüksek
model MAE'si Mart'ta, en düşük Ağustos'tadır. Yaz aylarındaki katkı
mevsimsel bir gözlemdir; sebebi bu tablodan belirlenemez. Genel %20,60
aylık yüzdelerin basit ortalaması değildir; bütün örneklerin kayıtlı
hatalarından hesaplanmıştır. Aylık sayılar toplamı ve ağırlıklı MAE/
karelerden birleştirilen RMSE genel sonuçla uyuşmuştur.

## Sonucun desteklediği iddia

Sabit model, seçilmiş kalite koşullarını geçen 2023 örneklerinde gelecek
NDMI özetini geçmiş özetle aynı kabul eden basit yönteme göre daha düşük
hata vermiştir. Bu karşılaştırma, aylık uydu indeksi araştırması için
ölçülmüş bir sonuçtur. Gerçek tutuşma olasılığı, yakıt nemi yüzdesi,
kesin konumda yangın güvenliği veya canlı ürün doğruluğu değildir.

2023 önceden teknik veri kontrolünde görülmüştür; kör test diye sunulmaz.
Zaman ayrımı vardır, yeni bölgelerde coğrafi dış değerlendirme yoktur.
Tekrarlanan hücreler/örtüşen pencereler bağımsız örnek sayılmadı; bağımsız
örnek varsayımıyla güven aralığı veya anlamlılık iddiası üretilmedi.
Mevsimsel ikinci referans, değişken gruplarının ayrı katkısı ve yardımcı
kalite eşiklerinde başarım henüz ölçülmedi. Bütün değişkenlerin tek tek
faydalı olduğu veya modelin olası en iyi model olduğu söylenmez.
2025 final verisi kapalıdır; eski yangın/PU sonuçları değiştirilmedi.

## Ürüne geçişte sıradaki teknik işler

Bu ilk eğitim ve ayrı yıl karşılaştırması tamamlandı. Canlı ürün için
ayrı girdi/erişim kontrolleri sürer; bu sonucun üzerine yeni yangın etiketi
veya ortak ağırlıklı risk puanı eklenmez.

1. **Aylık modelin girdileri:** 11 hava girdisi için geçmiş zaman aralıkları,
   birimler ve erişim zamanı; dört uydu girdisi için geçmiş 30/60 günün
   aynı özetleme yöntemi ve gözlem yaşı; 12 statik alan için harita sürümü;
   bir takvim girdisi için kabul edilmiş uç ufku korunacak. ERA5-Land
   yeniden analizini güncel hava tahminiyle doğrudan değiştirmek bu
   deneyde doğrulanmadı. Mevcut `forecast_inputs.py` örneği nokta/saatlik
   hava yapısını kontrol eder; 28 girdili bu modelin kabul edilmiş canlı
   okuyucusu değildir.
2. **Günlük hava tehlikesi katmanı:** mevcut EFFIS incelemesi metadata
   düzeyinde; sayısal değer, kaynak zamanı, kullanılabilir gün aralığı ve
   konumsal destek ayrı doğrulanacak. Bu katman aylık NDMI modelinin
   skoru ile ağırlıklı tek puana dönüştürülmeyecek.
3. **Teslim bağlantıları:** web sitesi canlı erişimi doğrulanan gün ve
   konumlarla hazırlanacak; görünüm/akış kararlarını araştırmacı verecek.
   Geçmiş sonuçların Power BI incelemesini araştırmacı adım adım yapacak;
   mevcut sonuç tablosunun hazır olması PBIX dosyasının tamamlanması değil.

Bu üç madde yeni model deneyi, indirme, dış iletişim veya canlı yayımlama
yapıldığı anlamına gelmez. Veri güncelliği bilinmeyen örnek otomatik
olarak güvenli/yeşil sınıfına çevrilmez.

## Denetim ve sonuç kimlikleri

Tek özet kaydı: `configs/monthly_ndmi_experiment_receipt_v1.json`.

- Seçim SHA: `1c53183f4745550092517c713caa19dccbdbfcd1395d361f648a6bffc4ffc5ac`.
- Model SHA: `66d5172f94e087809b76376cc20275abf0affb54bd80222e9305366aa8c80de8`.
- 2023 sonuç klasörü: `outputs/reports/experiments/monthly_ndmi_assessment_2023_v1/20261209T140716Z_0a015947`.
- Sonuç JSON SHA: `aec55a54e3237e444b633641733fd168035bb87a1b1c72091fdb120937969521`.
- Tahmin Parquet SHA: `8f5e3f1fb26aa4d86c878a7737dca109bbc7e621299e8cf70118d89d886b81c9`.
- Aylık CSV SHA: `5c4d3d212309e9cf008683bf1c6ee79c33065961f6f1fcb149689531f9140b93`.

Kaynak/başlangıç/kod/model/girdi/çıktı kimlikleri, JSON–CSV aylık sayıları,
ağırlıklı genel hata aritmetiği ve tahmin dosyasının hücre–zaman anahtarları
kontrol edildi. Bu bir yerel bütünlük ve sonuç geri okuma kontrolüdür;
bağımsız veri toplama veya bağımsız yeniden deney değildir.

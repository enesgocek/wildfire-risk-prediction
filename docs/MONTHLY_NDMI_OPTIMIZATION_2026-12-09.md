# Eğitim devri sonrası kontrollü model karşılaştırması

9 Aralık 2026. Araştırmacı eğitim, deney ve değerlendirme yürütmesini
asistana açıkça devretti. Önceki iki model eğitimi ve ilk 2023 değerlendirmesi
araştırmacının manuel çalışması olarak korunur. Aşağıdaki yeni çalışmaları
asistan yerel bilgisayarda yürüttü; ücretli bulut kullanılmadı.

## Plan ve tamamlanan kapsam

Orijinal veri, onay makbuzları, model ve kodlar değiştirilmedi. Yeni
`configs/monthly_ndmi_assistant_training_v1.json` yetkiyi ve planı kaydeder.
2018–2021'in 357.962 ana satırında 28 girdiyle öğrenme; 2022'nin 86.655
satırında MAE ile seçim yapıldı. Dört ayar profili iki hedef dönüşümüyle
karşılaştırıldı: sekiz aday. Seçilen ayarla iki girdi çıkarma deneyi ve
bir daha eski tarih kontrolü yapıldı: üç tanı modeli. 11 modelin tamamı
4 CPU iş parçacığıyla toplam 541,125 saniyede tamamlandı; 900 saniyelik
deney sınırı aşılmadı. Ağ/veri indirme veya yeni veri birleşimi yoktur.

Yeni arama sırasında 2023/2025 dosyaları açılmadı. 2023'ün önceki sonucu
bilindiğinden çalışma keşifsel ek karşılaştırma olarak tanımlandı. Aday
seçimi 2022 ile bitirilip ayrı JSON'da sabitlendikten sonra aynı 2023
benchmark'ında bir devam karşılaştırması yapıldı. Bu sonuç yeni kör
final test değildir; ardından 2023'e göre yeniden ayar yapılmadı.

## 2022 aday sonuçları

Doğrudan model gelecek NDMI'yi, değişim modeli gelecek NDMI ile geçmiş
30 günlük NDMI'nin farkını öğrenir. Değişim çıktısına geçmiş değer
eklenerek gerçek NDMI ölçeğine dönülür; bütün hatalar bu ölçekte hesaplandı.
Ham değişim, doğrudan NDMI veya yangın olasılığı diye gösterilmez.

| Çıktı yaklaşımı | Profil | Seçilen ağaç | MAE | RMSE |
|---|---|---:|---:|---:|
| Doğrudan | Derinlik 4 | 1.200 | 0,019101 | 0,026777 |
| Doğrudan | Derinlik 6, düzenleme | 1.200 | 0,018273 | 0,025625 |
| Doğrudan | Derinlik 3, düzenleme | 1.200 | 0,019590 | 0,027473 |
| Doğrudan | Derinlik 8, düzenleme | 1.197 | 0,018028 | 0,025341 |
| Değişim | Derinlik 4 | 1.200 | 0,019054 | 0,026722 |
| Değişim | Derinlik 6, düzenleme | 1.200 | 0,018201 | 0,025597 |
| Değişim | Derinlik 3, düzenleme | 1.200 | 0,019610 | 0,027493 |
| **Değişim** | **Derinlik 8, düzenleme** | **1.200** | **0,017941** | **0,025263** |

Seçilen aday: `delta_from_past_30d_ndmi_depth8_regularized`. Derinlik 8,
öğrenme hızı 0,03, `min_child_weight=20`, `reg_lambda=10`, satır örnekleme
0,8, sütun örnekleme 0,9, tohum 42 ve en fazla 1.200 ağaç kullanıldı.
Eğitim amacı kare hata, ayar ölçüsü MAE ve erken durdurma sabrı 50 turdur.
Seçilen model üst sınıra ulaştı; bu bütün olası ayarların en iyisi veya
daha fazla ağacın yararsız olduğu iddiası değildir. En iyi doğrudan
adayla arasındaki MAE farkı yaklaşık %0,48'dir; değişim yaklaşımının
evrensel üstünlüğü veya bu farkın istatistiksel anlamlılığı ileri sürülmedi.

2022 referansları: geçmiş değeri sabit tutma MAE 0,024526/RMSE 0,034230;
yalnız öğrenme yıllarının hücre–ay hedef ortalaması MAE 0,027597/RMSE
0,048198. Mevsimsel ortalamada 285 satır için öğrenme yıllarının genel
ay ortalamasına dönüldü; değerlendirme hedefleri ortalamaya alınmadı.
Yeni aday, sabit geçmişe göre MAE'yi %26,85; ilk 600 ağaçlı modele göre
%8,35 azalttı. Mevsimsel referans bu örneklemde sabit geçmişten daha kötüydü.

## Girdi grupları ve tarih kontrolü

| Sabit seçilen profille tanı | Girdi | 2022 MAE |
|---|---:|---:|
| Tam model | 28 | 0,017941 |
| Hava bilgileri çıkarılmış | 17 | 0,019154 |
| Yalnız dört uydu indeksi ve bilinen uç süresi | 5 | 0,022188 |

Tam modelin MAE'si havasız tanıya göre %6,33, yalnız uydu/takvim tanısına
göre %19,14 daha düşük. Bu sonuçlar seçilen profil ve örneklem için
girdi grubu çıkarma ölçümüdür; nedensellik veya her grubun ayrı ayrı
en iyi ayarlarla karşılaştırılması değildir. Tanı modelleri sonradan
sekizli aday seçim listesine eklenmedi.

Daha eski tarih kontrolünde 2018–2020'den 264.541 satırla öğrenilip
2021'in 88.969 satırında seçilen 1.200 ağaç sayısı sabit tutularak ölçüm
yapıldı. Gelecek hedefi 2021 sınırını geçen 4.452 satır öğrenmeden ayrıldı.
MAE 0,019148/RMSE 0,029499; sabit geçmiş MAE 0,025583/RMSE 0,038614.
MAE azalması %25,15. Öğrenme yıllarıyla hesaplanan mevsimsel referans
MAE 0,024903/RMSE 0,046815; 1.313 genel ay geri dönüşü vardı. Bu,
2022'de seçilmiş profilin geçmişe dönük tanısıdır; yeni bağımsız test değil.

## Sabit adayın daha önce görülmüş 2023 benchmark'ı

| Yöntem | MAE | RMSE | Sabit geçmişe göre MAE hata azalması |
|---|---:|---:|---:|
| Sabit geçmiş | 0,027258 | 0,038752 | — |
| İlk 600 ağaçlı model | 0,021642 | 0,031138 | %20,60 |
| Yeni sabit değişim adayı | **0,019778** | **0,028892** | **%27,44** |

Aynı 86.498 ana kayıtta yeni adayın MAE'si ilk modele göre %8,61 daha
düşük. Sabit geçmişe göre RMSE azalması %25,44'tür. 1 Ocak–29 Kasım
kesimleri vardır; Aralık yoktur. Mevcut 11 ayın hepsinde yeni modelin
MAE'si basit yöntemden ve ilk modelden düşük. Örneğin Temmuz/Ağustos'ta
sabit geçmişe göre MAE azalması %42,41/%43,00; Ocak'ta %7,96'dır.
Ham NDMI tahminleri kırpılmadı; aralık dışı tahmin sayısı 0.

Bu sayılar gerçek yangın olasılığı/başarımı veya mutlak yakıt nemi
yüzdesi değildir. Aynı 2023 verisinin önceden görülmüş olduğu saklanmaz;
2023'e bakarak yeniden aday araması yapılmadı. Güven aralığı, bağımsız
örnek anlamlılığı, yeni bölgelerde coğrafi dış test ve yardımcı kalite
eşiklerinde model başarımı bu çalışma kapsamında hesaplanmadı.
Canlı uydu/hava girdi uyumu ve ayrı günlük FWI katmanı çalışmaları devam
eder. Veri kaynağının erişilebilirliği modelin canlı doğruluğu değildir.

## Kod, denetim ve devam

Öğrenme açıklaması [model eğitimi rehberinde](MODEL_TRAINING_EXPLAINED_2026-12-09.md).
Tek güncel sonuç kaydı `configs/monthly_ndmi_optimization_receipt_v1.json`;
aktif araştırma adayı `configs/monthly_ndmi_assistant_selection_v1.json`.
Eski `monthly_ndmi_frozen_selection_v1.json` ilk modelin tarihsel seçimidir.
Yeni adayın ham çıktısını kullanacak okuyucu değişim dönüşümünü uygulamalıdır.

- Arama: `monthly_ndmi_assistant_search_v1/20261209T144120Z_435d1954`.
- Arama denetimi: `monthly_ndmi_assistant_search_audit_v1/20261209T145311Z_d72e2770`.
- Sabit adayın 2023 devamı: `monthly_ndmi_candidate_confirmation_v1/20261209T145343Z_c22cba47`.
- Grafik/geri okuma: `monthly_ndmi_optimization_review_v1/20261209T145551Z_8c78b17b`.

11 modelin kimlikleri, hücre–zaman anahtarları ve gerçek hedefleri kaynak
dosyalarla karşılaştırıldı; kaydedilmiş hatalar ayrı NumPy hesabıyla
doğrulandı. Seçim, kaynak hash'leri ve aynı 2023 satırlarının kullanımı
kontrol edildi. Grafikler kaydedilmiş sonuçlardan üretildi ve görsel
incelendi. Model ağırlıkları/tahminler Git'e gönderilmez; kod ve küçük
kayıtlar izlenir. 2025 final kapalı, veri yeniden birleştirilmedi.

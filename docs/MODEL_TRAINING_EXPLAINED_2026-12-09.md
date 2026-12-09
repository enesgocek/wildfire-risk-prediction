# Model eğitimini ve kodunu anlatabilmek

9 Aralık 2026. Amaç, projedeki yöntemi ve kodun görevini araştırmacının
kendi sözcükleriyle açıklayabilmesidir. Bu metin ezberlenecek bir başarı
iddiası değil; deney sonuçları ayrıca raporlanır.

## Çözdüğümüz problem

Girdi satırı, bir araştırma hücresinin belirli tarihteki geçmiş bilgilerini
temsil eder. Hedef, yaklaşık bir ay ileride biten 30 günlük uydu NDMI
özetidir. NDMI sayısal bir indeks olduğu için problem **regresyon**dur.
Bu hedef, yangın var/yok sınıfı veya yüzde yangın olasılığı değildir.

28 girdinin dağılımı: 11 geçmiş hava, 12 arazi/örtü, dört geçmiş NDVI/NDMI
özeti ve takvimden bilinen bir ileri uç süresi. Örneğin son 30 günlük NDMI,
son 60 günlük NDMI, geçmiş yağış ve orman oranı aynı satırda bulunur.
Gelecekteki gerçek hava, hedefin gözlem kalitesi ve rol sütunu girdi değildir.
Orijinal veri paketi değiştirilmeden bu sütunlar adlarıyla seçilir.

## Neden XGBoost seçildi?

Modelin girdisi ham uydu fotoğrafı değil, sayısal bir tablodur. XGBoost,
bu tür tablolarda doğrusal olmayan ilişkileri ve değişken etkileşimlerini
öğrenebilen bir adaydır. Örneğin aynı sıcaklığın etkisi, yağış ve geçmiş
bitki örtüsü durumuyla birlikte değişebilir. Bu gerekçe tek başına başarı
kanıtı değildir; basit yöntemlere karşı ölçülen hatayla sınanır.

Boosting yaklaşımında ağaçlar sırayla eklenir. Kullandığımız kare hata
amacında yeni ağaçlar önceki tahminin hatasını azaltacak düzeltmeleri
öğrenir. Son tahmin, başlangıç değeri ve ağaç katkılarının toplamıdır.
Küçük öğrenme hızı her ağacın katkısını küçültür. Ağaçlar eşiklerle bölme
yaptığı için bu deneyde standartlaştırma kullanılmadı.

## Öğrenme, ayar ve ayrı yıl

- **2018–2021 / 357.962 satır:** ağaçların kurallarının öğrenildiği bölüm.
- **2022 / 86.655 satır:** ağaç sayısı ve model ayarlarının seçildiği bölüm.
- **2023 / 86.498 satır:** ilk sabit modelin ayrı yıl karşılaştırması;
  kesimler 1 Ocak–29 Kasım, Aralık yok.

2022 `eval_set` içinde olduğunda hata izlenir ve erken durdurma için
kullanılır. Dolayısıyla 2022 başarımı final test başarımı diye sunulmaz.
Komşu tarihlerde aynı hücrenin pencere verileri ilişkili olduğu için
satırları rastgele karıştırıp ayırmak yerine zaman ayrımı kullanıldı.
Yeni iç tarih kontrolünde 2018–2020 hedefi 2021'e taşıyorsa o satır
öğrenmeden çıkarılır; böylece gelecekteki hedef dönemi sınırı aşmaz.

2023 ilk model için görüldükten sonra yapılan yeni çalışmalar keşifsel
ek karşılaştırmadır. Yeni arama 2023 dosyasını okumaz; eski 2023 sonucu
silinmez veya yeni açılmış kör test diye sunulmaz. 2025 final kapalıdır.

## Kodun izlediği yol

```python
# X: yalnız geçmişteki 28 girdi; y: öğrenilecek gelecek indeks özeti.
X_train = learning[features]
y_train = learning_target(learning, target, mode)
y_tune = learning_target(tuning, target, mode)

model.fit(X_train, y_train,
          eval_set=[(tuning[features], y_tune)])
raw = model.predict(tuning[features])
predicted_ndmi = restore_ndmi(raw, tuning, mode)
metrics = regression_errors(tuning[target], predicted_ndmi)
```

`fit`, öğrenme örneklerinden ağaçları kurar. `predict`, kurulmuş modeli
yeni girdiye uygular. `regression_errors`, gerçek hedef ile tahmini
karşılaştırır. Gerçek çalıştırıcı erken durdurmanın seçtiği ağaç aralığını
açıkça verir; yukarıdaki parça yalnız ana akışın öğretici özetidir.

Dosya görevleri:

- `configs/monthly_ndmi_assistant_training_v1.json`: hangi denemelerin
  yapılacağı, kaynak sınırı ve açık yürütme yetkisi.
- `scripts/training/06_run_authorized_experiments.py`: veriyi doğrular,
  deney sırasını yürütür ve her sonucu ayrı klasöre kaydeder.
- `src/wildfire_risk_prediction/monthly_ndmi_experiments.py`: hedef
  dönüşümü, mevsimsel referans ve tarih ayrımı gibi ortak hesaplar.
- `src/wildfire_risk_prediction/monthly_ndmi_training.py`: rol/veri
  kontrolleri ve hata hesapları. Önceki deneyde kullanılmış kod korunur.
- `tests/test_monthly_ndmi_experiments.py`: küçük yapay sayılarla özellikle
  veri sızıntısı ve hedef dönüşümü hatalarını kontrol eder.

## İki farklı öğrenme hedefi

**Doğrudan yaklaşım:** model gelecekteki NDMI'nin tamamını öğrenir.

**Değişim yaklaşımı:** model `gelecek NDMI − geçmiş 30 günlük NDMI`
farkını öğrenir. Sonuç üretilirken geçmiş değer tekrar eklenir.
Örneğin geçmiş değer 0,20, gerçek gelecek değer 0,25 ise öğrenilecek
değişim +0,05'tir. Model +0,04 öngörürse son NDMI tahmini 0,24 ve
mutlak hata 0,01 olur. İki yaklaşım aynı gerçek NDMI hedefinde ölçülür.
Değişim modelinin ham çıktısını doğrudan NDMI diye göstermek hatalıdır;
bu yüzden çıktı dönüşümü model dosyasının yanında kaydedilir.

## Hangi ayarlar neyi değiştirir?

| Ayar | Bu projede anlamı |
|---|---|
| `max_depth` | Ağaçların katman sayısını ve kurabilecekleri karmaşık kuralları sınırlar. |
| `n_estimators` | En fazla kaç ağaç ekleneceğini belirtir. |
| `learning_rate` | Her yeni ağacın katkısının büyüklüğünü belirler. |
| `min_child_weight` | Yeni bir yaprak için gereken toplam öğrenme desteğini sınırlar; doğrudan genel bir satır sayısı kuralı değildir. |
| `reg_lambda` | Yaprak katkılarını cezalandırarak aşırı büyük düzeltmeleri sınırlar. |
| `subsample` | Her ağaç için örneklenen öğrenme satırlarının oranıdır. |
| `colsample_bytree` | Her ağaç için örneklenen girdi sütunlarının oranıdır. |
| `early_stopping_rounds` | Ayar hatası belirtilen tur sayısında iyileşmezse öğrenmeyi durdurur. |
| `random_state` | Örnekleme rastgeleliğini kontrol eder; sürüm/donanım kayıtları da tekrar üretim için gerekir. |

Eğitim amacı `reg:squarederror`, izlenen seçim ölçüsü `mae`dir. Bunlar
aynı şey değildir: ağaçlar kare hata amacını iyileştirirken, hangi turu
ve adayı tutacağımızı mutlak hatayla seçiyoruz. Erken durdurma ve sınırlı
deney bütçesi, bütün olası ayarları denediğimiz anlamına gelmez.

[Ayar tanımları için resmî XGBoost belgesi](https://xgboost.readthedocs.io/en/stable/parameter.html).

## Sonucu savunmak

MAE, örneklerdeki mutlak hataların ortalamasıdır. RMSE, kare hataların
ortalamasının kareköküdür; büyük hataları daha fazla öne çıkarır. İkisi
de NDMI indeks birimindedir ve düşük olması tercih edilir.

Basit referans, gelecekteki NDMI'yi geçmiş değerle aynı kabul eder.
İkinci referans yalnız öğrenme yıllarının aynı hücre/ay hedef ortalamasını
kullanır; değerlendirme hedefi bu ortalamaya girmez. Yeni bir hücre/ay
varsa öğrenme yıllarının genel ay ortalamasına dönülür ve bu durum sayılır.

Bir değişken grubunun katkısı, o grup çıkarılarak aynı yöntemle kurulan
tanı modeliyle incelenir. Bu, nedensellik kanıtı değildir. Ağaçların önem
sırası da bir değişkenin gerçek dünyada yangına sebep olduğunu göstermez.

İlk sabit model 2023'te basit referansa göre MAE'yi %20,60 azalttı.
Bu **%20,60 yangın doğruluğu** veya **%79,40 başarı oranı** değildir;
aynı örneklerde NDMI hata azalmasıdır. Kullanılacak kısa anlatım:

Sonraki açık eğitim devriyle yapılan sekiz aday/üç tanı çalışmasında
değişim modeli 2022 ile seçildi; daha önce görülmüş 2023 devamında sabit
geçmişe göre MAE hata azalması %27,44 oldu. Bu yeni kör test değildir.
Güncel sayılar [iyileştirme raporunda](MONTHLY_NDMI_OPTIMIZATION_2026-12-09.md).
İlk modelin aşağıdaki %20,6 ifadesi tarihsel ilk karşılaştırmaya aittir;
mülakatta hangi sürümün sonucunu anlattığını belirtmek gerekir.

> Geçmiş uydu ve meteoroloji özetlerinden yaklaşık aylık uydu nem
> indeksini tahmin eden bir regresyon modeli geliştirdik. Zaman ayrımı
> yaptık ve modeli geçmiş değeri sabit tutan basit yöntemle karşılaştırdık.
> İlk sabit model ayrı 2023 örneklerinde ortalama mutlak hatayı yaklaşık
> yüzde 20,6 azalttı. Günlük hava tehlikesi indeksini ayrı bir kaynak
> katmanı olarak ele alıyoruz; bunu gerçek yangın olasılığı diye sunmuyoruz.

Canlı kullanımda geçmiş verinin gerçekten o tarihte yayımlanmış olması,
uydu gözlem yaşı ve güncel girdi yöntemi ayrıca doğrulanmalıdır. Geçmiş
yeniden analizle alınmış iyi sonuç, bu kontrollerin yerine geçmez.

## Eğitimden sonra aynı girdiyi hazırlamak

`fit(X, y)` geçmiş örneklerden ağaçları öğrenir. Kayıtlı ağaçları
yükleyip `predict(X_yeni)` çalıştırmak yeniden eğitim değildir. Ancak
`X_yeni` yalnız aynı isimli 28 sütun olmakla yetinmez: sütunların birimi,
tarih aralığı ve alan ortalaması da eğitimle aynı anlamı taşımalıdır.

Örneğin model rüzgârı m/s ile öğrendiyse 36 km/saat değerini 36 diye
vermek yerine 10 m/s'ye çevirmek gerekir. Model önceki 24 saatin
ortalamasını öğrendiyse yarının tek saatlik tahminini o sütuna yazamayız.
Hava servisinin boş yağışı, yağışın gerçekten sıfır olduğu anlamına
gelmez. Bunlar için eksik girdide tahmini durduran bir kontrol yazıldı.

Kodun bu aşamadaki yolu:

```python
kontrol = prepare_features(hazirlanmis_kaynak_paketi, izinli_hucreler)
if kontrol["ready"]:
    # Bu model değişimi öğrenmişti; geçmiş NDMI geri eklenir.
    degisim = kayitli_model.predict(kontrol["frame"])
    gelecek_ndmi = degisim + kontrol["frame"]["vegetation_30d_ndmi"]
```

Bu kısa örnek yöntemi gösterir; gerçek kodda ayrıca sabit ağaç sayısı,
model/dosya kimliği ve kaynak kanıtı kontrolü bulunur. Modeli internete
bağlamak, bir API'den gelen her sayıyı modele vermek değildir.

9 Aralık provasındaki altı geçmiş örnekte, ayrı hava/uydu/arazi
parçalarından hazırlanan 168 sayı eğitim tablosuyla birebir eşleşti.
Bu, hazırlama kodunun o örneklerde doğru çalıştığını gösterir; güncel
verinin mevcut olduğunu veya modelin her koşulda doğru olduğunu
göstermez. Güncel kaynakta eksik rüzgâr/yağış görülünce model çalışmadı.

Mülakatta kısa anlatım: “Modeli zaman ayrımıyla eğittikten sonra,
kullanım girdilerinin eğitimdeki birim, zaman ve alan hesaplarıyla
uyumunu kontrol eden ayrı bir katman hazırladık. Eksik veriyi sıfır
saymadık; uygun girdi oluşmadan tahmin üretmedik.”

## Tek güncel örnekte ne öğrendik?

İki resmî hava dosyasından aynı zaman/birim hesabı üretildi; yerel uydu
okuyucusu da bir hücrenin 30/60 günlük indekslerini hazırladı. Bu kodun
temel sırası `ham dosya → kalite ve zaman kontrolü → 28 girdi → kayıtlı
model` şeklindedir. Model tekrar `fit` edilmedi; yalnız `predict` çağrıldı.

Eski ve yerel uydu işlemi birebir eşdeğer kabul edilmedi. Dört geçmiş
örnekte iki tür girdiyi aynı sabit modele vererek yalnız bu farkın
tahmine etkisini karşılaştırdık. Gerçek hedefi okumadığımız için bu bir
MAE doğruluk ölçümü değildir. Araştırmacının ayrı kararıyla tek Muğla
örneğinin deneysel çıktısı incelendi; genel ürün kontrolü kapalı kaldı.

Somut hesap: geçmiş NDMI `0.22425389`, modelin öğrendiği değişim yaklaşık
`+0.01731895`; geri toplandığında hedef dönem özeti `0.24157285` olur.
NDMI fiziksel su yüzdesi değildir. Hedef dönem 29 Kasım–29 Aralık olduğu
için 9 Aralık'ta “önümüzdeki 30 gün” de diyemeyiz. Mülakatta önemli
nokta: başarılı geçmiş değerlendirme, farklı güncel kaynağın otomatik
kabulü değildir; hem yöntemi hem verinin yaşını ayrıca açıklamak gerekir.

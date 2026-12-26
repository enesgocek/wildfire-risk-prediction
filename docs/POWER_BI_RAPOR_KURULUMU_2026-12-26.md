# Orman Atlası · Power BI Desktop raporu

Rapor üç sayfadan oluşur. **Model başarımı** sayfası 2023 tahmin
hatalarını, **Veri kapsamı** sayfası kullanılan yılları ve kayıt
sayılarını, **Uydu işaretleri** sayfası geçmiş FIRMS işaret sıklığını
gösterir. Raporu yerel bir `.pbix` dosyası olarak kaydetmek yeterlidir.
[Power BI Desktop ve çevrimiçi pano farkı](https://learn.microsoft.com/power-bi/create-reports/service-dashboard-create).

## 1. Üç CSV dosyasını yükle

Dosyalar proje kökündeki `outputs/presentation/PowerBI-Atlas-v1/`
klasöründedir. Dosya adlarını Power Query'deki tablo adları olarak kullan.

| Dosya | Satır × sütun | Her satırın anlamı |
| --- | ---: | --- |
| `NDMI2023.csv` | 86.498 × 11 | 2023'te bir 5 km hücre ve bir referans tarihi |
| `VeriKapsami.csv` | 6 × 3 | 2018–2023 arasındaki bir yılın veri rolü ve araştırma kayıt sayısı |
| `UyduIsaretleri.csv` | 8 × 5 | Bir yıl, bir örtü grubu ve bir nem grubu |

1. **Giriş → Veri al → Metin/CSV** seç ve ilk dosyayı aç.
2. Önizlemede dosya kaynağı **65001: Unicode (UTF-8)**, ayırıcı
   **noktalı virgül** olsun. **Verileri dönüştür** düğmesine tıkla.
3. Power Query'de gerekiyorsa **Değiştirilen Tür** adımını sil.
   `NDMI2023` için `İl`, `Hücre` ve `Tek il içinde` sütunlarını
   **Metin** yap. `Referans tarihi UTC` sütununu **Tarih** yap.
   `Gözlenen NDMI` ile başlayan son yedi sayısal sütunu seç ve
   **Türü değiştir → Yerel ayarı kullan → Ondalık sayı → Türkçe (Türkiye)**
   uygula. İlk satır Antalya, İzmir, Mersin ya da Muğla olmalı ve ondalık
   değerler `0,1756…` gibi görünmeli.
4. Diğer iki CSV'yi de ekle. `VeriKapsami` tablosunda `Yıl` ve
   `Kayıt`, `UyduIsaretleri` tablosunda `Yıl`, `Uygun hücre-gün`
   ve `İşaretli hücre-gün` **Tam sayı** olsun. Grup ve rol sütunları
   **Metin** olarak kalsın.
5. **Kapat ve uygula**. **Model görünümü** altında bu üç tablo bağımsız
   kalsın. Otomatik ilişki oluştuysa kaldır. Tabloların satır düzeyi
   farklıdır ve görseller ilgili sayfanın tablosuyla filtrelenir.

[Metin/CSV bağlayıcısı](https://learn.microsoft.com/en-us/power-query/connectors/textcsv)
· [Dosya yerel ayarı](https://learn.microsoft.com/power-bi/fundamentals/supported-languages-countries-regions).

## 2. Model başarımı sayfasını yap

**Modelleme → Yeni ölçü** üzerinden aşağıdaki beş ölçüyü **birer birer**
ekle. Değerleri modelin hatalarını içeren sütunlardan hesapla.

```dax
Değerlendirme sayısı = COUNTROWS('NDMI2023')

Model MAE = AVERAGE('NDMI2023'[Asıl model mutlak hata])

Referans MAE = AVERAGE('NDMI2023'[Önceki 30 gün mutlak hata])

İl dışarıda MAE = AVERAGE('NDMI2023'[İl dışarıda mutlak hata])

Hata azalması = IF([Referans MAE] > 0, 1 - DIVIDE([Model MAE], [Referans MAE]))
```

`Hata azalması` biçimini **Yüzde**, diğer hata ölçülerini beş veya altı
ondalıklı **Ondalık sayı** yap. Seçimlerde formül ayracı hatası çıkarsa
DAX'taki argüman virgüllerini noktalı virgül olarak gir.

Çizgi grafiği için `NDMI2023` tablosuna **Yeni sütun** ile ayın ilk
gününü temsil eden bir tarih ekleyebilirsin.

```dax
Ay = DATE(YEAR('NDMI2023'[Referans tarihi UTC]), MONTH('NDMI2023'[Referans tarihi UTC]), 1)
```

| Görsel | Yerleştirilecek alan |
| --- | --- |
| Üstte dört kart | Değerlendirme sayısı · Model MAE · Referans MAE · Hata azalması |
| Dilimleyici | `NDMI2023[İl]` |
| Çizgi grafiği | X ekseni `Ay` (tarih hiyerarşisi yerine doğrudan tarih alanı). Y ekseni üç MAE ölçüsü |
| Kümelenmiş yatay çubuk | Y ekseni `İl`. X ekseni model, referans ve il dışarıda MAE |
| İsteğe bağlı ayrıntı tablosu | `İl`, `Hücre`, `Referans tarihi UTC`, gözlenen NDMI, asıl model NDMI ve asıl model mutlak hata |

Grafik başlığı **Referans ayına göre tahmin hatası (NDMI)** olsun.
İl dilimleyicisi temizken **86.498**, **0,019778**, **0,027258** ve
**%27,44** değerlerini görmelisin. İl dışarıda ölçüsü **0,023355**.
Muğla seçilince sayı **18.643** olur. Grafik Ocak–Kasım 2023'ü kapsar.
Bu sonuç daha önce incelenmiş bir 2023 değerlendirmesine ait.
[Model ve il dışlama deneyi](ATLAS_VALIDATION_2026-12-18.md).

## 3. Veri kapsamı sayfasını yap

1. **Kümelenmiş sütun grafiği** ekle. X eksenine `VeriKapsami[Yıl]`,
   Y eksenine `VeriKapsami[Kayıt]` (**Toplam**), göstergeye
   `VeriKapsami[Veri rolü]` koy. Yılı kategorik göster.
2. Toplamı göstermek için bir kart ekle ve `Kayıt` alanını **Toplam**
   olarak kullan. Sonuç **531.115** olmalı.
3. Yıl, rol ve kayıt alanlarını bir tabloya ekle. 2018–2021 eğitim
   toplamı **357.962**, 2022 model seçimi **86.655**, 2023 ayrı
   değerlendirme **86.498**. Açıklama metnine **5 km hücreler, 28 model
   girdisi, aylık NDMI hedefi** yaz.
   [Aylık veri seti sayımı](MONTHLY_NDMI_RECOUNT_2026-12-14.md).

## 4. Uydu işaretleri sayfasını yap

Ölçüyü `UyduIsaretleri` tablosunda oluştur.

```dax
Bin hücre-günde işaret =
    1000 * DIVIDE(
        SUM('UyduIsaretleri'[İşaretli hücre-gün]),
        SUM('UyduIsaretleri'[Uygun hücre-gün])
    )
```

**Kümelenmiş sütun grafiği** ekle. X ekseni `Nem grubu`, Y ekseni
yukarıdaki ölçü, gösterge `Örtü grubu`. **Yıl** dilimleyicisi ekle.
Sütun başlığı **1.000 uygun hücre-gün başına FIRMS işareti** olsun.
İki yıl seçiliyken orman ve çalılık grubunda alt nem grubunun değeri
**0,513**, ortancada veya üstündeki grubun değeri **0,452** olmalı.
Oranı işaret ve uygun hücre-gün toplamlarından hesapla.
Grafik altına **Uydu işareti sayımıdır. Gözlem kapsamı bilinmeyen
günlere yangın yok etiketi verilmedi.** yaz.
[Geçmiş uydu işareti incelemesi](ATLAS_VALIDATION_2026-12-18.md#düşük-nem-ve-uydu-tespitleri-birlikte-mi-görülüyor).

## 5. Kaydet ve doğrula

Sayfaları **Model başarımı**, **Veri kapsamı**, **Uydu işaretleri**
olarak adlandır. 16:9 sayfa kullan. Atlas rengine yakın koyu yeşili
model için, griyi basit referans için kullan. Kartlarda **Görüntüleme
birimleri → Yok** seçersen 86,5 bin yerine tam sayı görünür.
**Dosya → Farklı Kaydet** ile `Orman_Atlasi_Analiz.pbix` adını ver.
Dilimleyicileri temizledikten sonra kaydet. Daha sonra **Yenile**
komutunu kullanacaksan CSV klasörünü aynı konumda tut.

## Aktarımın kaynağı

`NDMI2023.csv`, bölge denetiminin 86.498 satırlık doğrulanmış
CSV dışa aktarımının birebir kopyasıdır. `VeriKapsami.csv`, kabul
edilen ana Parquet dosyalarının UTC referans yılına göre sayımıdır.
`UyduIsaretleri.csv`, 18 Aralık uydu işareti denetiminin
`later_by_year.csv` sayımlarını okunur grup adlarıyla taşır. Üçü de
UTF-8, noktalı virgül ayırıcı ve virgüllü ondalık düzenini kullanır.
Kaynak dosyalar değiştirilmedi.

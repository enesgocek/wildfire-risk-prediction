# Orman Atlası · Dört aylık bitki nemi örneği

13 Aralık 2026 · Yerel araştırma görünümü

## 1 Aralık kayıtları

Antalya ve Mersin kartları aynı günün sonraki çalışmasında
8 Aralık referansına güncellendi. İzmir ve Muğla için aşağıdaki
1 Aralık kayıtları geçerli. [8 Aralık hesapları](FOREST_ATLAS_NDMI_DEC08_2026-12-13.md).

Her ilde 5 km genişliğinde bir çalışma hücresi seçildi. Tablodaki
iki sayı NDMI indeks birimindedir. İl ortalamasını, doğrudan ölçülmüş
yakıt nemini veya yangın çıkma olasılığını göstermez.

| İl | Hücre | Son seçili görüntü | Geçmiş 30 gün | Model çıktısı |
|---|---|---|---:|---:|
| Muğla | C546/R883 | 16 Kasım | 0,23097 | 0,25498 |
| Antalya | C594/R879 | 9 Kasım | 0,02671 | 0,06105 |
| İzmir | C526/R902 | 7 Kasım | 0,25296 | 0,23654 |
| Mersin | C652/R878 | 11 Kasım | 0,00035 | 0,01245 |

Referans 1 Aralık 2026 00.00 UTC. Hesaplama 10 Aralık’ta yapıldı.
Tahmin dönemi 2 Aralık 2026 00.00 UTC ile 1 Ocak 2027 00.00 UTC
arasındadır. Bitiş hariçtir. Dönemin bir kısmı hesaplama sırasında
geçmişti. Hedef gözlemi kullanılmadı. Dönem tamamlanıp uygun uydu
verisi geldiğinde tahmin hatası ayrıca ölçülebilir. Güncel girdi işleme
yöntemleriyle eğitimdeki yöntemlerin eşdeğerliği henüz gösterilmedi.

## Yapılan denetim

[Muğla](FOREST_ATLAS_NDMI_DECEMBER_REFERENCE_2026-12-10.md) ve
[diğer illerin](FOREST_ATLAS_NDMI_DECEMBER_PROVINCES_2026-12-10.md)
kayıtları ayrı ayrı okundu. Arşivdeki 336 saatlik hava verisi, iki
uydu penceresi, arazi bilgileri ve hedefe kalan süre kullanılarak
dört hücrenin 28’er girdisi yeniden oluşturuldu. Kayıtlı XGBoost
modeli ve ağaç sayısı korundu. Dört hücrenin girdileri ve dört tahmin
ilk hesapla birebir eşleşti. Yeni eğitim ve kapalı final okuması yapılmadı.

2.889 çalışma hücresinin her birinde içeride bir nokta sorgulandı.
Yalnız dört örnek hücrede değer döndü. İzmir, Antalya ve Mersin’in
varsayılan il noktaları bu örneklerin dışındadır. Bu nedenle harita
altındaki seçim, kullanıcıyı ilgili hücrenin içindeki bir noktaya taşır.
Günlük hava sorgusu da yeni konuma geçer. Hücre sınırında birden fazla
eşleşme, eksik kayıt ve süre bitiminde tahmin gösterilmez.

Tarayıcıda dört değerin doğru alanla açıldığı, varsayılan Antalya
noktasına dönünce tahminin kalktığı ve 360 ile 1366 piksel genişlikte
yatay taşma olmadığı kontrol edildi. 110 Python ve 8 arayüz testi geçti.

## Yeniden hesaplama

Yerel veri arşivleri korunmuş proje kökünden çalıştırılır.

```powershell
.\.venv\Scripts\python.exe -m scripts.quality.check_atlas_monthly_cells
```

[Kaynak dosya kimlikleri](../configs/atlas_monthly_cells_v1.json)
ve [yeniden hesaplama kodu](../scripts/quality/check_atlas_monthly_cells.py).
Kayıt `outputs/reports/dataset/atlas_monthly_cells_v1/20261213T110551Z_08efa398/replay.json`.
SHA-256 `172d4295a67ef0e7d315adf7e094e0ecb0562a3ed38fb4346625e9005962868e`.

Yukarıdaki denetim komutu Atlas’ın mevcut yapılandırmasıyla çalışır.
İlk dört 1 Aralık hesabının denetimi, yukarıda kimliği verilen
tarihsel kayıttadır. İzmir ve Muğla için 8 Aralık referansında ortak
Landsat sahnesinin eksikliği sürüyor.

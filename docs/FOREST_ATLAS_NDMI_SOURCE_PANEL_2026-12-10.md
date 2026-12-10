# Aylık bitki nemi tahmininde uydu kaynağı karşılaştırması

Antalya, İzmir, Mersin ve Muğla'daki önceki dört örneğe İzmir'in
komşu hücresi ve Atlas'taki Muğla hücresi eklendi. 1 Temmuz,
22 Kasım ve 29 Kasım 2022 kesimleri seçildi. Muğla Atlas hücresinin
22 Kasım için kabul edilmiş arşiv kaydı bulunmadı. Kalan 17 hücre–tarih
eşleşmesinin tamamında 30 ve 60 günlük pencereler hesaplandı.

## Kaynak ve hesap

USGS ile Planetary Computer'ın Landsat 8 Collection 2 Tier 1 sahne
listeleri aynı coğrafya ve edinim aralığında karşılaştırıldı. Sahne
eşleştirmesi Landsat sürümü, yol, satır ve edinim tarihini kullanır.
Ortak sahneler için korunmuş ayna kesitleri kullanıldı. USGS listesinde
bulunup aynada listelenmeyen dört sahne ile Muğla'da aynada listelendiği
hâlde rasteri tamamlanamayan iki sahnenin yerel resmî dosyaları eklendi.
İzmir için önceki iki ürün tekrar kullanıldı. Mersin ve Muğla için dört
yeni üründen 24 dosya, toplam 1.053.045.018 bayt indirildi. Yerel
kopyaların özetleri eşleşti ve 20 TIFF'in bütün blokları okundu.
Üstveri, bant kimliği, 30 m ızgara, yansıma ölçeği ve kalite maskeleri
kontrol edildi. [USGS Landsat kataloğunun açıklaması](https://www.usgs.gov/landsat-missions/spatiotemporal-asset-catalog-stac).

Her örnekte kayıtlı XGBoost modelinin dört uydu girdisi değiştirildi.
Hava, arazi ve takvim girdileri aynı arşiv satırından geldi. Aylık
NDMI tahmini arşiv girdileriyle üretilen tahminle karşılaştırıldı.
Bu ölçüm uydu kaynağı değişikliğinin tahmine etkisini gösterir.

## Sonuçlar

Aşağıdaki değerler arşiv girdisiyle hesaplanan tahmine göre işaretli
NDMI farklarıdır. İki pencerenin de en düşük geçerli alan payı %92,89.
Bütün pencereler mevcut %80 kalite kuralını geçti. Tamamlanmış kaynak
listesiyle arşiv tahmininden medyan mutlak fark `0,00001634`, en büyük
mutlak fark `0,00004264` NDMI oldu.

| Hücre | 2022 kesimi | Yalnız ayna | USGS listesi tamamlanınca |
|---|---|---:|---:|
| Antalya C594/R879 | 1 Temmuz | +0,00004264 | +0,00004264 |
| Antalya C594/R879 | 22 Kasım | +0,00000965 | +0,00000965 |
| Antalya C594/R879 | 29 Kasım | +0,00003205 | +0,00003205 |
| İzmir C526/R902 | 1 Temmuz | +0,00002945 | +0,00002945 |
| İzmir C526/R902 | 22 Kasım | +0,00801904 | +0,00002597 |
| İzmir C526/R902 | 29 Kasım | +0,02100089 | +0,00002625 |
| İzmir C525/R903 | 1 Temmuz | −0,00002990 | −0,00002990 |
| İzmir C525/R903 | 22 Kasım | +0,00886308 | −0,00000619 |
| İzmir C525/R903 | 29 Kasım | +0,01208327 | −0,00000639 |
| Mersin C652/R878 | 1 Temmuz | −0,00064654 | +0,00001111 |
| Mersin C652/R878 | 22 Kasım | +0,00064988 | −0,00000688 |
| Mersin C652/R878 | 29 Kasım | −0,00012391 | −0,00000688 |
| Muğla C550/R879 | 1 Temmuz | +0,00003872 | +0,00003872 |
| Muğla C550/R879 | 22 Kasım | +0,00033588 | +0,00001893 |
| Muğla C550/R879 | 29 Kasım | +0,01430715 | +0,00001631 |
| Muğla Atlas C546/R883 | 1 Temmuz | −0,00001634 | −0,00001634 |
| Muğla Atlas C546/R883 | 22 Kasım | Arşiv kaydı yok | Arşiv kaydı yok |
| Muğla Atlas C546/R883 | 29 Kasım | −0,00001050 | −0,00001050 |

Muğla C550/R879'un yalnız ayna değerleri, katalogda olup
aktarılamayan rasterler nedeniyle kısmi hesaplamadır. Son sütunda
17 eşleşmenin bütün USGS katalog sahneleri okunmuştur. Yakın hücreler
ve örtüşen zaman pencereleri ortak sahne kullanabildiği için bu
eşleşmeler bağımsız gözlem sayısı olarak kullanılmaz.

## Yerel kanıt ve kapsam

`scripts.quality.audit_atlas_ndmi_panel` alınan katalogları ve yerel
kesitleri yeniden kullanarak son ölçümleri `--local-only` ile üretti.
2022 ayar kaydından yalnız tarih, hücre ve girdi sütunları okundu.
49 ilgili test ve Ruff geçti. Ham kayıtlar `data/raw/external/landsat_ndmi_panel_2022/`
altında, sonuçlar `outputs/reports/dataset/atlas_ndmi_panel_v1/` altında.

| Yerel sonuç klasörü | `readback.json` SHA-256 |
|---|---|
| `20261210T012234Z_e4b510b8` | `61374790f42bf6b68127d2bd4f9e087de172faa0b67b84a804967a5c5a3a70c8` |
| `20261210T012234Z_639fc3fe` | `914b096b91b684bc193ddae2e1e326be4c191b907109babad5f4b238fa07c96c` |

## İşleme tarihi sınaması

Geriye dönük pencereler edinim saatine göre kuruldu. 17 eşleşmenin
13'ünde bugün katalogda görülen en az bir ürünün kimliğindeki işleme
tarihi, referans günü veya daha sonrasına aitti. 15 farklı ürün bu
koşula girdi. Bu ürünler çıkarılınca 16 eşleşme %80 destek kuralını
geçti. Mersin C652/R878 için 1 Temmuz'daki 30 günlük destek
%3,47'ye düştü ve tahmin hesaplanmadı. Kalan 16 eşleşmede arşiv
girdili modelden en büyük fark Muğla'da `0,02761630` NDMI oldu.

Ürün kimliğindeki işleme günü, kullanılan sürüm için en erken
olası erişim sınırıdır. İlk yayımlanma veya geçmişte farklı bir
sürümün erişilebilir olma zamanını göstermez. Güncel kullanım için
görüntülerin fiilî kullanılabilirlik zamanı ve canlı hava girdilerinin
uyumu ayrıca açık.

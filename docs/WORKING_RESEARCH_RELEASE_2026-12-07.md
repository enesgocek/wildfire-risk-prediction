# Veri, model ve harita için tek çalışma paketi — 7 Aralık 2026

## Açılış ve tamamlanan devir

Bu devamda [birleşik araştırma tablosunun](RESEARCH_DATA_ASSEMBLY_2026-12-07.md)
ardından teknik teslim bağlantısı da tamamlandı. Mevcut 499 dosyalık
araştırma paketi, yeni CSV/Parquet çalışma verisi ve 44.082 satırlık
filtreli ekran yeni sürümde bir araya getirildi. Önceki paketler değişmedi.

**Tek açılış:**
`outputs/reports/dataset/working_research_release_v1/20261207T173736Z_3223ddc8/package/index.html`.

Taşımak için aynı üst klasördeki `research_release.zip` tamamen çıkarılır,
çıkan klasörde `index.html` açılır. İnceleme için kod, internet, giriş,
bulut veya yeni model çalıştırmak gerekmez. Bu, ham girdilerden yeniden
üretim/eğitim veya lisanslara rağmen dış yayın izni anlamına gelmez.

Başlangıç sayfası iki farklı ekranı açık ayırır:

1. **Tüm çalışma verisini incele:** 44.082 kaynak koşullu hücre–gün;
   2018–2022, 822 hücre ve 27 özellik. Önceki tam inceleme ekranının
   değişmemiş kopyasıdır. 41.358 tam / 2.724 eksik özellikli kayıt var.
2. **Haritalı model sonuçları:** daha önce hesaplanan 2022 sonuçları.
   Varsayılan dört-il ekranında 6.573 kayıt/4.841 puanlanabilir satır var.
   Bu sayı bütün çalışma tablosunun satır sayısı değildir. Harita, 12
   örnek ve mevcut puan/kanıt gezinmesi korunur; yeni skor üretilmedi.

Aynı sayfada birleşik 106 sütunlu CSV, türleri koruyan Parquet, güncel
kapsam notu ve veri okuma rehberi bulunur. Diğer 79 sütun anahtar/kaynak/
kalite/üyelik bilgisidir; 106 sütunun tamamı modele girdi yapılmaz.

## Paket ve ayrı kontrol

| Ölçü | Sonuç |
|---|---:|
| Manifest dahil dosya | 518 |
| Önceki paketten değişmeden korunan dosya | 499 |
| ZIP baytı | 42.116.126 |
| Yeni başlangıç sayfasında taşındıktan sonra kontrol edilen bağlantı | 6 |

Ayrı standart doğrulayıcı manifest, dosya adları/boyut/hash, ZIP üye
tekilliği/CRC ve her üyenin dizinle tam bayt eşliğini kontrol etti.
Ayrı denetleyici eski 499 kopyayı ve yeni tablo dosyalarını kaynaklarla
karşılaştırdı. ZIP farklı bir klasöre çıkarıldı; çıkan bütün dosyalar
manifest hash'leriyle eşleşti. Altı yeni başlangıç bağlantısı yalnız
çıkarılmış klasör içindeki mevcut dosyalara gidiyor.

Bu, gerçek tarayıcı renderi veya bütün arayüzün yeni etkileşim testi
değildir. Bilimsel arayüz/hesap kodları değişmedi; eski DOM testleri
bugün yeniden koşulmuş gibi sayılmadı. Güncel 26 davranış testi önceki
birleştirme/katalog/nihai kapı kapsamına aittir. Yeni kodlarda Ruff/
biçim geçti. Rutin kullanıcı ekran testi ilerleme koşulu yapılmadı.

İlk paket kaynak kodunda iki uzun metin satırının biçimi düzeltildi;
ilk çıktı ve çalıştırılmış kod anlık görüntüsü ayrı eski klasörde kaldı.
Son sürüm yeniden üretildi. İç dosyaların manifest hash'i aynı;
ZIP üyelerinin zaman kayıtları nedeniyle arşiv hash'i farklı. Eski
arşivler elle güncellenmedi. Bu rapordaki kimlik yalnız son sürümündür.

## Bilimsel kapsam ve son durum

S aday önerisi, U atanmamış gün olarak kalır. Gerçek target/L boş;
günlük gözlem unknown, negatif etiket izni false. Yeni gerçek yangın
etiketi, model eğitimi/tahmini, 2023–2025 bilimsel değer erişimi veya
nihai etiketli birleşim yapılmadı. Dokuz eski model ve 2022 sonuçları
tarihsel deneylerdir; bugünkü paketlemeyle yeni başarım sayılmaz.

Deneysel çalışma verisinin teknik birleştirmesi, model şema devri ve
tek paket erişimi tamamlandı. Veri hazırlığını her seferinde yeniden
başlatmak gerekmiyor. Ana 24 saatlik gerçek yeni yangın hedefine olay,
PU aktarımı ve değerlendirme kanıtı; ayrıca 2024 bitki örtüsü açığı
sürüyor. Bunlar paketlemenin kapattığı konular değildir. Tam 2018–2023
0/1 etiketli nihai birleştirme onayı yok; kapı kapalıdır.

Sonraki teslim çalışması bu sabit deneysel kapsamı, mevcut model/harita
ve rapordaki iddialarla eşleştirmek; okul raporu/demo düzenini bitirmektir.
Kapsamı genişletecek yeni deneyin sorusu ve maliyeti ayrıca açık olmalı.
Tahmini 1 Ocak'a 25 takvim günü var; bu takvim bilimsel başarı garantisi
veya geçmiş iki haftada çalışma yapılmış olduğu iddiası değildir.

## Kimlikler

- Paket `readback.json` SHA:
  `7497b3f15e6f2b73123ba81cc9100076bdb9b062a024090345b31320fcfe284a`.
- Manifest SHA:
  `c1f277c7c9f3780d5605aef4e78ad20bb552dfaae85de5eff5b605472f50663c`.
- ZIP SHA:
  `73a6a1142296ffbdaf6dd1223d661cb3ed4406a16930f05df4c48131a8586f5e`.
- Ayrı denetim:
  `outputs/reports/dataset/working_research_release_audit_v1/20261207T173918Z_1d23c151/readback.json`.
- Önceki yerel-kısıtlı `BASLA.html` yeni pakete alınmadı; onun yerini
  taşınabilir `index.html` aldı. Veri dosyaları değiştirilmedi.

Büyük veri, modeller ve arşiv Git'e gönderilmez; kod/rapor/kimlik kayıtları
gizlilik denetimi sonrasında gönderilir.

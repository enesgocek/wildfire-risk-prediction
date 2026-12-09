# Kısa devam kaydı

Güncelleme: 9 Aralık 2026. Aylık gözlenen NDMI veri setinin dört kapanış işi
bitti; bu dosya yeni eğitim veya başka iş yetkisi değildir. AGENTS.md geçerli.

## Güncel durum — veri hazır, eğitim kullanıcıda

Tek sürümlü yol/kabul kaydı: `configs/monthly_ndmi_release_v1.json`.

Kullanıcı son rapora bağlı nihai birleştirmeyi açıkça onayladı. Rapor
MNDMI-20261209T004857Z_b761c843; kanonik SHA
`a01487b446c9801c7f7dfba2e81b35adaaa5e0e87bf61517df9e6f77e1f12378`.
Güncel parça/kaynak/kod kimlikleri onay kapısında önce/sonra uyuştu.
Birleştirme ve bağımsız veri/ZIP denetimi tamam. Yeniden üretme veya yeni
birleştirme onayı isteme. Asistan model eğitimi/puanlama çalıştırmadı;
araştırmacının tamamladığı basit referans hesabı aşağıda kayıtlı.

Paket: `outputs/reports/dataset/monthly_ndmi_training_package_v1/20261209T011203Z_9d24bdcc/package/`.
İlk açılacak dosya BASLANGIC.md; gerçek CSV/Parquet'ler veriler/ altında.
ZIP üst klasörde `aylik_bitki_ortusu_egitim_verisi_v1.zip`.
531.115 ana kayıt: learning 357.962 (2018–2021), tuning 86.655 (2022),
separate_assessment 86.498 (2023). Tam havuz 1.011.150 satır; eksikler/
ayrılanlar korunuyor. 40 sütun; yalnız columns.json içindeki 28 features
model girdisi. Gelecek kalite, rol ve hedef metadata'sını girdiye alma.

Bağımsız kabul: `monthly_ndmi_dataset_audit_v1/20261209T010701Z_961785ac`, SHA
`e84f550efd7ab260cbf2476fc6910fe1075c5bf5885cdde493c6980e41cdf23c`.
29.323.350 girdi/hedef karşılaştırıldı; üç CSV–Parquet en çok 0 fark.
Paket kabulü: `monthly_ndmi_training_package_audit_v1/20261209T011330Z_571b6ac7`, SHA
`add7cf308fdd73defe1feed3e6f15edc059bdb655e42d7e64ed36f3f457b5652`.
19 ZIP üyesi ve gerçek ön kontrol geçti; 10 yeni ilgili test tamamlandı.

## Sonraki çalışma sınırı

İlk manuel adım dosyası `scripts/training/01_open_monthly_data.py`.
Antigravity PowerShell terminalinde proje kökünden mevcut .venv Python'u
ile çalıştırıldı: araştırmacının paylaştığı sonuç X 357.962 × 28,
y 357.962 (2018–2021). Bu yalnız veri açma, eğitim/değerlendirme değil.
Bu dosyada model/tahmin yok; 2022/2023 verileri de okunmuyor.

İkinci adımı araştırmacı çalıştırdı. Referans sonuç klasörü:
`outputs/reports/experiments/monthly_ndmi_persistence_v1/20261209T133801Z_cdc12052`.
2022'nin 86.655 satırında MAE 0,02452562039, RMSE 0,03423004449 NDMI.
Sonuç ve altı bağlı dosya/kod hash'i asistan tarafından doğrulandı;
gerçek veri tekrar puanlanmadı.

Üçüncü adımı araştırmacı çalıştırdı. Sonuç:
`monthly_ndmi_first_xgboost_v1/20261209T135053Z_e71737cd`.
2018–2021 öğrenme/2022 ayar; MAE 0,02021503899/RMSE 0,02828078861 NDMI.
Aynı 2022 satırlarında basit referansa göre hata azalması %17,57583/%17,38022.
300 ağacın sonuncusu en iyi, süre 13,716 saniye. Dosya/kod/girdi hash'leri
ve kayıt aritmetiği doğrulandı; asistan gerçek veri puanlaması yapmadı.

Şimdi dördüncü adım kullanıcıda: `scripts/training/04_train_xgboost_600.py --run`.
Plan `configs/monthly_ndmi_xgboost_600_v1.json`; yalnız n_estimators 600'e
çıkarıldı, diğer ayarlar/girdiler/yıllar aynı. İlk plan/kod hash'leri sabit.
Bu bir ek denemedir, otomatik devam eden sınırsız arama değil. Sonuç gelince
düşük 2022 MAE'li modeli seç (eşitse ilk 300 sınırı); seçimi sabitleyip
2023 ayrı değerlendirmesini kullanıcı için hazırla. 2023/2025 açılmadı.
600 sınırı için henüz gerçek sonuç bildirilmedi; asistan eğitim/puanlama
başlatmaz. 2022 ayar sonuçları final başarı diye sunulmaz.

Kullanıcı eğitimleri öğrenerek kendisi elle yürütecek; asistan yönerge
verecek. Genel devam ifadesini asistanın fit/puanlama çalıştırma izni
sayma. Eğitim ortamını ve ilk deney adımını kullanıcıyla birlikte ilerlet.
Başlangıç yönergesindeki kod yalnız veriyi açar; model çalıştırmaz.

Hedef 30–36 gün ileri kesimdeki 30 günlük gözlenen NDMI özetidir; gerçek
yangın olasılığı veya mutlak yakıt nemi değil. Retrospektif yeniden analiz/
statik yayın sınırlamaları açık; canlı girdi uyumu ayrıca doğrulanacak.
2023 teknik QA'da görüldü; önceden açılmamış test diye sunma. 2025 final
kapalı, eski yangın/PU dosyaları korunuyor. Günlük canlı hava tehlikesi,
web ve manuel Power BI işleri ayrı aşamalar; şu an başlatılmadı.

[Son teslim ve bütün kimlikler](MONTHLY_NDMI_DATASET_DELIVERY_2026-12-09.md).
Önceki devam notlarının tarihsel bulguları ilgili raporlarda ve Git
geçmişinde korunur; eski yol/indirme/ön onay talimatları aktif görev değil.

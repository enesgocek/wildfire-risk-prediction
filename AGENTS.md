# Proje çalışma kuralları

Bu depo, Antalya, Muğla, İzmir ve Mersin için 24 saatlik yangın riski üzerine
bir bitirme araştırmasıdır. Kullanıcının 4 Kasım 2026 kararıyla TÜBİTAK
2209-A başvurusu artık planlanmıyor. Bilimsel doğruluk, izlenebilirlik,
tekrarlanabilirlik ve veri kabul ölçütleri başvurudan bağımsız korunur.
Önceki başvuru hazırlıkları tarihsel kayıttır; destek veya kabul iddiası değildir.

8 Aralık 2026 son ürün seçimi: ana ürün yönü **Orman Koşulları ve Yangına
Elverişlilik Asistanı** olarak seçildi. Konum ve desteklenen takvim günü
için hava tahminine dayalı yangın tehlikesi, ayrı uydu bitki örtüsü bağlamı
ve veri güncelliği gösterilir. Önceki gerçek yeni yangın/PU araştırması
tarihsel yardımcı çalışmadır; sonuçları bu ürünün doğrulanmış modeli diye
kullanılmaz. Güncel yön `configs/forest_conditions_product_direction_v1.json`
ve STATUS'tadır. Bu seçim veri/yöntem kabulü veya eğitime başlama değildir.

## Önce okunacak belgeler

8 Aralık 2026 kapsam açıklığı: ürün yalnız hava koşullarına indirgenmez.
Meteorolojiyle birlikte bitki/yakıt bağlamı, arazi, insan–orman teması,
uygun tarihli yol/yerleşim ve bulunabilirse yıldırım/geçmiş yangın bağlamı
bilimsel rol, veri kalitesi ve tahmin anında bulunurluk yönünden incelenir.
Özellik havuzu `configs/multifactor_feature_registry_v1.json` içindedir;
yeni aday ölçü hazırlığına devam edilir. Her değişkeni zorla modele almak,
doğrulanmamış ağırlıklarla ortak puan üretmek veya girdi toplamını gerçek
yangın etiketi saymak bu talimattan çıkarılmaz. Haritanın referans yılı,
yayımlanma tarihi ve fiziksel değişimin tarihi ayrı tutulur. Eğitim yine
kullanıcı tarafından manuel; son birleştirme rapora bağlı onay gerektirir.

- `docs/STATUS.md`: tarihli güncel durum ve açık konular.
- `docs/PROJECT.md`: bilimsel kapsam, zaman sözleşmesi ve veri ayrımı.
- `docs/research/RESEARCH_PLAN.md`: araştırma soruları ve aşama kabul ölçütleri.
- `docs/research/2209A_PREPARATION.md`: artık etkin olmayan başvuru planının tarihsel kaydı.
- `docs/README.md`: belge dizini ve dosya yerleşim kuralları.

## Bilimsel doğruluk ve kanıt

- Gerçekleştirilen çalışma, önerilen çalışma ve yorum ayrı belirtilir. Başarı,
  finansman, danışman onayı, bağımsız doğrulama veya yayın kabulü uydurulmaz.
- FIRMS tespit sayısı bağımsız yangın sayısı değildir. İlk uydu tespiti gerçek
  tutuşma zamanı değildir. Eksik gözlem otomatik olarak negatif etikete çevrilmez.
- `daily_observation_status=unknown` ve `negative_label_permitted=false`
  koşulları, bilimsel gerekçe ve doğrulanmış yeni protokol olmadan değiştirilmez.
- 4 Kasım 2026 yöntem yönü: yeni kurumsal talep açmadan pozitif–belirsiz
  (PU) öğrenmenin uygulanabilirliği araştırılır. Bu tercih yöntem kabulü,
  gerçek pozitif doğrulaması veya model eğitimine başlama onayı değildir.
- 19 Kasım 2026 sonraki yöntem yönü: hata içerebilen pozitiflerle PU
  uygulanabilirliği için girdi/varsayım pilotu hazırlanır. Salur'da iki
  kaynak işareti uyumu ve ilk yerel ham merkezinin ortak hücresi için
  olası L üyeliği önerisi hazırlanır; diğer üç ilk hücre aynı vaka
  kimliğiyle incelemede kalır. Bu kararlar Y=1 etiketi, genel eşleştirme
  kuralı, karışım varsayımı doğrulaması veya eğitim kabulü değildir.
- 19 Kasım 2026 kaynak edinimi tercihi: yeni yazışma açmadan açık
  kaynaklarla devam edilir. Mersin yazarına alan açıklaması soru taslağı
  tarihsel hazırlıktır; etkin gönderim görevi veya iletişim yetkisi değildir.
- 8 Aralık 2026 son kaynak açıklaması: kullanıcı yalnız üniversite üzerinden
  resmî yazı/öğrenci işleri yolunu istemiyor; bireysel veri taleplerine açık
  ve gönderimleri kendisi yapıyor. Önceki bütün bireysel iletişimin kapandığı
  yorumu düzeltilmiştir. Asistan uygun alıcıyı doğrulayıp taslak hazırlayabilir;
  genel devam talimatıyla mesaj göndermez. Üniversite yazısı ilerleme kapısı
  yapılmaz. Daha sonra ilk ürün alternatifi açıkça seçildi; kapsam yukarıdaki
  güncel ürün yönüdür. Bireysel iletişim açıklaması tek başına veri/yöntem,
  Y/L, renk eşiği veya eğitim kabulü değildir.
- 19 Kasım 2026 hücre kapsamı yönü: su kuralını geçen 2.889 hücre,
  asgari orman/çalı yüzdesiyle ek eleme yapılmadan inceleme/veri hazırlama
  havuzunda korunur. Olayın yerel örtüsü ayrı kontrol edilir. Bu tercih
  bütün habitat/etiket kabulü veya tüm hücrelerde risk yayımlama izni değildir.
- Eğitim 2018–2023, doğrulama 2024, kapalı final test 2025'tir. Tahmin anında
  bilinmeyen veriler girdiye alınmaz; ERA5-Land geriye dönük yeniden analizdir.
- Bir sonucun kaynağı açık olmalıdır: yerel denetim raporu, uzak iş günlüğü,
  manuel bildirim veya literatür. Uzak günlük tek başına yerel kabul değildir.
- Sayısal iddialarda dönem, birim, örneklem ve sınırlama yazılır. İyileştirme
  oranı yalnız ölçüldüğü karşılaştırmaya atfedilir. Eski test sayısı güncel sayılmaz.

## Yazım ve kayıt

- 13 Aralık 2026 ürün önceliği. Orman Atlası’nın ana odağı günlük
  meteorolojik yangın tehlikesidir. Yürüyüş ve kamp planlaması, temel
  web ürünü tamamlandıktan sonra ayrıca değerlendirilecek.

- Kullanıcının 9 Aralık 2026 son ürün açıklaması: web sitesi son
  kullanıcının seçtiği konum ve gelecek günlerdeki orman koşulları/
  yangına elverişliliği anlamasına yarayan üründür. Geçmiş veri satırları,
  model puan tabloları veya araştırma inceleme ekranı ana ürün değildir;
  geçmiş analiz Power BI'da kalır. Ürün önerisi nesnel sınırlarıyla
  hazırlanır; günlük resmî FWI ile kendi aylık NDMI modelinin rolleri
  karıştırılmaz, haftalık tutuşma olasılığı uydurulmaz. Önce 1. aşama
  güncel kaynak ve 2. aşama konum–tarih servis mantığı ilerletilir;
  web uygulaması 3. aşamada kullanıcı özelleştirmesiyle ele alınır.
  Önceki harita ana ekran tercihi kendiliğinden değiştirilmez. Öneri ve
  mevcut teknik sınır `configs/forest_planner_product_v1.json` içindedir.

- Kullanıcının 9 Aralık 2026 iki ayrı A kararı: aylık model son hazır
  referansla, referans yaşı ve gerçek hedef dönemi açıkça gösterilerek
  yardımcı bağlam olarak hazırlanır. Örneğin 29 Kasım–29 Aralık dönemi,
  9 Aralık'tan başlayan 30 günlük tahmin diye sunulmaz. Günlük ileri hava
  tehlikesi ayrı kalır. Ayrıca kaynak yöntemindeki fark korunarak yalnız
  hazırlanmış Muğla C546/R883 hücresinde tek deneysel aylık model çıktısı
  incelenmesi seçildi. Bu dar deney, yeni kaynakların genel eşdeğerliği,
  bütün konumlarda kullanım veya üretim kabulü değildir. Eski kaynak
  kontrolü değiştirilmez; eğitim veri seti/model ve kapalı 2025 korunur.

- Kullanıcının 9 Aralık 2026 günlük gösterim kararı: düşük, orta, yüksek,
  çok yüksek, aşırı ve çok aşırı olmak üzere altı kaynak sınıfı korunur;
  üç renge birleştirme yapılmaz. Eksik veya güncelliği doğrulanamayan
  kaynak ayrı gri durumda kalır. Bu seçim kaynak zamanı, genel üretim
  kabulü veya yangın olasılığı doğrulaması değildir. Karar ve sınır
  uygulaması `configs/fire_danger_presentation_v1.json` içindedir.

- Kullanıcının 9 Aralık 2026 açık iş bölümü değişikliği: model eğitimi,
  deney ve puanlama komutlarının yürütülmesi asistana devredildi. Bu karar
  aşağıdaki 8 Aralık manuel eğitim zorunluluğunun ve eski elle çalıştırma
  sınırlarının güncel uygulamada yerini alır. Eski hash-bağlı veri/kod/
  onay kayıtları değiştirilmez; yeni yetki ve deneyler ayrı sürümlenir.
  Yerel ve ücretsiz kaynaklarla kontrollü model karşılaştırmaları yapılır;
  daha önce görülen 2023 başarımı tekrar tekrar ayar hedefi yapılmaz,
  2025 final kapalı kalır. En iyi sonuç, sınırları belirli karşılaştırma
  içinde raporlanır; bütün olası modellerin en iyisi iddiası kurulmaz.
  Yapılan işlem, kod akışı ve sonuç burada öğrenci düzeyinde açıklanır;
  mülakatta anlatılabilecek gerekçeler ve küçük kod örnekleri hazırlanır.
  Web özelleştirmesi ve Power BI'ın kullanıcıda olması değişmedi. Bu
  yetki ücretli bulut, yeni nihai veri birleştirmesi veya dış mesaj izni değil.

- Kullanıcının 8 Aralık son ürün seçimi: takvimli konumsal yangına
  elverişlilik ürünü hazırlanır. Gelecek gün hesabı hava tahminine dayanır;
  gerçek tutuşma olasılığı veya yüzde yangın riski diye sunulmaz. Hava
  tehlike indeksi/sınıfı ile uydu bitki örtüsü bağlamı ayrı tutulur;
  doğrulanmamış ağırlıklarla tek risk puanına karıştırılmaz. Bitki nem
  indeksinin gelecekteki değeri ayrı AI araştırma hedefi adayıdır; ufuk,
  örnekleme ve mevcut girdilerle örtüşmeyen hedef tanımı veriyle hazırlanır.
  OGM olay verisi hava tehlikesi modülünün zorunlu girdisi değildir. Takvim
  gerçek erişilebilir tahmin aralığını aşmaz; eksik veri yeşil/düşük sınıf
  yapılmaz. Eski hedefler, hash-bağlı paketler ve model sonuçları korunur.
  Önce yeni hedefe uygun veri hazırlığı; eğitim/evaluasyon kullanıcıda,
  web ve Power BI iş bölümü değişmez. Nihai birleştirme kapısı kaldırılmaz.

- Kullanıcının 8 Aralık 2026 ürün amacı ve öncelik düzeltmesi: web sitesi,
  eğitim/değerlendirme sonrasında seçilen konum için gelecekteki yangın
  riskini gösterecek üründür; geçmiş kayıt inceleme sitesi ana teslim hedefi
  değildir. Geçmiş veri panosu Power BI'da kullanıcı tarafından yapılır.
  Veri seti bu gerçek hedef için hazır değilken web geliştirmesine devam
  edilmez; önce hedef/etiket-PU dayanağı, tahmin anında erişilebilir girdiler
  ve bağımsız değerlendirme çözülür. 44.082 satırlık deneysel tablo veya
  harita prototipi gerçek risk veri seti tamamlandı diye sunulmaz. Günlere
  göre tahmin istenen ürün yönüdür; gün sayısı, gelecek hava girdileri ve
  her ufuk için doğrulama ayrıca hazırlanır. Mevcut 24 saat/5 km sözleşmesi
  sessizce değiştirilmez; kesin konum/ev ölçeğinde doğruluk uydurulmaz.
  Bu açıklık önceki paralel web/BI öncelik planının yerini alır; mevcut
  çıktılar tarihsel yardımcı çalışma olarak korunur.
- Kullanıcının 8 Aralık 2026 web/Power BI iş bölümü: web sitesinin kodlama,
  teknik kurulum ve rutin kontrollerini asistan yapar; görünüm, içerik,
  özellikler ve kullanıcı akışına ilişkin özelleştirme kararlarını kullanıcı
  verir. Bu kararlar somut ekran/akış seçenekleriyle sorulur; son ürün
  tercihleri kullanıcı adına kesinleştirilmez. Power BI raporunu kullanıcı
  eğitimdeki gibi adım adım kendi uygular; asistan kaynakları ve yönergeleri
  hazırlar, beklenen ekran/sonucu açıklar ve sonuçları yorumlar. Genel devam
  talimatıyla Power BI'da kullanıcı yerine rapor oluşturma, görsel/ilişki
  düzenleme veya yenileme/kaydetme işlemi yapılmaz. Veri hazırlığı ve ortak
  aktarım dosyalarının teknik denetimi asistan tarafından sürdürülebilir.
- Kullanıcının 8 Aralık 2026 öğrenme ve iletişim tercihi: ilerleme anlatımı
  öğrenci düzeyinde sade Türkçe olacak; yapılan iş, amacı ve kalan adım
  somut örnekle açıklanacak. Gerekli teknik terim ilk kullanımda açıklanacak.
  Veri seti hazır olduğunda eğitim aşamasından önce kullanıcıya açıkça
  bildirilecek. Sonraki eğitim ve değerlendirme adımlarını kullanıcı kendi
  bilgisayarında çalıştıracak; asistan adım adım yönerge, beklenen çıktı ve
  sonuç yorumu sağlayacak. Asistan yeni model eğitimi/deneyi veya eğitim
  aşamasındaki puanlama/değerlendirme komutlarını kendiliğinden başlatmayacak.
  Genel “devam et” bu işlemleri kullanıcı yerine çalıştırma izni sayılmayacak.
  Önceki eğitilmiş araştırma modelleri tarihsel olarak korunur; kullanıcının
  kendi yaptığı nihai eğitim veya bilimsel kabul olarak sunulmaz. Eğitim
  öncesi veri/uygulama hazırlığı ve rutin teknik kontroller asistanın işidir.
- Kullanıcının 23 Kasım teknik iş bölümü açıklaması: sayım, filtre, satır
  seçimi, sayfalama, grafik/ayrıntı açılması ve benzeri rutin teknik kontroller
  asistanın sorumluluğudur; kullanıcıya test görevi veya ilerleme kapısı olarak
  aktarılmaz. Uygun otomasyonla yapılır. Araç kısıtı varsa doğrulama sınırı
  açık kaydedilir ve bağımsız işler sürdürülür; yapılmamış görsel tarayıcı
  kontrolü yapılmış sayılmaz. Kullanıcıya bilimsel/yöntem kararı, alan bilgisiyle
  insan yorumu veya yalnız kendisinin erişebildiği gerçek müdahale gerektiğinde
  danışılır. Eski rutin ekran kontrolü talepleri bu açıklıkla ilerleme koşulu değildir.
- Kullanıcının 19 Kasım özerk çalışma tercihi: bağımsız ve yetkilendirilmiş
  işler tamamlandıkça sıradaki işe geçilir; her küçük işin sonunda genel
  "devam et" yanıtı beklenmez. İnsan değerlendirmesi veya yöntem kararı
  gerektiğinde somut bulgu, seçenek ve gerekçeli öneri hazırlanarak sorulur.
  Ara bildirimler kısa ve anlamlı gelişmelere odaklı tutulur. Bilimsel kabul
  koşulları ve rapora bağlı nihai birleştirme onayı korunur.
- 13 Aralık 2026 rapor tercihi. Kullanıcı gelinen aşamaya kadar rapor
  istediğinde kısa ve sade Türkçe bir durum özeti ver. Önce doğrudan
  hangi aşamada olunduğunu belirt. Veri boyutu ve model girdileri, eğitim
  ve dönemler, ölçülen başarı ve karşılaştırma, aşamaların durumu ve
  sıradaki işler için kısa başlıklar ve tablolar kullan. Tahmini takvimi
  varsa güncelle. Tamamlanan, devam eden ve bekleyen işleri ayır.
  Teknik ayrıntıları gerektiğinde bağlantıyla sun.
- Kullanıcının 23 Ekim iletişim tercihi: iş bitiminde sohbet içinde yapılan
  işlem, anlaşılır somut örnek, ölçülen bulgu, veriseti hazırlığına katkı,
  açık kalan konu ve sonraki adım açıklanır. Uzun raporu okumak sonuçları
  anlayabilmenin ön koşulu yapılmaz; rapor bağlantısı destekleyici kalır.
- Karar akışı için kullanıcının 14 Ekim açıklaması: proje kararlarında nihai
  yetki kullanıcıdadır. Asistan anlaşılır seçenekler, gerekçeli bir öneri,
  yarar/sınırlama ve kararın sonuçlarını hazırlar; rutin teknik işleri yürütür.
  Danışmanın tek tek yöntem kararlarını incelemesi zorunlu ilerleme koşulu
  yapılmaz. Danışman/uzman katkısı gerektiğinde amacı açıklanan bir seçenek
  olarak sunulur; resmî başvuru koşulları ayrıca değerlendirilir. Kullanıcının
  yöntem tercihi bağımsız doğrulama veya bilimsel başarı kanıtı sayılmaz.
- Kullanıcının 14 Ekim tercihi: insan gözü/araştırmacı/uzman değerlendirmesi
  gereken işlerde neye bakılacağı, somut örnek veya dosya ve beklenen karar
  açıkça bildirilir. Otomatik kontrol insan incelemesi olarak sunulmaz;
  bağımsız teknik hazırlıklar bu bildirim nedeniyle gereksiz yere durdurulmaz.
- Türkçe, açık ve profesyonel araştırma dili kullanılır. Günlüklerde amaç,
  işlem, bulgu, sınırlama ve sonraki adım yer alır. Sohbet talep/yanıt dökümü yazılmaz.
- Günlükte birinci tekil kişi araştırma kararı veya gerçekten yapılan manuel
  iş için kullanılabilir. Otomatik hesaplamalar ve doğrulamalar yöntemleriyle anlatılır.
- Yapay zekâ kullanımını gizleme veya tüm işleri kişisel olarak yapılmış gösterme
  amacıyla kayıt değiştirilmez. Katkı kapsamı `docs/research/AI_USE.md` içinde tutulur;
  teslim, sunum veya olası yayın için katkı beyanı araştırmacı ve ilgili akademik
  sorumlular tarafından kontrol edilir. Başvuru planlanmaması şeffaflık kuralını kaldırmaz.
- Yeni sonuçlar ilgili rapora, güncel özet STATUS'a, günün çalışması Diary'a yazılır.
  PROJECT'in tarihsel bölümüne yeni uzun oturum günlükleri eklenmez.
- Önceki tarihlerdeki bulgular sonradan elde edilen sonuçlarla sessizce değiştirilmez.
  Editoryal düzenleme tarihi ile deney tarihi birbirine karıştırılmaz.

## Mimari ve dosya bütünlüğü

- `src/` ortak Python kütüphanesi, `scripts/` görev bazlı komutlar,
  `configs/` açık yapılandırmalar, `tests/` davranış kontrolleri içindir.
- `data/` veri, `outputs/` üretilmiş rapor/deney/paket alanıdır; büyük veri ve
  kimlik bilgileri Git'e eklenmez. Yeni üst düzey klasör yalnız gerçek gereksinimle açılır.
- Canlı bulut paketleri, dosya yolları, checkpoint anahtarları ve hash ile bağlı
  bilimsel kod, belge düzenlemesi nedeniyle değiştirilmez. Refaktör ayrı değişikliktir;
  paket yeniden üretimi, uyumluluk ve gerekli testlerle değerlendirilir.
- Kabul edilmiş ZIP/JSON/CSV/manifestler elle düzeltilmez; yeni sonuç yeni sürümle üretilir.
- `.env`, OAuth bağlantıları, tokenlar ve kişisel belgeler içerik taramasında yazdırılmaz.
- Anlamlı değişikliğe uygun kontrol çalıştırılır; yalnız metin düzenlemesi için
  bilimsel üretim veya bulut işi yeniden başlatılmaz.

## Nihai birleştirmeden önce son kontrol ve kullanıcı onayı — 14 Ekim 2026

Kullanıcı, nihai etiketli eğitim veri setinin tam birleştirilmesinden önce
birleştirilecek parçaların son kez ayrı kontrol edilmesini ve sonuçları
onayladıktan sonra birleştirme yapılmasını istedi. Meteoroloji, arazi/örtü,
bitki örtüsü, gözlem ve hedef parçalarının güncel manifest/hash, anahtar,
şema, eksik değer, zaman/split ve kabul protokolü sonuçları birlikte sunulur.
Önceki test başarıları bu son kontrolün yerine geçmez. Onay, son kontrol
raporunun kimliğine bağlanır; parça değişirse kontrol/onay yenilenir.
Genel "devam et" talimatı bu nihai birleştirme onayı sayılmaz. Önceden
hazırlanmış özellik adayları korunur; açıkça inceleme amaçlı sınırlı örnek
bağlamaları nihai etiketli birleştirme olarak raporlanmaz. Gelecekteki nihai
birleştirici `final_merge_gate.require_final_merge_approval` kontrolünü
güncel dosya doğrulamasıyla birlikte kullanmalıdır. Şu an gerçek onay makbuzu yoktur.

## GitHub güncelleme tercihi — 10 Ekim 2026

Kullanıcı, her önemli proje değişikliği ve güncellemesinin sonunda uygun
kontrollerden sonra commit ve normal GitHub push yapılmasını açıkça yetkilendirdi.
Her push öncesinde aday/staged dosyalar gizlilik açısından denetlenir: kimlik
bilgileri, OAuth bağlantıları, token/parola, kişisel belgeler, ham/ara veri,
çıktı arşivleri ve büyük ikili dosyalar gönderilmez. `.gitignore` tek başına
yeterli sayılmaz; Git index içeriği ayrıca kontrol edilir. Bulgu varsa
giderilmeden push yapılmaz. Kod/dokümantasyon ve küçük açık yapılandırmalar
izlenebilir commit'lerle gönderilir; force-push veya geçmiş silme yapılmaz.
Bu kalıcı tercih zamanlanmış görev ya da bulut işi başlatma yetkisi değildir.
Gönderim hedefi `https://github.com/enesgocek/wildfire-risk-prediction`, mevcut
`main` dalıdır. Kullanıcı 10 Ekim'de bu deponun kendisine ait olduğunu ve
kontrol edilmiş kod/rapor commit'lerinin gönderimini ayrıca açıkça teyit etti.
Standart içerik kontrolü: `python scripts/quality/check_git_privacy.py --scope staged`.
Otomatik kontrol bütün olası sızıntıları kanıtlamaz; staged diff, dosya listesi
ve boyut incelemesiyle birlikte uygulanır. Kimlik bilgisi bulguları değerleri
yazdırılmadan yalnız dosya/kural/satır bilgisiyle raporlanır.

## Bulut ve maliyet sınırı

Free Trial dışına çıkılmaması ve kişisel ödeme oluşmaması temel çalışma sınırıdır.
Güncel oturumun süre/Stop ayarı ve checkpoint düzeni korunur. Stop işlemi kaynak
silme olarak raporlanmaz. Tam kaynak kaldırma, doğrulanmış sonuçların korunmasıyla
birlikte `docs/GCP_FINAL_CLEANUP.md` planına göre yürütülür. Bu dosya yeni bir
bulut işi, ücretli yükseltme, kaynak silme veya dış iletişim yetkisi vermez.

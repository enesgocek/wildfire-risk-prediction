# Atlas NOAA yaz arşivi ve bölgesel çözünürlük kontrolü

13 Aralık 2026 akşamı, Antalya, İzmir, Mersin ve Muğla.

## Yaz arşivi

NOAA/CPC’nin `CPC/ID/FWI` ve `CPC/li.xu/FWI` adreslerindeki
katalogların SHA-256 değerleri aynıydı. Her ikisi de 8 Ekim–12
Aralık 2026 arasında 66 ardışık 00 UTC koşusu listeliyordu.
Haziran–Ağustos koşusu görünmedi. 15 Haziran, 15 Temmuz ve
15 Ağustos için katalogdaki dosya adı biçimiyle yapılan HTTP
başlık istekleri iki adreste de 404 döndü. Kataloğun bildirdiği
8 Ekim dosyası iki adreste de 200 döndü. Bu denetimde erişilebilen
NOAA/CPC yaz FWI dosyası bulunamadığı için doğrudan yaz doğrulaması açık.
[NOAA/CPC kataloğu](https://ftp.cpc.ncep.noaa.gov/CPC/ID/FWI/catalog.json).

NOAA’nın ayrı GEFS arşivi hava modeli girdilerini yayımlıyor.
CPC’nin FWI ürününü yeniden hesaplamak için bu girdilerle birlikte
başlangıç yakıt nemi ve ürünün hesaplama ayarları gerekir.
[GEFS açık arşivi](https://registry.opendata.aws/noaa-gefs/).

## Ekim koşusu

Kataloğun en eski koşusu olan 8 Ekim 00.00 UTC incelendi.
9–15 Ekim için dört örnek noktanın 28 değerinin tamamı okundu.
2.889 çalışma noktası 64 farklı NOAA merkezine eşlendi ve
bu koşudaki yedi günde hepsi sayısal değer buldu.

| Örnek nokta | 9–15 Ekim FWI aralığı |
|---|---:|
| Antalya | 0,20–8,46 |
| İzmir | 0,68–8,37 |
| Mersin | 0,14–8,74 |
| Muğla | 0,45–8,40 |

NetCDF üretimi 10 Ekim 02.01.59 UTC, sunucudaki değişiklik
zamanı 10 Ekim 02.02.02 UTC. Aralıkta incelenen koşuda
başlangıçtan dosya üretimine yaklaşık 28,5 saat, Ekimde yaklaşık
50 saat geçti. İncelenen Ekim dosyası, takvimdeki ilk geçerli gün
olan 9 Ekim geçtikten sonra oluşturulmuş. Bu dosyadaki 9 Ekim
satırı, 9 Ekim’de kullanıcıya sunulabilecek bir tahmin sayılamaz.
Farklı gecikmeler, üretim ve erişim zamanının her koşu için
ayrı kontrol edilmesini gerektiriyor.

## Haziran referansında ızgara etkisi

Yerelde önceden doğrulanmış 1–30 Haziran 2022 CEMS tarihsel
FWI dosyası kullanıldı. Aynı dosyada en yakın 0,25° merkezden
okunan değer ile yalnız 0,5° aralıklı mevcut merkezlerden seçilen
değer karşılaştırıldı. İki örneklemede de eksikler korundu.
Bu işlem, NOAA tahmini ile CEMS arasında bir başarı karşılaştırması
yapmadan bölgesel örnekleme farkını ölçer.
[CEMS tarihsel ürün kılavuzu](https://confluence.ecmwf.int/spaces/CEMS/pages/340779714/User+Guide+for+Fire+danger+indices+historical+data+from+the+Copernicus+Emergency+Management+Service).

| Örnek nokta | Eşleşen gün | Ortanca / en büyük fark, FWI |
|---|---:|---:|
| Antalya | 30/30 | 0,00 / 0,00 |
| İzmir | 30/30 | 4,50 / 13,45 |
| Mersin | 30/30 | 0,00 / 0,00 |
| Muğla | 30/30 | 1,18 / 5,22 |

Antalya ve Mersin örnekleri iki aralıkta aynı merkeze düştü.
Çalışma alanındaki 86.670 nokta-günün 86.610’unda her iki aralıkta
değer bulundu. Mutlak farkın ortancası 3,02, yüzde 90’lık dilimi
13,32 FWI birimi. Daha seyrek ızgarada 60 nokta-gün eksik kaldı.
Tek ay ve dört örnek nokta bütün sıcak sezonu temsil etmez.

## Atlas kararı

NOAA, kaynağı, üretim saati ve 0,5° ölçeği yazan bölgesel sayısal
FWI karşılaştırmasını teknik olarak destekliyor. Canlı tehlike
renkleri için yaz sezonunun gerçek NOAA tahminleri ve o tarihte
erişilebilirlik kanıtı eksik. Günlük kart ayrı bir kabul
tamamlanana kadar EFFIS kaynak durumunu gösteriyor.

Sayısal kayıtlar, `outputs/reports/dataset/` altında.

- Ekim koşusu `atlas_noaa_fwi_audit_v1/20261213T193819Z/report.json`
  · SHA-256 `aadb1e59be9da6592c38ce9785389d61f598eea738b181a4d95d19f1fd4224ae`
- Haziran ızgara etkisi `atlas_fwi_grid_sensitivity_v1/20261213T193752Z/report.json`
  · SHA-256 `2b747bc9e4f021d037b30498a3634605ee8a5f6160ef0848306462ca3ba777c6`

Yerelde aynı dosyalarla yeniden çalıştırma.

```powershell
.\.venv\Scripts\python.exe -m scripts.quality.audit_atlas_noaa_fwi outputs/cache/atlas_noaa_fwi/catalog-summer-check-ID.json --cycle 2026-10-08
.\.venv\Scripts\python.exe -m scripts.quality.audit_atlas_fwi_grid_sensitivity
```

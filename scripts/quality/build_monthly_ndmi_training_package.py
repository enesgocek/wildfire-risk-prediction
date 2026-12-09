"""Portable, hash-bound data handoff; no fitting or prediction."""

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

import pandas as pd
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_dictionary import dictionary_rows
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
AUDIT = BASE / "monthly_ndmi_dataset_audit_v1/20261209T010701Z_961785ac/readback.json"

PREFLIGHT = '''"""Veri aktarimini denetler; model egitmez veya puanlamaz."""
import hashlib
import json
from pathlib import Path
import pyarrow.parquet as pq

root = Path(__file__).resolve().parent
manifest = json.loads((root / "paket_manifesti.json").read_text(encoding="utf-8"))
for name, expected in manifest["files"].items():
    state = hashlib.sha256()
    with (root / name).open("rb") as stream:
        for block in iter(lambda: stream.read(2 * 1024 * 1024), b""):
            state.update(block)
    if state.hexdigest() != expected:
        raise ValueError("Dosya kimligi farkli: " + name)
columns = json.loads((root / "veriler/columns.json").read_text(encoding="utf-8"))
assert len(columns["features"]) == 28
for role, expected in manifest["primary_counts_by_role"].items():
    actual = pq.ParquetFile(root / "veriler" / (role + ".parquet")).metadata.num_rows
    assert actual == expected
    print(role, actual)
print("PASS: paket dosyalari dogrulandi; model egitimi veya puanlama yapilmadi.")
'''


def main():
    if digest(AUDIT) != "e84f550efd7ab260cbf2476fc6910fe1075c5bf5885cdde493c6980e41cdf23c":
        raise ValueError("Independent dataset acceptance changed")
    audit = json.loads(AUDIT.read_text())
    if not audit["ready_for_user_manual_training"] or audit["new_model_training_or_scoring"]:
        raise ValueError("Dataset has not passed independent acceptance")
    dataset = ROOT / audit["dataset_path"]
    if digest(dataset / "manifest.json") != audit["dataset_manifest_sha256"]:
        raise ValueError("Accepted dataset manifest changed")
    manifest = json.loads((dataset / "manifest.json").read_text())
    required = sum(item["bytes"] for item in manifest["artifacts"].values())
    if shutil.disk_usage(ROOT).free < required * 3 + 512 * 1024**2:
        raise ValueError("Insufficient space for an independent folder and ZIP copy")
    output = (
        BASE
        / "monthly_ndmi_training_package_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    package = output / "package"
    package.mkdir(parents=True, exist_ok=False)
    copied = {}

    def copy(source, name, expected=None):
        actual = digest(source)
        if expected is not None and actual != expected:
            raise ValueError("Accepted source changed before delivery copy")
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if digest(target) != actual:
            raise ValueError("Delivery copy changed content")
        copied[name] = {"source": str(source.relative_to(ROOT)), "sha256": actual}

    for name, item in manifest["artifacts"].items():
        copy(dataset / name, "veriler/" + name, item["sha256"])
    copy(
        dataset / "manifest.json",
        "izlenebilirlik/birlestirme_asamasi_manifest.json",
        audit["dataset_manifest_sha256"],
    )
    copy(AUDIT, "izlenebilirlik/bagimsiz_veriseti_denetimi.json")
    copy(
        ROOT / manifest["review_path"],
        "izlenebilirlik/onaylanan_son_kontrol.json",
        manifest["review_file_sha256"],
    )
    copy(
        ROOT / manifest["approval_path"],
        "izlenebilirlik/kullanici_onayi.json",
        manifest["approval_sha256"],
    )
    copy(
        ROOT / "configs/monthly_ndmi_dataset_protocol_v1.json",
        "izlenebilirlik/yontem_sozlesmesi.json",
        "7247574700b4b89372ce1c9cf29fe6d3750d1f52d8672bfe60d50ddf1aa75d00",
    )
    columns = json.loads((package / "veriler/columns.json").read_text())
    schema = pq.ParquetFile(package / "veriler/cohort.parquet").schema_arrow.names
    dictionary = dictionary_rows(schema, columns["features"], columns["target"])
    write_json(package / "degisken_sozlugu.json", {"columns": dictionary})
    pd.DataFrame(dictionary).to_csv(
        package / "degisken_sozlugu.csv", index=False, encoding="utf-8-sig"
    )
    write_json(
        package / "VERISETI_DURUMU.json",
        {
            "ready_for_user_manual_training": True,
            "task": "retrospective_monthly_observed_NDMI",
            "review_sha256": manifest["review_sha256"],
            "dataset_acceptance_sha256": digest(AUDIT),
            "features": columns["features"],
            "target": columns["target"],
            "cohort_rows": audit["cohort_rows_checked"],
            "primary_counts_by_role": audit["primary_counts_by_role"],
            "models_trained_or_scored": False,
            "live_fire_probability_validated": False,
            "2025_final_values_opened": False,
        },
    )
    (package / "egitim_oncesi_kontrol.py").write_text(PREFLIGHT, encoding="utf-8")
    (package / "BASLANGIC.md").write_text(
        """# Eğitim verisi — başlangıç

Bu paket, yaklaşık aylık gözlenen uydu nem indeksi (NDMI) araştırmasının
manuel model eğitimi için doğrulanmış veri setidir. Model henüz eğitilmedi.
Hedef; 30–36 gün ileride biten 30 günlük geçerli kara pikseli NDMI özetidir.
Gerçek yangın çıkma olasılığı veya ölçülmüş mutlak yakıt nemi değildir.

## Hangi dosya ne için?

| Dosya | Kullanım | Satır |
|---|---|---:|
| veriler/learning.parquet veya learning.csv | Öğrenme, 2018–2021 | 357.962 |
| veriler/tuning.parquet veya tuning.csv | Ayar karşılaştırması, 2022 | 86.655 |
| veriler/separate_assessment.* (CSV/Parquet) | Ayrı değerlendirme, 2023 | 86.498 |
| veriler/cohort.parquet | Eksikler/ayrılanlar dahil bütün araştırma havuzu | 1.011.150 |

CSV ve Parquet aynı kayıtları içerir; ikisini birbirine ekleme. Ana
öğrenme dosyalarında 28 girdi ve hedefte eksik/sonsuz değer yoktur.
Tam havuzda boşlar ve ayrılma nedenleri bilerek korunur; bu havuzu
doğrudan ana öğrenme dosyası yerine kullanma. Bir kayıt bir yangın değildir.

## Model girdisi seçimi

Yalnız `veriler/columns.json` içindeki `features` listesi kullanılır.
`target` alanı hedefin adıdır. Hedef, gelecek zaman/kalite alanları,
rol ve uygunluk bayrakları modele girdi olarak eklenmez. `drop(target)`
ile geriye kalan bütün sütunları kullanmak bu veri seti için doğru değildir.
40 sütunun birimleri ve rolleri değişken sözlüğündedir.

Yıl ayrımını karıştırma; rastgele satır ayrımı yapma. Ayarları 2022 ile
karşılaştır; 2023 sonucuna bakarak model/ayar seçme. 2023 teknik veri
kontrolünde görüldü, daha önce açılmamış test olarak sunulmayacak. Eski
yangın çalışmasının kapalı 2025 testi bu pakette yoktur.

## İlk elle açma — model çalıştırmaz

Çalışma dizini bu BASLANGIC.md dosyasının bulunduğu klasör olmalıdır.
Projenin mevcut Python ortamında pandas ve pyarrow bulunuyor.

```python
from pathlib import Path
import json
import pandas as pd

base = Path.cwd()
columns = json.loads((base / "veriler/columns.json").read_text(encoding="utf-8"))
learning = pd.read_parquet(base / "veriler/learning.parquet")
X = learning.loc[:, columns["features"]]
y = learning.loc[:, columns["target"]]
print(X.shape, y.shape)  # (357962, 28), (357962,)
```

Bu kod yalnız veriyi açar; eğitmez veya tahmin üretmez. Model ve deney
adımları araştırmacı tarafından elle yürütülecek. Taşıma sonrasında
`python egitim_oncesi_kontrol.py` dosya kimliklerini ve sayımları kontrol eder.

## Yöntem sınırları

Uydu girdileri geçmiş 30/60 günden, hedef gelecekteki ayrı 30 günden gelir.
En az 0,80 destek/AOI ve tam hava kuralı ana maskedir; 0,50/0,95 yardımcı
maskeler tam havuzda durur. Destek oranı kesin alan yüzdesi değildir;
oran aşımı işaretleri korunur. İndeks ormana özel piksel maskesi değildir;
karma tarım/yapay yüzey bağlamı bulunabilir. Eksiklik rastgele varsayılmaz.

ERA5-Land geriye dönük yeniden analizdir; canlı girdi uyumu ayrıca
doğrulanmalıdır. Bu veri setinin hazır olması günlük canlı yangın hava
tehlikesi ürününün tamamlandığı anlamına gelmez. Model değerlendirmesinde
NDMI hata birimi kullanılacak; gerçek yangın AP başarımı denmeyecek.

## Kabul ve izlenebilirlik

Güncel veri kabulü `VERISETI_DURUMU.json` ve bağımsız denetim kaydındadır.
Birleştirme aşaması manifesti, o anda son okuma beklediğini belirten
tarihsel durumuyla değiştirilmeden korunmuştur. Açık kullanıcı onayı,
onaylanan son rapor ve yöntem sözleşmesi izlenebilirlik klasöründedir.
Veri dosyalarını elle düzeltme; değişiklik gerekiyorsa yeni sürüm üret.
""",
        encoding="utf-8",
    )
    files = {
        path.relative_to(package).as_posix(): digest(path)
        for path in package.rglob("*")
        if path.is_file()
    }
    write_json(
        package / "paket_manifesti.json",
        {
            "version": "monthly_ndmi_training_package_v1",
            "files": files,
            "primary_counts_by_role": audit["primary_counts_by_role"],
            "ready_for_user_manual_training": True,
            "new_model_training_or_scoring": False,
        },
    )
    archive = output / "aylik_bitki_ortusu_egitim_verisi_v1.zip"
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=1) as zipped:
        for path in sorted(package.rglob("*")):
            if path.is_file():
                zipped.write(
                    path,
                    path.relative_to(package).as_posix(),
                    compress_type=ZIP_STORED if path.suffix == ".parquet" else ZIP_DEFLATED,
                    compresslevel=1,
                )
    write_json(
        output / "readback.json",
        {
            "status": "training_package_created_awaiting_independent_archive_audit",
            "producer_sha256": digest(Path(__file__)),
            "dictionary_helper_sha256": digest(
                ROOT / "src/wildfire_risk_prediction/monthly_ndmi_dictionary.py"
            ),
            "dataset_acceptance_sha256": digest(AUDIT),
            "package_manifest_sha256": digest(package / "paket_manifesti.json"),
            "source_copies": copied,
            "package_files": len(files) + 1,
            "archive_sha256": digest(archive),
            "archive_bytes": archive.stat().st_size,
            "source_artifacts_modified": False,
            "new_model_training_or_scoring": False,
            "2025_final_values_opened": False,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("training_package_created_awaiting_independent_archive_audit", flush=True)


if __name__ == "__main__":
    main()

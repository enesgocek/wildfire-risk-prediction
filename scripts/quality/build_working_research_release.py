"""Bundle the current inspection table and unchanged historical model/map interface."""

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

from verify_local_research_release import verify

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
OLD = BASE / "portable_research_release_v1/20261124T190220Z_58fe285c"
DATA = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99"
SCREEN = BASE / "experimental_SU_inspection_v2/20261123T102954Z_6d6e52c1"
AUDIT = BASE / "research_assembly_audit_v1/20261207T172107Z_2925af0f/readback.json"
HANDOFF = BASE / "research_model_handoff_v1/20261207T172704Z_effec3df/readback.json"
NOTE = ROOT / "docs/RESEARCH_DATA_ASSEMBLY_2026-12-07.md"


def save(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def main():
    pins = {
        DATA / "readback.json": "0e4cb3c9c767faf05599fd0ec20f9ea1eb06cc4809f9bcf409694704f0bf723b",
        AUDIT: "8a61125b66495325ae375fc4b47aa17db2a51863945969a7e125bc9a8481341e",
        HANDOFF: "4ddefe8d8edbe4c7c1fcc7a6355665c6b3c33e1e6effcbe88bf364e1290cb909",
        SCREEN
        / "readback.json": "86270dea5d9d12a1764ead780dcfa79166bed60a0977bf712e3df497d84bc366",
        Path(__file__): digest(Path(__file__)),
        NOTE: digest(NOTE),
    }
    if not all(digest(p) == h for p, h in pins.items()):
        raise ValueError("Changed pinned research source")
    original = json.loads((OLD / "readback.json").read_bytes())
    if (
        original["manifest_sha256"]
        != "3f53aa69098bc61fa282434e3cfeb2f40f0076eff9a2b375874bc1d9dae0af1a"
    ):
        raise ValueError("Unexpected historical package")
    old_check = verify(OLD)
    out = (
        BASE
        / "working_research_release_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    package = out / "package"
    package.mkdir(parents=True, exist_ok=False)
    print(out.relative_to(ROOT).as_posix(), flush=True)

    def copy(source, relative):
        if source.is_symlink() or not source.is_file() or not source.resolve().is_relative_to(ROOT):
            raise ValueError("Unexpected package source")
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        sha = digest(source)
        if digest(target) != sha:
            raise ValueError("Package copy mismatch")
        pins[source] = sha

    for source in sorted((OLD / "package").rglob("*")):
        if source.is_file():
            copy(source, "historical/" + source.relative_to(OLD / "package").as_posix())
    data_receipt = json.loads((DATA / "readback.json").read_bytes())
    for name, sha in data_receipt["artifact_sha256"].items():
        if name == "BASLA.html":
            continue  # Original local-only launcher is superseded here; data bytes are unchanged.
        if digest(DATA / name) != sha:
            raise ValueError("Working dataset artifact changed")
        copy(DATA / name, "working_dataset/" + name)
    copy(DATA / "readback.json", "working_dataset/source_receipt.json")
    screen_receipt = json.loads((SCREEN / "readback.json").read_bytes())
    for name in ("inceleme.html", "review_data.js"):
        if digest(SCREEN / name) != screen_receipt["artifact_sha256"][name]:
            raise ValueError("Original full-cohort interface changed")
        copy(SCREEN / name, "full_inspection/" + name)
    copy(AUDIT, "evidence/assembly_audit.json")
    copy(HANDOFF, "evidence/model_handoff.json")
    copy(NOTE, "notes/RESEARCH_DATA_ASSEMBLY_2026-12-07.md")
    (package / "index.html").write_text(
        "<!doctype html><html lang='tr'><meta charset='utf-8'>"
        "<title>Yangın araştırması — çalışma paketi</title>"
        "<style>body{font:18px system-ui;max-width:960px;margin:45px auto;padding:24px;"
        "background:#f5f7fa;color:#18334d}a{color:#175c91}li{margin:18px 0}"
        ".note{background:#fff4d7;border-left:5px solid #a47925;padding:16px}</style>"
        "<h1>Araştırma verisi ve model incelemesi</h1><p>Çalışma sürümü · 7 Aralık 2026</p>"
        "<p><b>44.082 hücre–gün · 822 hücre · 27 özellik · 9 adaylık ayarı</b></p>"
        "<ol><li><a href='full_inspection/inceleme.html'>"
        "Tüm çalışma verisini filtreleyerek incele</a>"
        "<br>2018–2022 kaynak koşullu takvim: 44.082 satır.</li>"
        "<li><a href='historical/interface/inceleme.html'>Haritalı model sonuçlarını aç</a>"
        "<br>Önceden hesaplanan 2022 sonuçları; varsayılan dört il ekranı 6.573 kayıt, "
        "4.841 puanlanabilir. Bütün veri tablosunun satır sayısı değildir.</li>"
        "<li><a href='working_dataset/research_review.csv'>Birleşik araştırma tablosu — CSV</a>"
        " · <a href='working_dataset/research_review.parquet'>Parquet</a>"
        "<br>106 sütun: özellik + kaynak + kalite + ayrı adaylık bayrakları.</li>"
        "<li><a href='notes/RESEARCH_DATA_ASSEMBLY_2026-12-07.md'>"
        "Güncel kapsam ve kontrol sonucu</a>"
        " · <a href='working_dataset/README.txt'>Veri okuma rehberi</a></li></ol>"
        "<div class='note'><b>Nasıl yorumlanmalı?</b> S aday önerisi, U üyeliği atanmamış "
        "gündür; gerçek yangın / yangın yok etiketleri değildir. Model puanı doğrulanmış "
        "yangın olasılığı sayılmaz. Gerçek hedef boş, gözlem unknown kalır. "
        "Bu paket nihai 0/1 etiketli eğitim birleşimi değildir.</div>"
        "<p>Yeni model çalıştırılmadı. 2024 uydu eksikleri bu pakete eklenmedi; "
        "2025 final testi kapalıdır. İnceleme için internet veya kullanıcı girişi gerekmez.</p>"
        "<p>Taşımak için ZIP'in tamamını çıkarıp index.html dosyasını açın. "
        "historical klasöründeki belgeler tarihsel anlık görüntülerdir.</p></html>",
        encoding="utf-8",
    )
    (package / "README.txt").write_text(
        "ÇALIŞMA PAKETİ — 7 Aralık 2026\n\nindex.html ile başlayın.\n"
        "working_dataset: güncel birleşik araştırma tablosu ve parça kontrolleri.\n"
        "full_inspection: özgün 44.082 satırlık filtre ekranının değişmemiş kopyası.\n"
        "historical: eski 499 dosyalık paket, modeller/2022 skorları/harita aynen korunur.\n"
        "evidence: ayrı denetim ve model şema devri; notes: güncel kapsam.\n"
        "S/U gerçek 0/1 değildir. Metadata ve kalite sütunları model girdisi değildir.\n"
        "Veri tablosunda gerçek target/L boş, observation unknown, negative false.\n"
        "Yeni eğitim, tahmin, yıl erişimi, nihai etiketli birleştirme veya yayın yapılmadı.\n"
        "Kod/birleştirme/otomatik kontroller yapay zekâ desteğiyle hazırlandı; insan saha\n"
        "etiketlemesi veya bağımsız bilimsel doğrulama olarak sunulmaz. Lisanslar korunur.\n",
        encoding="utf-8",
    )
    entries = {
        p.relative_to(package).as_posix(): {"bytes": p.stat().st_size, "sha256": digest(p)}
        for p in package.rglob("*")
        if p.is_file()
    }
    save(
        package / "manifest.json",
        {
            "version": "working_research_release_v1",
            "files": entries,
            "new_true_labels_or_training": False,
            "assembly_rows": 44082,
        },
    )
    archive = out / "research_release.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=6) as zipped:
        for path in sorted(package.rglob("*")):
            if path.is_file():
                zipped.write(path, path.relative_to(package).as_posix())
    if not all(digest(p) == h for p, h in pins.items()):
        raise ValueError("Source changed during packaging")
    result = {
        "status": "working_research_release_built_pending_independent_verification",
        "analysis_date": "2026-12-07",
        "files_including_manifest": len(entries) + 1,
        "historical_files_preserved": old_check["files_including_manifest"],
        "excluded_local_only_page": "working_dataset/BASLA.html",
        "manifest_sha256": digest(package / "manifest.json"),
        "zip_sha256": digest(archive),
        "zip_bytes": archive.stat().st_size,
        "new_training_prediction_or_final_labelled_merge": False,
        "input_sha256": {p.relative_to(ROOT).as_posix(): h for p, h in pins.items()},
        "producer_sha256": digest(Path(__file__)),
    }
    save(out / "readback.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "input_sha256"}), flush=True)


if __name__ == "__main__":
    main()

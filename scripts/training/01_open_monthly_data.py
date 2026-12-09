"""Manuel öğrenme adımı 1: yalnız veriyi açar; model eğitmez veya puanlamaz."""

import json
import sys
from pathlib import Path

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]


def main():
    # Türkçe açıklamalar terminalde bozulmasın.
    sys.stdout.reconfigure(encoding="utf-8")
    release = json.loads(
        (ROOT / "configs/monthly_ndmi_release_v1.json").read_text(encoding="utf-8")
    )
    dataset = ROOT / release["dataset_path"]
    if digest(dataset / "manifest.json") != release["dataset_manifest_sha256"]:
        raise ValueError("Kabul edilmiş veri setinin kimliği değişmiş")
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf-8"))
    for name in ("columns.json", "learning.parquet"):
        if digest(dataset / name) != manifest["artifacts"][name]["sha256"]:
            raise ValueError("Kabul edilmiş öğrenme dosyası değişmiş")

    columns = json.loads((dataset / "columns.json").read_text(encoding="utf-8"))
    features, target = columns["features"], columns["target"]
    learning = pd.read_parquet(dataset / "learning.parquet")

    # X: modelin kullanacağı geçmiş bilgiler. Yalnız onaylı 28 sütunu seçeriz.
    X = learning.loc[:, features]
    # y: öğrenilecek sayısal gelecek NDMI özeti; yüzde yangın riski değildir.
    y = learning.loc[:, target]

    print("Öğrenme verisi açıldı.")
    print(f"X (girdiler): {X.shape[0]} satır, {X.shape[1]} sütun")
    print(f"y (hedef): {len(y)} değer")
    print(f"Hedef sütunu: {target}")
    print("Dönem: 2018-2021")
    print("\nİlk üç kayıttan geçmiş bilgi ve gelecek hedef örneği:")
    print(
        learning[["temperature_mean_c", "vegetation_30d_ndmi", target]]
        .head(3)
        .to_string(index=False)
    )
    print("\nBu adım yalnız veriyi açtı. Eğitim veya tahmin çalıştırılmadı.")
    print("2022 ayar ve 2023 ayrı değerlendirme dosyaları açılmadı.")


if __name__ == "__main__":
    main()

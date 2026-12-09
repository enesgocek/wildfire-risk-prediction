"""Turkish data dictionary with an exact approved predictor whitelist."""

from wildfire_risk_prediction.monthly_ndmi_final_merge_gate import feature_columns


def dictionary_rows(columns, features, target):
    if features != feature_columns() or target != "target_future_30d_ndmi":
        raise ValueError("Dictionary must describe the approved 28-input task")
    definitions = {
        "grid_id": ("kimlik", "metin", "Mevcut yaklaşık 5 km araştırma hücresinin kimliği."),
        "issue_cutoff_utc": (
            "zaman_anahtarı",
            "UTC",
            "Geçmiş girdilerin bittiği 00:00 UTC kesimi.",
        ),
        "temperature_mean_c": (
            "girdi",
            "°C",
            "Önceki 24 saatin alan ağırlıklı ortalama sıcaklık özeti.",
        ),
        "temperature_min_c": (
            "girdi",
            "°C",
            "Yerel kaynak hücrelerindeki 24 saatlik minimumların alan ağırlıklı özeti.",
        ),
        "temperature_max_c": (
            "girdi",
            "°C",
            "Yerel kaynak hücrelerindeki 24 saatlik maksimumların alan ağırlıklı özeti.",
        ),
        "dewpoint_mean_c": ("girdi", "°C", "Önceki 24 saatin ortalama çiğ noktası sıcaklık özeti."),
        "wind_speed_mean_ms": (
            "girdi",
            "m/s",
            "Saatlik 10 m rüzgâr hızlarının geçmiş 24 saat ortalama özeti.",
        ),
        "wind_speed_max_ms": (
            "girdi",
            "m/s",
            "Saatlik rüzgâr hızlarının maksimum özeti; hamle/gust ölçümü değildir.",
        ),
        "soil_water_layer_1_mean": (
            "girdi",
            "m³/m³",
            "Birinci toprak katmanının geçmiş 24 saat hacimsel su özeti.",
        ),
        "elevation_mean_m": (
            "girdi",
            "m",
            "Araştırma alanındaki kaynak yükseltilerinin alan ağırlıklı ortalaması.",
        ),
        "elevation_std_m": (
            "girdi",
            "m",
            "Kaynak yükseltilerinin alan ağırlıklı standart sapması.",
        ),
        "slope_mean_deg": ("girdi", "derece", "Arazi eğiminin alan ağırlıklı ortalaması."),
        "northness_mean": (
            "girdi",
            "boyutsuz",
            "Eğimli geçerli alanda bakı kosinüsünün ortalaması.",
        ),
        "eastness_mean": ("girdi", "boyutsuz", "Eğimli geçerli alanda bakı sinüsünün ortalaması."),
        "known_endpoint_lead_days": (
            "girdi",
            "gün",
            "Takvimden kesim anında bilinen uç ufku: 30,31,32,35,36 gün.",
        ),
        "target_future_30d_ndmi": (
            "hedef",
            "boyutsuz_indeks",
            "Gelecek kesimde son 30 günün piksel medyanlarının alan ağırlıklı NDMI özeti; "
            "yangın olasılığı değildir.",
        ),
        "future_cutoff_utc": (
            "hedef_zamanı",
            "UTC",
            "Gelecek 30 günlük gözlem aralığının hariç bitişi; girdi listesine alınmaz.",
        ),
        "future_window_start_utc": (
            "hedef_zamanı",
            "UTC",
            "Gelecek gözlem aralığının dahil başlangıcı; kesimden 0–6 gün sonra olabilir.",
        ),
        "role": ("ayrım", "kategori", "learning:2018–2021, tuning:2022, separate_assessment:2023."),
        "main_0p8": (
            "kalite_maskesi",
            "bool",
            "Seçilen ana yıl, gözlem, sonlu girdi, en az 0,80 destek ve tam hava kuralını sağlar.",
        ),
        "sensitivity_0p5": (
            "yardımcı_maske",
            "bool",
            "Aynı diğer kurallarla 0,50 uydu destek eşiği; model girdisi değildir.",
        ),
        "sensitivity_0p95": (
            "yardımcı_maske",
            "bool",
            "Aynı diğer kurallarla 0,95 uydu destek eşiği; model girdisi değildir.",
        ),
        "selected_main_exclusion_bits": (
            "denetim",
            "bit_maskesi",
            "1:rol sınırı;2:sonlu olmayan girdi;4:hedef eksik;8:hava tam değil;"
            "16:destek<0,80. Birden çok bit bulunabilir.",
        ),
        "support_ratio_above_one_any": (
            "denetim",
            "bool",
            "Geçmiş/hedef destek oranı 1+1e-7 üstünde; ham oran kırpılmadı. "
            "Gelecek kalite içerdiği için girdi değildir.",
        ),
        "target_within_role_boundary": (
            "ayrım_denetimi",
            "bool",
            "Gelecek gözlem aralığı kendi rolünün sonunu geçmiyor; model girdisi değildir.",
        ),
    }
    covers = {
        "forest": "orman",
        "shrub": "çalı",
        "herbaceous": "otsu örtü",
        "agriculture": "tarım",
        "urban": "yapay yüzey",
        "water": "su",
        "natural_vegetation": "orman+çalı+otsu örtü",
    }
    for name, description in covers.items():
        definitions[name + "_fraction"] = (
            "girdi",
            "oran_0_1",
            f"2017 haritasındaki {description} alan oranı; yayımlanma tarihi ayrı konudur.",
        )
    for hours in (24, 72, 168, 336):
        definitions[f"rain_{hours}h_nonnegative_mm"] = (
            "girdi",
            "mm",
            f"Kesimden bir saat önce biten {hours} saatlik yağış özeti; "
            "küçük negatif toplamlar mevcut politika ile düzeltilir.",
        )
    for days in (30, 60):
        for index in ("ndvi", "ndmi"):
            definitions[f"vegetation_{days}d_{index}"] = (
                "girdi",
                "boyutsuz_indeks",
                f"Geçmiş {days} günün kara pikseli medyan {index.upper()} değerlerinin "
                "alan ağırlıklı özeti; ormana özel maske değildir.",
            )
    if len(set(columns)) != len(columns) or set(columns) != set(definitions):
        raise ValueError("Dictionary schema has a missing, repeated or unknown column")
    rows = []
    for column in columns:
        role, unit, description = definitions[column]
        if (column in features) != (role == "girdi"):
            raise ValueError("Metadata/target was incorrectly declared a model input")
        rows.append(
            {
                "column": column,
                "role": role,
                "unit": unit,
                "use_as_primary_input": column in features,
                "description_tr": description,
            }
        )
    return rows

"""Six source bands; numeric access alone never authorizes a reassuring display."""

import math

LABELS = {
    "low": "Düşük",
    "moderate": "Orta",
    "high": "Yüksek",
    "very_high": "Çok yüksek",
    "extreme": "Aşırı",
    "very_extreme": "Çok aşırı",
}


def source_fwi_band(value):
    """Use upper bands at shared edges; the source explicitly defines very extreme as >70."""
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("finite_nonnegative_fwi_required")
    if value > 70:
        return "very_extreme"
    for edge, band in ((50, "extreme"), (38, "very_high"), (21.3, "high"), (11.2, "moderate")):
        if value >= edge:
            return band
    return "low"


def danger_presentation(value, *, source_state):
    """Internal presentation only; a trusted source adapter must attest its own state.

    This function does not verify forecast freshness. The current observed adapter
    has no publication/run evidence and must use freshness_unknown, never verified.
    No civil-day conversion, source-age threshold or new combined risk is inferred.
    """
    if source_state not in ("verified", "freshness_unknown", "unavailable"):
        raise ValueError("explicit_source_state_required")
    if source_state == "unavailable" and value is not None:
        raise ValueError("unavailable_source_must_not_contain_a_value")
    band = source_fwi_band(value) if value is not None else None
    if value is None or source_state != "verified":
        return {
            "state": "unavailable" if value is None else "freshness_unknown",
            "display_label": "Veri yok" if value is None else "Güncellik doğrulanmadı",
            "display_band": None,
            "display_tone": "neutral_gray",
            "source_fwi": value,
            "numeric_source_band_for_research_only": band,
            "fire_occurrence_probability": False,
        }
    return {
        "state": "source_verified",
        "display_label": LABELS[band],
        "display_band": band,
        "display_tone": "source_band_" + band,
        "source_fwi": value,
        "numeric_source_band_for_research_only": band,
        "fire_occurrence_probability": False,
    }

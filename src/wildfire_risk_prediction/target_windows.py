"""Time-window diagnostics for candidate targets, without creating any labels."""

from datetime import datetime, timedelta


def overlap_days(issue_time: datetime, input_days: int, lead_days: int, target_days: int):
    """Intersect [T-input,T) and [T+lead-target,T+lead), using UTC-aware T."""
    if issue_time.tzinfo is None or issue_time.utcoffset() is None:
        raise ValueError("Timezone-aware issue time required")
    if any(type(x) is not int or x <= 0 for x in (input_days, lead_days, target_days)):
        raise ValueError("Positive integer day lengths required")
    start = max(
        issue_time - timedelta(days=input_days),
        issue_time + timedelta(days=lead_days - target_days),
    )
    end = min(issue_time, issue_time + timedelta(days=lead_days))
    return max(0.0, (end - start).total_seconds() / 86400)

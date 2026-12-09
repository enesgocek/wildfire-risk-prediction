"""Apply the explicitly selected new-task roles; no quality or merge admission."""

from datetime import UTC, datetime, timedelta

ROLE_BOUNDS = (
    ("learning", datetime(2018, 1, 1, tzinfo=UTC), datetime(2022, 1, 1, tzinfo=UTC)),
    ("tuning", datetime(2022, 1, 1, tzinfo=UTC), datetime(2023, 1, 1, tzinfo=UTC)),
    ("separate_assessment", datetime(2023, 1, 1, tzinfo=UTC), datetime(2024, 1, 1, tzinfo=UTC)),
)


def selected_role(issue, future_end):
    """A future interval ending exactly at the role boundary is within that role."""
    for stamp in (issue, future_end):
        if (
            not isinstance(stamp, datetime)
            or stamp.tzinfo is None
            or stamp.utcoffset() != timedelta(0)
            or (stamp.hour, stamp.minute, stamp.second, stamp.microsecond) != (0, 0, 0, 0)
        ):
            raise ValueError("Explicit UTC midnight cutoffs required")
    if (future_end - issue) not in {timedelta(days=n) for n in (30, 31, 32, 35, 36)}:
        raise ValueError("Nonoverlapping monthly calendar required")
    for name, start, end in ROLE_BOUNDS:
        if start <= issue < end:
            within = future_end <= end
            return {
                "role": name,
                "role_end_exclusive_utc": end.isoformat(),
                "target_within_role_boundary": within,
                "role_exclusion_reason": "" if within else "future_target_crosses_role_boundary",
            }
    raise ValueError("Issue outside the selected 2018-2023 new-task period")

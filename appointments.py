"""Desired, estimated and promised dates have separate owners and storage."""
from datetime import datetime


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("An ISO timestamp with timezone is required.")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Include a timezone in the interval.")
    return parsed


def interval(data):
    start, end = timestamp(data.get("start")), timestamp(data.get("end"))
    if end <= start:
        raise ValueError("Interval end must follow its start.")
    reason = data.get("reason")
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 1000:
        raise ValueError("A scheduling reason is required.")
    return {"start": start.isoformat(), "end": end.isoformat(), "reason": reason.strip()}

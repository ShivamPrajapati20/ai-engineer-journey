"""Tools the model can ask for. Our code runs them; the model only requests them."""
from datetime import datetime, timezone

TOOLS = [{
    "name": "get_current_datetime",
    "description": "Current date and time in UTC, with the weekday. Use it for any question about "
                   "today's date, the current time, or how long until or since a date.",
    "input_schema": {"type": "object", "properties": {}},
}]


def get_current_datetime() -> dict[str, str]:
    now = datetime.now(timezone.utc)
    return {"utc": now.isoformat(timespec="seconds"), "weekday": now.strftime("%A")}


RUNNERS = {"get_current_datetime": get_current_datetime}

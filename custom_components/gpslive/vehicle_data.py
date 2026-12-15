"""Interpret documented GPSLive sensor definitions without guessing OBD keys."""
from __future__ import annotations

from math import isfinite


def merge_devices(locations: list[dict], details: list[dict]) -> list[dict]:
    """Keep current location data authoritative and attach sensor definitions."""
    indexed = {item.get("imei"): item for item in details if item.get("imei")}
    return [dict(item, sensors=indexed.get(item.get("imei"), {}).get("sensors", []))
            for item in locations]


def sensor_value(device: dict, definition: dict) -> float | str | None:
    """Read an unscaled value; unsupported formulas must never look converted."""
    if str(definition.get("formula") or "").strip():
        return None
    params = device.get("params")
    if not isinstance(params, dict):
        return None
    value = params.get(definition.get("param"))
    if value is None or value == "":
        return None
    if definition.get("resultType") == "logic":
        if str(value).lower() in ("1", "true"):
            return definition.get("text_1") or "On"
        if str(value).lower() in ("0", "false"):
            return definition.get("text_0") or "Off"
        return None
    if definition.get("resultType") != "value":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if isfinite(number) else None

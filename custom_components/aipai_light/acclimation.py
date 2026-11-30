"""Acclimation ramp: dim a light's program now, climb back to 100% over days.

Pure functions only (no Home Assistant imports) so the ramp maths can be
tested on its own. The ramp never edits a stored program: it is a per-lamp
multiplier that is applied whenever the program is written to the lamp.

Stored per lamp (``night_store`` key ``acclim``)::

    {"started": "2026-11-30", "start_pct": 80, "days": 14, "applied_pct": 80}

``start_pct`` is the share of the program on day 0 (80 = 20% darker).
``applied_pct`` is what was last written to the lamp, so a restart or a lamp
that was offline at midnight is caught up on the next check.

The ramp climbs in whole-day steps (linear): day 0 = ``start_pct``,
day ``days`` = 100%, and the ramp ends there.
"""
from __future__ import annotations

from datetime import date
from typing import Any

MIN_START_PCT = 10   # never dim below 10% of the program
MAX_DAYS = 120


def normalize(cfg: dict[str, Any] | None) -> dict[str, Any] | None:
    """Validate a stored ramp; accept the pre-0.30 ``weeks`` form."""
    if not isinstance(cfg, dict):
        return None
    try:
        started = date.fromisoformat(str(cfg["started"])).isoformat()
        start_pct = int(cfg.get("start_pct", 80))
        days = int(cfg["days"]) if "days" in cfg else int(cfg.get("weeks", 4)) * 7
    except (KeyError, TypeError, ValueError):
        return None
    out = {
        "started": started,
        "start_pct": max(MIN_START_PCT, min(100, start_pct)),
        "days": max(1, min(MAX_DAYS, days)),
    }
    if isinstance(cfg.get("applied_pct"), int):
        out["applied_pct"] = cfg["applied_pct"]
    return out


def new_ramp(reduce_pct: int, days: int, today: date) -> dict[str, Any]:
    """A ramp that starts ``reduce_pct`` percent below the program today."""
    reduce_pct = max(1, min(100 - MIN_START_PCT, int(reduce_pct)))
    return normalize({"started": today.isoformat(), "start_pct": 100 - reduce_pct, "days": int(days)})


def elapsed_days(cfg: dict[str, Any], today: date) -> int:
    return max(0, (today - date.fromisoformat(cfg["started"])).days)


def ramp_percent(cfg: dict[str, Any] | None, today: date) -> int:
    """Today's share of the program in whole percent (100 = unchanged)."""
    if not cfg:
        return 100
    elapsed = elapsed_days(cfg, today)
    if elapsed >= cfg["days"]:
        return 100
    start = cfg["start_pct"]
    return round(start + (100 - start) * elapsed / cfg["days"])


def days_remaining(cfg: dict[str, Any] | None, today: date) -> int:
    if not cfg:
        return 0
    return max(0, cfg["days"] - elapsed_days(cfg, today))


def is_complete(cfg: dict[str, Any] | None, today: date) -> bool:
    return bool(cfg) and elapsed_days(cfg, today) >= cfg["days"]


def scale_levels(levels: list[int], pct: int) -> list[int]:
    if pct >= 100:
        return list(levels)
    return [max(0, min(100, round(level * pct / 100))) for level in levels]


def scale_points(points: list[dict], pct: int) -> list[dict]:
    """A scaled copy of a Studio day program's points; the input is untouched."""
    return [{**point, "levels": scale_levels(point["levels"], pct)} for point in points]


def snapshot(cfg: dict[str, Any] | None, today: date) -> dict[str, Any] | None:
    """What the Studio panel shows for a running ramp."""
    if not cfg:
        return None
    end = date.fromordinal(date.fromisoformat(cfg["started"]).toordinal() + cfg["days"])
    return {
        "started": cfg["started"],
        "ends": end.isoformat(),
        "start_pct": cfg["start_pct"],
        "days": cfg["days"],
        "day": min(cfg["days"], elapsed_days(cfg, today)),
        "percent": ramp_percent(cfg, today),
        "applied_pct": cfg.get("applied_pct"),
        "days_remaining": days_remaining(cfg, today),
    }

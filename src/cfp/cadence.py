"""Draft market slots; never posts or schedules to external services."""

from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta, timezone
from typing import TypedDict
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .inputs import InputError

PRESETS = {"NG": "Africa/Lagos", "UK": "Europe/London", "GH": "Africa/Accra"}
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
UTC = timezone.utc


class Slot(TypedDict):
    local: str
    utc: str
    kind: str
    label: str | None


def minute(value):
    hour, mins = map(int, value.split(":"))
    return 60 * hour + mins


def stable_time(day, minute_of_day, zone):
    naive = datetime.combine(day, time(*divmod(minute_of_day, 60)))
    instants = set()
    for fold in (0, 1):
        candidate = naive.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        if candidate.astimezone(zone).replace(tzinfo=None) == naive:
            instants.add(candidate)
    if len(instants) != 1:
        return None, "ambiguous_dst" if instants else "nonexistent_dst"
    utc = instants.pop()
    return (utc.astimezone(zone), utc), None


def market_plan(market, cfg, days):
    zone_key = cfg.get("time_zone", PRESETS.get(market))
    if zone_key is None:
        raise InputError(f"market {market}: custom market requires time_zone")
    try:
        zone = ZoneInfo(zone_key)
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise InputError(f"market {market}: invalid IANA time zone") from exc
    windows: dict[str, set[int]] = defaultdict(set)
    for index, window in enumerate(cfg["windows"], 1):
        start, end = minute(window["start"]), minute(window["end"])
        if end <= start:
            raise InputError(f"market {market}: window {index} must end after it starts (same day)")
        for weekday in window["days"]:
            windows[weekday].update(range(start, end, int(window.get("interval_minutes", 60))))
    special = defaultdict(list)
    for event in cfg.get("special_slots", []):
        day = date.fromisoformat(event["date"])
        if not days[0] <= day <= days[-1]:
            raise InputError(f"market {market}: special slot date outside requested range")
        special[day].append(event)

    rejected: Counter[str] = Counter()
    candidates = []
    for day in days:
        events = special[day]
        blocked = [event for event in events if event["mode"] == "block"]
        reservations = [event for event in events if event["mode"] == "reserve"]
        times = {minute(event["time"]): event for event in reservations}
        if len(times) != len(reservations):
            raise InputError(f"market {market}: duplicate reservation on {day}")
        if blocked and reservations:
            raise InputError(f"market {market}: block conflicts with a reservation on {day}")
        normal_times = windows[DAYS[day.weekday()]]
        if blocked:
            rejected["blocked_date"] += len(normal_times)
            continue
        for when in sorted(normal_times | times.keys()):
            stamp, reason = stable_time(day, when, zone)
            event = times.get(when)
            if reason:
                if event:
                    raise InputError(f"market {market}: reservation on {day} has {reason}")
                rejected[reason] += 1
            else:
                candidates.append((stamp, day, event))

    daily: Counter[date] = Counter()
    weekly: Counter[tuple[int, int]] = Counter()
    slots: list[Slot] = []
    # Reserve special events first, then fill each market in chronological order.
    candidates.sort(key=lambda row: (row[2] is None, row[0][1]))
    for (local, utc), day, event in candidates:
        year, week, _ = day.isocalendar()
        week_key = (year, week)
        reason = ("daily_cap" if daily[day] >= cfg["daily_cap"] else
                  "weekly_cap" if weekly[week_key] >= cfg["weekly_cap"] else None)
        if reason:
            if event:
                raise InputError(f"market {market}: reservation on {day} exceeds {reason}")
            rejected[reason] += 1
            continue
        daily[day] += 1
        weekly[week_key] += 1
        slots.append({"local": local.isoformat(timespec="minutes"),
                      "utc": utc.isoformat(timespec="minutes").replace("+00:00", "Z"),
                      "kind": event["kind"] if event else "regular",
                      "label": event["label"] if event else None})
    slots.sort(key=lambda slot: slot["utc"])
    return {"market": market, "time_zone": zone_key, "slots": slots,
            "blocked_dates": [{"date": day.isoformat(), "labels": [e["label"] for e in special[day]
                               if e["mode"] == "block"]} for day in days
                              if any(e["mode"] == "block" for e in special[day])],
            "skipped_candidates": dict(sorted(rejected.items()))}


def cadence(data):
    start = date.fromisoformat(data["start_date"])
    end = date.fromisoformat(data["end_date"])
    span = (end - start).days
    if not 0 <= span <= 30:
        raise InputError("date range must be ordered and contain at most 31 days inclusive")
    if start.year < 1900 or end.year > 9998:
        raise InputError("cadence dates must be in years 1900 through 9998")
    days = [start + timedelta(days=offset) for offset in range(span + 1)]
    return {"start_date": data["start_date"], "end_date": data["end_date"],
            "markets": [market_plan(key, cfg, days) for key, cfg in sorted(data["markets"].items())]}

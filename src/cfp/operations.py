"""Deterministic content policy checks and weekly review."""

import re
from datetime import date

from .inputs import InputError

TARGETS = {"skill_career": 30, "opportunities": 25, "community_proof": 20,
           "mindset": 15, "brand_subscription": 10}
SIGNALS = ("saves", "clicks", "dms", "comments")
METRICS = ("impressions", *SIGNALS, "subscriptions")
AGENDA = [{"minutes": 3, "step": "Review weekly totals and rates"},
          {"minutes": 7, "step": "Discuss the top three posts and why they worked"},
          {"minutes": 5, "step": "Choose one test or rule tweak for next week"}]


def unique_ids(rows):
    ids = set()
    for index, row in enumerate(rows):
        if row["id"] in ids:
            raise InputError(f"row {index + 1}: duplicate id")
        ids.add(row["id"])


def buckets(data):
    counts = {key: int(value) for key, value in data["counts"].items()}
    total = sum(counts.values())
    if not total:
        raise InputError("weekly plan must contain at least one post")
    rows = []
    for key, target in TARGETS.items():
        count = counts[key]
        # Exact integer comparison: relative drift <= 1/10, inclusive.
        delta = 100 * count - target * total
        passed = 10 * abs(delta) <= target * total
        nearest = ((9 * target * total + 999) // 1000 if delta < 0
                   else 11 * target * total // 1000)
        rows.append({"bucket": key, "count": count, "target_pct": target,
                     "actual_pct": round(100 * count / total, 6),
                     "relative_drift_pct": round(100 * delta / (target * total), 6),
                     "allowed_share_pct": [target * 9 / 10, target * 11 / 10],
                     "pass": passed,
                     "count_adjustment_at_fixed_total": 0 if passed else nearest - count})
    return {"pass": all(row["pass"] for row in rows), "total_posts": total,
            "relative_drift_tolerance_pct": 10, "buckets": rows}


def quality(data):
    unique_ids(data["items"])
    primary = data.get("primary_cta", "SUBSCRIBE!")
    phrase = re.compile(r"(?<!\w)" + re.escape(primary) + r"(?!\w)", re.IGNORECASE)
    rows = []
    for item in data["items"]:
        hook = [] if item["hook_score"] >= 3 else ["Rewrite the opening; rescore at least 3/5."]
        clarity = [message for field, message in (
            ("one_idea", "Reduce to one idea."), ("one_angle", "Choose one angle."),
            ("readable", "Make the post immediately understandable to the target reader."))
            if not item["clarity"][field]]
        cta = item["cta"]
        actions = []
        if not phrase.search(cta["text"]):
            actions.append("Include the configured primary CTA as a standalone phrase.")
        if not cta["reason_to_subscribe"]:
            actions.append("State or clearly imply a reason to subscribe.")
        if cta["competing_cta"]:
            actions.append("Remove competing calls to action.")
        gates = {name: {"pass": not issues, "actions": issues} for name, issues in
                 (("hook_strength", hook), ("clarity", clarity), ("cta_clarity", actions))}
        rows.append({"id": item["id"], "hook_score": int(item["hook_score"]),
                     "pass": not (hook or clarity or actions), "gates": gates})
    return {"pass": all(row["pass"] for row in rows), "items": rows}


def review(data):
    if date.fromisoformat(data["week_start"]).weekday() != 0:
        raise InputError("week_start must be a Monday")
    unique_ids(data["posts"])
    totals = dict.fromkeys(METRICS, 0)
    ranked = []
    for post in data["posts"]:
        metrics = {key: int(value) for key, value in post["metrics"].items()}
        for key in METRICS:
            totals[key] += metrics[key]
        score = sum(metrics[key] for key in SIGNALS)
        if score:
            ranked.append({**post, "metrics": metrics, "signal_score": score,
                           "why_it_worked": post.get("why_it_worked")})
    ranked.sort(key=lambda p: (-p["signal_score"], -p["metrics"]["subscriptions"], p["id"]))

    def ratio(numerator, denominator):
        return round(100 * totals[numerator] / totals[denominator], 4) if totals[denominator] else None

    return {"week_start": data["week_start"], "duration_minutes": 15, "agenda": [dict(item) for item in AGENDA],
            "posts_reviewed": len(data["posts"]), "totals": totals,
            "rates_pct": {"clicks_per_impression": ratio("clicks", "impressions"),
                          "subscriptions_per_click": ratio("subscriptions", "clicks")},
            "top_posts": ranked[:3], "next_test": data.get("next_test")}

"""CLI entry point. Exit 0 for success, 1 for policy failure, 2 for input errors."""

import argparse
import io
import json
import re
import sys
from importlib.metadata import version

from .cadence import cadence
from .inputs import KINDS, InputError, load, validate
from .operations import buckets, quality, review

OPERATIONS = {"buckets": buckets, "quality": quality, "review": review, "cadence": cadence}
DESCRIPTIONS = {"buckets": "Check the weekly content mix against the relative drift budget.",
                "quality": "Check the three daily quality gates for each content item.",
                "review": "Generate a 15-minute weekly conversion review.",
                "cadence": "Generate draft, local-time and UTC market slots.",
                "validate": "Check the selected input schema and semantic rules (not policy outcome)."}


ANSI_CSI = re.compile(r"(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]")
ANSI_OSC = re.compile(r"(?:\x1b\]|\x9d).*?(?:\x07|\x1b\\\\|\x9c|$)", re.DOTALL)
ANSI_CONTROL_STRING = re.compile(r"(?:\x1b[P^_X]|[\x90\x98\x9e\x9f]).*?(?:\x1b\\\\|\x9c|$)", re.DOTALL)
ANSI_ESCAPE = re.compile(r"\x1b[ -/]*[0-~]")
CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f-\x9f]")
BIDI_CONTROLS = re.compile(r"[\u202a-\u202e\u2066-\u2069\u200e\u200f\u061c]")


def sanitize_output(value):
    """Remove terminal and bidirectional controls from untrusted display text."""
    text = str(value)
    text = ANSI_CSI.sub("", text)
    text = ANSI_OSC.sub("", text)
    text = ANSI_CONTROL_STRING.sub("", text)
    text = ANSI_ESCAPE.sub("", text)
    text = CONTROL_CHARS.sub(" ", text)
    return BIDI_CONTROLS.sub("", text)


def safe_line(value):
    # Escape Markdown punctuation after removing terminal and direction controls.
    text = " ".join(sanitize_output(value).split())
    return re.sub(r"[!-/:-@\[-`{-~]", lambda m: "\\" + m[0], text)


def render(kind, result):
    if kind == "buckets":
        lines = [f"{'PASS' if result['pass'] else 'FAIL'}: {result['total_posts']} posts; ±10% relative tolerance."]
        for row in result["buckets"]:
            lines.append(f"{'PASS' if row['pass'] else 'FAIL'} {sanitize_output(row['bucket'])}: "
                         f"{row['actual_pct']:g}% vs {row['target_pct']}% target "
                         f"({row['relative_drift_pct']:+g}% relative); "
                         f"fixed-total count adjustment {row['count_adjustment_at_fixed_total']:+d}")
        return "\n".join(lines)
    if kind == "quality":
        lines = []
        for item in result["items"]:
            lines.append(f"{'PASS' if item['pass'] else 'FAIL'} {sanitize_output(item['id'])} (hook {item['hook_score']}/5)")
            for gate, status in item["gates"].items():
                if not status["pass"]:
                    actions = " ".join(sanitize_output(action) for action in status["actions"])
                    lines.append(f"  {sanitize_output(gate)}: {actions}")
        return "\n".join(lines)
    if kind == "review":
        lines = [f"# Weekly conversion review - {sanitize_output(result['week_start'])}", "", "## 15-minute agenda", ""]
        lines.extend(f"- {step['minutes']} min: {sanitize_output(step['step'])}" for step in result["agenda"])
        lines.extend(["", "## KPIs", "", f"- Posts reviewed: {result['posts_reviewed']}"])
        lines.extend(f"- {sanitize_output(key.title())}: {value}" for key, value in result["totals"].items())
        for key, value in result["rates_pct"].items():
            label = key.replace("_", " ").capitalize()
            lines.append(f"- {label}: {f'{value:g}%' if value is not None else 'N/A'}")
        lines.extend(["", "## Top posts", ""])
        if not result["top_posts"]:
            lines.append("No posts recorded saves, clicks, DMs, or comments.")
        for post in result["top_posts"]:
            lines.extend([f"- **{safe_line(post['id'])}** ({post['signal_score']} signals)",
                          f"  - CTA angle: {sanitize_output(post['cta_angle'])}",
                          f"  - Hook: {safe_line(post['hook_style'])}",
                          "  - Why it likely worked: " + (safe_line(post["why_it_worked"])
                                                          if post["why_it_worked"] else "[Discuss]")])
        lines.extend(["", "## One next test", "",
                      safe_line(result["next_test"]) if result["next_test"] else "[Choose one test or rule tweak.]"])
        return "\n".join(lines)
    lines = [f"Draft cadence: {sanitize_output(result['start_date'])} through {sanitize_output(result['end_date'])}"]
    for market in result["markets"]:
        lines.append(f"\n{sanitize_output(market['market'])} ({sanitize_output(market['time_zone'])}): {len(market['slots'])} slots")
        lines.extend(f"  {sanitize_output(slot['local'])} / {sanitize_output(slot['utc'])} "
                     f"[{sanitize_output(slot['kind'])}] {sanitize_output(slot['label']) if slot['label'] else ''}".rstrip()
                     for slot in market["slots"])
        lines.extend(f"  Blocked {sanitize_output(row['date'])}: " +
                     ", ".join(sanitize_output(label) for label in row["labels"])
                     for row in market["blocked_dates"])
        for reason, count in market["skipped_candidates"].items():
            lines.append(f"  Skipped {reason}: {count}")
    return "\n".join(lines)


def main(argv=None):
    # Keep reports UTF-8 when piping or redirecting on Windows too.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="cfp", description="Creative Forge Protocol offline content tools.")
    parser.add_argument("--version", action="version", version=version("creative-forge-protocol"))
    sub = parser.add_subparsers(dest="command", required=True)
    for command, description in DESCRIPTIONS.items():
        entry = sub.add_parser(command, help=description, description=description)
        if command == "validate":
            entry.add_argument("kind", choices=KINDS)
        entry.add_argument("input", help="Path to a UTF-8 JSON input file")
        entry.add_argument("--json", action="store_true", help="Return a JSON report")
    args = parser.parse_args(argv)
    kind = args.kind if args.command == "validate" else args.command
    try:
        data = load(args.input)
        validate(kind, data)
        result = OPERATIONS[kind](data)
    except InputError as exc:
        if args.json:
            print(json.dumps({"error": sanitize_output(str(exc)), "kind": kind}))
        else:
            print(f"cfp {kind}: {sanitize_output(str(exc))}", file=sys.stderr)
        return 2
    if args.command == "validate":
        print(json.dumps({"valid": True, "kind": kind}) if args.json else f"Valid {kind} input")
        return 0
    print(json.dumps(result, indent=2, allow_nan=False) if args.json else render(kind, result))
    return 0 if result.get("pass", True) else 1

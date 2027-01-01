"""Tests against the installed package and worked inputs."""

import json
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from cfp.cadence import cadence
from cfp.cli import render, sanitize_output
from cfp.inputs import KINDS, InputError, load, validate
from cfp.operations import buckets, quality, review

PACK = Path(__file__).resolve().parents[1] / "examples" / "fictional-launch"


def example(kind):
    return load(PACK / f"{kind}.json")


def command(*args):
    return subprocess.run([sys.executable, "-X", "utf8", "-m", "cfp", *map(str, args)],
                          encoding="utf-8", capture_output=True, check=False)


def schedule(start="2026-10-05", end="2026-10-11", market="UK", **overrides):
    return {"start_date": start, "end_date": end, "markets": {market: {
        "daily_cap": 2, "weekly_cap": 3,
        "windows": [{"days": ["mon", "tue", "sun"], "start": "09:00", "end": "11:00"}],
        **overrides}}}


def plan(data):
    validate("cadence", data)
    return cadence(data)["markets"][0]


class OutputSanitization(unittest.TestCase):
    def test_ansi_csi_and_osc_sequences_are_removed(self):
        self.assertEqual(sanitize_output("start\\x1b[31mred\\x1b[0mend"), "startredend")
        self.assertEqual(sanitize_output("start\\x1b]0;private title\\x07end"), "startend")
        self.assertEqual(sanitize_output("start\\x9b31mred\\x9b0mend"), "startredend")
        self.assertEqual(sanitize_output("start\\x9d0;title\\x9cend"), "startend")

    def test_c0_c1_and_bidi_controls_are_removed(self):
        self.assertEqual(sanitize_output("one\\x00two\\x85three"), "one two three")
        value = "A\\u202eB\\u2066C\\u2069D\\u200eE\\u200fF\\u061cG"
        self.assertEqual(sanitize_output(value), "ABCDEFG")

    def test_readable_unicode_is_preserved(self):
        self.assertEqual(sanitize_output("Café 東京 🙂"), "Café 東京 🙂")

    def test_review_and_cadence_render_paths_sanitize_untrusted_labels(self):
        review_data = example("review")
        review_data["posts"][0]["hook_style"] = "Hook\\x1b[31m style"
        review_data["posts"][0]["why_it_worked"] = "Evidence\\u202e hidden"
        review_data["next_test"] = "Next\\x00test"
        review_output = render("review", review(review_data))
        self.assertNotIn("\\x1b", review_output)
        self.assertNotIn("\\u202e", review_output)
        self.assertIn("Hook style", review_output)
        self.assertIn("Next test", review_output)

        cadence_data = example("cadence")
        cadence_data["markets"]["NG"]["special_slots"][0]["label"] = "Workshop\\x1b]0;title\\x07 done"
        cadence_output = render("cadence", cadence(cadence_data))
        self.assertNotIn("\\x1b", cadence_output)
        self.assertIn("Workshop done", cadence_output)


class Buckets(unittest.TestCase):
    def test_exact_targets(self):
        result = buckets(example("buckets"))
        self.assertTrue(result["pass"])
        self.assertEqual(result["total_posts"], 100)
        self.assertEqual([row["relative_drift_pct"] for row in result["buckets"]], [0] * 5)

    def test_relative_drift_boundary_both_directions(self):
        for delta, pass_, expected in ((100, True, 10), (-100, True, -10),
                                       (101, False, 10.1), (-101, False, -10.1)):
            with self.subTest(delta=delta):
                counts = {k: v * 100 for k, v in example("buckets")["counts"].items()}
                counts["brand_subscription"] += delta
                counts["skill_career"] -= delta
                data = {"counts": counts}
                validate("buckets", data)
                result = buckets(data)
                self.assertEqual(result["pass"], pass_)
                row = result["buckets"][-1]
                self.assertEqual(row["relative_drift_pct"], expected)
                self.assertEqual(row["allowed_share_pct"], [9, 11])
                self.assertEqual(row["count_adjustment_at_fixed_total"], 0 if pass_ else (-1 if delta > 0 else 1))

    def test_empty_total(self):
        with self.assertRaisesRegex(InputError, "at least one post"):
            buckets({"counts": dict.fromkeys(example("buckets")["counts"], 0)})


class Quality(unittest.TestCase):
    def test_minimum_hook_and_custom_case_insensitive_cta(self):
        data = example("quality")
        data["items"] = [data["items"][1]]
        data["primary_cta"] = "Join the list"
        data["items"][0]["cta"]["text"] = "Try the exercise. JOIN THE LIST for the answer."
        self.assertTrue(quality(data)["pass"])

    def test_each_gate_independently_prevents_pass(self):
        for key in ("hook_strength", "clarity", "cta_clarity"):
            with self.subTest(gate=key):
                data = example("quality")
                item = data["items"][0]
                if key == "hook_strength":
                    item["hook_score"] = 2
                elif key == "clarity":
                    item["clarity"]["one_angle"] = False
                else:
                    item["cta"]["text"] = "UNSUBSCRIBE!"
                report = quality(data)
                self.assertFalse(report["pass"])
                self.assertTrue(report["items"][1]["pass"])
                gates = report["items"][0]["gates"]
                self.assertEqual([k for k, v in gates.items() if not v["pass"]], [key])
                self.assertEqual(len(gates[key]["actions"]), 1)

    def test_cta_reason_and_competing_cta_are_separate(self):
        data = example("quality")
        data["items"][0]["cta"].update(reason_to_subscribe=False, competing_cta=True)
        gate = quality(data)["items"][0]["gates"]["cta_clarity"]
        self.assertEqual(gate["actions"], ["State or clearly imply a reason to subscribe.",
                                           "Remove competing calls to action."])

    def test_duplicate_ids(self):
        data = example("quality")
        data["items"].append(deepcopy(data["items"][0]))
        with self.assertRaisesRegex(InputError, "duplicate id"):
            quality(data)


class Review(unittest.TestCase):
    def test_agenda_is_copied_for_each_result(self):
        first = review(example("review"))
        first["agenda"][0]["step"] = "Mutated by caller"
        second = review(example("review"))
        self.assertEqual(second["agenda"][0]["step"], "Review weekly totals and rates")
        self.assertIsNot(first["agenda"], second["agenda"])
        self.assertIsNot(first["agenda"][0], second["agenda"][0])

    def test_kpis_rank_and_agenda(self):
        result = review(example("review"))
        self.assertEqual(result["totals"], {"impressions": 1200, "saves": 29, "clicks": 50,
                                          "dms": 6, "comments": 13, "subscriptions": 13})
        self.assertEqual(result["rates_pct"], {"clicks_per_impression": 4.1667,
                                               "subscriptions_per_click": 26})
        self.assertEqual([p["id"] for p in result["top_posts"]], ["ng-launch", "gh-launch", "uk-launch"])
        self.assertEqual([p["minutes"] for p in result["agenda"]], [3, 7, 5])

    def test_rank_caps_at_three_with_deterministic_tie_break(self):
        data = example("review")
        base = data["posts"][0]
        data["posts"] = [{**base, "id": name, "metrics": {**base["metrics"], "subscriptions": subs}}
                         for name, subs in [("d", 2), ("c", 2), ("b", 2), ("a", 2), ("z", 5)]]
        self.assertEqual([p["id"] for p in review(data)["top_posts"]], ["z", "a", "b"])

    def test_zero_denominator_and_no_ranked_signals(self):
        data = example("review")
        post = data["posts"][0]
        data["posts"] = [{**post, "metrics": dict.fromkeys(post["metrics"], 0)}]
        out = review(data)
        self.assertEqual(out["top_posts"], [])
        self.assertEqual(out["rates_pct"], {"clicks_per_impression": None, "subscriptions_per_click": None})

    def test_non_monday_and_duplicate(self):
        data = example("review")
        with self.assertRaisesRegex(InputError, "Monday"):
            review({**data, "week_start": "2026-10-06"})
        data["posts"].append(deepcopy(data["posts"][0]))
        with self.assertRaisesRegex(InputError, "duplicate id"):
            review(data)


class Cadence(unittest.TestCase):
    def test_sample_market_time_zones_slots_and_utc(self):
        data = example("cadence")
        validate("cadence", data)
        by_code = {m["market"]: m for m in cadence(data)["markets"]}
        self.assertEqual({k: len(v["slots"]) for k, v in by_code.items()}, dict.fromkeys(("NG", "UK", "GH", "CA"), 4))
        self.assertEqual({k: v["slots"][0]["utc"] for k, v in by_code.items()}, {
            "NG": "2026-10-05T17:00Z", "UK": "2026-10-05T16:00Z",
            "GH": "2026-10-05T16:00Z", "CA": "2026-10-05T16:00Z"})
        self.assertEqual(by_code["NG"]["slots"][-1], {"local": "2026-10-09T19:30+01:00",
                         "utc": "2026-10-09T18:30Z", "kind": "cultural", "label": "Fictional skills workshop"})
        self.assertEqual(by_code["GH"]["blocked_dates"], [{"date": "2026-10-07", "labels": ["Fictional editorial pause"]}])
        self.assertEqual(by_code["GH"]["skipped_candidates"], {"blocked_date": 2})

    def test_overlap_half_open_and_iso_week_reset(self):
        window = {"days": ["sun", "mon"], "start": "09:00", "end": "11:00"}
        result = plan(schedule("2027-01-03", "2027-01-04", weekly_cap=2,
                               windows=[window, {**window, "start": "10:00"}]))
        self.assertEqual([s["local"] for s in result["slots"]], [
            "2027-01-03T09:00+00:00", "2027-01-03T10:00+00:00",
            "2027-01-04T09:00+00:00", "2027-01-04T10:00+00:00"])

    def test_spring_gap_and_autumn_repeat_skip_regular_slots(self):
        for day, reason, final in (("2026-03-29", "nonexistent_dst", "2026-03-29T01:00Z"),
                                   ("2026-10-25", "ambiguous_dst", "2026-10-25T02:00Z")):
            with self.subTest(day=day):
                data = schedule(day, day, windows=[{"days": ["sun"], "start": "01:00", "end": "03:00"}])
                result = plan(data)
                self.assertEqual(result["skipped_candidates"], {reason: 1})
                self.assertEqual([s["utc"] for s in result["slots"]], [final])
                data["markets"]["UK"]["special_slots"] = [self.reservation(day, "01:00")]
                with self.assertRaisesRegex(InputError, reason):
                    plan(data)

    @staticmethod
    def reservation(day, time):
        return {"date": day, "time": time, "kind": "cultural", "mode": "reserve", "label": "Workshop"}

    def test_reserved_overlap_consumes_one_slot_and_wins_over_earlier_regular(self):
        event = self.reservation("2026-10-06", "09:00")
        result = plan(schedule(weekly_cap=1, special_slots=[event]))
        self.assertEqual(len(result["slots"]), 1)
        self.assertEqual(result["slots"][0]["utc"], "2026-10-06T08:00Z")
        self.assertEqual(result["slots"][0]["kind"], "cultural")
        self.assertEqual(result["skipped_candidates"], {"weekly_cap": 5})

    def test_invalid_semantics(self):
        event = self.reservation("2026-10-06", "12:00")
        cases = [
            (schedule(market="CA"), "requires time_zone"),
            (schedule(time_zone="No/Such_Zone"), "invalid IANA"),
            (schedule("2026-10-11", "2026-10-05"), "date range"),
            (schedule("2026-10-01", "2026-11-01"), "date range"),
            (schedule(windows=[{"days": ["mon"], "start": "23:00", "end": "01:00"}]), "same day"),
            (schedule(daily_cap=0, special_slots=[event]), "exceeds daily_cap"),
            (schedule(weekly_cap=0, special_slots=[event]), "exceeds weekly_cap"),
            (schedule(special_slots=[event, event]), "duplicate reservation"),
            (schedule(special_slots=[event, {"date": event["date"], "kind": "holiday", "mode": "block",
                                                 "label": "Pause"}]), "block conflicts"),
            (schedule(special_slots=[self.reservation("2026-10-12", "12:00")]), "outside requested range"),
        ]
        for data, reason in cases:
            with self.subTest(reason=reason), self.assertRaisesRegex(InputError, reason):
                plan(data)


class SchemasAndCLI(unittest.TestCase):
    def test_missing_required_and_unknown_fields_all_kinds(self):
        first_key = {"buckets": "counts", "quality": "items", "review": "posts", "cadence": "markets"}
        for kind in KINDS:
            with self.subTest(kind=kind):
                data = example(kind)
                data["unknown"] = True
                with self.assertRaisesRegex(InputError, "additionalProperties"):
                    validate(kind, data)
                del data["unknown"]
                del data[first_key[kind]]
                with self.assertRaisesRegex(InputError, first_key[kind]):
                    validate(kind, data)

    def test_invalid_nested_and_calendar_fields(self):
        data = example("quality")
        data["items"][0]["hook_score"] = True
        with self.assertRaisesRegex(InputError, "/items/0/hook_score"):
            validate("quality", data)
        data = example("buckets")
        data["counts"]["mindset"] = 15.25
        with self.assertRaisesRegex(InputError, "/counts/mindset"):
            validate("buckets", data)
        data = example("cadence")
        data["end_date"] = "2026-02-30"
        with self.assertRaisesRegex(InputError, "/end_date"):
            validate("cadence", data)
        data = schedule(special_slots=[{"date": "2026-10-05", "kind": "holiday", "mode": "reserve", "label": "Test"}])
        with self.assertRaisesRegex(InputError, "missing required field.*time"):
            validate("cadence", data)

    def test_samples_and_help_via_module(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                path = PACK / f"{kind}.json"
                result = command(kind, path, "--json")
                self.assertEqual(result.returncode, 0, result.stderr)
                key = {"buckets": "total_posts", "quality": "items", "review": "totals", "cadence": "markets"}[kind]
                self.assertIn(key, json.loads(result.stdout))
                help_result = command(kind, "--help")
                self.assertEqual(help_result.returncode, 0, help_result.stderr)
                self.assertIn("--json", help_result.stdout)

    def test_human_outputs(self):
        for kind, needle in (("buckets", "PASS: 100 posts"), ("quality", "PASS uk-launch (hook 3/5)"),
                             ("review", "## One next test"), ("cadence", "GH (Africa/Accra): 4 slots")):
            with self.subTest(kind=kind):
                result = command(kind, PACK / f"{kind}.json")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(needle, result.stdout)

    def test_markdown_input_is_escaped(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            data = example("review")
            data["next_test"] = "<img src=x>\n# heading"
            path.write_text(json.dumps(data), encoding="utf-8")
            result = command("review", path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(r"\<img src\=x\> \# heading", result.stdout)

    def test_policy_exit_one_validation_pass_and_invalid_json_exit_two(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plan.json"
            data = example("buckets")
            data["counts"]["brand_subscription"] += 20
            path.write_text(json.dumps(data), encoding="utf-8")
            failed = command("buckets", path, "--json")
            self.assertEqual(failed.returncode, 1)
            self.assertFalse(json.loads(failed.stdout)["pass"])
            valid = command("validate", "buckets", path, "--json")
            self.assertEqual(valid.returncode, 0)
            self.assertEqual(json.loads(valid.stdout), {"valid": True, "kind": "buckets"})
            data = example("quality")
            data["items"][0]["hook_score"] = 2
            path.write_text(json.dumps(data), encoding="utf-8")
            quality_result = command("quality", path)
            self.assertEqual(quality_result.returncode, 1)
            self.assertIn("Rewrite the opening", quality_result.stdout)
            for value, reason in (("{", "invalid JSON"), ('{"x":1,"x":2}', "duplicate JSON"),
                                  ('{"x":NaN}', "NaN or Infinity")):
                path.write_text(value, encoding="utf-8")
                invalid = command("buckets", path, "--json")
                self.assertEqual(invalid.returncode, 2)
                self.assertIn(reason, json.loads(invalid.stdout)["error"])

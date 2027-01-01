"""Prove the public hygiene gate rejects synthetic bad inputs."""

import unittest

from tools.check_repo import distribution_errors, distribution_summary, findings, markdown_errors


class PublicHygiene(unittest.TestCase):
    def test_positive_patterns(self):
        cases = [
            ("Damilary " + "Cre8tive Concept", "legacy branding"),
            ("Abdul" + "rahmon", "legacy branding"),
            ("damilary\ncre8tive concept", "legacy branding"),
            ("tester" + "@" + "example.invalid", "email address"),
            ("+1 (202) " + "555-" + "0107", "phone-like number"),
            ("020" + " 79" + "46 " + "0958", "phone-like number"),
            ("202.555." + "0107", "phone-like number"),
            ("202555" + "0107", "phone-like number"),
            ("AK" + "IA" + "N" * 16, "potential credential material"),
            ("-----BEGIN " + "PRIVATE KEY-----", "potential credential material"),
            ("api_key" + " = " + "x" * 15, "potential credential material"),
            (chr(67) + chr(58) + "/Users/" + "synthetic", "local home path"),
            (chr(67) + chr(58) + "secret.md", "local Windows drive-relative path"),
        ]
        for value, expected in cases:
            with self.subTest(expected=expected):
                self.assertIn(expected, list(findings(value)))

    def test_approved_text_is_not_flagged(self):
        for value in ("Abdulrahman Damilare Jimoh", "[Veloce Creative](https://github.com/veloce-creative)",
                      "2026-10-05", "v1.1.0", "30 / 25 / 20 / 15 / 10", "1200 impressions"):
            with self.subTest(value=value):
                self.assertEqual(list(findings(value)), [])

    def test_markdown_missing_title_link_and_fence(self):
        text = "## Not a title\n\nSee [broken](nonexistent.md).\n\n```mermaid\nflowchart LR\n"
        self.assertEqual(markdown_errors("README.md", text, {"README.md"}), [
            "line 3: broken relative link", "unclosed fenced code block", "expected exactly one H1, found 0"])


    def test_distribution_has_18_source_assets_and_20_placements(self):
        self.assertEqual(distribution_summary(), {
            "source_by_format": {"Reels": 10, "Carousels": 5, "Statics": 3},
            "source_assets": 18,
            "placements_by_format": {"Reels": 10, "Carousels": 6, "Statics": 4},
            "placements": 20,
            "placements_by_platform": {"Instagram": 6, "Facebook": 6, "TikTok": 5, "X": 3},
            "reused_assets": ["C01", "S01"],
            "creative_totals": {"Creative 1": 6, "Creative 2": 6, "Creative 3": 6},
            "creative_by_format": {"Reels": 10, "Carousels": 5, "Statics": 3},
        })
        self.assertEqual(distribution_errors(), [])

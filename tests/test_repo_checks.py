"""Prove the public hygiene gate rejects synthetic bad inputs."""

import unittest

from tools.check_repo import findings, markdown_errors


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
            ("C:" + "/Users/" + "synthetic", "local home path"),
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

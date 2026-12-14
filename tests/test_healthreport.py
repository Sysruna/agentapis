# SPDX-License-Identifier: Apache-2.0
import json
import tempfile
import unittest
from pathlib import Path

from agentapis.healthreport import diff, is_regression, load_previous, render_body, render_summary

ISSUE_WITH_STATE = [
    {
        "number": 7,
        "body": "some text\n\n```json\n{\n  \"generated_at\": \"2026-12-14 03:00 UTC\",\n  \"statuses\": {\n    \"a\": \"healthy\",\n    \"b\": \"blocked_or_forbidden\"\n  }\n}\n```\n",
    }
]


class TestHealthReport(unittest.TestCase):
    def test_previous_state_and_issue_number_are_read_from_issue_body(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "issue.json"
            path.write_text(json.dumps(ISSUE_WITH_STATE), encoding="utf-8")
            statuses, number = load_previous(path)
        self.assertEqual(number, 7)
        self.assertEqual(statuses, {"a": "healthy", "b": "blocked_or_forbidden"})

    def test_missing_issue_means_baseline(self):
        self.assertEqual(load_previous(None), ({}, None))

    def test_diff_and_regression_classification(self):
        current = {"a": "blocked_or_forbidden", "b": "healthy", "c": "healthy"}
        previous = {"a": "healthy", "b": "blocked_or_forbidden", "c": "healthy"}
        changes = diff(current, previous)
        self.assertEqual(changes, [("a", "healthy", "blocked_or_forbidden"), ("b", "blocked_or_forbidden", "healthy")])
        self.assertTrue(is_regression("healthy", "blocked_or_forbidden"))
        self.assertTrue(is_regression("healthy", "unreachable"))
        self.assertFalse(is_regression("blocked_or_forbidden", "healthy"))
        self.assertFalse(is_regression("skipped", "healthy"))

    def test_summary_and_body_carry_state_block(self):
        results = [
            {"entry_id": "a", "url": "https://a.test", "status": "blocked_or_forbidden", "http_code": 403, "detail": "Forbidden"},
            {"entry_id": "b", "url": None, "status": "skipped", "http_code": None, "detail": "No healthcheck_url configured"},
        ]
        current = {"a": "blocked_or_forbidden", "b": "skipped"}
        summary = render_summary(results, current, [("a", "healthy", "blocked_or_forbidden")], False, "2026-12-15 03:00 UTC")
        self.assertIn("1 endpoint(s) changed status", summary)
        self.assertIn("`a`", summary)
        body = render_body(summary, current, "2026-12-15 03:00 UTC")
        self.assertIn('"a": "blocked_or_forbidden"', body)
        parsed = json.loads(body.split("```json\n")[1].split("\n```")[0])
        self.assertEqual(parsed["statuses"], current)


if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: Apache-2.0
import json
import tempfile
import unittest
from pathlib import Path

from agentapis.healthreport import (
    FAILURE_THRESHOLD,
    evaluate,
    is_regression,
    load_previous,
    main,
    render_alert_comment,
    render_body,
    render_recovery_comment,
    render_summary,
)

LEGACY_ISSUE = [
    {
        "number": 7,
        "body": "some text\n\n```json\n{\n  \"generated_at\": \"2026-12-14 03:00 UTC\",\n  \"statuses\": {\n    \"a\": \"healthy\",\n    \"b\": \"blocked_or_forbidden\"\n  }\n}\n```\n",
    }
]

V2_ISSUE = [
    {
        "number": 7,
        "body": "some text\n\n```json\n"
        + json.dumps(
            {
                "schema": 2,
                "generated_at": "2026-12-20 03:00 UTC",
                "entries": {
                    "a": {
                        "status": "unreachable",
                        "consecutive_failures": 2,
                        "first_failed_at": "2026-12-19 03:00 UTC",
                        "last_ok_at": "2026-12-18 03:00 UTC",
                        "notified": False,
                    }
                },
            }
        )
        + "\n```\n",
    }
]


def _result(entry_id: str, status: str, profile: str = "standard", code=None, detail=""):
    return {
        "entry_id": entry_id,
        "url": f"https://{entry_id}.test/",
        "status": status,
        "http_code": code,
        "detail": detail,
        "profile": profile,
    }


class TestHealthReport(unittest.TestCase):
    def test_previous_state_is_read_from_v2_and_legacy_issue_bodies(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "issue.json"
            path.write_text(json.dumps(LEGACY_ISSUE), encoding="utf-8")
            states, number = load_previous(path)
            self.assertEqual(number, 7)
            self.assertEqual(states["a"]["status"], "healthy")
            self.assertEqual(states["b"]["status"], "blocked_or_forbidden")
            self.assertEqual(states["b"]["consecutive_failures"], 0)

            path.write_text(json.dumps(V2_ISSUE), encoding="utf-8")
            states, number = load_previous(path)
            self.assertEqual(number, 7)
            self.assertEqual(states["a"]["consecutive_failures"], 2)
            self.assertEqual(states["a"]["first_failed_at"], "2026-12-19 03:00 UTC")

    def test_missing_issue_means_baseline(self):
        self.assertEqual(load_previous(None), ({}, None))

    def test_diff_and_regression_classification(self):
        self.assertTrue(is_regression("healthy", "blocked_or_forbidden"))
        self.assertTrue(is_regression("healthy", "unreachable"))
        self.assertFalse(is_regression("blocked_or_forbidden", "healthy"))
        self.assertFalse(is_regression("skipped", "healthy"))

    def test_failure_needs_three_consecutive_runs_and_alerts_once(self):
        now = "2026-12-15 03:00 UTC"
        prev = {"e1": {"status": "healthy", "consecutive_failures": 0, "first_failed_at": None, "last_ok_at": None, "notified": False}}
        results = [_result("e1", "unreachable")]

        ev1 = evaluate(results, prev, now)
        self.assertEqual(ev1["entries"]["e1"]["consecutive_failures"], 1)
        self.assertEqual(ev1["entries"]["e1"]["first_failed_at"], now)
        self.assertEqual(len(ev1["new_alerts"]), 0)
        self.assertEqual(ev1["confirmed_standard"], [])

        ev2 = evaluate(results, ev1["entries"], now)
        self.assertEqual(ev2["entries"]["e1"]["consecutive_failures"], 2)
        self.assertEqual(ev2["entries"]["e1"]["first_failed_at"], now)
        self.assertEqual(len(ev2["new_alerts"]), 0)

        ev3 = evaluate(results, ev2["entries"], now)
        self.assertEqual(ev3["entries"]["e1"]["consecutive_failures"], FAILURE_THRESHOLD)
        self.assertEqual(len(ev3["new_alerts"]), 1)
        self.assertTrue(ev3["entries"]["e1"]["notified"])
        self.assertEqual(ev3["confirmed_standard"], ["e1"])

        ev4 = evaluate(results, ev3["entries"], now)
        self.assertEqual(len(ev4["new_alerts"]), 0)  # no repeat comment while it stays down
        self.assertEqual(ev4["entries"]["e1"]["consecutive_failures"], 4)
        self.assertEqual(ev4["entries"]["e1"]["first_failed_at"], now)
        self.assertEqual(ev4["confirmed_standard"], ["e1"])  # standard failure still fails the job

        ev5 = evaluate([_result("e1", "healthy", code=200)], ev4["entries"], now)
        self.assertEqual(ev5["entries"]["e1"]["consecutive_failures"], 0)
        self.assertFalse(ev5["entries"]["e1"]["notified"])
        self.assertEqual(len(ev5["recoveries"]), 1)
        self.assertEqual(ev5["confirmed_standard"], [])
        recovery = render_recovery_comment(ev5, now)
        self.assertIn("`e1`", recovery)

    def test_gov_public_profile_is_advisory_only(self):
        prev = {}
        now = "2026-12-15 03:00 UTC"
        state = prev
        results = [_result("gov", "unreachable", profile="gov-public"), _result("ok", "healthy", code=200)]
        for _ in range(FAILURE_THRESHOLD):
            ev = evaluate(results, state, now)
            state = ev["entries"]
        self.assertEqual(ev["confirmed_standard"], [])
        self.assertEqual(ev["confirmed_advisory"], ["gov"])
        self.assertEqual(len(ev["new_alerts"]), 1)
        comment = render_alert_comment(ev, now)
        self.assertIn("Advisory", comment)
        self.assertIn("`gov`", comment)

    def test_alert_comment_and_body_carry_state_block(self):
        results = [
            _result("a", "blocked_or_forbidden", code=403, detail="Forbidden"),
            _result("b", "skipped"),
        ]
        current = {"a": "blocked_or_forbidden", "b": "skipped"}
        summary = render_summary(results, current, [("a", "healthy", "blocked_or_forbidden")], False, "2026-12-15 03:00 UTC")
        self.assertIn("1 endpoint(s) changed status", summary)
        self.assertIn("`a`", summary)
        ev = evaluate(results, {}, "2026-12-15 03:00 UTC")
        body = render_body(summary, ev["entries"], "2026-12-15 03:00 UTC")
        parsed = json.loads(body.split("```json\n")[1].split("\n```")[0])
        self.assertEqual(parsed["schema"], 2)
        self.assertEqual(parsed["entries"]["a"]["status"], "blocked_or_forbidden")
        self.assertEqual(parsed["entries"]["a"]["consecutive_failures"], 1)

    def test_main_rewrites_body_and_emits_threshold_outputs(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            report = td / "report.json"
            issue = td / "issue.json"
            out = td / "out.txt"
            comment = td / "comment.md"
            recovery = td / "recovery.md"
            body = td / "body.md"
            summary = td / "summary.md"
            prev_state = {
                "schema": 2,
                "generated_at": "2026-12-14 03:00 UTC",
                "entries": {
                    "a": {
                        "status": "unreachable",
                        "consecutive_failures": 2,
                        "first_failed_at": "2026-12-13 03:00 UTC",
                        "last_ok_at": None,
                        "notified": False,
                    }
                },
            }
            issue.write_text(
                json.dumps([{"number": 1, "body": "x\n\n```json\n" + json.dumps(prev_state) + "\n```\n"}]),
                encoding="utf-8",
            )
            report.write_text(
                json.dumps([_result("a", "unreachable", detail="urlopen error timed out")]), encoding="utf-8"
            )
            rc = main(
                [
                    "--report", str(report),
                    "--issue-json", str(issue),
                    "--summary", str(summary),
                    "--comment-out", str(comment),
                    "--recovery-out", str(recovery),
                    "--body-out", str(body),
                    "--github-output", str(out),
                ]
            )
            self.assertEqual(rc, 0)
            outputs = dict(line.split("=", 1) for line in out.read_text(encoding="utf-8").splitlines())
            self.assertEqual(outputs["fail"], "1")
            self.assertEqual(outputs["new_alerts"], "1")
            self.assertEqual(outputs["issue_number"], "1")
            self.assertIn("`a`", comment.read_text(encoding="utf-8"))
            new_state = json.loads(body.read_text(encoding="utf-8").split("```json\n")[1].split("\n```")[0])
            self.assertEqual(new_state["entries"]["a"]["consecutive_failures"], 3)
            self.assertTrue(new_state["entries"]["a"]["notified"])
            self.assertEqual(recovery.read_text(encoding="utf-8"), "")
            self.assertIn("Confirmed failures", summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

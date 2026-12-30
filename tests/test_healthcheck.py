# SPDX-License-Identifier: Apache-2.0
import io
import unittest
import urllib.error

from agentapis.healthcheck import PROFILES, build_request_headers, check_entry


class _FakeResp:
    def __init__(self, status: int):
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestHealthcheck(unittest.TestCase):
    def test_probe_classifies_healthy_x402_blocked_and_skipped(self):
        r_skip = check_entry({"id": "x", "healthcheck_url": None})
        self.assertEqual(r_skip.status, "skipped")

        r_ok = check_entry({"id": "ok", "healthcheck_url": "https://example.com"}, opener=lambda req, timeout=8: _FakeResp(200))
        self.assertEqual(r_ok.status, "healthy")
        self.assertEqual(r_ok.http_code, 200)

        def err_402(req, timeout=8):
            raise urllib.error.HTTPError(req.full_url, 402, "Payment Required", {}, io.BytesIO(b""))

        r_402 = check_entry({"id": "pay", "healthcheck_url": "https://example.com"}, opener=err_402)
        self.assertEqual(r_402.status, "payment_required_x402")

        def err_403(req, timeout=8):
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, io.BytesIO(b""))

        r_403 = check_entry({"id": "blk", "healthcheck_url": "https://example.com"}, opener=err_403)
        self.assertEqual(r_403.status, "blocked_or_forbidden")

        def err_401(req, timeout=8):
            raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b""))

        r_401 = check_entry({"id": "auth", "healthcheck_url": "https://example.com"}, opener=err_401)
        self.assertEqual(r_401.status, "auth_required")

    def test_profile_controls_timeout_and_retries_and_not_403(self):
        seen = []

        def capture(req, timeout=8):
            seen.append(timeout)
            return _FakeResp(200)

        r_std = check_entry({"id": "std", "healthcheck_url": "https://example.com"}, opener=capture)
        self.assertEqual(r_std.profile, "standard")
        self.assertEqual(seen[-1], PROFILES["standard"]["timeout"])

        r_gov = check_entry(
            {"id": "gov", "healthcheck_url": "https://example.com", "healthcheck_profile": "gov-public"},
            opener=capture,
        )
        self.assertEqual(r_gov.profile, "gov-public")
        self.assertEqual(seen[-1], PROFILES["gov-public"]["timeout"])

        calls = []

        def err_403(req, timeout=8):
            calls.append(1)
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, io.BytesIO(b""))

        r = check_entry({"id": "blk", "healthcheck_url": "https://example.com"}, opener=err_403)
        self.assertEqual(r.status, "blocked_or_forbidden")
        self.assertEqual(len(calls), 1)  # a definite 403 is not retried

    def test_timeout_is_retried_with_backoff(self):
        attempts = []
        sleeps = []

        def flaky(req, timeout=8):
            attempts.append(1)
            if len(attempts) < 3:
                raise TimeoutError("timed out")
            return _FakeResp(200)

        r = check_entry(
            {"id": "slow", "healthcheck_url": "https://example.com", "healthcheck_profile": "gov-public"},
            opener=flaky,
            sleep=sleeps.append,
        )
        self.assertEqual(r.status, "healthy")
        self.assertEqual(r.attempts, 3)
        self.assertEqual(len(sleeps), 2)

        attempts.clear()
        r2 = check_entry({"id": "slow", "healthcheck_url": "https://example.com"}, opener=flaky, sleep=lambda s: None)
        self.assertEqual(r2.attempts, 2)  # standard profile: single retry
        self.assertEqual(r2.status, "unreachable")

    def test_github_api_probe_uses_workflow_token_only_for_api_github_com(self):
        headers = build_request_headers("https://api.github.com/zen", {"GITHUB_TOKEN": "t0ken"})
        self.assertEqual(headers["Authorization"], "Bearer t0ken")
        self.assertNotIn("Authorization", build_request_headers("https://example.com/zen", {"GITHUB_TOKEN": "t0ken"}))
        self.assertNotIn("Authorization", build_request_headers("https://api.github.com/zen", {}))

        captured = {}

        def capture(req, timeout=8):
            captured["auth"] = req.get_header("Authorization")
            return _FakeResp(200)

        r = check_entry(
            {"id": "github-api", "healthcheck_url": "https://api.github.com/zen"},
            opener=capture,
            env={"GITHUB_TOKEN": "t0ken"},
        )
        self.assertEqual(r.status, "healthy")
        self.assertEqual(captured["auth"], "Bearer t0ken")

    def test_per_entry_user_agent_override(self):
        captured = {}

        def capture(req, timeout=8):
            captured["ua"] = req.get_header("User-agent") or req.get_header("User-Agent")
            return _FakeResp(200)

        r = check_entry(
            {
                "id": "override",
                "healthcheck_url": "https://example.com",
                "healthcheck_user_agent": "agentapis-healthcheck/0.2 (Sysruna)",
            },
            opener=capture,
        )
        self.assertEqual(r.status, "healthy")
        self.assertEqual(captured["ua"], "agentapis-healthcheck/0.2 (Sysruna)")


if __name__ == "__main__":
    unittest.main()

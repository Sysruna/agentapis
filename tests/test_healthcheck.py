# SPDX-License-Identifier: Apache-2.0
import io
import unittest
import urllib.error

from agentapis.healthcheck import check_entry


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


if __name__ == "__main__":
    unittest.main()

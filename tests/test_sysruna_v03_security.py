# SPDX-License-Identifier: Apache-2.0
import datetime, unittest
from agentapis.healthcheck import validate_public_https_url, check_entries
from agentapis.schema import compute_freshness_status, validate_entry

class TestAgentapisSecurity(unittest.TestCase):
    def test_ssrf_blocks_http_loopback_and_metadata(self):
        self.assertIsNotNone(validate_public_https_url("http://example.com"))
        self.assertIsNotNone(validate_public_https_url("https://127.0.0.1/admin"))
        self.assertIsNotNone(validate_public_https_url("https://169.254.169.254/latest/meta-data/"))

    def test_freshness_90_day_decay_and_custom_policy_urn(self):
        today = datetime.date(2026, 12, 18)
        self.assertEqual(compute_freshness_status({"verified_at": "2026-12-01"}, today=today), "fresh")
        self.assertEqual(compute_freshness_status({"verified_at": "2026-08-01"}, today=today), "unverified_stale")
        validate_entry({
            "id": "custom-api", "name": "Custom", "category": "developer-and-code",
            "agent_access": "official_allowed", "auth": "none", "pricing": "free",
            "supports_mcp": False, "supports_x402": False, "docs_url": "https://example.com/docs",
            "recommended_vest_policy": "urn:x-sysruna:policy:custom-read", "notes": "Valid note entry",
        })

if __name__ == "__main__":
    unittest.main()

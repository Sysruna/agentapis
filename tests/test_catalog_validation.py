# SPDX-License-Identifier: Apache-2.0
import unittest
from pathlib import Path

from agentapis.schema import load_catalog, validate_entry

ROOT = Path(__file__).resolve().parent.parent


class TestCatalogValidation(unittest.TestCase):
    def test_seed_catalog_has_30_valid_entries_and_zero_private_leaks(self):
        entries = load_catalog(ROOT / "catalog")
        self.assertGreaterEqual(len(entries), 30)
        access_tiers = {e["agent_access"] for e in entries}
        self.assertEqual(access_tiers, {"official_allowed", "api_only", "conditional", "blocked", "unofficial_html"})

        # Verify all entry URLs use HTTPS and no local/private hosts exist in catalog data
        for entry in entries:
            for key in ("base_url", "policy_url"):
                url = entry.get(key)
                if url:
                    self.assertTrue(url.startswith("https://"), f"Non-HTTPS URL in {entry['id']}: {url}")
                    self.assertNotIn("localhost", url.lower())
                    self.assertNotIn("127.0.0.1", url)

    def test_government_entries_are_multi_country_and_advisory(self):
        entries = load_catalog(ROOT / "catalog")
        gov = [e for e in entries if e["category"] == "government"]
        self.assertGreaterEqual(len(gov), 15)
        for entry in gov:
            self.assertRegex(entry["jurisdiction"], r"^(?:[A-Z]{2}|EU|INTL)$")
            self.assertEqual(entry["healthcheck_profile"], "gov-public")
        self.assertGreaterEqual(len({e["jurisdiction"] for e in gov}), 2)

    def test_government_entry_requires_jurisdiction_and_gov_public_profile(self):
        base = {
            "id": "gov-test", "name": "Gov Test", "category": "government",
            "agent_access": "api_only", "auth": "none", "pricing": "free",
            "supports_mcp": False, "supports_x402": False, "docs_url": "https://example.go.kr/",
            "recommended_vest_policy": "vest-data-sql-readonly", "notes": "Government test entry.",
        }
        with self.assertRaises(ValueError):
            validate_entry(dict(base))
        with self.assertRaises(ValueError):
            validate_entry({**base, "jurisdiction": "KR"})  # healthcheck_profile missing
        with self.assertRaises(ValueError):
            validate_entry({**base, "jurisdiction": "KR", "healthcheck_profile": "standard"})
        validate_entry({**base, "jurisdiction": "KR", "healthcheck_profile": "gov-public"})


if __name__ == "__main__":
    unittest.main()

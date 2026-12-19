# SPDX-License-Identifier: Apache-2.0
import unittest
from pathlib import Path

from agentapis.schema import load_catalog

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


if __name__ == "__main__":
    unittest.main()

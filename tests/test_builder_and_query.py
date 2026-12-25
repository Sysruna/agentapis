# SPDX-License-Identifier: Apache-2.0
import json
import tempfile
import unittest
from pathlib import Path

from agentapis.builder import build_catalog_json, query_entries
from agentapis.schema import load_catalog

ROOT = Path(__file__).resolve().parent.parent


class TestBuilderAndQuery(unittest.TestCase):
    def test_build_and_filters(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "catalog.json"
            built = build_catalog_json(ROOT / "catalog", out)
            loaded = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(loaded["total_entries"], built["total_entries"])
            self.assertGreaterEqual(loaded["total_entries"], 30)

        entries = load_catalog(ROOT / "catalog")
        mcp_allowed = query_entries(entries, access="official_allowed", mcp_only=True)
        self.assertGreaterEqual(len(mcp_allowed), 10)
        x402_list = query_entries(entries, x402_only=True)
        self.assertGreaterEqual(len(x402_list), 2)
        blocked = query_entries(entries, access="blocked")
        self.assertGreaterEqual(len(blocked), 3)
        for b in blocked:
            self.assertTrue(len(b["alternatives"]) >= 1)

        gov = query_entries(entries, category="government")
        self.assertGreaterEqual(len(gov), 15)
        kr_gov = query_entries(entries, category="government", jurisdiction="KR")
        self.assertGreaterEqual(len(kr_gov), 15)
        self.assertTrue(all(e["jurisdiction"] == "KR" for e in kr_gov))
        self.assertLess(len(kr_gov), len(gov))  # at least one non-KR government entry (US SEC)


if __name__ == "__main__":
    unittest.main()

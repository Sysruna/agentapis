# SPDX-License-Identifier: Apache-2.0
import tempfile
import unittest
from pathlib import Path

from agentapis.leakcheck import scan_paths


class TestLeakCheck(unittest.TestCase):
    def test_clean_catalog_line_passes(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "clean.yaml"
            path.write_text("  - docs_url: https://developers.example.com/docs\n", encoding="utf-8")
            self.assertEqual(scan_paths([path]), [])

    def test_private_address_range_and_suffix_are_reported(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "dirty.yaml"
            path.write_text(
                "a: https://192.168.0.12/api\nb: https://box.corp/\nc: http://10.1.2.3:8080/\n",
                encoding="utf-8",
            )
            findings = scan_paths([path])
        self.assertEqual(len(findings), 3)

    def test_credential_shaped_strings_are_reported(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "token.yaml"
            path.write_text("token: ghp_" + "a" * 24 + "\n", encoding="utf-8")
            findings = scan_paths([path])
        self.assertEqual(len(findings), 1)


if __name__ == "__main__":
    unittest.main()

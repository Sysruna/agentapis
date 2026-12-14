# SPDX-License-Identifier: Apache-2.0
"""Reject private hosts, private address ranges, and credential-shaped strings in catalog data.

The patterns are deliberately generic: nothing in this file describes a particular
organisation or deployment, so the check itself is safe to publish.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PATTERNS = [
    (re.compile(r"\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"), "private IPv4 address (10/8)"),
    (re.compile(r"\b127\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"), "loopback IPv4 address"),
    (re.compile(r"\b192\.168\.\d{1,3}\.\d{1,3}\b"), "private IPv4 address (192.168/16)"),
    (re.compile(r"\b172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b"), "private IPv4 address (172.16/12)"),
    (re.compile(r"://localhost\b", re.IGNORECASE), "loopback host"),
    (re.compile(r"\.(?:local|internal|intranet|lan|corp|home)(?:[/:?#\s\"']|$)", re.IGNORECASE), "internal-only suffix"),
    (re.compile(r"\bghp_[A-Za-z0-9]{20,}"), "GitHub personal access token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), "GitHub fine-grained token"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}"), "API secret key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key id"),
    (re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"), "private key block"),
]
SKIP_SUFFIX = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2"}


def scan_paths(paths: list[Path]) -> list[str]:
    findings: list[str] = []
    for root in paths:
        files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
        for path in files:
            if path.suffix.lower() in SKIP_SUFFIX:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                for pattern, label in PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{path}:{lineno}: {label}")
    return findings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="agentapis.leakcheck")
    ap.add_argument("paths", nargs="+", type=Path, default=["catalog", "dist"])
    args = ap.parse_args(argv)
    findings = scan_paths(args.paths)
    if findings:
        print(f"LEAK CHECK FAILED ({len(findings)} finding(s)):")
        for f in findings:
            print("  -", f)
        return 1
    print(f"LEAK CHECK PASSED: no private host, address, or credential-shaped string in {len(args.paths)} path(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

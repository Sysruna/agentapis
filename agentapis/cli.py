# SPDX-License-Identifier: Apache-2.0
"""agentapis CLI: validate, build, query, and healthcheck."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from agentapis.builder import build_catalog_json, query_entries
from agentapis.healthcheck import check_entries, check_entry
from agentapis.schema import load_catalog


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agentapis", description="Open registry of AI-agent-allowed APIs & MCP servers")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate all catalog/*.yaml entries")
    p_val.add_argument("--dir", default="catalog")

    p_bld = sub.add_parser("build", help="Compile catalog/*.yaml into dist/catalog.json")
    p_bld.add_argument("--dir", default="catalog")
    p_bld.add_argument("--out", default="dist/catalog.json")

    p_qry = sub.add_parser("query", help="Filter entries by access, category, MCP, x402, or VEST.md policy")
    p_qry.add_argument("--dir", default="catalog")
    p_qry.add_argument("--access", default=None)
    p_qry.add_argument("--category", default=None)
    p_qry.add_argument("--mcp", action="store_true")
    p_qry.add_argument("--x402", action="store_true")
    p_qry.add_argument("--vest-policy", default=None)
    p_qry.add_argument("--jurisdiction", default=None, help="Filter by ISO 3166-1 alpha-2 country code (e.g. KR, US)")

    p_hc = sub.add_parser("healthcheck", help="Run live HTTP probes against catalog healthcheck_urls")
    p_hc.add_argument("--dir", default="catalog")

    args = parser.parse_args(argv)
    if args.cmd == "validate":
        entries = load_catalog(Path(args.dir))
        print(f"OK: validated {len(entries)} agentapis entries.")
        return 0
    if args.cmd == "build":
        res = build_catalog_json(Path(args.dir), Path(args.out))
        print(f"BUILT: {args.out} ({res['total_entries']} entries)")
        return 0
    if args.cmd == "query":
        entries = load_catalog(Path(args.dir))
        matched = query_entries(entries, args.access, args.category, args.mcp, args.x402, args.vest_policy, args.jurisdiction)
        print(json.dumps(matched, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "healthcheck":
        entries = load_catalog(Path(args.dir))
        results = [r.__dict__ for r in check_entries(entries, env=os.environ)]
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())

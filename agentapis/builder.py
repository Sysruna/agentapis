# SPDX-License-Identifier: Apache-2.0
"""Compiles catalog/*.yaml into single-file dist/catalog.json and queries entries."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from agentapis.schema import load_catalog


def build_catalog_json(catalog_dir: str | Path, output_path: str | Path) -> dict[str, Any]:
    entries = load_catalog(catalog_dir)
    access_counts = dict(Counter(e["agent_access"] for e in entries))
    category_counts = dict(Counter(e["category"] for e in entries))
    payload = {
        "schema_version": "agentapis/v1",
        "license": "CC0-1.0",
        "total_entries": len(entries),
        "counts_by_access": access_counts,
        "counts_by_category": category_counts,
        "entries": entries,
    }
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return payload


def query_entries(
    entries: list[dict[str, Any]],
    access: str | None = None,
    category: str | None = None,
    mcp_only: bool = False,
    x402_only: bool = False,
    vest_policy: str | None = None,
    jurisdiction: str | None = None,
) -> list[dict[str, Any]]:
    res = entries
    if access:
        res = [e for e in res if e["agent_access"] == access]
    if category:
        res = [e for e in res if e["category"] == category]
    if mcp_only:
        res = [e for e in res if e["supports_mcp"] is True]
    if x402_only:
        res = [e for e in res if e["supports_x402"] is True]
    if vest_policy:
        res = [e for e in res if e["recommended_vest_policy"] == vest_policy]
    if jurisdiction:
        res = [e for e in res if e.get("jurisdiction") == jurisdiction]
    return res

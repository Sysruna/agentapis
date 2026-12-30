# SPDX-License-Identifier: Apache-2.0
"""Strict catalog schema validation and cross-entry integrity checks."""
from __future__ import annotations

import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import yaml

VALID_CATEGORIES = {
    "search-and-web", "developer-and-code", "productivity-and-docs",
    "payments-and-commerce", "data-and-weather", "blocked-with-alternatives",
    "korea-local", "government",
}
VALID_ACCESS = {"official_allowed", "api_only", "conditional", "blocked", "unofficial_html"}
VALID_AUTH = {"none", "api_key", "oauth2", "agent_key", "x402", "not_applicable"}
VALID_PRICING = {"free", "freemium", "paid", "pay_per_call", "not_applicable"}
VALID_HEALTHCHECK_PROFILES = {"standard", "gov-public"}
JURISDICTION_RE = re.compile(r"^(?:[A-Z]{2}|EU|INTL)$")
VALID_VEST_POLICIES = {
    "vest-github-code-pr", "vest-data-sql-readonly", "vest-support-ticket-ops",
    "vest-finance-billing-readonly", "vest-highrisk-legal-med-hitl",
    "vest-infra-k8s-readonly-triage", "vest-web-research-sandbox", "none",
}
ID_RE = re.compile(r"^[a-z0-9-]+$")
REQUIRED_KEYS = {
    "id", "name", "category", "agent_access", "auth", "pricing",
    "supports_mcp", "supports_x402", "docs_url", "recommended_vest_policy", "notes",
}


def load_catalog(catalog_dir: str | Path) -> list[dict[str, Any]]:
    root = Path(catalog_dir)
    all_entries: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for path in sorted(root.glob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or not isinstance(raw.get("entries"), list):
            raise ValueError(f"{path.name}: must contain top-level 'entries' list")
        for entry in raw["entries"]:
            validate_entry(entry, source=path.name)
            eid = entry["id"]
            if eid in seen_ids:
                raise ValueError(f"{path.name}: duplicate entry id '{eid}'")
            seen_ids.add(eid)
            all_entries.append(entry)

    # Cross-check alternatives references on blocked entries
    for entry in all_entries:
        if entry["agent_access"] == "blocked":
            alts = entry.get("alternatives") or []
            if not alts:
                raise ValueError(f"Blocked entry '{entry['id']}' must list at least one compliant alternative")
            for alt_id in alts:
                if alt_id not in seen_ids:
                    raise ValueError(f"Entry '{entry['id']}' references unknown alternative '{alt_id}'")

    return all_entries


def validate_entry(entry: dict[str, Any], source: str = "<memory>") -> None:
    if not isinstance(entry, dict):
        raise ValueError(f"{source}: entry must be a mapping")
    missing = REQUIRED_KEYS - set(entry.keys())
    if missing:
        raise ValueError(f"{source}: entry '{entry.get('id')}' missing keys {sorted(missing)}")
    if not ID_RE.match(str(entry["id"])):
        raise ValueError(f"{source}: invalid id '{entry['id']}'")
    if entry["category"] not in VALID_CATEGORIES:
        raise ValueError(f"{source}: invalid category '{entry['category']}'")
    if entry["agent_access"] not in VALID_ACCESS:
        raise ValueError(f"{source}: invalid agent_access '{entry['agent_access']}'")
    if entry["auth"] not in VALID_AUTH:
        raise ValueError(f"{source}: invalid auth '{entry['auth']}'")
    if entry["pricing"] not in VALID_PRICING:
        raise ValueError(f"{source}: invalid pricing '{entry['pricing']}'")
    if not isinstance(entry["supports_mcp"], bool) or not isinstance(entry["supports_x402"], bool):
        raise ValueError(f"{source}: supports_mcp and supports_x402 must be booleans")
    if not str(entry["docs_url"]).startswith("https://"):
        raise ValueError(f"{source}: docs_url must start with https://")
    pol = str(entry["recommended_vest_policy"])
    if pol not in VALID_VEST_POLICIES and not re.match(r"^(?:vest-[a-z0-9-]+|urn:x-sysruna:policy:.+)$", pol):
        raise ValueError(f"{source}: invalid recommended_vest_policy '{pol}'")
    if len(str(entry["notes"]).strip()) < 5:
        raise ValueError(f"{source}: notes too short for '{entry['id']}'")
    jurisdiction = entry.get("jurisdiction")
    if jurisdiction is not None and (not isinstance(jurisdiction, str) or not JURISDICTION_RE.match(jurisdiction)):
        raise ValueError(
            f"{source}: invalid jurisdiction '{jurisdiction}' for '{entry['id']}' (ISO 3166-1 alpha-2, EU or INTL)"
        )
    profile = entry.get("healthcheck_profile")
    if profile is not None and profile not in VALID_HEALTHCHECK_PROFILES:
        raise ValueError(f"{source}: invalid healthcheck_profile '{profile}' for '{entry['id']}'")
    ua = entry.get("healthcheck_user_agent")
    if ua is not None and (
        not isinstance(ua, str) or not ua.strip() or len(ua) > 200 or "\r" in ua or "\n" in ua
    ):
        raise ValueError(f"{source}: invalid healthcheck_user_agent for '{entry['id']}'")
    if entry["category"] == "government":
        if not jurisdiction:
            raise ValueError(f"{source}: government entry '{entry['id']}' must set jurisdiction")
        if profile != "gov-public":
            raise ValueError(
                f"{source}: government entry '{entry['id']}' must set healthcheck_profile: gov-public"
            )


def compute_freshness_status(entry: dict[str, Any], today: date | None = None) -> str:
    """Return 'unverified_stale' if verified_at exceeds 90 UTC days, else 'fresh' or 'unverified'."""
    raw = entry.get("verified_at")
    if not raw:
        return "unverified"
    try:
        ref = today or datetime.now(timezone.utc).date()
        vdate = date.fromisoformat(str(raw)[:10])
        return "unverified_stale" if (ref - vdate).days > 90 else "fresh"
    except Exception:
        return "unverified_stale"

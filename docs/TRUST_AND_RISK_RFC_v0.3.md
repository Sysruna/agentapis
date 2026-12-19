# RFC: `agentapis` Schema v0.3 — Trust, Risk & Operational Metadata

**Status:** Draft (non-breaking proposal — current catalog remains `v0.2.2`)

This RFC consolidates operational feedback from external PR reviews, third-party outreach, and automated agent polling into four concise, optional metadata blocks.

## Proposed Optional Blocks

1. **`verification`**
   - `checked_at`: ISO-8601 UTC timestamp
   - `method`: `http_probe | mcp_list_tools | x402_dry_run | manual_doc_review`
   - `observed_status`: integer HTTP status or `timeout` / `challenge`
   - `deprecation_status`: `active | deprecated | shutdown`

2. **`access_policy`**
   - `auth_model`: `none | api_key | oauth2 | rotating_ufq | signed_nonce | x402`
   - `write_scope`: `read | write | destructive`
   - `auth_failure_policy`: `retry | stop_and_log` (prevents infinite 401/403 retry loops)
   - `min_assurance_tier`: `TIER_1 | TIER_2 | TIER_3` (shared vocabulary with `ufq-id` v0.3, `rolemd`, and `vestmd`)

3. **`trust_and_risk`**
   - `maturity_tier`: `official_major | verified_community | experimental`
   - `license_spdx`: SPDX identifier or `unknown`
   - `domain_type`: `custom_domain | platform_subdomain | ephemeral_preview`
   - `risk_domain`: `none | medical | finance | crypto | legal`
   - `endorsement`: `none` (default explicit marker: listing is not a Sysruna endorsement or audit)

4. **`rate_and_pool`**
   - `rate_limit_header_support`: `true | false`
   - `isolation`: `per_caller | shared_pool`
   - `cooldown_sec`: integer seconds

## Compatibility

All four blocks are strictly optional. Existing `v0.1` and `v0.2` entries remain valid until a coordinated major contract bump updates `schemas/contracts/contracts.lock.json` across sibling repositories.

# Contributing to `agentapis`

Help build the open, verified registry of APIs, MCP servers, and web services that **welcome (or block)** AI agents.

## 0. Where your contribution lands (licence)

| You edit | Your contribution is under | SPDX header |
| --- | --- | --- |
| `catalog/**`, `dist/**` | CC0-1.0 (public domain dedication) | not needed for data; path mapping in [`.reuse/dep5`](.reuse/dep5) |
| `agentapis/**`, `schemas/**`, `tests/**`, `.github/**` | Apache-2.0 | `SPDX-License-Identifier: Apache-2.0` on line 1 |
| `docs/**`, root Markdown | CC-BY-4.0 | path mapping in [`.reuse/dep5`](.reuse/dep5) |

By submitting a pull request you agree that your contribution is licensed under the Apache-2.0 License, and that catalog data you submit may be redistributed under CC0-1.0.

## 1. Developer Certificate of Origin (DCO)

Every commit MUST carry a `Signed-off-by` trailer certifying that you have the right to submit the contribution under the licence above, and the trailer must use **your commit author address**:

```bash
git commit -s -m "feat(catalog): add <service-id>"
```

The DCO workflow ([`.github/workflows/dco.yml`](.github/workflows/dco.yml)) fails on a missing or mismatched trailer. There is no CLA.

## 2. Adding or Updating an Entry

1. Edit the matching category file under `catalog/*.yaml` (or add a new category file). One entry per service; merge near-duplicates instead of listing the same API twice.
2. Set the fields the schema requires:

```yaml
  - id: kebab-case-id              # ^[a-z0-9-]+$, globally unique, stable forever
    name: Service name
    category: search-and-web | developer-and-code | data-and-weather | productivity-and-docs | payments-and-commerce | government | korea-local | blocked-with-alternatives
    jurisdiction: KR | US | JP | GB | EU | INTL   # required for category: government (ISO 3166-1 alpha-2, EU or INTL)
    healthcheck_profile: standard | gov-public     # gov-public is required for category: government
    healthcheck_user_agent: ...      # optional; overrides the default probe User-Agent for this entry
    agent_access: official_allowed | api_only | conditional | blocked
    auth: none | api_key | oauth2 | agent_key | x402 | not_applicable
    pricing: free | freemium | paid | pay_per_call | not_applicable
    supports_mcp: true | false
    supports_x402: true | false
    docs_url: https://...            # HTTPS only
    healthcheck_url: https://... | null
    recommended_vest_policy: vest-github-code-pr | vest-data-sql-readonly | vest-support-ticket-ops | vest-finance-billing-readonly | vest-highrisk-legal-med-hitl | vest-infra-k8s-readonly-triage | vest-web-research-sandbox | none
    alternatives: []                 # required non-empty when agent_access is blocked
    notes: One or two lines on policy, quota, and real pitfalls.
```

3. Choose `agent_access` honestly:
   - `official_allowed`: official MCP server, agent key, x402 payment support, or an explicitly agent-friendly public API.
   - `api_only`: the official REST/OAuth API is permitted, but headless browser scraping is prohibited or blocked.
   - `conditional`: permitted under a paid tier, review, or strict rate/ToS conditions.
   - `blocked`: blocked for automated agents (WAF, CAPTCHA, ToS) — **must** list at least one `alternatives` id that exists in the catalog.
4. Rules that the validator enforces:
   - every `docs_url` is `https://`, and no local, private, or internal host appears anywhere in catalog data;
   - `alternatives` on a blocked entry point at ids that exist;
   - ids are unique across all category files;
   - category and enum values come from the list above.
5. `healthcheck_url` is optional and deliberate. Add it only for an endpoint (or canonical docs page) that answers an **unauthenticated GET** with 2xx/3xx, or 401 (`auth_required`, not treated as a failure by `healthreport.py`). Endpoints that answer 403/400/429 without credentials should point at a 200 docs page or stay `null` with auth details in `notes`.
6. Rebuild the machine-readable index — `dist/catalog.json` is generated, never hand-edited:

```bash
python3 -m agentapis.cli validate
python3 -m agentapis.cli build
python3 -m unittest discover -s tests -v
```

## 3. `v0.2` fields: evidence, freshness, routes, payments

An entry may additionally carry the optional `v0.2` members, described field by field in [`docs/SCHEMA_v0.2.md`](docs/SCHEMA_v0.2.md). Three rules a reviewer applies even before the runtime validator does:

- **`evidence_url` is first-party.** The vendor's own terms, developer terms, robots policy, pricing page or API documentation. A blog, forum, news article or another directory is not evidence for a verdict. A new or changed `agent_access` without it is refused.
- **`verified_at` records when the source was read**, not when the entry was edited. More than 90 days without re-reading means `unverified_stale`, and a stale entry is left visibly stale rather than confidently wrong.
- **`access_modes[]` must agree with the verdict and the evidence.** `official_api`, `oauth2_mcp`, `x402_pay_per_call` are Tier 1, `local_official_cli` is Tier 2, `blocked_consumer_session` is Tier 0 and is a recorded refusal, not a route.

Payments and MCP metadata are offers and links, never secrets:

- `x402` holds `amount` (integer string in the asset's smallest unit, for example `2000` for 0.002 USDC), `asset`, a CAIP-2 `network` (for example `eip155:8453`) and the fixed `PAYMENT-SIGNATURE` header. Never a signature, a wallet address, a key or a receipt.
- `mcp` holds `server_json_url` (official MCP Registry `server.json`), `registry_name`, `prm_url` (RFC 9728 Protected Resource Metadata) and `transport`. Link the upstream document; do not vendor a copy that will drift.

## 4. Language Policy

- Catalog fields, `notes`, and code are **English**: the index is consumed by agents and humans worldwide.
- Names of Korean services may be written in their official form; put the English descriptor first in `name` so the entry stays searchable.

## 5. Privacy and Safety

- Never include real account keys, tokens, phone numbers, private domains, or internal addresses. A finding that only reproduces with a private credential belongs in `notes` as a sentence, not as a value.
- Never add an entry that describes how to bypass a block; record the block and the compliant alternative instead.
- Provider disputes go through the issue form and [`DISPUTES.md`](DISPUTES.md), not through a direct edit that removes an inconvenient verdict.

## 6. Pull Requests

- Keep one concern per PR (catalog only, tooling only, CI only).
- Fill in `.github/PULL_REQUEST_TEMPLATE.md`, including the AI-assistance disclosure.
- The CI gates must be green: catalog schema and private-leak scan, `dist/catalog.json` build plus query filters, healthcheck classifier tests — and, for a `v0.2.0`-and-later change, the DCO check and the contract-digest check.
- A security-relevant report goes through the private advisory described in [SECURITY.md](SECURITY.md), not a public issue.

## 7. Changing a shared contract

`schemas/contracts/` is shared with the sibling projects and pinned by digest in `schemas/contracts/contracts.lock.json`.

- Never edit a contract in place: add a new file version and a new `$id`, update the lock, and say in the pull request which sibling repositories change in the same window.
- The digest workflow fails when a contract file changes without the lock being updated; that failure is the point, not an obstacle.
- A contract change that removes a member, narrows an enum or changes a pattern is a MAJOR change and needs a migration note in the release.

## 7b. Third-Party Inclusion & Non-Warranty Guidelines

- Catalog entries are dated observations published **`as-is`** — inclusion does not imply security audit, medical/financial advice, or Sysruna endorsement.
- External submissions should provide a stable custom `https://` domain, an explicit license on any referenced repo, and verifiable operational history (ephemeral preview/subdomain URLs may be deferred).
- Services handling medical, financial, or crypto mainnet payments must clearly disclose terms and disclaimers in their upstream documentation.

## 8. Removal or Deprecation

A service that shuts down or changes its policy is corrected, not deleted silently: update `agent_access`, keep the `id` stable so existing `alternatives` references still resolve, and note the date of the change.

## External Pull Request CI & Merge Procedure

1. First-time external contributor PRs pause in `action_required` until a `@Sysruna/maintainers` reviewer inspects the diff for workflow/script safety.
2. After inspection, the maintainer approves workflow execution (`Approve and run`).
3. All required checks — Gate 1 (schema + zero private leaks), Gate 2 (`agentapis build` + `git diff --exit-code dist/catalog.json`), Gate 3 (unit tests), `DCO 1.1`, and `contracts` — must report **green** before merging.
4. Always run `python3 -m agentapis.cli build` locally and commit the updated `dist/catalog.json` with `git commit -s`.

## Inactive PR & Issue Triage Policy (7-Day Window)

- When a maintainer requests changes or additional verification on an external PR or catalog issue, the author has **7 calendar days** to respond or push updates.
- If there is no response after 7 days, a maintainer leaves a final notice and closes the PR/issue as inactive (`stale`).
- Closed items can be reopened at any time once the requested updates, live endpoint verification, and DCO sign-off are ready.

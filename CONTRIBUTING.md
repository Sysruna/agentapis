# Contributing to `agentapis`

Help build the open, verified registry of APIs, MCP servers, and web services that **welcome (or block)** AI agents.

## 1. Developer Certificate of Origin (DCO)

Every commit MUST carry a `Signed-off-by` trailer certifying that you have the right to submit the contribution under the repository's dual licence (CC0-1.0 for catalog data, Apache-2.0 for code, schemas, and workflows):

```bash
git commit -s -m "feat(catalog): add <service-id>"
```

The CI does not merge a commit without it.

## Contribution Licensing

By submitting a pull request, you agree that your contribution is licensed under the Apache-2.0 License.

## 2. Adding or Updating an Entry

1. Edit the matching category file under `catalog/*.yaml` (or add a new category file). One entry per service; merge near-duplicates instead of listing the same API twice.
2. Set the fields the schema requires:

```yaml
  - id: kebab-case-id              # ^[a-z0-9-]+$, globally unique
    name: Service name
    category: search-and-web | developer-and-code | data-and-weather | productivity-and-docs | payments-and-commerce | blocked-with-alternatives | korea-local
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
5. `healthcheck_url` is optional and deliberate. Add it only for an endpoint that answers an **unauthenticated GET** with 2xx/3xx. An API that answers 401/403 without a key will be reported as blocked every day, so leave it `null` and describe the authentication in `notes`.
6. Rebuild the machine-readable index — `dist/catalog.json` is generated, never hand-edited:

```bash
python3 -m agentapis.cli validate
python3 -m agentapis.cli build
python3 -m unittest discover -s tests -v
```

## 3. Language Policy

- Catalog fields, `notes`, and code are **English**: the index is consumed by agents and humans worldwide.
- Names of Korean services may be written in their official form; put the English descriptor first in `name` so the entry stays searchable.

## 4. Privacy and Safety

- Never include real account keys, tokens, phone numbers, private domains, or internal addresses. A finding that only reproduces with a private credential belongs in `notes` as a sentence, not as a value.
- Never add an entry that describes how to bypass a block; record the block and the compliant alternative instead.

## 5. Pull Requests

- Keep one concern per PR (catalog only, tooling only, CI only).
- Fill in `.github/PULL_REQUEST_TEMPLATE.md`, including the AI-assistance disclosure.
- The three CI gates must be green: catalog schema and private-leak scan, `dist/catalog.json` build plus query filters, and healthcheck classifier tests.

## 6. Removal or Deprecation

A service that shuts down or changes its policy is corrected, not deleted silently: update `agent_access`, keep the `id` stable so existing `alternatives` references still resolve, and note the date of the change.

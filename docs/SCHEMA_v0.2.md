# Entry schema `v0.2` — field by field

[`schemas/entry.schema.json`](../schemas/entry.schema.json) is the normative shape of one catalog entry. This page states what each member means and why it exists, so a contributor can make a correct entry without reading the validator.

**Compatibility promise.** `v0.2` is additive. Every required member of `v0.1` is unchanged, every new member is optional, and an entry that omits all of them is read as a `v0.1` entry. No consumer needs to change to keep reading the catalog.

## Unchanged members

| Member | Type | Meaning |
| --- | --- | --- |
| `id` | kebab-case string | Globally unique, stable forever. Deprecate, never reuse. |
| `name` | string | English descriptor first, official local name after it. |
| `category` | enum (8) | Which catalog file the entry belongs to (`government` is the cross-country public-sector category). |
| `agent_access` | enum (4) | Human-facing verdict: `official_allowed`, `api_only`, `conditional`, `blocked`. |
| `auth` | enum (6) | `none`, `api_key`, `oauth2`, `agent_key`, `x402`, `not_applicable`. |
| `pricing` | enum (5) | `free`, `freemium`, `paid`, `pay_per_call`, `not_applicable`. |
| `supports_mcp` | boolean | An official MCP server exists. |
| `supports_x402` | boolean | The service accepts x402 pay-per-call. |
| `docs_url` | HTTPS URL | First-party documentation. |
| `healthcheck_url` | HTTPS URL or null | Only an endpoint that answers an unauthenticated GET with 2xx/3xx. |
| `healthcheck_user_agent` | string (optional) | Overrides the daily probe's default User-Agent for this entry (e.g. an edge WAF that rejects contact-bearing User-Agents). |
| `recommended_vest_policy` | enum (8) | Least-privilege policy profile a runtime should wrap the call in. |
| `alternatives` | id[] | Required for a `blocked` entry; every id must resolve. |
| `notes` | string | Policy, quota and pitfalls in one or two lines. |

## New in `v0.2`

### `schema_version`

`schema_version: "0.2"` marks an entry that uses any member below. Omitted means `0.1`. The member exists so a future MAJOR can be staged without a flag day: a reader can tell an old entry from a new one before parsing the new members.

### `evidence_url` — why a verdict is defensible

The registry publishes statements about third parties ("this service blocks agents"). Such a statement is only defensible with a **first-party** source:

- the vendor's own terms of service, developer terms, acceptable-use policy, robots policy, pricing page, or API documentation;
- **not** a blog post, a forum thread, a news article, another API directory, or this registry itself.

One URL per verdict. When terms are split across pages (ToS and pricing, for example), the ToS page wins because it carries the prohibition. The review checklist refuses a new or changed `agent_access` without this member.

### `verified_at` and `verification_status` — freshness, not optimism

| `verification_status` | Meaning |
| --- | --- |
| `verified` | `verified_at` is present and no more than 90 days old |
| `unverified_new` | no `verified_at` yet: the entry was never checked against its evidence |
| `unverified_stale` | `verified_at` is more than 90 days old |

`verified_at` records when the **primary source was read**, not when the entry was edited. Editing a note, a category, or an alternative does not refresh it. A stale verdict is displayed as stale, corrected by re-reading the source, and never silently upgraded — the whole point of the field is that a reader can see how old the observation is.

Ninety days is a documented constant so that every entry decays on the same clock. It is not a claim about how fast any particular vendor changes its terms.

### `access_modes[]` — the route, not the verdict

`agent_access` says *may*; `access_modes[]` says *how*. Both are needed: a service can be agent-friendly in principle while only one route is actually permitted (an official MCP server, but no REST for agents; or a paid x402 surface, but no free tier).

| Mode | Route | Loader tier |
| --- | --- | --- |
| `official_api` | documented REST/GraphQL with a documented auth mode | Tier 1 |
| `oauth2_mcp` | official MCP server, OAuth 2.1 or agent key | Tier 1 |
| `x402_pay_per_call` | paid per call through the x402 v2 offer below | Tier 1 |
| `local_official_cli` | the vendor's own CLI, run by the user on their machine | Tier 2 |
| `blocked_consumer_session` | a consumer browser session — **refused**, recorded so the block is documented | Tier 0 |

Rules: `blocked` entries carry `blocked_consumer_session` plus resolving `alternatives[]`; `official_allowed` entries carry at least one Tier 1 mode; `api_only` and `conditional` may carry several and the loader takes the highest available. Listing a mode is a statement about permission, so it needs the same `evidence_url` as the verdict.

### `x402` — a v2 payment offer, never a payment

```yaml
x402:
  version: "2"
  amount: "2000"          # 0.002 USDC in the asset's smallest unit
  asset: "USDC"
  network: "eip155:8453"
  payment_signature_header: PAYMENT-SIGNATURE
```

- `network` is a **CAIP-2** chain identifier (`<namespace>:<reference>`), so a reader knows which chain settles the payment without a sentence of prose.
- `amount` is an integer **string** (`^[0-9]+$`) in the smallest unit the asset defines — `2000` for 0.002 USDC, never `0.002`. A float would round and a rounded price is a wrong price, so the scale lives in the asset, not in the number.
- `payment_signature_header` is fixed at `PAYMENT-SIGNATURE` for x402 v2 request signing.
- The registry stores the **offer**: an amount, an asset, a chain. It never stores a signature, a wallet address, a key or a receipt — those belong to the caller's runtime and to the payment rail.

### `mcp` — official discovery metadata

```yaml
mcp:
  server_json_url: https://raw.githubusercontent.com/.../server.json
  registry_name: "io.github.vendor/server@1.2.0"
  prm_url: https://api.vendor.example/.well-known/oauth-protected-resource
  transport: streamable-http
```

- `server_json_url` points at the official MCP Registry `server.json`, which is the machine-readable record of the server's identity, packages and transport. Linking it lets a client install the right thing without trusting the registry's description.
- `prm_url` is the **RFC 9728 Protected Resource Metadata** document. A protected MCP resource advertises its authorization servers there, which is the difference between "needs OAuth" and "here is where to start".
- `transport` is one of `stdio`, `streamable-http`, `sse`; `sse` remains for servers that have not moved to streamable HTTP.

The registry links metadata; it does not vendor it. A broken upstream link is a healthcheck finding, not a copy that drifts out of date.

## New optional members (v0.2 — additive)

### `jurisdiction` and `healthcheck_profile` — government and public-sector APIs

`catalog/government.yaml` groups government and public-sector APIs of every country in one category, so the same rules apply to a Korean `.go.kr` portal, a U.S. federal API or a future EU/JP entry. No country-specific code path exists.

- `jurisdiction` — ISO 3166-1 alpha-2 country of the public body (`KR`, `US`, `JP`, `GB`...), `EU` for EU institutions, or `INTL` for multi-government bodies. Required when `category: government`.
- `healthcheck_profile` — probe policy for the daily healthcheck. `standard` (default when omitted): 10 s timeout, 2 attempts, and a failure confirmed after 3 consecutive runs fails the workflow. `gov-public` (required for `category: government`): 20 s timeout, 3 attempts with backoff, and the failure is **advisory only** — the tracking issue gets the `healthcheck-advisory` label and a warning, the workflow never fails for it. This keeps government endpoints that GitHub-hosted (US) runners reach unevenly from turning the daily run red.

```yaml
  - id: data-go-kr-api
    category: government
    jurisdiction: KR
    healthcheck_profile: gov-public
```

## Validation of a `v0.2` entry

The Python validator enforces the required members and the cross-entry rules (`alternatives` resolve, ids unique, HTTPS documentation, no private host, no credential-shaped string). It does **not** yet enforce the `v0.2` members: this release publishes them as schema and prose, and the runtime workstream adds the checks. Until then, a reviewer enforces the three rules that matter:

1. a verdict has an `evidence_url`;
2. `access_modes[]` agrees with `agent_access` and with the evidence;
3. a payment or MCP member contains no secret, no wallet address and no receipt.

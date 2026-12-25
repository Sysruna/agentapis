# Catalog build pipeline (three layers, one source of truth)

The registry answers one question per service — *may an AI agent call this, and how?* — and it must answer it the same way for a human reading GitHub and for an agent ingesting `dist/catalog.json`. That is only possible if exactly one layer is editable and the other two are derived.

```
Layer 1 — source        catalog/*.yaml                 hand-edited, reviewed in a PR
Layer 2 — gates         CI (schema, duplicates, leak)  machine-checked, no human trust needed
Layer 3 — artifact      dist/catalog.json              generated, never hand-edited
```

Status: layers 1–3 exist today (gates 1–3 in `.github/workflows/ci.yml`). The provenance rule for layer 3 and the extra fields named below are specified here and enforced by the runtime workstream.

## Layer 1 — `catalog/*.yaml`

- One file per category; one entry per service. A service proposed twice is merged into one canonical entry instead of being listed twice — duplicate consolidation is a review duty, not a CI accident.
- The entry fields are defined by [`schemas/entry.schema.json`](../schemas/entry.schema.json). Required fields are the ones a consumer needs to route a call: `id`, `name`, `category`, `agent_access`, `auth`, `pricing`, `supports_mcp`, `supports_x402`, `docs_url`, `recommended_vest_policy`, `notes`.
- `id` is a kebab-case slug and is **stable forever**. Deprecating a service means changing its `agent_access` and noting the date; it never means reusing the `id`.
- Entry-level `schema_version: "0.2"` marks an entry that uses any of the v0.2 fields. Missing means `0.1`, which stays valid.

## Layer 2 — gates (what CI must refuse)

| Gate | Refuses |
| --- | --- |
| 1 · schema and integrity | unknown category or enum value, non-HTTPS `docs_url`, duplicate `id`, a `blocked` entry without a resolving `alternatives[]`, a private/loopback host, a credential-shaped string |
| 2 · build and query | a `catalog/` that does not build, an index whose counts disagree with the entries, a query filter that drops or duplicates a row |
| 3 · classifier and change report | a healthcheck classifier that mislabels a status transition, a change report that hides a regression |

Two rules that are review policy today and CI policy once the runtime gate lands:

- **`dist/` provenance.** A pull request that changes `dist/` without changing `catalog/` is refused. The index is a build product; accepting a hand-edited index would let a value enter the artifact without passing a gate.
- **Evidence for a verdict.** A new or changed `agent_access`, or a new `blocked` entry, carries `evidence_url` pointing at the vendor's own terms. Review refuses a verdict whose only support is a third-party summary.

## Layer 3 — `dist/catalog.json`

Current shape (`agentapis/v1`): `schema_version`, `license`, `total_entries`, `counts_by_access`, `counts_by_category`, `entries`.

The consumer contract for the next shape (`agentapis/v2`) is published in [`schemas/catalog.index.schema.json`](../schemas/catalog.index.schema.json) and adds, all optional so a v1 file still validates:

| Field | Meaning |
| --- | --- |
| `generated_at` | RFC 3339 UTC timestamp of the build |
| `generator` | `{name, version}` of the tool that produced the file |
| `digest` | `{alg: "sha256", value}` over `entries` serialised canonically, so a consumer can pin the data without pinning formatting |
| `schema_url` | pinned raw URL of the entry schema this index was validated against |

Reproducibility rule: the same `catalog/` bytes plus the same generator version produce the same `entries` bytes. The digest in `digest.value` therefore identifies the *data*, while the file digest identifies the *file*; both are useful, and the shared identity contract accepts either as long as the consumer says which it pinned.

## Freshness and status transitions

```
unverified_new ──(dated probe or human re-read of evidence_url)──► verified
verified ──(90 days without re-verification)──► unverified_stale
unverified_stale ──(re-verification)──► verified
any ──(vendor dispute upheld)──► corrected value + dated note
```

- `verified_at` is the date the primary source was last read. It is not the date the entry was edited.
- A healthcheck probe may refresh `verified_at` only for the fact it actually observed (the endpoint's HTTP status). It may not refresh a ToS verdict it did not read.
- The 90-day threshold is a documented constant, not a per-entry judgment, so a stale entry is stale for everyone at the same time.
- A stale verdict is shown as stale. The pipeline never deletes it, because deletion would erase the record that a service was once classified.

## Healthcheck profiles and tracking-issue state

Each entry may set `healthcheck_profile` (default `standard`; `gov-public` is required for `category: government`). The daily healthcheck runs entirely on GitHub-hosted `ubuntu-latest` runners — no self-hosted runner and no personal credential is involved; the only token is the workflow's short-lived `GITHUB_TOKEN`.

| profile | timeout | attempts | on 3 consecutive failures |
| --- | --- | --- | --- |
| `standard` (default) | 10 s | 2 | alert comment, `healthcheck-regression` label, workflow fails |
| `gov-public` | 20 s | 3 | alert comment, `healthcheck-advisory` label, `::warning::` only |

- The tracking issue body is rewritten on **every** run (also when a failure is confirmed), so the state block the next run compares against can never freeze at an old baseline.
- Per-entry state: `status`, `consecutive_failures`, `first_failed_at`, `last_ok_at`, `notified`. A failure is announced once at the threshold; subsequent failed runs update the body without repeating the comment; a recovery posts one comment and clears the label.
- `api.github.com` probes use `GITHUB_TOKEN` from the workflow so shared runner IPs do not hit the anonymous 60 req/hour limit. The token is only sent to that host.

## `access_modes[]` → runtime loading tiers

`agent_access` is the verdict a human reads. `access_modes[]` is the route an agent's loader may take. The mapping is fixed:

| `access_modes[]` | Loader tier | Note |
| --- | --- | --- |
| `official_api` | Tier 1 | official REST/GraphQL with a documented auth mode |
| `oauth2_mcp` | Tier 1 | official MCP server; `mcp.server_json_url` / `mcp.prm_url` give discovery |
| `x402_pay_per_call` | Tier 1 | paid per call through the x402 v2 payment object |
| `local_official_cli` | Tier 2 | official local CLI run by the user, never a remote session |
| `blocked_consumer_session` | Tier 0 | consumer browser session; **refused** by the loader, recorded so the block is documented rather than attempted |

An entry with `agent_access: blocked` must carry `blocked_consumer_session` and at least one `alternatives[]` entry that resolves. An entry with `agent_access: official_allowed` must carry at least one Tier 1 mode. `api_only` and `conditional` may carry several modes; the loader takes the highest tier available.

## Adding a service — the short version

```bash
# 1. edit the matching catalog/<category>.yaml
# 2. validate and rebuild locally
python3 -m agentapis.cli validate
python3 -m agentapis.cli build
python3 -m unittest discover -s tests -v   # or: python3 -m unittest tests/test_catalog_validation.py -v
# 3. commit with a DCO sign-off
git commit -s -m "feat(catalog): add <service-id>"
```

`dist/catalog.json` is regenerated by step 2 and must be committed together with the `catalog/` change, because the artifact is what agents download.

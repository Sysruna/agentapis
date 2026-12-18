# `agentapis` P0 architecture audit — reflected design (`v0.2.0`)

- **Scope of this release:** documentation, JSON Schema contracts and governance only. No runtime behaviour is added or changed: the validation CLI, healthcheck and builder are untouched, and every item below is either *published* (a document or schema in this repository) or marked *runtime pending*, owned by the runtime workstream.
- **Companion documents:** [`CATALOG_PIPELINE.md`](./CATALOG_PIPELINE.md) (the three-layer build), [`SCHEMA_v0.2.md`](./SCHEMA_v0.2.md) (field-level schema additions), [`CONTRACTS.md`](./CONTRACTS.md) (the shared contracts), [`GOVERNANCE.md`](./GOVERNANCE.md) (licences, DCO, release gate), and the repository-root [`DISPUTES.md`](../DISPUTES.md) (72-hour vendor dispute SLA).
- **Audit basis:** an internal P0 architecture audit of the registry, dated 2026-12-15, whose findings are restated here in public form so that contributors can hold the project to them.

## 1. Package namespace scoping (avoiding a name collision)

`agentapis` is not a unique name: an unrelated Python package `codewandler/agentapis` and the site `agentapis.top` already exist. Distributing this project under the bare name would make installation ambiguous and would invite typosquatting of a registry that agents install by name.

| Channel | Distribution name | Import / command |
| --- | --- | --- |
| npm (planned) | `@sysruna/agentapis` | `npx @sysruna/agentapis` |
| PyPI | `sysruna-agentapis` | `python3 -m agentapis`, console script `agentapis` |
| GitHub | `Sysruna/agentapis` | unchanged |

The Python **import name stays `agentapis`**, so every existing command, test and CI step keeps working while the distribution name changes. Status: package metadata updated in `pyproject.toml` (published); npm package is runtime pending.

Rules that follow:

- A new distribution channel must publish under the `sysruna` scope; a bare-name package is never published.
- The repository reserves the bare name only as a GitHub topic and README keyword, never as an install target.
- `dist/` and the console script keep their names so a consumer's command line is stable across the rename.

## 2. Three-way licensing and REUSE/SPDX headers

One licence for everything would be wrong in both directions: `CC0-1.0` would erase the patent grant that the tooling needs, and `Apache-2.0` would attach attribution friction to data that is meant to be ingested by every agent everywhere.

| Path | Content | SPDX identifier | Licence text |
| --- | --- | --- | --- |
| `catalog/**`, `dist/catalog.json` | registry data | `CC0-1.0` | [`LICENSES/CC0-1.0.txt`](../LICENSES/CC0-1.0.txt) |
| `agentapis/**`, `schemas/**`, `.github/**`, `tests/**` | validation tooling, schemas, CI | `Apache-2.0` | [`LICENSES/Apache-2.0.txt`](../LICENSES/Apache-2.0.txt) |
| `docs/**`, `README.md`, `CONTRIBUTING.md`, `DISPUTES.md` | prose and guidance | `CC-BY-4.0` | [`LICENSES/CC-BY-4.0.txt`](../LICENSES/CC-BY-4.0.txt) |

Mechanics:

- Every licence text is present under `LICENSES/` with its SPDX file name, which is what REUSE expects.
- Files that already carry a header keep it; the bulk mapping for data, generated index and prose lives in [`.reuse/dep5`](../.reuse/dep5) so 92 catalog entries do not need 92 comment blocks. New source files carry `SPDX-License-Identifier` on line 1.
- [`NOTICE`](../NOTICE) states the same mapping in human form and lists the upstream standards the registry quotes.
- `pyproject.toml` declares `Apache-2.0` for the distribution; the data licence is stated in `dist/catalog.json` (`"license": "CC0-1.0"`) so an ingested file carries its own terms.
- A future change of licence must move data and code **separately** and must never retroactively restrict an already published digest.

## 3. Three-layer build pipeline and schema extension

```
catalog/*.yaml            single source of truth (one entry per service)
        │
        ▼
CI gates 1–3              schema + duplicate + private-leak + classifier tests
        │
        ▼
dist/catalog.json         generated index — never hand-edited
```

- **`dist/` is generated.** A pull request that touches `dist/` without a matching `catalog/` change is refused by review and, once the runtime gate lands, by CI. The index is reproducible: `python3 -m agentapis.cli build` over the same `catalog/` produces the same bytes.
- **Schema versioning.** The index declares `schema_version` in the form `agentapis/v<MAJOR>`; this release publishes the consumers' contract for `agentapis/v2` in [`schemas/catalog.index.schema.json`](../schemas/catalog.index.schema.json) while the generator still writes `agentapis/v1`. Entries may carry their own `schema_version: "0.2"` once the per-entry fields below are used; an entry without it is a `0.1` entry and stays valid.
- **`x402 v2` normalisation.** Payment terms are expressed with the v2 vocabulary, not with free text: `amount` (decimal string), `asset`, a CAIP-2 `network` identifier such as `eip155:8453`, and the `PAYMENT-SIGNATURE` request header. The registry stores the offer, never a signature, a wallet address or a key.
- **MCP official metadata.** An MCP-capable entry may point at the official MCP Registry `server.json` and, where the server exposes a protected resource, at its **RFC 9728 Protected Resource Metadata** document, so a client can discover the authorization server without scraping documentation.
- **`access_modes[]`.** Each entry may state how an agent is *allowed* to reach it: `official_api`, `oauth2_mcp`, `local_official_cli`, `x402_pay_per_call`, and — for the blocked tier — `blocked_consumer_session`. This is the join key to a synchronisation runtime's loading tiers (`Tier 1` official API or MCP, `Tier 2` official local CLI, `Tier 0` consumer-session scraping, which is refused). `agent_access` stays the human-facing verdict; `access_modes[]` is the machine-facing route.

Status: pipeline and field semantics published in [`CATALOG_PIPELINE.md`](./CATALOG_PIPELINE.md) and [`SCHEMA_v0.2.md`](./SCHEMA_v0.2.md); schema additions are optional and published in [`schemas/entry.schema.json`](../schemas/entry.schema.json); enforcement of `dist/` provenance and `access_modes[]` is runtime pending.

## 4. Legal exposure: disclaimer, evidence, freshness decay, dispute SLA

A registry that publishes "this service blocks agents" is publishing a statement about a third party. Three mechanisms keep that statement defensible:

1. **`as-is` disclaimer.** The status of an entry is an observation, not a warranty, and not legal advice. [`DISPUTES.md`](../DISPUTES.md) §1 and `README.md` carry the wording; the index itself states that it is offered `as-is`.
2. **Primary-source evidence URL, mandatory.** Every verdict (`official_allowed`, `conditional`, `blocked`) must cite the **first-party** source that supports it — the vendor's own ToS, developer terms, robots policy, pricing page or API documentation. A blog post, a forum thread or another registry is not evidence. The field is `evidence_url`; the review checklist refuses an entry without one.
3. **90-day freshness decay.** An entry records `verified_at`. When 90 days pass without re-verification, the daily healthcheck moves it to `verification_status: unverified_stale` instead of leaving a stale verdict standing. A stale verdict is displayed as stale; it is never silently upgraded or deleted. An entry that has never been verified is `unverified_new` and never claims a verified status.

   The decay is deliberately one-way and mechanical: only a human or a dated automated probe that re-reads the primary source can set `verified_at` forward.

4. **72-hour dispute SLA.** A service provider (or anyone acting for it) can contest a verdict through the *Change or dispute a catalog entry* issue form. [`DISPUTES.md`](../DISPUTES.md) commits to a first review within **72 hours**, and to the possible outcomes: correct, downgrade to `conditional`, mark `unverified_stale`, or keep with the cited evidence and the vendor's rebuttal recorded. A dispute is resolved by evidence, not by the identity of the complainant.

Status: published (`DISPUTES.md`, issue form, field semantics). Automated decay needs a dated probe, so it is runtime pending.

## 5. Shared contracts and governance lock

> **v0.2.1 note:** the shared contracts were replaced by the upstream `0.2.1` five-contract set (`identifier`, `schema-pin`, `authzen-decision`, `problem`, `receipt`) with a single `contracts.lock.json`; see [`schemas/contracts/`](../schemas/contracts/) and the `v0.2.1` entry in [`CHANGELOG.md`](../CHANGELOG.md). The paragraph below records the `v0.2.0` state.

The four lightweight contracts — identity (`urn` + `sha256`), JSON Schema Draft 2020-12 with `schema_version` and a pinned raw URL, AuthZEN 1.0 decisions with RFC 9457/6750 errors, and the common receipt envelope — are published in [`schemas/contracts/`](../schemas/contracts/) with a digest lock and a CI check. Governance (three-way licence, `NOTICE`, DCO 1.1, OIDC trusted publishing instead of long-lived tokens, a manual release gate, GitHub topics and raw-URL index alignment) is in [`GOVERNANCE.md`](./GOVERNANCE.md). The release itself is tag `v0.2.0`.

## What this release deliberately does not do

- It does not implement `access_modes[]` lookups, staleness automation, receipt emission, problem-detail responses or the npm package. Those are code and belong to the runtime workstream.
- It does not rewrite existing catalog entries to the new optional fields. Doing so would change `dist/catalog.json` bytes and is a data change with its own review.
- It does not weaken any existing CI gate. Gates 1–3 keep the same commands; a fourth workflow (DCO) and a fifth check (contract digests) are added beside them.

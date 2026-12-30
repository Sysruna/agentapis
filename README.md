<p align="center">
  <img src="./assets/banner.svg" alt="agentapis — Verified Registry of Agent-Allowed APIs, MCP Servers & x402 Endpoints" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Sysruna/agentapis/actions/workflows/ci.yml"><img src="https://github.com/Sysruna/agentapis/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/Sysruna/agentapis/actions/workflows/healthcheck.yml"><img src="https://github.com/Sysruna/agentapis/actions/workflows/healthcheck.yml/badge.svg" alt="Daily Healthcheck" /></a>
  <a href="https://github.com/Sysruna/agentapis/releases/tag/v0.4.0"><img src="https://img.shields.io/badge/Catalog-108%20Entries%20(v0.4.0)-3b82f6?style=flat-square" alt="Catalog v0.4.0" /></a>
  <a href="./LICENSES/CC0-1.0.txt"><img src="https://img.shields.io/badge/Data-CC0--1.0-10b981?style=flat-square" alt="CC0-1.0 Data" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/Code-Apache_2.0-6366f1?style=flat-square" alt="Apache-2.0" /></a>
  <a href="./llms.txt"><img src="https://img.shields.io/badge/AI%20Index-llms.txt-22d3ee?style=flat-square" alt="llms.txt" /></a>
</p>

# agentapis

[Korean (`README.ko.md`)](./README.ko.md) · [Agent Spec (`llms.txt`)](./llms.txt) · [Full Context (`llms-full.txt`)](./llms-full.txt) · [Showcase](https://www.sysruna.com/oss/agentapis)

**Think `public-apis` for the AI Agent era — a schema-validated, daily health-checked registry of APIs, MCP servers, and x402 services labeled by actual agent permissions.**

Instead of letting autonomous agents waste tokens crashing into Cloudflare blocks, CAPTCHAs, or ToS bans, `agentapis` delivers a verified, CC0 public-domain single-file index (`dist/catalog.json`) paired with compliant alternatives and recommended least-privilege [`VEST.md`](https://github.com/Sysruna/vestmd) guardrails.

### What Makes `agentapis` Different?

| Blind Directory Lists | `agentapis` Registry (`v0.4.0`) |
| :--- | :--- |
| Assumes every URL can be scraped or called | Explicit **4-tier `agent_access` classification**: `official_allowed`, `api_only`, `conditional`, `blocked` |
| Stale links & unverified claims | **Daily GitHub Actions healthcheck** + 90-day freshness decay (`unverified_stale`) |
| Blocked targets left as dead ends | Every `blocked` surface maps directly to **compliant open alternatives** |
| No machine-readable billing or guardrail hint | Native **`MCP` `server.json`**, **`x402 v2` CAIP-2 offers**, and **Korea local APIs (`korea-local`)** |

### Catalog Verification Pipeline

```mermaid
flowchart LR
  YAML["catalog/*.yaml
(108 First-Party Cited Entries)"] -->|"Schema + Leakcheck"| CI["Daily CI & Healthcheck
(90d Decay · 72h Disputes)"]
  CI --> IDX["dist/catalog.json
(Single-File CC0 Index)"]
  IDX --> CLI["agentapis CLI / Agent Router
(--access --mcp --category)"]
  IDX -.->|"Maps Guardrails"| VEST["VEST.md Sandbox Profile"]
```

- **Install name:** `sysruna-agentapis` on PyPI (import name `agentapis`, console script `agentapis`); `@sysruna/agentapis` on npm is planned.
- **Current release:** [`v0.4.0`](https://github.com/Sysruna/agentapis/releases/tag/v0.4.0) — 108 catalog entries (zero thin categories), weekly triage workflow, live x402 challenge header verification, schema `v0.2`, shared contracts `0.2.2`, three-way licence, security policy, and [`llms.txt`](./llms.txt). (Contract/schema pins below remain at [`v0.2.2`](https://github.com/Sysruna/agentapis/releases/tag/v0.2.2).)
- **Scope of `v0.2.2`:** closing patch. The shared contracts move to the upstream `0.2.2` set byte for byte, the entry schema `$id` becomes a three-part SemVer URN, and the `x402.amount` pattern is tightened to an integer string; runtime behaviour and the catalog are unchanged (see [What `v0.2.2` changes](#what-v022-changes)).
- **Scope of `v0.2.1`:** hotfix release. The shared contracts are replaced with the upstream `0.2.1` set byte for byte, and `SECURITY.md` is added.
- **Scope of `v0.2.0`:** documentation, JSON Schema and governance.

## Why `agentapis`?

Existing MCP directories list thousands of servers without checking whether the upstream service actually permits AI agent access, what auth/payment rail it requires, or what least-privilege guardrails should wrap it. `agentapis` fills that gap with:

1. **4-Tier Agent Access Classification (`agent_access`):**
   - `official_allowed` — Official MCP server, Agent API key, x402 pay-per-call, or explicitly open public API.
   - `api_only` — Official REST/OAuth API permitted; browser automation/scraping prohibited.
   - `conditional` — Permitted under specific paid plans, review, or strict ToS conditions.
   - `blocked` — Known WAF/CAPTCHA/ToS-blocked surfaces, paired with **compliant alternatives**.
2. **Machine-Readable Single-File Index (`dist/catalog.json`):** Drop into any personal AI assistant, MCP router, or agent harness in one line.
3. **Daily Automated Health-Check CI:** GitHub Actions probes catalog endpoints daily, writes a job summary, and keeps a tracking issue whose state block is compared on the next run — so a new `403` block, a timeout, or a `402 Payment Required` (x402) transition is reported once, when it happens.
4. **Native [`VEST.md`](https://github.com/Sysruna/vestmd) Policy Mapping:** Every entry maps to a recommended least-privilege `VEST.md` policy profile (read-only sandbox vs. HITL-gated write).
5. **Defensible verdicts (`v0.2`):** every verdict cites a first-party `evidence_url`, decays to `unverified_stale` after 90 days without re-verification, and can be disputed by its own provider under a published [72-hour SLA](DISPUTES.md).

## Quickstart

```bash
# Install the validator/CLI (distribution name is scoped; import name is not)
pip install sysruna-agentapis

# Validate all catalog/*.yaml entries against schemas/entry.schema.json
python3 -m agentapis.cli validate

# Query official_allowed APIs that support MCP
python3 -m agentapis.cli query --access official_allowed --mcp

# Find compliant alternatives for blocked surfaces
python3 -m agentapis.cli query --access blocked

# List Korean local, public, and commerce APIs
python3 -m agentapis.cli query --category korea-local

# Rebuild dist/catalog.json
python3 -m agentapis.cli build
```

Until the scoped package is published, run the same commands from a clone — the package metadata already declares the scoped name.

## Documents and machine-readable artifacts

Every artifact below is pinned to tag `v0.2.2`, so a consumer can pin what it read and verify the bytes with `sha256`.

| Artifact | Path in the repo | Pinned raw URL |
| --- | --- | --- |
| Catalog index (data) | `dist/catalog.json` | [`raw/v0.2.2/dist/catalog.json`](https://raw.githubusercontent.com/Sysruna/agentapis/v0.2.2/dist/catalog.json) |
| Entry schema `v0.2` | `schemas/entry.schema.json` | [`raw/v0.2.2/schemas/entry.schema.json`](https://raw.githubusercontent.com/Sysruna/agentapis/v0.2.2/schemas/entry.schema.json) |
| Index envelope schema | `schemas/catalog.index.schema.json` | [`raw/v0.2.2/schemas/catalog.index.schema.json`](https://raw.githubusercontent.com/Sysruna/agentapis/v0.2.2/schemas/catalog.index.schema.json) |
| Shared contracts (5) | `schemas/contracts/` | [`raw/v0.2.2/schemas/contracts/README.md`](https://raw.githubusercontent.com/Sysruna/agentapis/v0.2.2/schemas/contracts/README.md) |
| Contract digest lock | `schemas/contracts/contracts.lock.json` | [`raw/v0.2.2/schemas/contracts/contracts.lock.json`](https://raw.githubusercontent.com/Sysruna/agentapis/v0.2.2/schemas/contracts/contracts.lock.json) |
| Security policy | `SECURITY.md` | [`blob/v0.2.2/SECURITY.md`](https://github.com/Sysruna/agentapis/blob/v0.2.2/SECURITY.md) |
| Audit reflection | `docs/P0_AUDIT_v0.2.0.md` | [`blob/v0.2.2/docs/P0_AUDIT_v0.2.0.md`](https://github.com/Sysruna/agentapis/blob/v0.2.2/docs/P0_AUDIT_v0.2.0.md) |
| Build pipeline | `docs/CATALOG_PIPELINE.md` | [`blob/v0.2.2/docs/CATALOG_PIPELINE.md`](https://github.com/Sysruna/agentapis/blob/v0.2.2/docs/CATALOG_PIPELINE.md) |
| Field reference | `docs/SCHEMA_v0.2.md` | [`blob/v0.2.2/docs/SCHEMA_v0.2.md`](https://github.com/Sysruna/agentapis/blob/v0.2.2/docs/SCHEMA_v0.2.md) |
| Contracts, as consumed here | `docs/CONTRACTS.md` | [`blob/v0.2.2/docs/CONTRACTS.md`](https://github.com/Sysruna/agentapis/blob/v0.2.2/docs/CONTRACTS.md) |
| Governance | `docs/GOVERNANCE.md` | [`blob/v0.2.2/docs/GOVERNANCE.md`](https://github.com/Sysruna/agentapis/blob/v0.2.2/docs/GOVERNANCE.md) |
| Disputes and corrections | `DISPUTES.md` | [`blob/v0.2.2/DISPUTES.md`](https://github.com/Sysruna/agentapis/blob/v0.2.2/DISPUTES.md) |

## Catalog today (108 entries)

| category | entries |
| --- | --- |
| `developer-and-code` | 27 |
| `government` | 19 |
| `payments-and-commerce` | 12 |
| `productivity-and-docs` | 11 |
| `blocked-with-alternatives` | 10 |
| `search-and-web` | 10 |
| `korea-local` | 9 |
| `data-and-weather` | 10 |

`government` holds public-sector APIs from every country (`jurisdiction`: ISO 3166-1 alpha-2, `EU` or `INTL`), with their own advisory healthcheck profile (`gov-public`) so a country-restricted endpoint cannot fail the daily run.

By access tier: 56 `official_allowed`, 28 `api_only`, 11 `conditional`, 12 `blocked` (each with at least one catalogued alternative), 1 `unofficial_html`.
By auth: keyless public endpoints note `auth: none`; MCP-capable entries set `supports_mcp: true`.

### What `v0.2.2` changes

A **closing patch** for the contract and schema surface. No runtime behaviour and no catalog entry changes.

- **Shared contracts `0.2.2`** in `schemas/contracts/`: `identifier`, `schema-pin`, `authzen-decision`, `problem` and `receipt`, byte-identical to the sibling projects and pinned by `contracts.lock.json`. `identifier` gains the `agent`, `owner` and `adapter` kinds (14 in total) and allows a dotted reverse-domain namespace (`com.stripe`), and `receipt` pins `receipt_version: "0.2.2"`.
- **`schemas/entry.schema.json` `$id`** — `urn:x-sysruna:contract:agentapis/entry@0.2` (two-part) becomes `urn:x-sysruna:contract:agentapis/entry@0.2.0`, the three-part SemVer every other artifact URN already used.
- **`x402.amount`** — the pattern is tightened from a decimal string to an integer string (`^[0-9]+$`), so the field is the asset's smallest unit as x402 v2 defines it. Every catalog entry and `dist/catalog.json` still validate.
- **`README.md`** — the ecosystem list states what `vroker` and `syncdok` are, and every version, release and contract reference points at `0.2.2`.

### What `v0.2.1` changes

A **hotfix** release. No runtime behaviour and no catalog entry changes.

- **Shared contracts `0.2.1`** in `schemas/contracts/`: `identifier`, `schema-pin`, `authzen-decision`, `problem` and `receipt`, byte-identical to the sibling projects and pinned by `contracts.lock.json`.
- **`SECURITY.md`** — private vulnerability reporting for catalog data, schemas and workflows.
- The old `identity.schema.json`, `decision.schema.json` and `CONTRACTS.lock.json` are removed rather than kept beside the new files, so a path names exactly one contract version.

### What `v0.2.0` changes

This release is **documentation, JSON Schema and governance only**. There is no new runtime behaviour: the validator, the healthcheck and the builder keep the same commands, and CI gates 1–3 keep the same tests.

- **Scoped distribution name** (`sysruna-agentapis`, `@sysruna/agentapis`) so the project cannot be confused with an unrelated package of the same bare name.
- **Three-way licence** — `CC0-1.0` data, `Apache-2.0` code and schemas, `CC-BY-4.0` prose — with `LICENSES/`, [`.reuse/dep5`](.reuse/dep5) and [`NOTICE`](NOTICE), so every path has a machine-readable licence.
- **Schema `v0.2`** (every member optional, so `v0.1` entries stay valid): `evidence_url`, `verified_at` / `verification_status` (90-day decay), `access_modes[]`, the `x402 v2` payment offer (`amount`, `asset`, CAIP-2 `network`, `PAYMENT-SIGNATURE`), and official MCP metadata (`server.json`, RFC 9728 PRM, transport).
- **Shared contracts `0.2.1`** in `schemas/contracts/`: identifier (`urn:x-sysruna:…` + `sha256`), schema pinning, AuthZEN 1.0 decisions, RFC 9457/6750 errors, and a common receipt envelope — byte-identical to the sibling projects and pinned by digest.
- **Dispute and freshness governance:** `DISPUTES.md` (72-hour first review), a dispute issue form, and the 90-day staleness rule.
- **Governance automation:** a DCO 1.1 workflow and a contract-digest workflow beside the existing three gates.

## Part of the Open AI Agent Stack ([Sysruna](https://github.com/Sysruna))

Use `agentapis` standalone in one command, or pair it with the Sysruna stack (machine summary: [`llms.txt`](./llms.txt)):

- **[`ufq-id`](https://github.com/Sysruna/ufq-id)** — Post-quantum ephemeral agent identity (`ML-KEM-768` TOFU + `BLAKE3` ratchet + Redis Lua CAS)
- **[`rolemd`](https://github.com/Sysruna/rolemd)** — Portable `ROLE.md` job profiles, monotonic safety merge & `SKILL.md` / `AGENTS.md` compiler
- **[`vestmd`](https://github.com/Sysruna/vestmd)** — `VEST.md` JIT least-privilege delegation, AuthZEN 1.0 & confused-deputy parameter guards
- **[`agentapis`](https://github.com/Sysruna/agentapis)** — Machine-readable catalog of agent-allowed APIs, MCP servers & x402 endpoints
- **[`syncdok`](https://github.com/Sysruna/syncdok)** — ToS-safe multi-agent docking hub uniting CLI agents, BYOK APIs & local models for one owner
- **[`fromfive`](https://github.com/Sysruna/fromfive)** — Standalone personal AI staff & zero-token 5-minute pulse watcher with hard cost circuit breakers
- **[`vroker`](https://github.com/Sysruna/vroker)** — Open `VROKER.md` protocol for agent sourcing, barter credits & deterministic milestone escrow

## License

- **Repository license:** Apache-2.0 — [`LICENSE`](./LICENSE), [`LICENSES/Apache-2.0.txt`](./LICENSES/Apache-2.0.txt)
- **Catalog data** (`catalog/`, `dist/catalog.json`): **CC0-1.0** — [`LICENSES/CC0-1.0.txt`](./LICENSES/CC0-1.0.txt)
- **Documentation** (`docs/`, root Markdown): **CC-BY-4.0** — [`LICENSES/CC-BY-4.0.txt`](./LICENSES/CC-BY-4.0.txt)
- **Validation CLI, schemas, workflows** (`agentapis/`, `schemas/`, `.github/`): **Apache-2.0**
- Per-path mapping: [`.reuse/dep5`](.reuse/dep5) (REUSE specification) and [`NOTICE`](NOTICE).

## Status of the catalog data

Catalog entries are dated observations of public, first-party sources, published **`as-is`**: not legal advice, not a warranty, and not a statement about a company beyond the one surface recorded. A provider can dispute a verdict under [`DISPUTES.md`](DISPUTES.md) and gets a first review within 72 hours. Nothing here describes how to bypass a block; a blocked surface is recorded with a compliant alternative.

<!-- sysruna-ecosystem-v022 -->
## Sysruna Agent-Native Control Plane (31 Modular Repositories)

Every module in the **[Sysruna](https://github.com/Sysruna)** ecosystem is **100% standalone**, vendor-neutral, licensed under **Apache-2.0**, and shares **byte-pinned `v0.2.2` Draft 2020-12 JSON Schema contracts**, **RFC 9457 Problem Details**, and **stateless MCP `2026-07-28`**. Compose any subset independently or orchestrate **29 registered downstream services** behind [`Sysruna/ereon`](https://github.com/Sysruna/ereon) (`factscan` incubates Stage-1 inside `siftdex`).

- **Identity & Secrets**: [`ufq-id`](https://github.com/Sysruna/ufq-id) · [`safedok`](https://github.com/Sysruna/safedok) · [`sigpass`](https://github.com/Sysruna/sigpass)
- **Governance, Evaluation, Grants & Discovery**: [`rolemd`](https://github.com/Sysruna/rolemd) · [`vestmd`](https://github.com/Sysruna/vestmd) · [`agentapis`](https://github.com/Sysruna/agentapis) · [`toolskim`](https://github.com/Sysruna/toolskim) · [`gorigate`](https://github.com/Sysruna/gorigate) · [`spanproof`](https://github.com/Sysruna/spanproof) · [`seednow`](https://github.com/Sysruna/seednow) · [`factscan`](https://github.com/Sysruna/factscan)
- **Memory, Kinship & Routing**: [`memseal`](https://github.com/Sysruna/memseal) · [`wayve`](https://github.com/Sysruna/wayve) · [`fromfive`](https://github.com/Sysruna/fromfive) · [`folkdex`](https://github.com/Sysruna/folkdex)
- **Execution, Browser, Voice, KVM, Spatial & Alerts**: [`kaged`](https://github.com/Sysruna/kaged) · [`leowser`](https://github.com/Sysruna/leowser) · [`clearsip`](https://github.com/Sysruna/clearsip) · [`knokup`](https://github.com/Sysruna/knokup) · [`brefin`](https://github.com/Sysruna/brefin) · [`cellvane`](https://github.com/Sysruna/cellvane) · [`siftdex`](https://github.com/Sysruna/siftdex) · [`keyhelm`](https://github.com/Sysruna/keyhelm) · [`tiltmo`](https://github.com/Sysruna/tiltmo)
- **Orchestration, Stage, Intents, Intake & Settlement**: [`ereon`](https://github.com/Sysruna/ereon) · [`syncdok`](https://github.com/Sysruna/syncdok) · [`relaypad`](https://github.com/Sysruna/relaypad) · [`vroker`](https://github.com/Sysruna/vroker) · [`mimeroom`](https://github.com/Sysruna/mimeroom) · [`podtap`](https://github.com/Sysruna/podtap) · [`askbay`](https://github.com/Sysruna/askbay)

Indexes: [Portal (`www.sysruna.com/oss`)](https://www.sysruna.com/oss) · [Org Profile](https://github.com/Sysruna) · [OSS Benchmarks](https://github.com/Sysruna/.github/blob/main/docs/OSS_BENCHMARKS.md) · [`llms.txt`](https://www.sysruna.com/llms.txt) · [`llms-full.txt`](https://www.sysruna.com/llms-full.txt)
<!-- /sysruna-ecosystem-v022 -->

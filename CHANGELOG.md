# Changelog

## [Unreleased]

### Added

- `catalog/government.yaml` (`category: government`) — 19 government/public-sector APIs from every country (18 `KR`, 1 `US`), each with `jurisdiction` and `healthcheck_profile: gov-public`. The new `jurisdiction` filter is available on `agentapis query --jurisdiction`.
- `healthcheck_profile` probe policies (`standard`, `gov-public`): retries with backoff, 20 s timeout for government endpoints, and advisory-only reporting for `gov-public`.

### Changed

- `.github/workflows/healthcheck.yml` and `agentapis/healthreport.py` — the tracking-issue state is rewritten on every run (no frozen baseline), failures need 3 consecutive runs across one alert comment, recoveries post a comment and clear the label, and `api.github.com` probes use the workflow `GITHUB_TOKEN`.
- `agentapis/healthcheck.py` — contact-bearing User-Agent (`space@sysruna.com`) so SEC EDGAR answers 200; probe results carry `profile`, `attempts` and `duration_ms`.

## [0.2.2-ecosystem] - 2026-12-22
- Synchronized `README.md` with the 18-module `Sysruna` Agent-Native Control Plane (`toolskim`, `memseal`, `sigpass`, `clearsip`).


All notable changes to `agentapis` are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) for the catalog index and the shared contracts.

## [v0.2.2] — 2026-12-15

Closing patch for the shared contracts and the entry schema. **No runtime behaviour, catalog data or `dist/catalog.json` change:** the validator, builder and leak check keep the same commands, and the catalog stays at 92 entries.

### Changed

- `schemas/contracts/` — replaced with the upstream `0.2.2` set (`identifier`, `schema-pin`, `authzen-decision`, `problem`, `receipt`) and the single `contracts.lock.json`, byte-identical to the sibling repositories. `identifier.schema.json` adds the `agent`, `owner` and `adapter` kinds (14 in total) and a dotted reverse-domain namespace; `receipt.schema.json` pins `receipt_version: "0.2.2"`.
- `schemas/entry.schema.json` — `$id` corrected from `urn:x-sysruna:contract:agentapis/entry@0.2` to `urn:x-sysruna:contract:agentapis/entry@0.2.0`, the three-part SemVer every other artifact URN already used; `x402.amount` tightened from a decimal string to an integer string (`^[0-9]+$`), the asset's smallest unit as x402 v2 defines it.
- `README.md` — the ecosystem list now states what `vroker` (open sourcing, barter and escrow protocol) and `syncdok` (ToS-safe agent docking hub for one owner) are; release, version and contract references point at `0.2.2`.
- `docs/SCHEMA_v0.2.md`, `CONTRIBUTING.md`, `docs/CONTRACTS.md`, `docs/GOVERNANCE.md`, `schemas/contracts/README.md`, `pyproject.toml` — `x402.amount` described as an integer string, the contract set and the distribution at `0.2.2`, and pinned raw URLs at `v0.2.2`.

### Notes

- No catalog entry carries an `x402` block, so the narrowed pattern changes no entry: `python3 -m agentapis.cli validate` and `build` pass and reproduce `dist/catalog.json`.

## [v0.2.1] — 2026-12-15

Hotfix release. **No runtime behaviour, catalog data or `dist/catalog.json` change:** the validator, builder and healthcheck keep the same commands, and the catalog stays at 92 entries.

### Added

- `SECURITY.md` — private vulnerability reporting for the catalog, the schemas and the workflows: what is in scope, what is a dispute instead (see [`DISPUTES.md`](DISPUTES.md)), the 72-hour acknowledgement / 7-day assessment commitment, coordinated disclosure, and a safe-harbour statement for research on this repository.

### Changed

- `schemas/contracts/` — replaced with the upstream `0.2.1` set (`identifier`, `schema-pin`, `authzen-decision`, `problem`, `receipt`) and the single `contracts.lock.json`, byte-identical to the sibling repositories. `identity.schema.json`, `decision.schema.json` and `CONTRACTS.lock.json` are removed rather than kept beside the new files.
- `.github/workflows/contracts.yml` — validates exactly the locked contract set (file names, `$id` per file, Draft 2020-12), verifies `sha256` and byte length of every locked file, and fails on a contract file the lock does not list.
- `README.md`, `docs/CONTRACTS.md` — the five-contract mapping, the new lock path, `fromfive` and `vroker` in the ecosystem list, and `v0.2.1` pinned raw URLs.
- `docs/GOVERNANCE.md`, `CONTRIBUTING.md` — shared-contract section and lock path updated; `SECURITY.md` added to the reporting routes.

## [v0.2.0] — 2026-12-15

Documentation, JSON Schema and governance release. **No runtime behaviour is added or changed:** the validator, builder and healthcheck keep the same commands, and CI gates 1–3 keep the same tests. Catalog data is unchanged at 92 entries.

### Added

- `docs/P0_AUDIT_v0.2.0.md` — the P0 architecture audit reflected in public form: scoped package naming, three-way licence, three-layer pipeline, `x402 v2`, MCP `server.json` / RFC 9728 PRM / `access_modes[]`, `as-is` disclaimer, mandatory evidence URL, 90-day freshness decay, 72-hour dispute SLA, shared contracts.
- `docs/CATALOG_PIPELINE.md` — the three layers (source, gates, generated index), the `dist/` provenance rule, freshness transitions, and the fixed `access_modes[]` → loader-tier mapping.
- `docs/SCHEMA_v0.2.md` — field-by-field reference for the new optional entry members.
- `docs/CONTRACTS.md` — how the four shared contracts land on registry data.
- `docs/GOVERNANCE.md` — licence map, DCO, change control, supply chain and release gate, topics/raw-URL index alignment, contract process.
- `DISPUTES.md` — `as-is` disclaimer, how to dispute a verdict, the 24-hour acknowledgement and 72-hour first-review service level, possible outcomes, escalation.
- `.github/ISSUE_TEMPLATE/status-dispute.yml` — the dispute issue form.
- `schemas/entry.schema.json` v0.2 members, all optional: `schema_version`, `evidence_url`, `verified_at`, `verification_status`, `access_modes[]`, `x402` (v2 payment offer), `mcp` (`server_json_url`, `registry_name`, `prm_url`, `transport`).
- `schemas/catalog.index.schema.json` — envelope contract for `dist/catalog.json`, including the optional v2 members `generated_at`, `generator`, `schema_url`, `digest`.
- `schemas/contracts/` — the four lightweight shared contracts (identity, decision, problem, receipt), their README, and `CONTRACTS.lock.json` with a sha256 per file and a pinned raw URL at `v0.2.0`.
- `LICENSES/` — Apache-2.0, CC0-1.0 and CC-BY-4.0 licence texts; `.reuse/dep5` — per-path REUSE mapping; `NOTICE` — licence map plus upstream standard attributions.
- `.github/workflows/dco.yml` — DCO 1.1 sign-off check on every commit of a pull request and on a push to `main`.
- `.github/workflows/contracts.yml` — Draft 2020-12 validation of every contract schema and verification of the digest lock.

### Changed

- `pyproject.toml` — distribution name is now `sysruna-agentapis` (import name `agentapis` and console script unchanged), so the package cannot be confused with the unrelated bare-name package.
- `README.md` — install name, pinned raw-URL index of every artifact, `v0.2.0` change summary, three-way licence, data-status and dispute section.
- `CONTRIBUTING.md` — licence table, DCO author matching, `v0.2` review rules (evidence, freshness, routes, payments), contract-change process.

### Notes

- The new entry members are optional and no existing entry uses them yet; adopting them is a data change with its own review and its own `dist/catalog.json` bytes.
- Runtime work not in this release: `access_modes[]` lookups, automated staleness, receipt emission, problem-detail responses, the npm package, and CI enforcement of the `dist/` provenance rule.

## [2026-12-15] Licence adoption (untagged)

### Changed

- `LICENSE` replaced with the canonical Apache License 2.0 text; the catalog data notice moved to `LICENSE-DATA` (CC0-1.0) and is linked from the README.

## [v0.2.0-alpha] — 2026-12-14

### Added

- `korea-local` category (20 entries: public data portal, Kakao Local, Naver Open API, TourAPI, law open API, road-name addresses, KOBIS, Seoul open data, DART, KOSIS, ECOS and more).
- `agentapis.healthreport` — turns a probe report into a job summary and a change report against the previous run's state held in the tracking issue.
- Maintenance set: `CODEOWNERS`, pull-request template with AI disclosure, two issue forms, and a healthcheck workflow that opens or updates a tracking issue on change.

### Changed

- 79 proposed entries merged into 62 catalog entries by consolidating duplicates (Kakao Local, data.go.kr, Naver search, TourAPI KorService1/2, AirKorea, Naver Cloud geocoding, juso address API, Coupang, Fiverr).
- HTTPS re-check: `law.go.kr` serves its DRF API over HTTPS; the Seoul open API host could not be reached on 80/443 on 2026-12-15, so its entry documents the plain-HTTP endpoint and marks HTTPS unverified.

## [v0.1.0-alpha] — 2026-12-14

### Added

- Initial catalog: 4-tier `agent_access`, `VEST.md` policy mapping, single-file `dist/catalog.json` index, three CI gates, and a daily healthcheck workflow.

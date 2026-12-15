# Changelog

All notable changes to `agentapis` are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) for the catalog index and the shared contracts.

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

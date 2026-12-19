# Sysruna lightweight shared contracts (v0.2.2)

Five zero-dependency contracts that every repository of the open agent stack publishes in the same form, at the same path, with byte-identical content:

| # | Contract | File | Answers |
| --- | --- | --- | --- |
| 1 | Artifact identifier | [`identifier.schema.json`](./identifier.schema.json) | Which exact artifact is this, and which bytes? |
| 2 | Schema pin | [`schema-pin.schema.json`](./schema-pin.schema.json) | Which schema version, URN and digest does a consumer verify against? |
| 3 | Authorization decision | [`authzen-decision.schema.json`](./authzen-decision.schema.json) | May this action proceed, and why? |
| 4 | Transport error | [`problem.schema.json`](./problem.schema.json) | What failed on the wire, and may it be retried? |
| 5 | Receipt envelope | [`receipt.schema.json`](./receipt.schema.json) | What happened, by which version, against which inputs? |

Every schema is JSON Schema Draft 2020-12 and carries its own `$id` under `https://schemas.sysruna.com/contracts/0.2.2/`. The five files, and [`contracts.lock.json`](./contracts.lock.json), are copied **byte for byte** from the single upstream set: no repository edits them locally.

## Why documents instead of an SDK

The stack is **standalone-first**. `rolemd`, `agentapis`, `vestmd`, `syncdok`, `fromfive` and the personal-agent runtime must each stay installable and testable on their own, with no shared runtime package that can drag a dependency, a version conflict or a supply-chain risk into all of them. So the shared surface is: a Markdown document, a JSON Schema, and a digest. A consumer that can read JSON can honour all five contracts.

Consequences that are part of the contract:

- No shared library is required, recommended or implied.
- A contract is published at a **pinned raw URL** and never edited in place: a change means a new file version plus a new digest, so a consumer can always re-read what it originally pinned.
- The schemas are normative for *shape*. Semantics that a schema cannot express (for example "a refusal is HTTP 200") are stated in the field descriptions and repeated in [`docs/CONTRACTS.md`](../../docs/CONTRACTS.md).

## Versioning

- JSON Schema Dialect: **Draft 2020-12** (`"$schema": "https://json-schema.org/draft/2020-12/schema"`).
- The contract set is versioned once in [`contracts.lock.json`](./contracts.lock.json): `lock_version` and `contract_version` are `0.2.2`, and every `$id` is `https://schemas.sysruna.com/contracts/0.2.2/<file>`.
- Additive changes bump MINOR; a removed member, a narrowed enum or a changed pattern bumps MAJOR. This repository publishes `0.2.2`.
- The artifact URN carries a **semver** (`urn:x-sysruna:<kind>:<namespace>/<name>@<semver>`), the contract set carries its own version: they are deliberately separate, because one artifact can be re-issued without the contract changing.

## Identifier

```
urn:x-sysruna:<kind>:<namespace>/<name>@<semver>
        kind = contract | schema | policy | tool | receipt | event | role | overlay | api | catalog | task
             | agent | owner | adapter
```

`digest` is `sha256:<64 lower-case hex>` over the exact artifact bytes (UTF-8, no BOM, no line-ending conversion). A consumer compares the digest *before* parsing, and refuses on mismatch when `enforcement` is `required_if_present` or `fail_closed`.

## The HTTP rules that a schema cannot state

| Situation | Response | Body |
| --- | --- | --- |
| Policy evaluation, allowed | `200 OK` | `{"decision": true, ...}` |
| Policy evaluation, refused | `200 OK` (**not** 403) | `{"decision": false, "context": {...}}` |
| Malformed request, auth failure, timeout, internal fault | matching 4xx/5xx | `application/problem+json` per RFC 9457 |
| `401` | `401` | problem body **and** `WWW-Authenticate: Bearer realm="<service>", error="invalid_token"` per RFC 6750 |

A caller therefore never has to guess whether "no" came from policy or from a broken connection: policy says `200` + `decision: false`, the wire says `4xx/5xx` + problem.

## Integrity of this directory

[`contracts.lock.json`](./contracts.lock.json) pins, for every file in this directory, its `sha256`, its exact `bytes`, and the `$id` the schema must declare. CI (`.github/workflows/contracts.yml`) recomputes the digests on every push, fails when a file changes without the lock being updated, and fails when a contract file exists that the lock does not list. The same five files are byte-identical in every repository of the stack, so the same digest appears in each repository's lock.

The lock also records two **wire schemas** — `schemas/pulse.schema.json` (SyncDok `GET /v2/pulse`, v2.0) and `schemas/claim.schema.json` (SyncDok `POST /v2/claim` lease, v2.0). They are shared by `syncdok` and `fromfive`, not published by this repository, and the lock lists them so a consumer can see the full cross-project surface in one place.

## Verification without this repository

```bash
curl -fsSL "https://raw.githubusercontent.com/Sysruna/agentapis/v0.2.2/schemas/contracts/identifier.schema.json" \
  | python3 -c 'import hashlib,sys; print("sha256:"+hashlib.sha256(sys.stdin.buffer.read()).hexdigest())'
```

Compare that line with `contracts.lock.json`. If it differs, the artifact is not the one you pinned: stop, do not parse, report.

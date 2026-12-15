# Sysruna lightweight shared contracts (v1.0)

Four zero-dependency contracts that every repository of the open agent stack publishes in the same form, at the same path, with byte-identical content:

| # | Contract | File | `$id` | Answers |
| --- | --- | --- | --- | --- |
| 1 | Identity & integrity | [`identity.schema.json`](./identity.schema.json) | `urn:x-sysruna:contract:sysruna/identity@1.0` | Which exact artifact is this, and which bytes? |
| 2 | Authorization decision | [`decision.schema.json`](./decision.schema.json) | `urn:x-sysruna:contract:sysruna/decision@1.0` | May this action proceed, and why? |
| 3 | Transport error | [`problem.schema.json`](./problem.schema.json) | `urn:x-sysruna:contract:sysruna/problem@1.0` | What failed on the wire, and may it be retried? |
| 4 | Receipt envelope | [`receipt.schema.json`](./receipt.schema.json) | `urn:x-sysruna:contract:sysruna/receipt@1.0` | What happened, by which version, against which inputs? |

## Why documents instead of an SDK

The stack is **standalone-first**. `rolemd`, `agentapis`, `vestmd`, `syncdok` and the personal-agent runtime must each stay installable and testable on their own, with no shared runtime package that can drag a dependency, a version conflict or a supply-chain risk into all of them. So the shared surface is: a Markdown document, a JSON Schema, and a digest. A consumer that can read JSON can honour all four contracts.

Consequences that are part of the contract:

- No shared library is required, recommended or implied.
- A contract is published at a **pinned raw URL** and never edited in place: a change means a new file version plus a new digest, so a consumer can always re-read what it originally pinned.
- The schemas are normative for *shape*. Semantics that a schema cannot express (for example "a refusal is HTTP 200") are stated in the field descriptions and repeated in [`docs/CONTRACTS.md`](../../docs/CONTRACTS.md).

## Versioning

- JSON Schema Dialect: **Draft 2020-12** (`"$schema": "https://json-schema.org/draft/2020-12/schema"`).
- Each schema and each instance carries `schema_version: "MAJOR.MINOR"`. Additive changes bump MINOR; a removed member, a narrowed enum or a changed pattern bumps MAJOR. This repository publishes `1.0`.
- The artifact URN carries a **semver**, the schema carries a **MAJOR.MINOR**: they are deliberately separate, because one artifact can be re-issued without the contract changing.

## Identifier

```
urn:x-sysruna:<kind>:<namespace>/<name>@<semver>
        kind = contract | role | policy | api | profile | bundle | receipt
```

`digest` is `sha256:<64 lower-case hex>` over the exact artifact bytes (UTF-8, no BOM, no line-ending conversion). A consumer compares the digest *before* parsing, and refuses on mismatch when `enforcement` is `required`.

## The HTTP rules that a schema cannot state

| Situation | Response | Body |
| --- | --- | --- |
| Policy evaluation, allowed | `200 OK` | `{"decision": true, ...}` |
| Policy evaluation, refused | `200 OK` (**not** 403) | `{"decision": false, "context": {...}}` |
| Malformed request, auth failure, timeout, internal fault | matching 4xx/5xx | `application/problem+json` per RFC 9457 |
| `401` | `401` | problem body **and** `WWW-Authenticate: Bearer realm="<service>", error="invalid_token"` per RFC 6750 |

A caller therefore never has to guess whether "no" came from policy or from a broken connection: policy says `200` + `decision: false`, the wire says `4xx/5xx` + problem.

## Integrity of this directory

[`CONTRACTS.lock.json`](./CONTRACTS.lock.json) pins the sha256 of each file in this directory together with its pinned raw URL at tag `v0.2.0`. CI (`.github/workflows/contracts.yml`) recomputes the digests on every push and fails when a file changes without the lock being updated. The same four files are byte-identical in every repository of the stack, so the same digest appears in each repository's lock.

## Verification without this repository

```bash
curl -fsSL "https://raw.githubusercontent.com/wgd85/agentapis/v0.2.0/schemas/contracts/identity.schema.json" \
  | python3 -c 'import hashlib,sys; print("sha256:"+hashlib.sha256(sys.stdin.buffer.read()).hexdigest())'
```

Compare that line with `CONTRACTS.lock.json`. If it differs, the artifact is not the one you pinned: stop, do not parse, report.

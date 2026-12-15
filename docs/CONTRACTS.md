# Shared contracts as consumed by `agentapis`

This repository publishes the four lightweight contracts of the open agent stack in [`schemas/contracts/`](../schemas/contracts/), byte-identical to `rolemd`, `vestmd`, `syncdok` and the personal-agent runtime, and explains here how each one lands on registry data. The normative schemas live in that directory; this page only records the mapping.

Status legend: **published** = the document and schema are in this repository at `v0.2.0`; **runtime** = a code path that enforces it, owned by the runtime workstream (not part of the `v0.2.0` documentation release).

## 1. Identity & integrity — `identity.schema.json`

| Where it is used | Example | Status |
| --- | --- | --- |
| Pinning one catalog entry as an artifact | `urn:x-sysruna:api:agentapis/naver-open-api@0.2.0` + `sha256:<64 hex>` of the entry's canonical JSON | published |
| Pinning the compiled index (`dist/catalog.json`) | `urn:x-sysruna:bundle:agentapis/catalog@0.2.0` + digest of the file | published |
| `optional_bindings[]` handed to a policy engine | the same pair, with `enforcement: required \| advisory` | published |

Rules that follow from the contract:

- An entry `id` is stable forever; renaming an entry means deprecating the old `id`, never reusing it, so a pinned URN keeps resolving to the same subject.
- The digest is over the exact entry bytes as published. Rebuilding `dist/catalog.json` with the same entries therefore yields the same digest; a formatting change is a digest change and is treated as a new release.
- `enforcement: required` means the consumer must refuse to act on a digest mismatch. The registry itself performs no enforcement: it supplies the pair.

## 2. Authorization decision — `decision.schema.json`

The registry is a read-mostly data source, so its own server surface uses this contract in exactly one place: an agent whose API key is scoped read-only **reading** is allowed; a write proposal (a new entry, a block change) is a *policy refusal*, not a permission error. Publishing an entry through CI passes; publishing it by editing `dist/` is refused by policy.

```
HTTP 200 OK
{"decision": false, "context": {"reason": "generated_artifact_is_not_a_source", "advice": "edit catalog/*.yaml and rebuild"}}
```

Consumers of the registry also use this contract when they decide whether an entry may be called at all: `agent_access: blocked` maps to `decision: false`, `official_allowed` / `api_only` / `conditional` map to `decision: true` with the entry's `recommended_vest_policy` as advice. Status: published (mapping), runtime (emission).

## 3. Transport error — `problem.schema.json`

Every non-policy failure of the registry's read API is a `application/problem+json` body:

```json
{
  "type": "https://agentapis.org/problems/catalog-unavailable",
  "title": "Catalog index unavailable",
  "status": 503,
  "detail": "dist/catalog.json was not readable at request time.",
  "retryable": true,
  "trace_id": "0f8c2f4e"
}
```

- `retryable: true` is reserved for faults that a repeated identical request can pass (timeouts, upstream 5xx, cold-start).
- `retryable: false` accompanies a rejected payload, so a client stops retrying and fixes the request.
- A `401` carries both the problem body and `WWW-Authenticate: Bearer realm="agentapis", error="invalid_token"` (RFC 6750). The challenge never echoes the presented credential.

Status: published.

## 4. Receipt envelope — `receipt.schema.json`

Two registry events emit a receipt when the consumer asks for one:

| Event | `event.type` | `bindings[]` |
| --- | --- | --- |
| Daily healthcheck run that changed an entry's `verification_status` | `execution` | the catalog bundle URN+digest, plus the schema URN+digest |
| A CI release that published a new index | `release` | the new index digest and the previous index digest |

A receipt is a claim, not a proof: this repository does not sign receipts, and a consumer that needs proof must pin the index digest itself. Status: published (shape), runtime (emission).

## Reporting a gap

If a consumer needs a field that these four contracts cannot express, open an issue using the *Change or dispute a catalog entry* form and describe the consumer, the field and the failure it prevents. Contract changes are negotiated with the sibling repositories in the same release window; a contract is never edited in place under a published digest.

# Governance

This page is the project's operating contract with its contributors, consumers and the services it describes. If a rule here is inconvenient, change the rule in a pull request; do not make an exception in a commit.

## 1. Licence map

| Path | Licence | SPDX |
| --- | --- | --- |
| `catalog/**`, `dist/**` | Creative Commons Zero 1.0 | `CC0-1.0` |
| `agentapis/**`, `schemas/**`, `tests/**`, `.github/**` | Apache License 2.0 | `Apache-2.0` |
| `docs/**`, root Markdown (`README.md`, `CONTRIBUTING.md`, `DISPUTES.md`, `NOTICE`) | Creative Commons Attribution 4.0 | `CC-BY-4.0` |

- Licence texts live in [`LICENSES/`](../LICENSES/) under their SPDX file names; the machine-readable mapping for paths without per-file headers is [`.reuse/dep5`](../.reuse/dep5), which follows the REUSE specification. New source files carry `SPDX-License-Identifier` on line 1.
- The reason for three licences: data must be ingestible by any agent with zero friction (`CC0-1.0`), tooling needs an explicit patent grant (`Apache-2.0`), and prose should be quotable with attribution (`CC-BY-4.0`). One licence for all three would be wrong for two of them.
- A licence change is a MAJOR governance event: it moves data and code separately, is announced in the release notes, and never restricts an already published digest retroactively.
- [`NOTICE`](../NOTICE) restates the map for humans and carries the upstream attributions (JSON Schema, RFC 9457/6750, OpenID AuthZEN, x402, the Model Context Protocol and its registry).

## 2. Contributor sign-off (DCO 1.1)

- Every commit carries `Signed-off-by: Name <email>` for the person who wrote it, produced by `git commit -s`.
- [`.github/workflows/dco.yml`](../.github/workflows/dco.yml) checks every commit of a pull request and the head commit of a push to `main`, and fails the check when the trailer is missing or malformed. There is no separate CLA: the DCO is the whole agreement.
- A commit whose author and signer differ is refused, because the sign-off is a statement by the author, not by whoever last touched the branch.
- An AI-assisted commit is allowed; the pull request template records the assistance and attests that a human verified every taxonomy, statute, URL and verdict.

## 3. Change control on the catalog

- `catalog/*.yaml` is the only editable data layer; `dist/catalog.json` is generated. A hand-edited index is refused.
- A verdict (`agent_access`, `access_modes[]`, a `blocked` entry) requires `evidence_url` pointing at a first-party source. Review refuses a verdict supported only by a third-party summary.
- A dispute from a service provider is handled under [`DISPUTES.md`](../DISPUTES.md), not by an out-of-band edit.
- An entry is deprecated, never deleted: the `id` stays, the verdict changes, the date is noted. Deleting an entry would break a pinned URN and an existing `alternatives[]` reference.

## 4. Supply chain and release

- **No long-lived publish token.** Publishing to npm/PyPI uses OIDC trusted publishing with a short-lived workload identity; a stored `NPM_TOKEN` or `PYPI_TOKEN` is not created. This release publishes no package, so the setting is documented for the runtime workstream.
- **Manual release gate.** A release is a reviewed commit on `main`, a green CI run, then an **annotated** tag and a GitHub Release written by a human. Tags are signed by the maintainer account (`wgd85 <wgd85@users.noreply.github.com>`), carry the release notes in the tag message, and are created only after the three CI gates and the DCO check pass on that exact commit.
- **Immutable releases.** A published tag is never moved or force-pushed. A mistake is corrected by a new patch tag.
- **Workflow permissions.** Read-only by default (`permissions: contents: read`); only the healthcheck workflow requests `issues: write`, because it records its state in a tracking issue.
- **Secrets.** Nothing in this repository is a credential. The leak check refuses credential-shaped strings, private hosts and private address ranges in `catalog/` and `dist/`; the same rules apply to `docs/`.

## 5. Index alignment (topics and raw URLs)

A consumer finds the project through three indexes, and they must agree:

1. **GitHub topics** — the repository's topics describe exactly what the README says the project is: `agent-directory`, `ai-agents`, `agent-apis`, `mcp`, `model-context-protocol`, `x402`, `json-schema`, `open-source`, `public-apis`.
2. **README index** — the README lists the same capabilities in the same order, and links each machine-readable artifact at a **pinned raw URL** (`https://raw.githubusercontent.com/Sysruna/agentapis/v0.2.2/...`) so a consumer can pin what it read.
3. **Machine index** — `dist/catalog.json` (`schema_version: agentapis/v1`) carries the data, and `schemas/entry.schema.json` carries its shape.

When a topic changes, the README section changes in the same pull request; a topic that the README does not describe is removed rather than left as decoration.

## 6. Contracts with the sibling projects

- `schemas/contracts/` publishes the five lightweight contracts (identifier, schema-pin, AuthZEN decision, problem, receipt). The files are **byte-identical** across `agentapis`, `rolemd`, `vestmd`, `syncdok`, `fromfive` and the personal-agent runtime, and each repository pins them by digest in `schemas/contracts/contracts.lock.json`.
- Changing a contract means a new file version plus a new digest, announced in the release notes of every sibling repository in the same window. An in-place edit under a published digest breaks every consumer that pinned it.
- No shared runtime dependency is introduced between the projects: contracts are documents and schemas, not an SDK.

## 7. Conduct and scope

- Reviews discuss the artifact, not the person. A disagreement about a verdict is settled by the cited primary source.
- The project does not publish instructions for bypassing a block, authenticating with stolen credentials, or evading a rate limit. A blocked surface is recorded with a compliant alternative.
- Nothing in the catalog is legal advice. The verdicts are dated observations offered `as-is`.

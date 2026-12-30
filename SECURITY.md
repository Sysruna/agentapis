# Security Policy

[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/Sysruna/agentapis/badge)](https://securityscorecards.dev/viewer/?uri=github.com/Sysruna/agentapis)

## What this repository is responsible for

`agentapis` publishes dated, first-party observations about public APIs, MCP servers and x402 services, plus the schemas and workflows that keep that catalog consistent. A security report here is about **our** artifact, not about a service we describe.

**In scope**

- A catalog entry that would lead an agent into an unsafe act: a `blocked` surface given a route around the block, a credential or personal data pasted into an entry, an `alternatives` link that points somewhere unrelated or malicious.
- A private host, private address range or credential-shaped string that slipped past the leak check into `catalog/` or `dist/`.
- A schema or validator flaw that lets a malformed entry pass, or a workflow with more permission than it needs (`permissions: contents: read` is the default and should stay that way).
- A supply-chain issue in the build, the healthcheck or the issue templates.

**Out of scope**

- A service that blocks agents, or a verdict a provider disagrees with: that is a **dispute**, not a vulnerability — use [DISPUTES.md](DISPUTES.md) and the *Change or dispute a catalog entry* issue form.
- A vulnerability in a third-party service listed in the catalog. Report it to that service; we only record whether it permits agent access.
- A request for a way around a WAF, CAPTCHA, rate limit or terms-of-service block. The project does not publish those, and a report asking for one is closed.

## How to report

Use **GitHub Security Advisories → Report a vulnerability** (private vulnerability reporting) on this repository. Do not open a public issue for a security report, and do not include a live credential in any report — a description of where it is and what it looks like is enough; rotate it first if it is yours.

Please include:

1. the affected path or URL and the commit you read;
2. what an agent or a consumer would do wrongly because of it;
3. the smallest reproduction you have (the entry `id`, the schema member, the workflow step);
4. whether the issue is already public anywhere.

## What happens next

| Step | Commitment |
| --- | --- |
| Acknowledgement | within **72 hours** |
| Assessment and severity | within **7 days**, with the fix or a mitigation plan |
| Fix | in a patch release; a catalog data fix ships as a new `dist/catalog.json` digest, a schema or workflow fix as a normal reviewed commit |
| Disclosure | coordinated with the reporter; the advisory is published once a fixed release exists, and the reporter is credited unless they ask not to be |

A report that turns out to be a dispute or a documentation question is answered with a pointer to the right channel rather than left open.

## Safe harbour

Good-faith research on this repository — reading the catalog, running the validator, testing a workflow in a fork — is welcome. The project will not pursue or support action against a researcher who reports in good faith under this policy. Research against a **third-party service** is not covered by this policy and must follow that service's own terms.

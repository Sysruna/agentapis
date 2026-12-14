## Summary

<!-- What does this PR add or change: entries, category, tooling, CI? One concern per PR. -->

## Checklist

- [ ] All commits are signed off for DCO (`git commit -s` / `Signed-off-by:`)
- [ ] `python3 -m agentapis.cli validate` passes with zero errors
- [ ] `python3 -m agentapis.cli build` was run and `dist/catalog.json` is committed
- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] Every `docs_url` is `https://` and no private host, internal address, key, or personal data is included
- [ ] Every `blocked` entry has at least one `alternatives` id that exists in the catalog
- [ ] `healthcheck_url` is set only where an unauthenticated GET answers 2xx/3xx, otherwise `null`

## AI Disclosure & Human Verification Attestation

- [ ] AI tools were used to draft this PR (leave unchecked if fully human-written)
- [ ] **Human Verification Attestation**: I checked the service's current published policy, authentication method, and quota against the `notes` in this PR, on the date recorded there.

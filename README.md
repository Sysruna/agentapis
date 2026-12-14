# agentapis

**The open, machine-readable registry of APIs, MCP servers, and x402 services that are allowed — or blocked — for AI agents.**

Think of `agentapis` as **`public-apis` for the AI Agent era**. Instead of guessing which services welcome AI agents and which ones hit you with Cloudflare blocks, CAPTCHAs, or ToS bans, `agentapis` provides a community-maintained, schema-validated, daily health-checked catalog that both humans and AI agents can query in one line.

## Why `agentapis`?
Existing MCP directories list thousands of servers without checking whether the upstream service actually permits AI agent access, what auth/payment rail it requires, or what least-privilege guardrails should wrap it. `agentapis` fills that gap with:

1. **4-Tier Agent Access Classification (`agent_access`):**
   - `official_allowed` — Official MCP server, Agent API key, x402 pay-per-call, or explicitly open public API.
   - `api_only` — Official REST/OAuth API permitted; browser automation/scraping prohibited.
   - `conditional` — Permitted under specific paid plans, review, or strict ToS conditions.
   - `blocked` — Known WAF/CAPTCHA/ToS-blocked surfaces, paired with **compliant alternatives**.
2. **Machine-Readable Single-File Index (`dist/catalog.json`):** Drop into any personal AI assistant, MCP router, or agent harness in one line.
3. **Daily Automated Health-Check CI:** GitHub Actions probes catalog endpoints daily to detect broken URLs, sudden `403` blocks, or `402 Payment Required` (x402) transitions.
4. **Native [`VEST.md`](https://github.com/wgd85/vestmd) Policy Mapping:** Every entry maps to a recommended least-privilege `VEST.md` policy profile (read-only sandbox vs. HITL-gated write).

## Quickstart
```bash
# Validate all catalog/*.yaml entries against schemas/entry.schema.json
python3 -m agentapis.cli validate

# Query official_allowed APIs that support MCP
python3 -m agentapis.cli query --access official_allowed --mcp

# Find compliant alternatives for blocked surfaces
python3 -m agentapis.cli query --access blocked

# Rebuild dist/catalog.json
python3 -m agentapis.cli build
```

## Part of the Open AI Agent Stack ([Sysruna](https://github.com/wgd85))
- **[`rolemd`](https://github.com/wgd85/rolemd)** — Portable `ROLE.md` job & capability specs
- **[`vestmd`](https://github.com/wgd85/vestmd)** — `VEST.md` JIT least-privilege delegation & parameter guards
- **[`synkdok`](https://github.com/wgd85/synkdok)** — Synchronized multi-agent collaboration & documentation engine
- **`agentapis`** — Verified registry of agent-allowed APIs, MCP servers & x402 endpoints

## License
- Catalog data (`catalog/`, `dist/catalog.json`): **CC0-1.0** (Public Domain)
- Validation CLI, schemas, workflows (`agentapis/`, `schemas/`, `.github/`): **Apache-2.0**

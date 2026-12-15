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
3. **Daily Automated Health-Check CI:** GitHub Actions probes catalog endpoints daily, writes a job summary, and keeps a tracking issue whose state block is compared on the next run — so a new `403` block, a timeout, or a `402 Payment Required` (x402) transition is reported once, when it happens.
4. **Native [`VEST.md`](https://github.com/wgd85/vestmd) Policy Mapping:** Every entry maps to a recommended least-privilege `VEST.md` policy profile (read-only sandbox vs. HITL-gated write).

## Quickstart
```bash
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

## Catalog today (v0.2.0-alpha, 92 entries)

| category | entries |
| --- | --- |
| `developer-and-code` | 23 |
| `korea-local` | 20 |
| `blocked-with-alternatives` | 12 |
| `productivity-and-docs` | 11 |
| `payments-and-commerce` | 10 |
| `search-and-web` | 10 |
| `data-and-weather` | 6 |

By access tier: 46 `official_allowed`, 25 `api_only`, 9 `conditional`, 12 `blocked` (each with at least one catalogued alternative).
By auth: keyless public endpoints note `auth: none`; MCP-capable entries set `supports_mcp: true`.

### What v0.2.0-alpha adds

- **`korea-local` category** for Korean local, public, and commerce APIs (public data portal, Kakao Local, Naver Open API, TourAPI, law open API, road-name addresses, KOBIS, Seoul open data, DART, KOSIS, ECOS, and more), each merged to one canonical entry instead of one per contributor.
- **Duplicate consolidation**: the same service proposed under several ids (Kakao Local, data.go.kr, Naver search, TourAPI KorService1/2, AirKorea, Naver Cloud geocoding, juso address API, Coupang, Fiverr) is now a single entry with the merged facts.
- **HTTPS check**: the two plain-HTTP proposals were re-checked. `law.go.kr` serves the DRF API over HTTPS, so the entry is HTTPS. The Seoul open API host (`openapi.seoul.go.kr:8088`) could not be reached over 80/443 on 2026-12-15, so its entry documents the plain-HTTP endpoint and marks HTTPS as unverified rather than claiming it.
- **Maintenance set at `rolemd` level**: DCO in `CONTRIBUTING.md`, `.github/CODEOWNERS`, a PR template with an AI-disclosure and human-verification attestation, two issue forms (new API/MCP proposal, block or policy change), and a healthcheck workflow that summarises results and opens or updates a tracking issue on change.
- **`agentapis.healthreport`**: turns a probe report into a job summary and a change report against the previous run's state, which lives in the tracking issue.

## Part of the Open AI Agent Stack ([Sysruna](https://github.com/wgd85))
- **[`rolemd`](https://github.com/wgd85/rolemd)** — Portable `ROLE.md` job & capability specs
- **[`vestmd`](https://github.com/wgd85/vestmd)** — `VEST.md` JIT least-privilege delegation & parameter guards
- **[`synkdok`](https://github.com/wgd85/synkdok)** — Synchronized multi-agent collaboration & documentation engine
- **`agentapis`** — Verified registry of agent-allowed APIs, MCP servers & x402 endpoints

## License
- Repository license: **Apache-2.0** — see [LICENSE](./LICENSE)
- Catalog data (`catalog/`, `dist/catalog.json`): **CC0-1.0** (Public Domain) — see [LICENSE-DATA](./LICENSE-DATA)
- Validation CLI, schemas, workflows (`agentapis/`, `schemas/`, `.github/`): **Apache-2.0**

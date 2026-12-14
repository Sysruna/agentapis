# Contributing to `agentapis`

Help build the open, verified registry of APIs, MCP servers, and web services that **welcome (or block)** AI agents.

## Adding or Updating an Entry
1. Edit the matching category file under `catalog/*.yaml` (or add a new category file).
2. Set `agent_access` accurately:
   - `official_allowed`: Official MCP server, Agent Key, x402 payment support, or explicitly agent-friendly public API.
   - `api_only`: Official REST/OAuth API is permitted, but headless browser scraping is prohibited or blocked.
   - `conditional`: Permitted under specific paid tiers, approval, or rate/ToS conditions.
   - `blocked`: Explicitly blocked for automated agents (WAF/CAPTCHA/ToS) — **must** include at least one `alternatives` entry pointing to a compliant API!
3. Run validation and rebuild `dist/catalog.json`:
```bash
python3 -m agentapis.cli validate
python3 -m agentapis.cli build
python3 -m unittest discover -s tests -v
```
4. Sign your commit with DCO:
```bash
git commit -s -m "feat(catalog): add <service-id>"
```

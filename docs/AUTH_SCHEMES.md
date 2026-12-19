<!--
SPDX-FileCopyrightText: 2026 Sysruna
SPDX-License-Identifier: Apache-2.0
-->

# Supported Authentication Scheme Identifiers

To keep `agentapis` entries machine-readable across autonomous agent runtimes, catalog entries should tag authentication requirements using canonical scheme tokens:

| Token | Meaning |
|---|---|
| `none` | Public read-only endpoint, no credentials required |
| `api_key` | Static header or query API key |
| `oauth2` | OAuth 2.0 / OIDC bearer token |
| `dpop` | RFC 9449 Demonstrating Proof-of-Possession bound token (e.g., `vestmd`) |
| `x402` | HTTP 402 pay-per-request settlement flow |
| `ufq-id` | Post-quantum one-time dynamic identifier (`ufq1_...`, `Sysruna/ufq-id`) |

New schemes may be proposed via PR without breaking existing catalog entries.

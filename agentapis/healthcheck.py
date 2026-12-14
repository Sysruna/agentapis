# SPDX-License-Identifier: Apache-2.0
"""Daily automated endpoint health-check probe (detects 2xx healthy, 402 x402, 403 WAF block, timeout)."""
from __future__ import annotations

import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable

DEFAULT_UA = "agentapis-healthcheck/0.1 (+https://github.com/wgd85/agentapis)"


@dataclass(frozen=True)
class ProbeResult:
    entry_id: str
    url: str | None
    status: str  # healthy | payment_required_x402 | auth_required | blocked_or_forbidden | unreachable | skipped
    http_code: int | None
    detail: str


def probe_url(url: str, timeout: int = 8, opener: Callable[..., Any] | None = None) -> tuple[int | None, str]:
    req = urllib.request.Request(url, headers={"User-Agent": DEFAULT_UA}, method="GET")
    fn = opener or urllib.request.urlopen
    try:
        with fn(req, timeout=timeout) as resp:
            return int(getattr(resp, "status", 200)), "OK"
    except urllib.error.HTTPError as e:
        return int(e.code), str(e.reason)
    except Exception as exc:
        return None, str(exc)


def check_entry(entry: dict[str, Any], opener: Callable[..., Any] | None = None) -> ProbeResult:
    url = entry.get("healthcheck_url")
    if not url:
        return ProbeResult(entry["id"], None, "skipped", None, "No healthcheck_url configured")
    code, detail = probe_url(url, opener=opener)
    if code is None:
        return ProbeResult(entry["id"], url, "unreachable", None, detail)
    if 200 <= code < 400:
        return ProbeResult(entry["id"], url, "healthy", code, detail)
    if code == 402:
        return ProbeResult(entry["id"], url, "payment_required_x402", code, detail)
    if code == 401:
        # Authentication required is the declared contract for api_key/oauth2 entries,
        # not a block, so it must not be reported as one.
        return ProbeResult(entry["id"], url, "auth_required", code, detail)
    if code in (403, 429):
        return ProbeResult(entry["id"], url, "blocked_or_forbidden", code, detail)
    return ProbeResult(entry["id"], url, "unreachable", code, detail)

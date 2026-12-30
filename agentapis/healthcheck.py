# SPDX-License-Identifier: Apache-2.0
"""SSRF-safe concurrent endpoint health-check probe."""
from __future__ import annotations

import ipaddress
import os
import socket
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

DEFAULT_UA = "agentapis-healthcheck/0.2 (Sysruna; space@sysruna.com)"

# Per-entry `healthcheck_profile` -> probe policy. An entry without the field uses
# "standard". "gov-public" is the advisory profile for government / public-sector
# and country-restricted endpoints that GitHub-hosted (US) runners reach unevenly.
PROFILES: dict[str, dict[str, Any]] = {
    "standard": {"timeout": 10, "attempts": 2, "backoff": 1.0},
    "gov-public": {"timeout": 20, "attempts": 3, "backoff": 2.0},
}
DEFAULT_PROFILE = "standard"
X402_CHALLENGE_HEADERS = ("payment-required", "x-payment", "x-402-version", "x-payment-required")
TRANSIENT_HTTP_CODES = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class ProbeResult:
    entry_id: str
    url: str | None
    status: str  # healthy | payment_required_x402 | auth_required | blocked_or_forbidden | unreachable | skipped
    http_code: int | None
    detail: str
    profile: str = DEFAULT_PROFILE
    attempts: int = 1
    duration_ms: int | None = None
    x402_header_verified: bool | None = None


@dataclass(frozen=True)
class _ProbeOutcome:
    code: int | None
    detail: str
    attempts: int
    duration_ms: int
    x402_header_verified: bool | None = None


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(newurl, code, f"Redirect blocked ({code})", headers, fp)


def _is_forbidden_ip(ip_str: str) -> bool:
    ip = ipaddress.ip_address(ip_str)
    return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified


def validate_public_https_url(url: str) -> str | None:
    parsed = urlparse(url)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        return "Only public https:// URLs are permitted"
    host = parsed.hostname
    try:
        if _is_forbidden_ip(host):
            return f"Blocked private/reserved IP host: {host}"
    except ValueError:
        try:
            infos = socket.getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
        except OSError as exc:
            return f"DNS resolution failed: {exc}"
        for info in infos:
            addr = info[4][0].split("%")[0]
            if _is_forbidden_ip(addr):
                return f"Blocked resolved non-public IP: {addr}"
    return None


def build_request_headers(url: str, env: Mapping[str, str] | None = None) -> dict[str, str]:
    """Request headers for one probe.

    The GitHub API probe is authenticated with the workflow's short-lived
    GITHUB_TOKEN when it is present, so a shared runner IP does not hit the
    anonymous 60 req/hour limit. The token is only ever sent to api.github.com.
    """
    headers = {"User-Agent": DEFAULT_UA}
    host = (urlparse(url).hostname or "").lower()
    token = (env if env is not None else os.environ).get("GITHUB_TOKEN")
    if host == "api.github.com" and token:
        headers["Authorization"] = f"Bearer {token}"
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    return headers


def _probe(
    url: str,
    timeout: int,
    opener: Callable[..., Any] | None,
    headers: dict[str, str] | None,
    attempts: int,
    backoff: float,
    sleep: Callable[[float], None],
) -> _ProbeOutcome:
    err = validate_public_https_url(url) if opener is None else None
    if err:
        return _ProbeOutcome(None, err, 0, 0)
    fn = opener if opener is not None else urllib.request.build_opener(_NoRedirectHandler()).open
    req_headers = headers or {"User-Agent": DEFAULT_UA}
    attempts = max(1, attempts)
    last = _ProbeOutcome(None, "", 0, 0)
    started = time.monotonic()
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(url, headers=req_headers, method="GET")
        try:
            with fn(req, timeout=timeout) as resp:
                return _ProbeOutcome(
                    int(getattr(resp, "status", 200)), "OK", attempt, int((time.monotonic() - started) * 1000)
                )
        except urllib.error.HTTPError as e:
            code = int(e.code)
            hdr_ok = _has_x402_header(getattr(e, "headers", None)) if code == 402 else None
            detail = str(e.reason)
            if code == 402:
                detail = f"{detail} (x402 challenge header verified)" if hdr_ok else f"{detail} (no x402 challenge header)"
            last = _ProbeOutcome(code, detail, attempt, int((time.monotonic() - started) * 1000), hdr_ok)
            if code not in TRANSIENT_HTTP_CODES:
                return last
        except Exception as exc:  # network error, timeout, TLS failure
            last = _ProbeOutcome(None, str(exc), attempt, int((time.monotonic() - started) * 1000))
        if attempt < attempts:
            sleep(backoff * attempt)
    return last


def probe_url(
    url: str,
    timeout: int = 8,
    opener: Callable[..., Any] | None = None,
    headers: dict[str, str] | None = None,
    attempts: int = 1,
    backoff: float = 1.0,
    sleep: Callable[[float], None] = time.sleep,
) -> tuple[int | None, str]:
    out = _probe(url, timeout, opener, headers, attempts, backoff, sleep)
    return out.code, out.detail



def _has_x402_header(headers: Mapping[str, str] | None) -> bool:
    if not headers:
        return False
    low = {str(k).lower(): str(v) for k, v in headers.items()}
    if any(low.get(h) for h in X402_CHALLENGE_HEADERS):
        return True
    auth = low.get("www-authenticate", "").lower()
    return "x402" in auth or "l402" in auth

def _classify(code: int | None, detail: str) -> str:
    if code is None:
        return "unreachable"
    if 200 <= code < 400:
        return "healthy"
    if code == 402:
        return "payment_required_x402"
    if code == 401:
        return "auth_required"
    if code in (403, 429):
        return "blocked_or_forbidden"
    return "unreachable"


def check_entry(
    entry: dict[str, Any],
    opener: Callable[..., Any] | None = None,
    env: Mapping[str, str] | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> ProbeResult:
    url = entry.get("healthcheck_url")
    profile = entry.get("healthcheck_profile") or DEFAULT_PROFILE
    if profile not in PROFILES:
        profile = DEFAULT_PROFILE
    if not url:
        return ProbeResult(entry["id"], None, "skipped", None, "No healthcheck_url configured", profile=profile)
    policy = PROFILES[profile]
    headers = build_request_headers(url, env)
    ua_override = entry.get("healthcheck_user_agent")
    if ua_override:
        headers["User-Agent"] = str(ua_override)
    out = _probe(
        url,
        timeout=int(policy["timeout"]),
        opener=opener,
        headers=headers,
        attempts=int(policy["attempts"]),
        backoff=float(policy["backoff"]),
        sleep=sleep,
    )
    status = _classify(out.code, out.detail)
    return ProbeResult(
        entry["id"],
        url,
        status,
        out.code if out.code is not None else None,
        out.detail,
        profile=profile,
        attempts=out.attempts,
        duration_ms=out.duration_ms,
        x402_header_verified=out.x402_header_verified,
    )


def check_entries(
    entries: list[dict[str, Any]],
    max_workers: int = 16,
    opener: Callable[..., Any] | None = None,
    env: Mapping[str, str] | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> list[ProbeResult]:
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(lambda e: check_entry(e, opener=opener, env=env, sleep=sleep), entries))

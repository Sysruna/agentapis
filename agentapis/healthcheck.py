# SPDX-License-Identifier: Apache-2.0
"""SSRF-safe concurrent endpoint health-check probe."""
from __future__ import annotations

import ipaddress
import socket
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable
from urllib.parse import urlparse

DEFAULT_UA = "agentapis-healthcheck/0.2 (+https://github.com/Sysruna/agentapis)"


@dataclass(frozen=True)
class ProbeResult:
    entry_id: str
    url: str | None
    status: str  # healthy | payment_required_x402 | auth_required | blocked_or_forbidden | unreachable | skipped
    http_code: int | None
    detail: str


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


def probe_url(url: str, timeout: int = 8, opener: Callable[..., Any] | None = None) -> tuple[int | None, str]:
    err = validate_public_https_url(url) if opener is None else None
    if err:
        return None, err
    req = urllib.request.Request(url, headers={"User-Agent": DEFAULT_UA}, method="GET")
    if opener is not None:
        fn = opener
    else:
        fn = urllib.request.build_opener(_NoRedirectHandler()).open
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
        return ProbeResult(entry["id"], url, "auth_required", code, detail)
    if code in (403, 429):
        return ProbeResult(entry["id"], url, "blocked_or_forbidden", code, detail)
    return ProbeResult(entry["id"], url, "unreachable", code, detail)


def check_entries(entries: list[dict[str, Any]], max_workers: int = 16, opener: Callable[..., Any] | None = None) -> list[ProbeResult]:
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(lambda e: check_entry(e, opener=opener), entries))

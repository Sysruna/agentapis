# SPDX-License-Identifier: Apache-2.0
"""Turn a healthcheck report into a job summary, alert/recovery comments and a tracking-issue body.

The tracking issue carries the previous run's per-entry state in a fenced JSON block. That state is
rewritten on every run (also when failures happen), so the next run compares against yesterday, not
against a frozen baseline. A failure is only announced after ``FAILURE_THRESHOLD`` consecutive runs;
once announced, a recovery comment is posted and the alert flag resets.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATUS_ORDER = ["healthy", "payment_required_x402", "auth_required", "blocked_or_forbidden", "unreachable", "skipped"]
FAILURE_STATUSES = {"blocked_or_forbidden", "unreachable"}
FAILURE_THRESHOLD = 3
STATE_SCHEMA_VERSION = 2
STATE_BLOCK_RE = re.compile(r"```json\s*\n(\{.*?\})\s*\n```", re.DOTALL)
DEFAULT_PROFILE = "standard"
ADVISORY_PROFILE = "gov-public"


def load_results(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path}: expected a JSON list of probe results")
    return data


def _default_entry_state(status: str = "skipped") -> dict[str, Any]:
    return {
        "status": status,
        "consecutive_failures": 0,
        "first_failed_at": None,
        "last_ok_at": None,
        "notified": False,
    }


def _normalize_state(state: Any) -> dict[str, dict[str, Any]]:
    """Accept the v2 ``entries`` map and the legacy v1 ``statuses`` map."""
    if not isinstance(state, dict):
        return {}
    if isinstance(state.get("entries"), dict):
        out: dict[str, dict[str, Any]] = {}
        for entry_id, raw in state["entries"].items():
            if not isinstance(raw, dict):
                continue
            st = _default_entry_state(str(raw.get("status") or "skipped"))
            try:
                st["consecutive_failures"] = int(raw.get("consecutive_failures") or 0)
            except (TypeError, ValueError):
                st["consecutive_failures"] = 0
            st["first_failed_at"] = raw.get("first_failed_at") if isinstance(raw.get("first_failed_at"), str) else None
            st["last_ok_at"] = raw.get("last_ok_at") if isinstance(raw.get("last_ok_at"), str) else None
            st["notified"] = bool(raw.get("notified"))
            out[str(entry_id)] = st
        return out
    statuses = state.get("statuses")
    if isinstance(statuses, dict):
        return {str(entry_id): _default_entry_state(str(status)) for entry_id, status in statuses.items()}
    return {}


def load_previous(issue_json: Path | None) -> tuple[dict[str, dict[str, Any]], int | None]:
    """Return (previous per-entry state, tracking issue number) from the open tracking issue."""
    if not issue_json or not issue_json.exists():
        return {}, None
    raw = issue_json.read_text(encoding="utf-8").strip()
    if not raw:
        return {}, None
    issues = json.loads(raw)
    if not isinstance(issues, list) or not issues:
        return {}, None
    issue = issues[0]
    number = issue.get("number")
    body = issue.get("body") or ""
    match = STATE_BLOCK_RE.search(body)
    if not match:
        return {}, number if isinstance(number, int) else None
    try:
        state = json.loads(match.group(1))
    except json.JSONDecodeError:
        return {}, number if isinstance(number, int) else None
    return _normalize_state(state), number if isinstance(number, int) else None


def is_regression(before: str, after: str) -> bool:
    return before == "healthy" and after in FAILURE_STATUSES | {"payment_required_x402"}


def evaluate(
    results: list[dict[str, Any]],
    previous: dict[str, dict[str, Any]],
    generated_at: str,
) -> dict[str, Any]:
    """Advance per-entry failure counters and decide what needs an alert or recovery comment."""
    profiles: dict[str, str] = {}
    entries: dict[str, dict[str, Any]] = {}
    changes: list[tuple[str, str, str, str]] = []
    new_alerts: list[dict[str, Any]] = []
    recoveries: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []

    for result in results:
        entry_id = str(result["entry_id"])
        status = str(result.get("status") or "skipped")
        profile = str(result.get("profile") or DEFAULT_PROFILE)
        profiles[entry_id] = profile
        prev = previous.get(entry_id) or {}
        prev_status = prev.get("status")
        prev_failures = int(prev.get("consecutive_failures") or 0)
        prev_notified = bool(prev.get("notified"))

        if prev_status is not None and prev_status != status:
            changes.append((entry_id, prev_status, status, profile))

        if status in FAILURE_STATUSES:
            consecutive = prev_failures + 1 if prev_status in FAILURE_STATUSES else 1
            first_failed = (
                prev.get("first_failed_at")
                if prev_status in FAILURE_STATUSES and prev.get("first_failed_at")
                else generated_at
            )
            notified = prev_notified if prev_status in FAILURE_STATUSES else False
            state = {
                "status": status,
                "consecutive_failures": consecutive,
                "first_failed_at": first_failed,
                "last_ok_at": prev.get("last_ok_at"),
                "notified": notified,
            }
            if consecutive >= FAILURE_THRESHOLD and not notified:
                state["notified"] = True
                new_alerts.append({"entry_id": entry_id, "profile": profile, "result": result, "state": state})
            elif 0 < consecutive < FAILURE_THRESHOLD:
                pending.append({"entry_id": entry_id, "profile": profile, "result": result, "state": state})
        else:
            was_confirmed = prev_status in FAILURE_STATUSES and (
                prev_notified or prev_failures >= FAILURE_THRESHOLD
            )
            state = {
                "status": status,
                "consecutive_failures": 0,
                "first_failed_at": None,
                "last_ok_at": prev.get("last_ok_at") if status == "skipped" else generated_at,
                "notified": False,
            }
            if was_confirmed:
                recoveries.append({"entry_id": entry_id, "profile": profile, "result": result, "prev": prev})
        entries[entry_id] = state

    confirmed_standard = sorted(
        eid
        for eid, st in entries.items()
        if st["consecutive_failures"] >= FAILURE_THRESHOLD and profiles.get(eid) == "standard"
    )
    confirmed_advisory = sorted(
        eid
        for eid, st in entries.items()
        if st["consecutive_failures"] >= FAILURE_THRESHOLD and profiles.get(eid) == ADVISORY_PROFILE
    )
    return {
        "profiles": profiles,
        "entries": entries,
        "changes": changes,
        "new_alerts": new_alerts,
        "recoveries": recoveries,
        "pending": pending,
        "confirmed_standard": confirmed_standard,
        "confirmed_advisory": confirmed_advisory,
        "baseline": not previous,
    }


def _escape(value: Any) -> str:
    return str(value).replace("|", "/").replace("\n", " ")[:140]


def render_summary(
    results: list[dict[str, Any]],
    current: dict[str, str],
    changes: list[tuple[str, str, str]],
    baseline: bool,
    generated_at: str,
    evaluation: dict[str, Any] | None = None,
) -> str:
    counts: dict[str, int] = {}
    for status in current.values():
        counts[status] = counts.get(status, 0) + 1
    lines = [f"### agentapis healthcheck — {generated_at}", ""]
    lines.append(" | ".join(f"**{s}**: {counts.get(s, 0)}" for s in STATUS_ORDER if s in counts))
    lines.append("")
    if baseline:
        lines.append("Baseline recorded. Failures are reported after 3 consecutive runs.")
        lines.append("")
    elif not changes:
        lines.append("No endpoint changed status since the last run.")
        lines.append("")
    else:
        lines.append(f"**{len(changes)} endpoint(s) changed status:**")
        lines.append("")
        lines.append("| entry | profile | before | after |")
        lines.append("| --- | --- | --- | --- |")
        for change in changes:
            entry_id, before, after = change[0], change[1], change[2]
            profile = change[3] if len(change) > 3 else DEFAULT_PROFILE
            lines.append(f"| `{entry_id}` | {profile} | {before} | {after} |")
        lines.append("")

    ev = evaluation or {}
    by_id = {r["entry_id"]: r for r in results}

    def failure_table(ids: list[str]) -> list[str]:
        rows = ["| entry | profile | status | code | streak | first failed | detail |",
                "| --- | --- | --- | --- | --- | --- | --- |"]
        for eid in ids:
            r = by_id.get(eid, {})
            st = ev["entries"].get(eid, {})
            rows.append(
                f"| `{eid}` | {ev['profiles'].get(eid, DEFAULT_PROFILE)} | {r.get('status', '')} | "
                f"{r.get('http_code')} | {st.get('consecutive_failures', 0)} | "
                f"{st.get('first_failed_at') or ''} | {_escape(r.get('detail', ''))} |"
            )
        return rows

    confirmed_standard = ev.get("confirmed_standard", [])
    confirmed_advisory = ev.get("confirmed_advisory", [])
    pending = ev.get("pending", [])
    recoveries = ev.get("recoveries", [])

    if confirmed_standard:
        lines.append(f"**Confirmed failures — standard (workflow fails): {len(confirmed_standard)}**")
        lines.append("")
        lines.extend(failure_table(confirmed_standard))
        lines.append("")
    if confirmed_advisory:
        lines.append(f"**Advisory failures — gov-public (warning only): {len(confirmed_advisory)}**")
        lines.append("")
        lines.extend(failure_table(confirmed_advisory))
        lines.append("")
    if pending:
        lines.append(f"<details><summary>Pending failures ({len(pending)}) — fewer than {FAILURE_THRESHOLD} consecutive runs</summary>")
        lines.append("")
        lines.append("| entry | profile | status | code | streak | first failed | detail |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for item in pending:
            r = item["result"]
            st = item["state"]
            lines.append(
                f"| `{item['entry_id']}` | {item['profile']} | {r.get('status')} | {r.get('http_code')} | "
                f"{st['consecutive_failures']}/{FAILURE_THRESHOLD} | {st.get('first_failed_at') or ''} | "
                f"{_escape(r.get('detail', ''))} |"
            )
        lines.append("")
        lines.append("</details>")
        lines.append("")
    if recoveries:
        lines.append(f"**Recovered since the last run: {len(recoveries)}**")
        lines.append("")
        lines.append("| entry | profile | status | previous streak | failing since |")
        lines.append("| --- | --- | --- | --- | --- |")
        for item in recoveries:
            r = item["result"]
            prev = item["prev"]
            lines.append(
                f"| `{item['entry_id']}` | {item['profile']} | {r.get('status')} | "
                f"{prev.get('consecutive_failures', 0)} | {prev.get('first_failed_at') or ''} |"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_alert_comment(evaluation: dict[str, Any], generated_at: str) -> str:
    alerts = evaluation["new_alerts"]
    by_id = {a["entry_id"]: a for a in alerts}
    lines = [
        f"### agentapis healthcheck — {generated_at}",
        "",
        f"{len(alerts)} endpoint(s) reached {FAILURE_THRESHOLD} consecutive failed runs.",
        "",
    ]

    def table(ids: list[str]) -> list[str]:
        rows = ["| entry | status | code | first failed | detail |", "| --- | --- | --- | --- | --- |"]
        for eid in ids:
            a = by_id[eid]
            r = a["result"]
            rows.append(
                f"| `{eid}` | {r.get('status')} | {r.get('http_code')} | "
                f"{a['state'].get('first_failed_at') or ''} | {_escape(r.get('detail', ''))} |"
            )
        return rows

    standard = [a["entry_id"] for a in alerts if a["profile"] == "standard"]
    advisory = [a["entry_id"] for a in alerts if a["profile"] == "gov-public"]
    if standard:
        lines.append(f"**Standard — the workflow fails until these recover ({len(standard)}):**")
        lines.append("")
        lines.extend(table(standard))
        lines.append("")
    if advisory:
        lines.append(f"**Advisory — government/public-sector, warning only ({len(advisory)}):**")
        lines.append("")
        lines.extend(table(advisory))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_recovery_comment(evaluation: dict[str, Any], generated_at: str) -> str:
    recoveries = evaluation["recoveries"]
    lines = [
        f"### agentapis healthcheck — {generated_at}",
        "",
        f"{len(recoveries)} previously confirmed failing endpoint(s) are responding again:",
        "",
        "| entry | profile | status | previous streak | failing since |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in recoveries:
        r = item["result"]
        prev = item["prev"]
        lines.append(
            f"| `{item['entry_id']}` | {item['profile']} | {r.get('status')} | "
            f"{prev.get('consecutive_failures', 0)} | {prev.get('first_failed_at') or ''} |"
        )
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_body(summary: str, entries_state: dict[str, dict[str, Any]], generated_at: str) -> str:
    state = json.dumps(
        {"schema": STATE_SCHEMA_VERSION, "generated_at": generated_at, "entries": entries_state},
        sort_keys=True,
        separators=(",", ":"),
    )
    return (
        summary
        + "\n"
        + "This issue is maintained by `.github/workflows/healthcheck.yml`. The state block below is "
        + "rewritten on every run; it records each endpoint's consecutive failure count, the first "
        + "failure of the current streak, and whether an alert was already posted.\n\n"
        + "```json\n"
        + state
        + "\n```\n"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="agentapis.healthreport")
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--issue-json", type=Path, default=None, help="gh issue list --json number,body output")
    ap.add_argument("--summary", type=Path, default=None, help="File to append the markdown summary to")
    ap.add_argument("--comment-out", type=Path, default=None, help="Alert comment written when a threshold is reached")
    ap.add_argument("--recovery-out", type=Path, default=None, help="Recovery comment written when a confirmed failure recovers")
    ap.add_argument("--body-out", type=Path, default=None, help="Full tracking-issue body including state")
    ap.add_argument("--github-output", type=Path, default=None)
    args = ap.parse_args(argv)

    results = load_results(args.report)
    current = {r["entry_id"]: r["status"] for r in results}
    previous, issue_number = load_previous(args.issue_json)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    evaluation = evaluate(results, previous, generated_at)
    entries_state = evaluation["entries"]
    summary = render_summary(
        results, current, evaluation["changes"], evaluation["baseline"], generated_at, evaluation
    )

    if args.summary:
        with args.summary.open("a", encoding="utf-8") as fh:
            fh.write(summary + "\n")
    if args.comment_out:
        args.comment_out.write_text(
            render_alert_comment(evaluation, generated_at) if evaluation["new_alerts"] else "",
            encoding="utf-8",
        )
    if args.recovery_out:
        args.recovery_out.write_text(
            render_recovery_comment(evaluation, generated_at) if evaluation["recoveries"] else "",
            encoding="utf-8",
        )
    if args.body_out:
        args.body_out.write_text(render_body(summary, entries_state, generated_at), encoding="utf-8")
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as fh:
            fh.write(f"changed={len(evaluation['changes'])}\n")
            fh.write(f"new_alerts={len(evaluation['new_alerts'])}\n")
            fh.write(f"recoveries={len(evaluation['recoveries'])}\n")
            fh.write(f"pending={len(evaluation['pending'])}\n")
            fh.write(f"fail={1 if evaluation['confirmed_standard'] else 0}\n")
            fh.write(f"advisory={len(evaluation['confirmed_advisory'])}\n")
            fh.write(f"baseline={1 if evaluation['baseline'] else 0}\n")
            fh.write(f"issue_number={issue_number or ''}\n")

    print(
        f"healthcheck: {len(results)} probed, {len(evaluation['changes'])} changed, "
        f"{len(evaluation['new_alerts'])} new alert(s), {len(evaluation['recoveries'])} recovery(ies), "
        f"{len(evaluation['confirmed_standard'])} standard confirmed failure(s), "
        f"{len(evaluation['confirmed_advisory'])} advisory, baseline={evaluation['baseline']}, issue={issue_number}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

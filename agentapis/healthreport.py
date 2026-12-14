# SPDX-License-Identifier: Apache-2.0
"""Turn a healthcheck report into a job summary, a change report, and a tracking-issue body.

The tracking issue carries the previous run's statuses in a fenced JSON block, so a change
is reported once and stays reported until it is fixed or the issue is refreshed.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ORDER = ["healthy", "payment_required_x402", "auth_required", "blocked_or_forbidden", "unreachable", "skipped"]
BAD = {"blocked_or_forbidden", "unreachable"}
STATE_BLOCK_RE = re.compile(r"```json\s*\n(\{.*?\})\s*\n```", re.DOTALL)
STATE_MARKER = "healthcheck-state"


def load_results(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path}: expected a JSON list of probe results")
    return data


def load_previous(issue_json: Path | None) -> tuple[dict[str, str], int | None]:
    """Return (previous statuses, tracking issue number) from the open tracking issue."""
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
    statuses = state.get("statuses") if isinstance(state, dict) else None
    return (statuses if isinstance(statuses, dict) else {}), number if isinstance(number, int) else None


def diff(current: dict[str, str], previous: dict[str, str]) -> list[tuple[str, str, str]]:
    changes = []
    for entry_id, status in current.items():
        before = previous.get(entry_id)
        if before and before != status:
            changes.append((entry_id, before, status))
    return sorted(changes)


def is_regression(before: str, after: str) -> bool:
    return before == "healthy" and after in BAD | {"payment_required_x402"}


def render_summary(
    results: list[dict[str, Any]],
    current: dict[str, str],
    changes: list[tuple[str, str, str]],
    baseline: bool,
    generated_at: str,
) -> str:
    counts: dict[str, int] = {}
    for status in current.values():
        counts[status] = counts.get(status, 0) + 1
    lines = [f"### agentapis healthcheck — {generated_at}", ""]
    lines.append(" | ".join(f"**{s}**: {counts.get(s, 0)}" for s in ORDER if s in counts))
    lines.append("")
    if baseline:
        lines.append("Baseline recorded. Changes will be reported from the next run onward.")
        lines.append("")
    elif not changes:
        lines.append("No endpoint changed status since the last run.")
        lines.append("")
    else:
        lines.append(f"**{len(changes)} endpoint(s) changed status:**")
        lines.append("")
        lines.append("| entry | before | after |")
        lines.append("| --- | --- | --- |")
        for entry_id, before, after in changes:
            lines.append(f"| `{entry_id}` | {before} | {after} |")
        lines.append("")

    attention = [(e["entry_id"], e["status"], e.get("http_code"), e.get("detail", "")) for e in results if e["status"] in BAD]
    if attention:
        lines.append("<details><summary>Endpoints needing attention</summary>")
        lines.append("")
        lines.append("| entry | status | code | detail |")
        lines.append("| --- | --- | --- | --- |")
        for entry_id, status, code, detail in attention:
            detail = str(detail).replace("|", "/")[:120]
            lines.append(f"| `{entry_id}` | {status} | {code} | {detail} |")
        lines.append("")
        lines.append("</details>")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_body(summary: str, current: dict[str, str], generated_at: str) -> str:
    state = json.dumps({"generated_at": generated_at, "statuses": current}, indent=2, sort_keys=True)
    return (
        summary
        + "\n"
        + "This issue is maintained by `.github/workflows/healthcheck.yml`. "
        + "A comment is added whenever an endpoint changes status, and the block below is the "
        + "state the next run compares against.\n\n"
        + "```json\n"
        + state
        + "\n```\n"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="agentapis.healthreport")
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--issue-json", type=Path, default=None, help="gh issue list --json number,body output")
    ap.add_argument("--summary", type=Path, default=None, help="File to append the markdown summary to")
    ap.add_argument("--comment-out", type=Path, default=None, help="Comment body written when something changed")
    ap.add_argument("--body-out", type=Path, default=None, help="Full tracking-issue body including state")
    ap.add_argument("--github-output", type=Path, default=None)
    args = ap.parse_args(argv)

    results = load_results(args.report)
    current = {r["entry_id"]: r["status"] for r in results}
    previous, issue_number = load_previous(args.issue_json)
    baseline = not previous
    changes = [] if baseline else diff(current, previous)
    regressions = [c for c in changes if is_regression(c[1], c[2])]
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    summary = render_summary(results, current, changes, baseline, generated_at)
    if args.summary:
        with args.summary.open("a", encoding="utf-8") as fh:
            fh.write(summary + "\n")
    if args.comment_out:
        args.comment_out.write_text(summary, encoding="utf-8")
    if args.body_out:
        args.body_out.write_text(render_body(summary, current, generated_at), encoding="utf-8")
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as fh:
            fh.write(f"changed={1 if changes else 0}\n")
            fh.write(f"regressions={len(regressions)}\n")
            fh.write(f"baseline={1 if baseline else 0}\n")
            fh.write(f"issue_number={issue_number or ''}\n")

    print(
        f"healthcheck: {len(results)} probed, {len(changes)} changed, "
        f"{len(regressions)} regression(s), baseline={baseline}, issue={issue_number}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Export the completed server audit without performing network checks."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from typing import Any, Mapping

CHECK_INFO = "info"
CHECK_PASS = "pass"
CHECK_WARN = "warn"
CHECK_FAIL = "fail"
CHECK_SKIPPED = "skipped"

def summarize_checks(checks: list[dict[str, Any]]) -> dict[str, Any]:
    counts = {CHECK_PASS: 0, CHECK_WARN: 0, CHECK_FAIL: 0, CHECK_INFO: 0, CHECK_SKIPPED: 0}
    for check in checks:
        status = check.get("status")
        if status in counts:
            counts[status] += 1
    overall = CHECK_FAIL if counts[CHECK_FAIL] else CHECK_WARN if counts[CHECK_WARN] else CHECK_PASS
    return {
        "overallStatus": overall,
        "pass": counts[CHECK_PASS],
        "warn": counts[CHECK_WARN],
        "fail": counts[CHECK_FAIL],
        "info": counts[CHECK_INFO],
        "skipped": counts[CHECK_SKIPPED],
        "total": sum(counts.values()),
    }

def render_markdown(report: Mapping[str, Any]) -> str:
    summary = _as_mapping(report.get("summary"))
    lines = [
        "# Email Deliverability Technical Setup Audit",
        "",
        f"- Organization: `{report.get('orgId')}`",
        f"- Generated: `{report.get('generatedAt')}`",
        f"- Overall: **{summary.get('overallStatus', 'unknown')}**",
        (
            f"- Checks: {summary.get('pass', 0)} pass, {summary.get('warn', 0)} warn, "
            f"{summary.get('fail', 0)} fail, {summary.get('skipped', 0)} skipped"
        ),
        "",
        "## Priority Findings",
        "",
    ]
    issues = [
        check
        for check in _as_list(report.get("checks"))
        if isinstance(check, Mapping) and check.get("status") in {CHECK_FAIL, CHECK_WARN}
    ]
    if issues:
        for check in issues[:12]:
            lines.append(f"- **{str(check['status']).upper()}** `{check['subject']}` {check['title']}: {check['message']}")
    else:
        lines.append("- No failing or warning checks found.")
    lines.extend(["", "## Domains", ""])
    domains = [item for item in _as_list(report.get("domains")) if isinstance(item, Mapping)]
    for item in domains:
        statuses = summarize_checks(list(item.get("checks") or []))
        lines.append(
            f"- `{item['domain']}`: {statuses['pass']} pass, {statuses['warn']} warn, "
            f"{statuses['fail']} fail, {statuses['skipped']} skipped"
        )
    if not domains:
        lines.append("- No domains were returned by MCP.")
    sender = _as_mapping(report.get("sender"))
    short_links = _as_mapping(report.get("shortLinks"))
    lines.extend(
        [
            "",
            "## Sender And Links",
            "",
            f"- Sender domains: {', '.join(f'`{domain}`' for domain in sender.get('domains', [])) or 'none'}",
            f"- Short-link domains: {', '.join(f'`{domain}`' for domain in short_links.get('domains', [])) or 'none'}",
            "",
        ]
    )
    return "\n".join(lines)

def _as_mapping(value: Any) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}

def _as_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if value is None:
        return []
    return [value]


def export_audit(payload: dict, *, organization_id: str, output_dir: Path) -> tuple[Path, Path]:
    audit = payload.get("audit")
    if not isinstance(audit, dict):
        raise ValueError("The tool result must include a completed server audit")
    if (
        not re.fullmatch(r"[0-9]+", organization_id)
        or str(payload.get("orgId")) != organization_id
        or str(audit.get("orgId")) != organization_id
    ):
        raise ValueError("The report must belong to the selected organization")
    generated_at = audit.get("generatedAt")
    if not isinstance(generated_at, str) or not re.fullmatch(r"[0-9T:Z.+-]{1,48}", generated_at):
        raise ValueError("The server audit must identify its generation time")
    checks = audit.get("checks")
    summary = audit.get("summary")
    if (
        not isinstance(summary, dict)
        or not isinstance(checks, list)
        or summary.get("total") != len(checks)
        or not summary.get("overallStatus")
    ):
        raise ValueError("The server audit has an incomplete check list or summary")
    lines = ["## Checks", ""]
    fields = ("subject", "title", "status", "message")
    for check in checks:
        if not isinstance(check, dict) or not all(isinstance(check.get(key), str) for key in fields):
            raise ValueError("The server audit contains an incomplete finding")
        lines.append(f"- **{check['status']}** `{check['subject']}` — {check['title']}. {check['message']}")
        if check.get("recommendation"):
            lines.append(f"  {check['recommendation']}")
    if not checks:
        lines.append("No checks were returned.")
    timestamp = re.sub(r"[^0-9A-Za-z]", "", generated_at)
    stem = f"technical_setup_{organization_id}_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)
    markdown_path, json_path = output_dir / f"{stem}.md", output_dir / f"{stem}.json"
    markdown_path.write_text(render_markdown(audit) + "\n" + "\n".join(lines) + "\n", encoding="utf-8")
    json_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return markdown_path, json_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--organization-id", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("The tool result must be a JSON object")
        paths = export_audit(payload, organization_id=args.organization_id, output_dir=args.output_dir)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Unable to export deliverability audit: {error}\n")
    print(*paths, sep="\n")


if __name__ == "__main__":
    main()

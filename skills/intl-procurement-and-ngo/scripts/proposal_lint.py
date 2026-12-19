#!/usr/bin/env python3
"""Two-Envelope Technical Proposal Compliance & Budget Guardrail Linter.

Scans technical proposal drafts (Markdown/Text) for:
1. Fatal Two-Envelope disqualification triggers (leaked currency symbols, fee rates, financial totals).
2. Unresolved placeholder or unverified-claim markers ([TBD], [TODO], [UNVERIFIED], XXX).
3. Optional indirect-cost rate cap verification (e.g., UN IP 7%, MOFA N-ren 5%/10%).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PRICE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "currency_amount",
        re.compile(
            r"(?:US\$|\$|USD|EUR|€|JPY|¥|GBP|£)\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:USD|EUR|JPY|万円|億円|米ドル)",
            re.IGNORECASE,
        ),
    ),
    (
        "rate_leak",
        re.compile(
            r"\b(?:daily\s+rate|man-month\s+rate|person-month\s+rate|hourly\s+rate|total\s+bid\s+price|financial\s+offer|人月単価|日額単価|提案金額|見積総額)\b",
            re.IGNORECASE,
        ),
    ),
]

PLACEHOLDER_PATTERN = re.compile(
    r"\[(?:TBD|TODO|UNVERIFIED|INSERT|要確認|未定|仮置き)[^\]]*\]|\bTBD\b|\bFIXME\b",
    re.IGNORECASE,
)

PAST_PERF_CONTEXT = re.compile(
    r"(?:past\s+performance|contract\s+value|reference\s+project|donor\s+budget|既往実績|過去契約額|事業規模実績)",
    re.IGNORECASE,
)


def lint_technical_file(path: Path, allow_past_perf_amounts: bool = True) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    lines = path.read_text(encoding="utf-8").splitlines()

    for idx, line in enumerate(lines, start=1):
        for kind, pat in PRICE_PATTERNS:
            for match in pat.finditer(line):
                if kind == "currency_amount" and allow_past_perf_amounts and PAST_PERF_CONTEXT.search(line):
                    findings.append(
                        {
                            "file": str(path),
                            "line": idx,
                            "severity": "WARNING",
                            "rule": "past_performance_amount_verify",
                            "match": match.group(0),
                            "message": "Currency figure detected on a past-performance line; verify it is historical contract value only, NEVER current bid pricing.",
                        }
                    )
                else:
                    findings.append(
                        {
                            "file": str(path),
                            "line": idx,
                            "severity": "CRITICAL",
                            "rule": f"two_envelope_{kind}",
                            "match": match.group(0),
                            "message": "Potential financial/pricing leak inside Technical Proposal (fatal Two-Envelope disqualification risk).",
                        }
                    )

        for match in PLACEHOLDER_PATTERN.finditer(line):
            findings.append(
                {
                    "file": str(path),
                    "line": idx,
                    "severity": "CRITICAL",
                    "rule": "unresolved_placeholder",
                    "match": match.group(0),
                    "message": "Unresolved placeholder or unverified claim marker must be resolved before submission.",
                }
            )

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lint Technical Proposal files for Two-Envelope price leaks, placeholders, and indirect cost caps."
    )
    parser.add_argument("paths", nargs="*", help="Markdown/text files or directories of the Technical Proposal")
    parser.add_argument(
        "--strict-no-currency",
        action="store_true",
        help="Treat even historical past-performance currency figures as CRITICAL",
    )
    parser.add_argument("--direct-cost", type=float, default=None, help="Optional: Direct programme cost total")
    parser.add_argument("--indirect-cost", type=float, default=None, help="Optional: Indirect/overhead cost total")
    parser.add_argument(
        "--max-indirect-pct",
        type=float,
        default=None,
        help="Optional: Donor cap on indirect cost %% (e.g. 7.0 for UN IP, 5.0 for MOFA N-ren base)",
    )
    parser.add_argument("--json", action="store_true", help="Output JSON report")

    args = parser.parse_args()

    target_files: list[Path] = []
    for raw in args.paths:
        p = Path(raw)
        if p.is_dir():
            target_files.extend(sorted(x for x in p.rglob("*") if x.is_file() and x.suffix.lower() in {".md", ".txt"}))
        elif p.is_file():
            target_files.append(p)
        else:
            print(f"Path not found: {raw}", file=sys.stderr)
            return 2

    all_findings: list[dict[str, Any]] = []
    for f in target_files:
        all_findings.extend(lint_technical_file(f, allow_past_perf_amounts=not args.strict_no_currency))

    budget_check: dict[str, Any] | None = None
    if args.direct_cost is not None and args.indirect_cost is not None:
        if args.direct_cost <= 0:
            print("--direct-cost must be > 0", file=sys.stderr)
            return 2
        pct = (args.indirect_cost / args.direct_cost) * 100.0
        exceeded = args.max_indirect_pct is not None and pct > args.max_indirect_pct + 1e-9
        budget_check = {
            "direct_cost": args.direct_cost,
            "indirect_cost": args.indirect_cost,
            "indirect_pct_of_direct": round(pct, 3),
            "max_indirect_pct": args.max_indirect_pct,
            "status": "CRITICAL" if exceeded else "PASS",
        }
        if exceeded:
            all_findings.append(
                {
                    "file": "<budget>",
                    "line": 0,
                    "severity": "CRITICAL",
                    "rule": "indirect_cost_cap_exceeded",
                    "match": f"{pct:.2f}% > {args.max_indirect_pct:.2f}%",
                    "message": "Indirect cost exceeds donor cap; reclassify justifiable project-dedicated items to Direct Programme Costs or adjust rate.",
                }
            )

    critical_count = sum(1 for x in all_findings if x["severity"] == "CRITICAL")
    warning_count = sum(1 for x in all_findings if x["severity"] == "WARNING")

    report = {
        "status": "FAIL" if critical_count > 0 else "PASS",
        "files_scanned": len(target_files),
        "critical_count": critical_count,
        "warning_count": warning_count,
        "budget_check": budget_check,
        "findings": all_findings,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"=== Technical Proposal Compliance Lint: {report['status']} ===")
        print(f"Files scanned: {len(target_files)} | Critical: {critical_count} | Warnings: {warning_count}")
        if budget_check:
            print(
                f"Indirect Cost: {budget_check['indirect_pct_of_direct']:.2f}% of direct cost "
                f"(Cap: {budget_check['max_indirect_pct']}%) -> {budget_check['status']}"
            )
        for item in all_findings:
            loc = f"{item['file']}:{item['line']}" if item["line"] else item["file"]
            print(f"[{item['severity']}] {loc} ({item['rule']}): '{item['match']}' -> {item['message']}")

    return 1 if critical_count > 0 else 0


if __name__ == "__main__":
    sys.exit(main())

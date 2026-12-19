#!/usr/bin/env python3
"""Validate SKILL.md frontmatter, progressive-disclosure size budget, relative references, and helper scripts."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "intl-procurement-and-ngo"
SKILL_MD = SKILL_DIR / "SKILL.md"
RESERVED_NAMES = {"status", "review", "init", "resume", "config", "help", "login", "logout"}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("SKILL.md YAML frontmatter closing '---' not found")
    raw_fm = text[4:end]
    body = text[end + 5 :]
    data: dict[str, str] = {}
    for line in raw_fm.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data, body


def main() -> int:
    errors: list[str] = []

    if not SKILL_MD.is_file():
        print(f"[FAIL] Missing {SKILL_MD}", file=sys.stderr)
        return 1

    text = SKILL_MD.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except ValueError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,62}", name):
        errors.append(f"Invalid skill name '{name}'")
    if name in RESERVED_NAMES:
        errors.append(f"Skill name '{name}' shadows a built-in command")
    if len(desc) < 80:
        errors.append("Frontmatter 'description' is too short; include clear 'Use when...' & trigger keywords")

    line_count = len(text.splitlines())
    if line_count > 250:
        errors.append(f"SKILL.md has {line_count} lines (>250); keep SKILL.md lean for progressive disclosure")

    # Verify all backticked references/*.md and scripts/*.py exist
    for rel in re.findall(r"(?:references/[a-zA-Z0-9_.-]+\.md|scripts/[a-zA-Z0-9_.-]+\.py)", body):
        candidate = SKILL_DIR / rel
        if not candidate.is_file():
            errors.append(f"Referenced path in SKILL.md does not exist: {candidate}")

    # Verify marketplace.json validity
    mp_path = REPO_ROOT / ".claude-plugin" / "marketplace.json"
    if not mp_path.is_file():
        errors.append("Missing .claude-plugin/marketplace.json")
    else:
        mp = json.loads(mp_path.read_text(encoding="utf-8"))
        for plugin in mp.get("plugins", []):
            for sk in plugin.get("skills", []):
                if not (REPO_ROOT / sk / "SKILL.md").is_file():
                    errors.append(f"marketplace.json skill path invalid: {sk}")

    # Smoke-test helper scripts
    scorer = SKILL_DIR / "scripts" / "bid_scorer.py"
    linter = SKILL_DIR / "scripts" / "proposal_lint.py"
    res1 = subprocess.run(
        [
            sys.executable,
            str(scorer),
            "--tech-score",
            "86",
            "--price",
            "420000",
            "--rival-tech",
            "80",
            "--rival-price",
            "360000",
            "--tech-weight",
            "0.80",
            "--fit-scores",
            "4,4,4,5,5,3,5",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if res1.returncode != 0:
        errors.append(f"bid_scorer.py smoke test failed: {res1.stderr}")
    else:
        parsed = json.loads(res1.stdout)
        if parsed["our_qcbs"]["combined_score"] <= parsed["rival_qcbs"]["combined_score"]:
            errors.append("bid_scorer.py math check unexpected result")

    res2 = subprocess.run(
        [sys.executable, str(linter), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res2.returncode != 0:
        errors.append(f"proposal_lint.py --help failed: {res2.stderr}")

    if errors:
        print("[FAIL] Skill validation errors:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    ref_files = sorted((SKILL_DIR / "references").glob("*.md"))
    print(f"[PASS] Skill '{name}' validated successfully!")
    print(f"  - SKILL.md lines      : {line_count} (Progressive Disclosure compliant)")
    print(f"  - Reference files     : {len(ref_files)} ({', '.join(p.name for p in ref_files)})")
    print("  - Helper CLI scripts  : bid_scorer.py, proposal_lint.py (smoke-tested)")
    print("  - Marketplace manifest: .claude-plugin/marketplace.json (valid)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

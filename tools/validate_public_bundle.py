#!/usr/bin/env python3
"""Validate the public repository bundle using only the Python standard library."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "verify-credit-revenue"
REQUIRED = [
    SKILL / "SKILL.md",
    SKILL / "agents" / "openai.yaml",
    SKILL / "scripts" / "calculate_revenue_risk.py",
    SKILL / "assets" / "revenue-verification-report.docx",
    SKILL / "assets" / "revenue-verification-workpapers.xlsx",
    ROOT / "examples" / "scoring-input.example.json",
    ROOT / "LICENSE",
]
PUBLIC_BLOCKLIST = (
    "江苏" + "苏商" + "银行",
    "苏商" + "银行",
)


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_required() -> None:
    missing = [str(path.relative_to(ROOT)) for path in REQUIRED if not path.is_file()]
    if missing:
        fail("missing required files: " + ", ".join(missing))


def check_frontmatter_and_links() -> None:
    path = SKILL / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, flags=re.DOTALL)
    if not match:
        fail("SKILL.md frontmatter is missing")
    frontmatter = match.group(1)
    if not re.search(r"(?m)^name:\s*verify-credit-revenue\s*$", frontmatter):
        fail("unexpected skill name")
    if not re.search(r"(?m)^description:\s*\S", frontmatter):
        fail("skill description is missing")
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
        if "://" in target or target.startswith("#"):
            continue
        resolved = (SKILL / target.split("#", 1)[0]).resolve()
        if not resolved.exists():
            fail(f"broken SKILL.md link: {target}")


def check_office_assets() -> None:
    for relative in (
        "assets/revenue-verification-report.docx",
        "assets/revenue-verification-workpapers.xlsx",
    ):
        path = SKILL / relative
        if not zipfile.is_zipfile(path):
            fail(f"invalid Office container: {relative}")


def check_score_script() -> None:
    command = [
        sys.executable,
        str(SKILL / "scripts" / "calculate_revenue_risk.py"),
        str(ROOT / "examples" / "scoring-input.example.json"),
    ]
    completed = subprocess.run(command, check=False, capture_output=True, text=True)
    if completed.returncode != 0:
        fail("score script failed: " + completed.stderr.strip())
    result = json.loads(completed.stdout)
    if result.get("ok") is not True:
        fail("score script did not return ok=true")
    if not 0 <= result["rrs"]["score"] <= 100 or not 0 <= result["ecs"]["score"] <= 100:
        fail("score is outside 0-100")


def check_public_markers() -> None:
    text_extensions = {".md", ".py", ".json", ".yaml", ".yml", ".txt"}
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in text_extensions:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for marker in PUBLIC_BLOCKLIST:
            if marker in text and path.name != "validate_public_bundle.py":
                fail(f"blocked public marker in {path.relative_to(ROOT)}: {marker}")


def main() -> int:
    check_required()
    check_frontmatter_and_links()
    check_office_assets()
    check_score_script()
    check_public_markers()
    print("OK: public bundle validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Automated Harness quality, hygiene, link, and privacy gate for taurus-agent-architecture."""
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    ".gitignore",
    ".harness/README.md",
    ".harness/STATE.md",
    ".harness/ROADMAP.md",
    ".harness/REPO-TOPOLOGY.md",
    ".harness/CHANGELOG.md",
    ".harness/HANDOFF.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/workflows/harness-check.yml",
    "docs/overview/COMPETITIVENESS.md",
    "docs/overview/PROBLEM-ANALYSIS.md",
    "docs/overview/EVOLUTION.md",
    "docs/principles/ENGINEERING-PRINCIPLES.md",
    "docs/architecture/README.md",
    "docs/architecture/00-master-architecture.md",
    "docs/architecture/09-mvp-loop-bootstrap.md",
    "docs/architecture/10-multi-engine-kb-sharing.md",
    "docs/architecture/11-frontend-ux-answer-template-and-ops-portal.md",
    "docs/architecture/12-evaluation-engineering-and-code-audit.md",
    "docs/plans/README.md",
    "docs/plans/contextbase-dual-write.md",
    "docs/plans/master-tasks.csv",
    "docs/playbooks/README.md",
    "docs/adr/README.md",
]

MAX_LINES = {
    "README.md": 210,
    "AGENTS.md": 120,
    ".harness/STATE.md": 140,
}

MAX_FILE_BYTES = 2 * 1024 * 1024  # 2 MiB hard cap

DISALLOWED_EXTENSIONS = {
    ".pptx", ".ppt", ".mp4", ".webm", ".mov", ".avi",
    ".sqlite", ".sqlite3", ".db", ".zip", ".tar", ".gz", ".tgz", ".7z",
}

# Privacy, local machine, and raw internal dump redlines (skip self-check on this script)
FORBIDDEN_PATTERNS = [
    ("local_home_path", re.compile(r"/home/[a-zA-Z0-9._-]+/|/root/[a-zA-Z0-9._-]+")),
    ("local_loopback_port", re.compile(r"127\.0\.0\.1:\d+|localhost:\d+")),
    ("raw_internal_calibration", re.compile(r"INTERNAL-EVAL-CALIBRATION|INTERNAL_REPORTED|USER_REPORTED|BASE-01|FOLLOWUP-01|internal-calibration")),
    ("raw_internal_telemetry_dump", re.compile(r"9,?824|2,?286|417\s*次|215\s*次|1,?120\s*条|pilot_42|14\.8%|8\.2%|7\.2%|92\.8%")),
    ("old_repo_issue_link", re.compile(r"business-agent-engineering/issues/|business-agent-engineering/blob/")),
    ("old_archive_dirs", re.compile(r"session-archives/|source/dialogue\.md")),
    ("personal_real_name", re.compile(r"马明迪|(?<!告警)(?<!流量)洪峰(?!限流|演进)")),
]

LINK_RE = re.compile(r"!?\[[^\]]+\]\(([^)]+)\)")


def check_required_files(errors: list[str]) -> None:
    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            errors.append(f"MISSING required file: {rel}")


def check_line_limits(errors: list[str]) -> None:
    for rel, limit in MAX_LINES.items():
        p = ROOT / rel
        if p.is_file():
            n = len(p.read_text(encoding="utf-8").splitlines())
            if n > limit:
                errors.append(f"LINE LIMIT EXCEEDED: {rel} has {n} lines (max {limit}; keep entry docs overwrite-only)")


def check_file_sizes_and_types(errors: list[str]) -> None:
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if p.suffix.lower() in DISALLOWED_EXTENSIONS:
            errors.append(f"DISALLOWED BINARY/ARCHIVE TYPE: {rel}")
        size = p.stat().st_size
        if size > MAX_FILE_BYTES:
            errors.append(f"FILE TOO LARGE ({size} bytes > {MAX_FILE_BYTES}): {rel}")


def check_links_and_redlines(errors: list[str]) -> None:
    for p in sorted(ROOT.rglob("*")):
        if ".git" in p.parts or not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if p.suffix.lower() not in {".md", ".csv", ".yml", ".yaml", ".txt"}:
            continue
        text = p.read_text(encoding="utf-8")

        # 1. Privacy / local / raw internal dump redline scan
        # Allow AGENTS.md and .harness/REPO-TOPOLOGY.md to mention policy examples cleanly
        for rule_name, pat in FORBIDDEN_PATTERNS:
            for idx, line in enumerate(text.splitlines(), 1):
                if pat.search(line):
                    # Allow AGENTS.md example syntax `/home/...` (already excluded by regex) and `127.0.0.1:...` (excluded since no digits)
                    errors.append(f"REDLINE [{rule_name}] in {rel}:{idx}: {line.strip()[:120]}")

        # 2. Relative markdown link resolution
        if p.suffix.lower() == ".md":
            # Strip fenced code blocks before checking links
            cleaned = re.sub(r"```[\s\S]*?```", "", text)
            for match in LINK_RE.finditer(cleaned):
                target = match.group(1).strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = target.split("#", 1)[0].split("?", 1)[0]
                if not target_path:
                    continue
                resolved = (p.parent / target_path).resolve()
                if not resolved.exists():
                    errors.append(f"BROKEN LINK in {rel}: ({target}) -> {resolved}")


def check_csv(errors: list[str]) -> None:
    csv_path = ROOT / "docs/plans/master-tasks.csv"
    if not csv_path.is_file():
        return
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if len(rows) < 2:
        errors.append("CSV EMPTY: docs/plans/master-tasks.csv")
        return
    header_len = len(rows[0])
    for i, row in enumerate(rows[1:], 2):
        if len(row) != header_len:
            errors.append(f"CSV COLUMN MISMATCH in docs/plans/master-tasks.csv:{i} ({len(row)} != {header_len})")


def main() -> int:
    errors: list[str] = []
    check_required_files(errors)
    check_line_limits(errors)
    check_file_sizes_and_types(errors)
    check_links_and_redlines(errors)
    check_csv(errors)

    if errors:
        print(f"HARNESS CHECK FAILED ({len(errors)} issue(s)):")
        for e in errors:
            print(f"  - {e}")
        return 1

    md_count = len(list(ROOT.rglob("*.md")))
    total_files = len([p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts])
    total_kb = sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts) / 1024
    print(f"HARNESS CHECK PASSED: {total_files} files ({md_count} markdown), {total_kb:.1f} KiB total, 0 broken links, 0 redline violations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

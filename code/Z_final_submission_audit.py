"""Final submission audit for the POLI3148 ACLED Sudan project."""

from __future__ import annotations

import csv
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
TXT_PATH = TABLE_DIR / "final_submission_audit.txt"
CSV_PATH = TABLE_DIR / "final_submission_audit.csv"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def add(results: list[dict[str, str]], check_name: str, status: str, details: str) -> None:
    results.append({"check_name": check_name, "status": status, "details": details})


def gitignore_lines() -> list[str]:
    text = read_text(PROJECT_ROOT / ".gitignore")
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def ignored_by_simple_rules(path: str, patterns: list[str]) -> bool:
    normalized = path.replace("\\", "/")
    for pattern in patterns:
        pat = pattern.replace("\\", "/")
        if pat.endswith("/"):
            if normalized == pat.rstrip("/") or normalized.startswith(pat):
                return True
        elif pat == normalized:
            return True
        elif "*" in pat:
            regex = "^" + re.escape(pat).replace("\\*", "[^/]*") + "$"
            if re.match(regex, normalized):
                return True
    return False


def main() -> int:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, str]] = []

    required_files = [
        "README.md",
        "note_on_ai_use.md",
        "requirements.txt",
        "AGENTS.md",
        "PROJECT_PLAN.md",
        "data/raw/acled_sudan_2022_2025.csv",
        "data/processed/acled_sudan_clean.csv",
        "code/00_raw_data_audit.py",
        "code/01_data_cleaning.ipynb",
        "code/02_exploratory_analysis.ipynb",
        "code/03_main_analysis.ipynb",
        "code/Z_generate_report.py",
        "docs/index.html",
        "outputs/tables/report_generation_diagnostics.txt",
        "outputs/tables/main_findings_for_report.csv",
        "outputs/tables/main_analysis_summary.txt",
    ]

    for rel_path in required_files:
        path = PROJECT_ROOT / rel_path
        add(
            results,
            f"required_file_exists:{rel_path}",
            "PASS" if path.exists() else "FAIL",
            "Found." if path.exists() else "Missing required file.",
        )

    html_path = PROJECT_ROOT / "docs" / "index.html"
    html = read_text(html_path)
    add(
        results,
        "html_exists_nonempty",
        "PASS" if html_path.exists() and html_path.stat().st_size > 0 else "FAIL",
        f"Size: {html_path.stat().st_size:,} bytes." if html_path.exists() else "Missing docs/index.html.",
    )
    html_checks = [
        ("html_no_cdn_plotly", "cdn.plot.ly", False),
        ("html_no_qa_defense", "Q&A defense", False),
        ("html_no_confirmed_deaths", "confirmed deaths", False),
        ("html_contains_reported_fatalities", "reported fatalities", True),
    ]
    for check_name, needle, should_contain in html_checks:
        contains = needle.lower() in html.lower()
        add(
            results,
            check_name,
            "PASS" if contains == should_contain else "FAIL",
            f"Contains {needle!r}: {contains}.",
        )

    absolute_path_patterns = [
        r"[A-Za-z]:\\(?:Users|Program Files|Windows|tmp|Temp)\\",
        r"[A-Za-z]:/(?:Users|Program Files|Windows|tmp|Temp)/",
        r"C:/Users",
        r"C:\\Users",
    ]
    absolute_path_found = any(re.search(pattern, html) for pattern in absolute_path_patterns)
    add(
        results,
        "html_no_absolute_windows_paths",
        "PASS" if not absolute_path_found else "FAIL",
        f"Absolute local Windows path pattern found: {absolute_path_found}.",
    )

    readme_path = PROJECT_ROOT / "README.md"
    readme = read_text(readme_path)
    readme_requirements = [
        ("readme_project_title", "From Capital Battle to Multi-Regional War"),
        ("readme_research_question", "How did the April 2023 outbreak of war transform the geography and civilian impact of political violence in Sudan?"),
        ("readme_acled", "ACLED"),
        ("readme_reported_fatalities", "reported fatalities"),
        ("readme_how_to_reproduce", "How to Reproduce"),
        ("readme_uid", "UID: 3036674912"),
    ]
    for check_name, needle in readme_requirements:
        add(
            results,
            check_name,
            "PASS" if needle in readme else "FAIL",
            f"Contains {needle!r}: {needle in readme}.",
        )

    note_path = PROJECT_ROOT / "note_on_ai_use.md"
    add(
        results,
        "note_on_ai_use_exists_only",
        "PASS" if note_path.exists() else "FAIL",
        "File exists; content quality intentionally not evaluated in this phase." if note_path.exists() else "Missing note_on_ai_use.md.",
    )

    requirements = read_text(PROJECT_ROOT / "requirements.txt").lower()
    required_packages = ["pandas", "numpy", "plotly", "jupyter", "nbformat", "matplotlib", "jinja2", "markdown", "kaleido"]
    for package in required_packages:
        add(
            results,
            f"requirements_contains:{package}",
            "PASS" if package in requirements else "FAIL",
            f"{package} listed: {package in requirements}.",
        )

    patterns = gitignore_lines()
    add(
        results,
        "gitignore_tmp_ignored",
        "PASS" if ".tmp/" in patterns or ".tmp" in patterns else "FAIL",
        f".tmp ignored: {'.tmp/' in patterns or '.tmp' in patterns}.",
    )
    not_ignored_targets = [
        "data/raw/acled_sudan_2022_2025.csv",
        "docs/index.html",
        "outputs/tables/",
    ]
    for target in not_ignored_targets:
        ignored = ignored_by_simple_rules(target, patterns)
        add(
            results,
            f"gitignore_not_ignored:{target}",
            "PASS" if not ignored else "FAIL",
            f"Simple .gitignore rule check says ignored={ignored}.",
        )

    tmp_path = PROJECT_ROOT / ".tmp"
    add(
        results,
        "tmp_directory_not_required",
        "WARN" if tmp_path.exists() else "PASS",
        ".tmp exists locally but is ignored; remove it before zipped submission if required." if tmp_path.exists() else ".tmp directory is absent and not required.",
    )

    pass_count = sum(row["status"] == "PASS" for row in results)
    warn_count = sum(row["status"] == "WARN" for row in results)
    fail_count = sum(row["status"] == "FAIL" for row in results)

    with CSV_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["check_name", "status", "details"])
        writer.writeheader()
        writer.writerows(results)

    lines = [
        "Final Submission Audit",
        "======================",
        "",
        f"PASS: {pass_count}",
        f"WARN: {warn_count}",
        f"FAIL: {fail_count}",
        "",
        "Checks:",
    ]
    for row in results:
        lines.append(f"- [{row['status']}] {row['check_name']}: {row['details']}")
    TXT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"PASS: {pass_count}")
    print(f"WARN: {warn_count}")
    print(f"FAIL: {fail_count}")
    print("Audit outputs:")
    print(f"- {TXT_PATH.relative_to(PROJECT_ROOT)}")
    print(f"- {CSV_PATH.relative_to(PROJECT_ROOT)}")
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

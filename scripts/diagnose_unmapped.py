"""
Diagnostic script: identify all unmapped tests and produce JSON + CSV reports.

Run: python scripts/diagnose_unmapped.py

Outputs:
    reports/unmapped_test_cases.json
    reports/unmapped_test_cases.csv
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, ".")
from utils.coverage_metrics_report import CoverageMetricsReport, _FILE_TO_ENDPOINT

# ── Root-cause categories ─────────────────────────────────────────────────
# These are files that are genuinely non-API (unit/config tests) — no endpoint.
_NON_API_FILES = {
    "test_config.py",
    "test_validators.py",
}

# ── Reason classifier ─────────────────────────────────────────────────────
def _classify_reason(file_name: str, test_name: str, content: str) -> str:
    if file_name in _NON_API_FILES:
        return "Non-API / unit test — no endpoint applicable"
    if "ENDPOINT" in content and re.search(r"ENDPOINT\w*\s*=\s*[\"']", content):
        return "Endpoint stored in test-data class constant (not yet in _FILE_TO_ENDPOINT)"
    if re.search(r"self\.(ENDPOINT\w+)", content):
        return "Endpoint stored in class instance constant"
    if re.search(r"\.(get|post|put|patch|delete)\(\s*f[\"']", content):
        return "Endpoint built via f-string with runtime variable"
    if re.search(r"\.(get|post|put|patch|delete)\(\s*[\"']/", content):
        return "Endpoint is a direct string literal (file not in _FILE_TO_ENDPOINT)"
    return "Endpoint could not be inferred — file not in _FILE_TO_ENDPOINT"


def _sniff_endpoint(content: str) -> str:
    """Best-effort endpoint sniff from file source."""
    # Direct string literal calls
    hits = re.findall(
        r"\.(get|post|put|patch|delete)\(\s*[\"']([^\"']+)[\"']", content
    )
    if hits:
        method, path = hits[0]
        # Normalise dynamic segments
        path = re.sub(r"/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "/{id}", path)
        path = re.sub(r"/[A-Z]{2,}[0-9_]+", "/{id}", path)
        return f"{method.upper()} {path}"
    # Class constant ENDPOINT
    m = re.search(r"ENDPOINT\w*\s*=\s*[\"']([^\"']+)[\"']", content)
    if m:
        return f"<from class constant: {m.group(1)}>"
    return ""


def main() -> None:
    CoverageMetricsReport.collect_framework_inventory()
    inv = CoverageMetricsReport._framework_inventory
    unmapped = [t for t in inv if t["endpoint"] == "Not mapped"]

    print(f"Total tests in framework : {len(inv)}")
    print(f"Total unmapped           : {len(unmapped)}")
    print()

    # ── Load source files ────────────────────────────────────────────────
    file_content_cache: dict = {}
    for t in unmapped:
        fname = t["file_name"]
        if fname not in file_content_cache:
            candidates = list(Path("tests").rglob(fname))
            if candidates:
                file_content_cache[fname] = candidates[0].read_text(
                    encoding="utf-8", errors="replace"
                )
            else:
                file_content_cache[fname] = ""

    # ── Build diagnostic records ─────────────────────────────────────────
    records: list = []
    reason_counts: dict = defaultdict(int)

    for t in unmapped:
        fname   = t["file_name"]
        content = file_content_cache.get(fname, "")
        reason  = _classify_reason(fname, t["test_name"], content)
        ep_hint = _sniff_endpoint(content) if fname not in _NON_API_FILES else "N/A"

        # Build recommended marker
        if fname in _NON_API_FILES:
            recommended = "# No endpoint marker needed — non-API test"
        elif ep_hint.startswith("<"):
            recommended = (
                f'@pytest.mark.endpoint("{ep_hint.replace("<from class constant: ", "").rstrip(">")}")'
                f"  # verify method"
            )
        elif ep_hint:
            recommended = f'@pytest.mark.endpoint("{ep_hint}")'
        else:
            recommended = f'@pytest.mark.endpoint("METHOD /api/...")  # fill in manually'

        reason_counts[reason] += 1
        records.append({
            "file_path":        str(next(iter(Path("tests").rglob(fname)), fname)),
            "test_class":       t["nodeid"].split("::")[-2] if "::" in t["nodeid"] else "",
            "test_name":        t["test_name"],
            "service":          t["service"],
            "http_method":      t["http_method"],
            "endpoint":         "Not mapped",
            "endpoint_hint":    ep_hint,
            "reason":           reason,
            "recommended_marker": recommended,
        })

    # ── Print reason summary ─────────────────────────────────────────────
    print("REASON BREAKDOWN:")
    for reason, count in sorted(reason_counts.items(), key=lambda x: -x[1]):
        print(f"  {count:3d}  {reason}")
    print()

    # ── Write JSON ───────────────────────────────────────────────────────
    out_dir = Path("reports")
    out_dir.mkdir(exist_ok=True)

    json_path = out_dir / "unmapped_test_cases.json"
    json_path.write_text(
        json.dumps({"summary": dict(reason_counts), "tests": records}, indent=2),
        encoding="utf-8",
    )
    print(f"JSON written : {json_path}")

    # ── Write CSV ────────────────────────────────────────────────────────
    csv_path = out_dir / "unmapped_test_cases.csv"
    fieldnames = [
        "file_path", "test_class", "test_name", "service",
        "http_method", "endpoint", "endpoint_hint", "reason", "recommended_marker",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    print(f"CSV written  : {csv_path}")


if __name__ == "__main__":
    main()

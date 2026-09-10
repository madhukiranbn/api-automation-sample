"""
update_markers.py
=================
Updates pytest markers across ALL test files in the tests/ directory.

Rules applied:
  1.  Every API test → @pytest.mark.api
  2.  Happy-path tests → api + http + regression + positive + validation
  3.  Smoke tests → keep smoke, add positive + validation (no regression)
  4.  Negative tests → api + http + regression + negative + validation
  5.  Security tests → api + http + security + negative  (NO regression unless already present)
  6.  Performance tests → add @pytest.mark.performance
  7.  Exactly one HTTP method marker per test
  8.  Do NOT touch @pytest.mark.endpoint(...) or @pytest.mark.service(...)
  9.  No duplicate markers
  10. Enforce canonical marker order

Canonical order:
  api → get/post/put/patch/delete → smoke → regression → security
  → performance → positive → negative → validation
"""

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TESTS_DIR = Path(__file__).parent.parent / "tests"

NON_API_FILES = {"test_config.py", "test_validators.py"}

MARKER_ORDER = [
    "api",
    "get", "post", "put", "patch", "delete",
    "smoke",
    "regression",
    "security",
    "performance",
    "positive",
    "negative",
    "validation",
]

HTTP_MARKERS = {"get", "post", "put", "patch", "delete"}

# Infer HTTP method from file stem (longest-match first so test_bulk_delete_ beats test_delete_)
FILE_HTTP_HINTS = [
    ("test_bulk_delete_",   "delete"),
    ("test_bulk_release_",  "post"),
    ("test_bulk_order_lines_", "post"),
    ("test_get_",           "get"),
    ("test_post_",          "post"),
    ("test_put_",           "put"),
    ("test_patch_",         "patch"),
    ("test_delete_",        "delete"),
    ("test_create_",        "post"),
    ("test_update_",        "put"),
    ("test_release_",       "post"),
    ("test_add_",           "post"),
    ("test_device_configuration_", "post"),   # test_device_configuration_api.py → POST
    ("test_system_logic_",  "put"),
    ("test_system_company_", "put"),
    ("test_workstation_setup_", "get"),
    ("test_workstation_preferences_", "put"),
    ("test_tote_management_", "put"),
    ("test_location_assignment_", "put"),
    ("test_order_filters_", "get"),
]

NEGATIVE_KEYWORDS = [
    "invalid", "missing", "empty", "bad", "incorrect", "wrong",
    "unsupported", "unexpected", "not_found", "sql", "duplicate",
    "null", "blank", "malformed", "error", "no_body",
    "returns_400", "returns_404", "returns_409", "returns_500",
    "returns_415", "returns_422", "returns_405",
    "exceeding_max_length", "plaintext_id", "numeric_id",
    "special_chars_id", "special_chars_name", "numeric_name",
    "success_is_false",
]

SECURITY_KEYWORDS = [
    "without_auth", "unauthorized", "forbidden", "missing_token",
    "invalid_token", "expired_token", "access_denied", "permission",
]

PERFORMANCE_KEYWORDS = ["response_time", "performance"]

HAPPY_PATH_KEYWORDS = [
    "returns_200", "returns_success", "response_structure",
    "response_fields", "data_types", "persistence", "persists",
    "get_returns", "update_returns", "create_returns", "delete_returns",
    "_data_field_is_true", "_is_no_longer_accessible",
    "_includes_", "_have_", "_has_", "_all_items_",
    "_non_negative", "_is_list", "_is_non_negative",
    "generates_token",
    # content/value verification patterns
    "_contains_", "_data_contains_", "_request_type_echoed",
    "_returns_correct_", "_reflects_in_get", "_updated_entry_reflects",
    "_app_order_is_positive", "_fields_are_", "_fields_", "_is_valid",
    "_record_is_present", "_list_is_not_empty", "_count_is_",
    "_total_is_", "_pagination_", "_sorting_", "_all_sort_",
    "_all_lookup_", "_boolean_flags_", "_verify_each_item_",
    "_response_time", "_data_sections_", "_structure",
    "_filtered_by_", "_without_zone_filter_",
    "_records_total_", "_device_preference_",
    "_non_existing_name_response_structure",
    "_non_existing_id_response_structure",
    "_non_existing_name_never_returns_200",
    "_invalid_name_never_returns_200",
    "_invalid_id_never_returns_200",
    "_non_existing_id_never_returns_200",
]

# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------

# Simple marker:  @pytest.mark.foo   (no parentheses)
RE_SIMPLE_MARKER = re.compile(r'^(\s*)@pytest\.mark\.([A-Za-z0-9_]+)\s*$')

# Marker with args: @pytest.mark.foo(
RE_COMPLEX_MARKER_START = re.compile(r'^(\s*)@pytest\.mark\.([A-Za-z0-9_]+)\s*\(')

# Test function definition
RE_TEST_DEF = re.compile(r'^(\s*)(async\s+)?def\s+(test_[A-Za-z0-9_]+)\s*\(')

# ---------------------------------------------------------------------------
# Stats
# ---------------------------------------------------------------------------

stats = {
    "files_modified": 0,
    "tests_updated": 0,
    "smoke_tests_updated": 0,
    "regression_tests_updated": 0,
    "security_tests_updated": 0,
    "performance_tests_updated": 0,
    "positive_markers_added": 0,
    "negative_markers_added": 0,
    "validation_markers_added": 0,
    "files_skipped": 0,
    "modified_file_names": [],
    "skipped_file_names": [],
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _has(name: str, keywords: list) -> bool:
    n = name.lower()
    return any(k in n for k in keywords)


def _infer_http(file_stem: str, existing: set) -> str | None:
    """Return the single HTTP method to use."""
    http_in = existing & HTTP_MARKERS
    if len(http_in) == 1:
        return next(iter(http_in))
    if len(http_in) > 1:
        for m in MARKER_ORDER:
            if m in http_in:
                return m
    # Infer from file stem
    stem = file_stem.lower()
    for prefix, method in FILE_HTTP_HINTS:
        if stem.startswith(prefix):
            return method
    return None


def _desired_markers(test_name: str, file_stem: str, existing: set) -> list:
    """Compute the complete, ordered marker list for a test."""
    markers = set(existing)

    # Rule 1 – api
    markers.add("api")

    # Rule 7 – exactly one HTTP marker
    http = _infer_http(file_stem, markers)
    if http:
        markers -= HTTP_MARKERS
        markers.add(http)

    name = test_name.lower()
    is_security    = _has(name, SECURITY_KEYWORDS)
    is_negative    = _has(name, NEGATIVE_KEYWORDS)
    is_performance = _has(name, PERFORMANCE_KEYWORDS)
    is_smoke       = "smoke" in markers
    is_happy       = _has(name, HAPPY_PATH_KEYWORDS) or is_smoke

    # Rule 5 – security
    if is_security:
        markers.add("security")
        markers.add("negative")
        # Do NOT add regression unless already present

    # Rule 4 – negative (non-security)
    if is_negative and not is_security:
        markers.add("regression")
        markers.add("negative")
        markers.add("validation")

    # Rule 6 – performance
    if is_performance:
        markers.add("performance")

    # Rule 2 – happy path (non-security, non-negative)
    if is_happy and not is_security and not is_negative:
        if not is_smoke:
            markers.add("regression")
        markers.add("positive")
        markers.add("validation")

    # Rule 3 – smoke also gets positive + validation
    if is_smoke:
        markers.add("positive")
        markers.add("validation")

    # Build ordered list
    return [m for m in MARKER_ORDER if m in markers]


# ---------------------------------------------------------------------------
# File tokeniser
# ---------------------------------------------------------------------------

class _Token:
    """Represents a line range in the source file."""
    __slots__ = ("kind", "start", "end", "marker_name", "indent")
    # kind: "simple_marker" | "complex_marker" | "test_def" | "other"

    def __init__(self, kind, start, end, marker_name=None, indent=""):
        self.kind = kind
        self.start = start          # 0-based line index (inclusive)
        self.end = end              # 0-based line index (inclusive)
        self.marker_name = marker_name
        self.indent = indent


def _tokenise(lines: list[str]) -> list[_Token]:
    """
    Walk through lines and produce tokens.
    Multi-line complex markers (parametrize etc.) are collapsed into one token.
    """
    tokens = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]

        m_test = RE_TEST_DEF.match(line)
        if m_test:
            tokens.append(_Token("test_def", i, i, indent=m_test.group(1)))
            i += 1
            continue

        m_simple = RE_SIMPLE_MARKER.match(line)
        if m_simple:
            tokens.append(_Token(
                "simple_marker", i, i,
                marker_name=m_simple.group(2),
                indent=m_simple.group(1),
            ))
            i += 1
            continue

        m_complex = RE_COMPLEX_MARKER_START.match(line)
        if m_complex:
            # Consume until parentheses are balanced
            depth = line.count("(") - line.count(")")
            j = i
            while depth > 0 and j + 1 < n:
                j += 1
                depth += lines[j].count("(") - lines[j].count(")")
            tokens.append(_Token(
                "complex_marker", i, j,
                marker_name=m_complex.group(2),
                indent=m_complex.group(1),
            ))
            i = j + 1
            continue

        tokens.append(_Token("other", i, i))
        i += 1

    return tokens


# ---------------------------------------------------------------------------
# Core file processor
# ---------------------------------------------------------------------------

def process_file(filepath: Path) -> bool:
    source = filepath.read_text(encoding="utf-8")
    lines = source.splitlines(keepends=True)
    file_stem = filepath.stem

    tokens = _tokenise(lines)
    n_tok = len(tokens)

    # We'll build a new list of lines by deciding for each test_def token
    # what markers to emit above it.
    # Collect (test_def_token_index, desired_markers, existing_simple_set) tuples.

    changes: list[tuple] = []  # (test_def_tok_idx, desired, existing_simple, added)

    for ti, tok in enumerate(tokens):
        if tok.kind != "test_def":
            continue

        test_name = lines[tok.start]
        m = RE_TEST_DEF.match(test_name)
        test_name_str = m.group(3)

        # Scan backwards for the contiguous marker block
        j = ti - 1
        block: list[_Token] = []
        while j >= 0 and tokens[j].kind in ("simple_marker", "complex_marker"):
            block.insert(0, tokens[j])
            j -= 1

        existing_simple = {t.marker_name for t in block if t.kind == "simple_marker"}
        desired = _desired_markers(test_name_str, file_stem, existing_simple)

        # Check if a change is needed
        current_ordered = [t.marker_name for t in block if t.kind == "simple_marker"]
        if current_ordered == desired:
            continue  # already correct

        added = set(desired) - existing_simple
        changes.append((ti, desired, existing_simple, block, added))

    if not changes:
        return False

    # Apply changes: rebuild lines
    # Build a set of line-index ranges to delete (old simple markers)
    # and a map of test_def line index → new marker lines to insert before it.

    lines_to_delete: set[int] = set()
    insertions: dict[int, list[str]] = {}  # line_idx → list of new marker lines

    for (ti, desired, existing_simple, block, added) in changes:
        test_def_tok = tokens[ti]
        indent = test_def_tok.indent

        # Delete old simple marker lines
        for t in block:
            if t.kind == "simple_marker":
                for li in range(t.start, t.end + 1):
                    lines_to_delete.add(li)

        # Find the insertion point:
        # Right before the test def line, but AFTER any complex markers in the block.
        # The complex markers stay in place; we insert simple markers just before the def.
        insert_before_line = test_def_tok.start

        # If there are complex markers in the block, insert simple markers
        # BEFORE the first complex marker (so order is: simple markers, complex, def)
        complex_in_block = [t for t in block if t.kind == "complex_marker"]
        if complex_in_block:
            insert_before_line = complex_in_block[0].start

        new_marker_lines = [f"{indent}@pytest.mark.{m}\n" for m in desired]
        insertions[insert_before_line] = new_marker_lines

        # Update stats
        stats["tests_updated"] += 1
        if "smoke" in desired:
            stats["smoke_tests_updated"] += 1
        if "regression" in added:
            stats["regression_tests_updated"] += 1
        if "security" in desired and "security" in added:
            stats["security_tests_updated"] += 1
        if "performance" in desired:
            stats["performance_tests_updated"] += 1
        if "positive" in added:
            stats["positive_markers_added"] += 1
        if "negative" in added:
            stats["negative_markers_added"] += 1
        if "validation" in added:
            stats["validation_markers_added"] += 1

    # Rebuild lines
    new_lines = []
    for li, line in enumerate(lines):
        if li in insertions:
            new_lines.extend(insertions[li])
        if li not in lines_to_delete:
            new_lines.append(line)

    new_source = "".join(new_lines)
    if new_source == source:
        return False

    filepath.write_text(new_source, encoding="utf-8")
    stats["files_modified"] += 1
    stats["modified_file_names"].append(str(filepath.relative_to(TESTS_DIR.parent)))
    return True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    test_files = sorted(TESTS_DIR.rglob("test_*.py"))

    for fp in test_files:
        if fp.name in NON_API_FILES:
            stats["files_skipped"] += 1
            stats["skipped_file_names"].append(str(fp.relative_to(TESTS_DIR.parent)))
            continue

        try:
            process_file(fp)
        except Exception as exc:
            print(f"ERROR processing {fp.name}: {exc}", file=sys.stderr)
            import traceback
            traceback.print_exc()
            stats["files_skipped"] += 1
            stats["skipped_file_names"].append(str(fp.relative_to(TESTS_DIR.parent)))

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("MARKER UPDATE SUMMARY")
    print("=" * 60)
    print(f"Files modified:            {stats['files_modified']}")
    print(f"Tests updated:             {stats['tests_updated']}")
    print(f"Smoke tests updated:       {stats['smoke_tests_updated']}")
    print(f"Regression tests updated:  {stats['regression_tests_updated']}")
    print(f"Security tests updated:    {stats['security_tests_updated']}")
    print(f"Performance tests updated: {stats['performance_tests_updated']}")
    print(f"Positive markers added:    {stats['positive_markers_added']}")
    print(f"Negative markers added:    {stats['negative_markers_added']}")
    print(f"Validation markers added:  {stats['validation_markers_added']}")
    print(f"Files skipped:             {stats['files_skipped']}")

    if stats["modified_file_names"]:
        print("\nModified files:")
        for f in stats["modified_file_names"]:
            print(f"  {f}")

    if stats["skipped_file_names"]:
        print("\nSkipped files:")
        for f in stats["skipped_file_names"]:
            print(f"  {f}")


if __name__ == "__main__":
    main()

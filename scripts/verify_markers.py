"""
verify_markers.py
=================
Verifies that all API test functions have the required markers.
Uses the same tokeniser logic as update_markers.py to correctly
handle multi-line @pytest.mark.parametrize blocks.
"""

import re
import sys
from pathlib import Path

TESTS_DIR = Path(__file__).parent.parent / "tests"
NON_API_FILES = {"test_config.py", "test_validators.py"}
HTTP_MARKERS = {"get", "post", "put", "patch", "delete"}

RE_SIMPLE_MARKER = re.compile(r'^(\s*)@pytest\.mark\.([A-Za-z0-9_]+)\s*$')
RE_COMPLEX_MARKER_START = re.compile(r'^(\s*)@pytest\.mark\.([A-Za-z0-9_]+)\s*\(')
RE_TEST_DEF = re.compile(r'^(\s*)(async\s+)?def\s+(test_[A-Za-z0-9_]+)\s*\(')


def tokenise(lines):
    tokens = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        m = RE_TEST_DEF.match(line)
        if m:
            tokens.append(("test_def", i, i, m.group(3)))
            i += 1
            continue
        m = RE_SIMPLE_MARKER.match(line)
        if m:
            tokens.append(("simple", i, i, m.group(2)))
            i += 1
            continue
        m = RE_COMPLEX_MARKER_START.match(line)
        if m:
            depth = line.count("(") - line.count(")")
            j = i
            while depth > 0 and j + 1 < n:
                j += 1
                depth += lines[j].count("(") - lines[j].count(")")
            tokens.append(("complex", i, j, m.group(2)))
            i = j + 1
            continue
        tokens.append(("other", i, i, None))
        i += 1
    return tokens


def check_file(fp):
    lines = fp.read_text(encoding="utf-8").splitlines()
    tokens = tokenise(lines)
    issues = []

    for ti, tok in enumerate(tokens):
        if tok[0] != "test_def":
            continue
        test_name = tok[3]

        # Collect marker block above
        j = ti - 1
        markers = set()
        while j >= 0 and tokens[j][0] in ("simple", "complex"):
            if tokens[j][0] == "simple":
                markers.add(tokens[j][3])
            j -= 1

        # Check rules
        if "api" not in markers:
            issues.append(f"  MISSING @api: {test_name}")
        if not (markers & HTTP_MARKERS):
            issues.append(f"  MISSING HTTP method: {test_name}")

    return issues


def main():
    total_tests = 0
    total_issues = 0
    files_with_issues = 0

    for fp in sorted(TESTS_DIR.rglob("test_*.py")):
        if fp.name in NON_API_FILES:
            continue
        issues = check_file(fp)
        # Count tests
        lines = fp.read_text(encoding="utf-8").splitlines()
        for line in lines:
            if RE_TEST_DEF.match(line):
                total_tests += 1

        if issues:
            files_with_issues += 1
            total_issues += len(issues)
            print(f"\n{fp.relative_to(TESTS_DIR.parent)}:")
            for iss in issues:
                print(iss)

    print("\n" + "=" * 50)
    print(f"Total API tests scanned : {total_tests}")
    print(f"Files with issues       : {files_with_issues}")
    print(f"Total issues found      : {total_issues}")
    if total_issues == 0:
        print("\n✅ ALL TESTS HAVE CORRECT MARKERS")
    else:
        print("\n❌ ISSUES FOUND — see above")
    return total_issues


if __name__ == "__main__":
    sys.exit(main())

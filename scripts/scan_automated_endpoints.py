"""
Scan all test files and test data files to extract automated API endpoints.
"""
import os
import re
from pathlib import Path

# Patterns to find endpoint strings in Python files
ENDPOINT_PATTERN = re.compile(
    r'["\']'
    r'(/api/[a-zA-Z0-9_/{}.-]+)'
    r'["\']'
)

results = {}  # endpoint -> list of files

for root, dirs, files in os.walk("."):
    # Skip hidden dirs, __pycache__, venv, etc.
    dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "venv", "env", "node_modules")]

    for fname in files:
        if not fname.endswith(".py"):
            continue
        fpath = Path(root) / fname
        rel = str(fpath).replace("\\", "/").lstrip("./")

        # Only scan test/ and test_data/ and services/
        if not any(rel.startswith(p) for p in ("tests/", "test_data/", "services/", "scripts/")):
            continue

        try:
            content = fpath.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        found = ENDPOINT_PATTERN.findall(content)
        for ep in found:
            # Normalise: strip trailing slash, lowercase
            ep = ep.rstrip("/")
            if ep not in results:
                results[ep] = set()
            results[ep].add(rel)

print("\n=== AUTOMATED ENDPOINTS FOUND ===")
for ep in sorted(results):
    files = sorted(results[ep])
    print(ep)
    for f in files:
        print(f"    -> {f}")

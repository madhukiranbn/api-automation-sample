#!/usr/bin/env python3
"""
Resolve the OWASP ZAP download URL for a given version.

Used by the OWASP ZAP Security Scan workflow to find the correct release
asset download URL without hard-coding a filename.  ZAP changes its Linux
package filename between versions (e.g. `ZAP_2.15.0_Linux.tar.gz` vs
`ZAP_2.15.0_unix.sh`), so we query the GitHub release API and pick the best
available asset.

Usage:
    python resolve_zap_url.py <version>

    e.g. python resolve_zap_url.py 2.15.0

Output:
    Prints the resolved download URL to stdout (consumed by the workflow).
    Prints diagnostics (available assets, selected asset) to stderr.
    Exits 1 if no suitable asset is found.

Asset preference order:
    1. ZAP_<version>_Linux.tar.gz        (silent tar extract — preferred)
    2. ZAP_<version_underscored>_Linux.tar.gz
    3. ZAP_<version>_unix.sh             (IzPack self-extracting installer)
    4. ZAP_<version_underscored>_unix.sh
"""

import json
import os
import sys
import urllib.request

# Known candidate asset filenames for a ZAP version, in preference order.
# ZAP 2.14+ ships a self-extracting unix installer; older versions ship a
# Linux tar.gz.  We try both for maximum compatibility.
_DOWNLOAD_BASE = "https://github.com/zaproxy/zaproxy/releases/download"


def _candidate_names(version: str) -> list[str]:
    """Return candidate ZAP asset filenames for a version, in preference order."""
    underscored = version.replace(".", "_")
    return [
        f"ZAP_{version}_Linux.tar.gz",
        f"ZAP_{underscored}_Linux.tar.gz",
        f"ZAP_{version}_unix.sh",
        f"ZAP_{underscored}_unix.sh",
    ]


def _url_exists(url: str) -> bool:
    """Return True if a HEAD/GET request to the URL does not 404."""
    req = urllib.request.Request(url, method="HEAD")
    req.add_header("User-Agent", "github-actions-owasp-zap")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def _resolve_via_api(version: str) -> str | None:
    """
    Try to resolve the download URL via the GitHub release API.

    Returns the best asset URL, or None if the API call fails (e.g. 404,
    rate-limit). Falls back to direct-URL probing in that case.
    """
    api_url = (
        f"https://api.github.com/repos/zaproxy/zaproxy/releases/tags/v{version}"
    )
    req = urllib.request.Request(api_url)
    req.add_header("User-Agent", "github-actions-owasp-zap")
    req.add_header("Accept", "application/vnd.github+json")

    # Use GITHUB_TOKEN when available to avoid unauthenticated rate limits.
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        req.add_header("Authorization", f"Bearer {token}")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except Exception as exc:  # network error, 404, rate-limit, etc.
        print(
            f"WARNING: GitHub API lookup failed for v{version} ({exc}). "
            "Falling back to direct URL probing.",
            file=sys.stderr,
        )
        return None

    assets = {
        asset["name"]: asset["browser_download_url"]
        for asset in data.get("assets", [])
    }
    print(f"Available assets (API): {sorted(assets.keys())}", file=sys.stderr)

    for candidate in _candidate_names(version):
        if candidate in assets:
            print(f"Selected asset (API): {candidate}", file=sys.stderr)
            return assets[candidate]

    for name, url in assets.items():
        if name.endswith("_Linux.tar.gz") or name.endswith("_unix.sh"):
            print(f"Fallback asset (API): {name}", file=sys.stderr)
            return url

    return None


def _resolve_via_direct_url(version: str) -> str | None:
    """
    Resolve the download URL by probing well-known direct download URLs.

    This does not require the GitHub API and is immune to API rate-limiting.
    Returns the first candidate URL that exists, or None.
    """
    for name in _candidate_names(version):
        url = f"{_DOWNLOAD_BASE}/v{version}/{name}"
        if _url_exists(url):
            print(f"Selected asset (direct): {name}", file=sys.stderr)
            return url
        print(f"  Not found: {name}", file=sys.stderr)
    return None


def resolve(version: str) -> str:
    """
    Return the best ZAP download URL for the given version.

    Strategy:
      1. Try the GitHub release API (authenticated with GITHUB_TOKEN if set).
      2. If the API fails (404 / rate-limit), probe well-known direct URLs.

    Args:
        version: ZAP version string, e.g. "2.14.0".

    Returns:
        The download URL of the preferred release asset.

    Raises:
        SystemExit: if no suitable asset can be found by either method.
    """
    url = _resolve_via_api(version)
    if url:
        return url

    url = _resolve_via_direct_url(version)
    if url:
        return url

    print(
        f"ERROR: No suitable ZAP asset found for v{version} "
        "(tried GitHub API and direct URL probing).",
        file=sys.stderr,
    )
    raise SystemExit(1)



def main() -> None:
    """CLI entry point."""
    if len(sys.argv) != 2:
        print("Usage: python resolve_zap_url.py <version>", file=sys.stderr)
        raise SystemExit(2)

    version = sys.argv[1].strip().lstrip("v")
    url = resolve(version)
    # Print ONLY the URL to stdout so the workflow can capture it cleanly.
    print(url)


if __name__ == "__main__":
    main()

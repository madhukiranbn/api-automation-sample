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
import sys
import urllib.request


def resolve(version: str) -> str:
    """
    Return the best ZAP download URL for the given version.

    Args:
        version: ZAP version string, e.g. "2.15.0".

    Returns:
        The browser_download_url of the preferred release asset.

    Raises:
        SystemExit: if the release or a suitable asset cannot be found.
    """
    api_url = (
        f"https://api.github.com/repos/zaproxy/zaproxy/releases/tags/v{version}"
    )
    req = urllib.request.Request(
        api_url,
        headers={"User-Agent": "github-actions-owasp-zap"},
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except Exception as exc:  # network error, 404, etc.
        print(
            f"ERROR: Could not fetch ZAP release v{version}: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    assets = {
        asset["name"]: asset["browser_download_url"]
        for asset in data.get("assets", [])
    }

    print(f"Available assets: {sorted(assets.keys())}", file=sys.stderr)

    underscored = version.replace(".", "_")
    candidates = [
        f"ZAP_{version}_Linux.tar.gz",
        f"ZAP_{underscored}_Linux.tar.gz",
        f"ZAP_{version}_unix.sh",
        f"ZAP_{underscored}_unix.sh",
    ]

    for candidate in candidates:
        if candidate in assets:
            print(f"Selected asset: {candidate}", file=sys.stderr)
            return assets[candidate]

    # Last resort: any Linux tar.gz or unix.sh asset present in the release
    for name, url in assets.items():
        if name.endswith("_Linux.tar.gz") or name.endswith("_unix.sh"):
            print(f"Fallback asset: {name}", file=sys.stderr)
            return url

    print(
        f"ERROR: No suitable ZAP asset found for v{version}.",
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

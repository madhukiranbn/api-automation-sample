"""
Swagger JSON Parser — utility for PickPro 2.0 API Automation Framework.

Fetches swagger.json from the 3 PickPro QA services and returns the
delivered API inventory per service.

API Counting Rules (enforced by this module):
  - Every HTTP Method + Exact Swagger Path = 1 unique API.
  - Never merge APIs by common prefix or parameter structure.
  - GET /api/workstations, GET /api/workstations/{id},
    GET /api/workstations/by-code/{workstationCode} = 3 unique APIs.
  - Each Swagger spec belongs to exactly one service.
  - No endpoint is counted under multiple services.
  - No endpoint is omitted from service counts.

Swagger Sources:
  - Inventory Service: https://pickpro-inventory-service-qa.azurewebsites.net/swagger/v1/swagger.json
  - Order Service:     https://pickpro-order-service-qa.azurewebsites.net/swagger/v1/swagger.json
  - Settings Service:  https://pickpro-settings-service-qa.azurewebsites.net/swagger/v1/swagger.json

Cache:
  - Swagger responses are cached to reports/swagger_cache.json
  - If Swagger is unreachable, the cache is used with a timestamp warning
  - If no cache exists and Swagger is unreachable, report is marked as unavailable
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.request import urlopen
from urllib.error import URLError

logger = logging.getLogger(__name__)

# ======================================================================
# Swagger URLs — single source of truth for all 3 services.
# Each Swagger spec belongs to EXACTLY one service.
# ======================================================================
SWAGGER_URLS: Dict[str, str] = {
    "Inventory Service": "https://pickpro-inventory-service-qa.azurewebsites.net/swagger/v1/swagger.json",
    "Order Service":     "https://pickpro-order-service-qa.azurewebsites.net/swagger/v1/swagger.json",
    "Settings Service":  "https://pickpro-settings-service-qa.azurewebsites.net/swagger/v1/swagger.json",
}

# HTTP methods recognised in Swagger path items.
_VALID_METHODS: Set[str] = {"get", "post", "put", "patch", "delete"}

# Cache file path
_CACHE_FILE = Path("reports") / "swagger_cache.json"


def fetch_swagger_json(url: str, timeout: int = 15) -> dict:
    """Fetch and parse a swagger.json URL.  Returns the parsed dict."""
    with urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _extract_operations(spec: dict) -> List[str]:
    """
    Extract all unique API operations from a Swagger spec.

    Returns a list of "METHOD /exact/path" strings.
    Each entry is one unique API. Exact paths are preserved
    (no normalisation, no param collapsing).
    """
    operations: List[str] = []
    paths = spec.get("paths", {})
    for path, path_item in paths.items():
        for method_name in path_item:
            if method_name in _VALID_METHODS:
                operations.append(f"{method_name.upper()} {path}")
    return operations


def _load_cache() -> Optional[dict]:
    """Load cached Swagger data if available."""
    if _CACHE_FILE.exists():
        try:
            data = json.loads(_CACHE_FILE.read_text(encoding="utf-8"))
            return data
        except (json.JSONDecodeError, OSError):
            return None
    return None


def _save_cache(data: dict) -> None:
    """Save Swagger data to cache."""
    _CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    _CACHE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def fetch_delivered_counts() -> Dict[str, dict]:
    """
    Fetch swagger.json from all 3 services and return delivered API data.

    Each Swagger spec belongs to EXACTLY one service.
    Every operation in a spec is counted under that service only.
    No splitting, no reclassification.

    Returns a dict keyed by service name:
        {
            "Inventory Service": {
                "delivered": 108,
                "apis": ["GET /api/Admin/...", ...],
                "source": "live",
                "fetched_at": "2026-08-05T03:20:00",
            },
            "Order Service": {...},
            "Settings Service": {...},
        }

    If a service cannot be reached:
      1. Uses cached data if available (source="cache", cache_timestamp shown)
      2. If no cache, marks as unavailable (delivered=0, source="unavailable")

    Never falls back to hardcoded values.
    """
    results: Dict[str, dict] = {}
    cache = _load_cache()
    now = datetime.now().isoformat(timespec="seconds")
    any_live = False

    for service_name, url in SWAGGER_URLS.items():
        try:
            spec = fetch_swagger_json(url)
            apis = _extract_operations(spec)
            results[service_name] = {
                "delivered": len(apis),
                "apis": apis,
                "source": "live",
                "fetched_at": now,
            }
            any_live = True
            logger.info(f"Swagger LIVE: {service_name} → {len(apis)} APIs")
        except (URLError, json.JSONDecodeError, OSError, Exception) as exc:
            # Try cache
            if cache and service_name in cache:
                cached = cache[service_name]
                results[service_name] = {
                    "delivered": cached["delivered"],
                    "apis": cached["apis"],
                    "source": "cache",
                    "fetched_at": cached.get("fetched_at", "unknown"),
                    "error": f"Live fetch failed: {exc}",
                }
                logger.warning(
                    f"Swagger CACHE: {service_name} → {cached['delivered']} APIs "
                    f"(cached at {cached.get('fetched_at', 'unknown')})"
                )
            else:
                results[service_name] = {
                    "delivered": 0,
                    "apis": [],
                    "source": "unavailable",
                    "fetched_at": None,
                    "error": f"Live fetch failed and no cache: {exc}",
                }
                logger.error(f"Swagger UNAVAILABLE: {service_name} — {exc}")

    # Save cache with live data
    if any_live:
        cache_data = {}
        for svc, info in results.items():
            if info["source"] == "live":
                cache_data[svc] = {
                    "delivered": info["delivered"],
                    "apis": info["apis"],
                    "fetched_at": info["fetched_at"],
                }
            elif info["source"] == "cache":
                # Preserve existing cache for services that failed
                cache_data[svc] = {
                    "delivered": info["delivered"],
                    "apis": info["apis"],
                    "fetched_at": info["fetched_at"],
                }
        _save_cache(cache_data)

    return results


def get_all_swagger_operations() -> Dict[str, List[str]]:
    """
    Get all Swagger operations grouped by service.

    Returns:
        {"Inventory Service": ["GET /api/...", ...], ...}
    """
    results = fetch_delivered_counts()
    return {
        svc: info["apis"]
        for svc, info in results.items()
        if info["source"] != "unavailable"
    }

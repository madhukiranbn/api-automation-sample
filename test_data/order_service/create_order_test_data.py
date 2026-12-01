"""
Test data for Create Order API.

Payload structure aligned with JMeter recording (2026-10-13) of a successful
QA Create Order workflow via the frontend gateway.

Key differences from old payload (corrected per JMeter evidence):
- username and wsid added to body (required by backend service context)
- sourceId changed from 1 to 2 (confirmed from JMeter recording)
- requiredDate set to null (JMeter used null; backend accepts null)
- emergency, label, inProcess set to false (JMeter used false)
- lines[0] includes importDate, locationClassifierId, statusId (JMeter evidence)
- Removed fields not present in JMeter: importExportJobId (optional), lineNumber,
  unitOfMeasureId (optional), lotNumber (optional), toteId (optional)

PLN-18052 (2026-11-25): itemId in the order line is resolved at runtime via
_resolve_item_id() instead of using str(uuid4()).  A random UUID was never
validated against the Inventory service, producing orphaned OrderLine records
that return 404 on subsequent lookups.

The random UUID last-resort fallback has been removed (PLN-18052, 2026-11-25).
If no valid Inventory Item ID can be resolved, the test is skipped with a clear
prerequisite message rather than silently using an invalid UUID.
See docs/PLN-18052-fix-summary.md.
"""

import logging
from datetime import datetime, timezone
from random import choice
from uuid import uuid4

import requests

from config.settings import config

_logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# PLN-18052: Runtime item-ID resolution
# ---------------------------------------------------------------------------
# Priority order:
#   1. AUTOMATION_ITEM_ID environment variable (set by CI or developer)
#   2. Session-level in-process cache (avoids repeated network calls)
#   3. Runtime GET /api/Common/searchitem lookup (AllowAnonymous — no token needed)
#   4. _FALLBACK_ITEM_ID constant (None until a safe QA seed value is confirmed
#      by the DBA; see docs/PLN-18052-fix-summary.md §Outstanding Dependencies)
#   5. pytest.skip() — no random UUID fallback; tests must not pass with invalid data.
# ---------------------------------------------------------------------------

# Set to a confirmed-stable QA Inventory Item ID once the DBA provides one.
# Leave as None until then so the runtime lookup is always attempted first.
_FALLBACK_ITEM_ID: str | None = None

# Module-level session cache — populated on the first successful lookup.
_cached_item_id: str | None = None


def _resolve_item_id() -> str:
    """Return a valid, active Inventory Item ID for use in order-line payloads.

    Resolution strategy (PLN-18052):
      1. AUTOMATION_ITEM_ID env var — validated as non-empty, non-null-GUID string.
      2. In-process session cache (populated after first successful lookup).
      3. GET /api/Common/searchitem — read-only, AllowAnonymous, no side effects.
      4. _FALLBACK_ITEM_ID constant (None until DBA confirms a safe seed value).
      5. pytest.skip() — if no valid ID can be resolved, the test is skipped with
         a clear prerequisite message rather than silently using an invalid UUID.

    The random UUID fallback has been intentionally removed (PLN-18052, 2026-11-25).
    A random UUID is never a valid Inventory Item ID and always produces orphaned
    OrderLine records that return 404 on resolution. Tests must not silently pass
    with invalid data.

    This function is intentionally side-effect-free: it only reads from the
    Inventory API and never creates, modifies, or deletes any records.

    Returns:
        A UUID string confirmed to be a valid active Inventory Item ID.

    Raises:
        pytest.skip.Exception: if no valid Inventory Item ID can be resolved.
    """
    global _cached_item_id  # noqa: PLW0603

    import os

    # 1. Environment variable override — validate non-empty, non-null-GUID
    env_item_id = os.environ.get("AUTOMATION_ITEM_ID", "").strip()
    if env_item_id and env_item_id != "00000000-0000-0000-0000-000000000000":
        _logger.debug("_resolve_item_id: using AUTOMATION_ITEM_ID env var → %s", env_item_id)
        _cached_item_id = env_item_id
        return env_item_id

    # 2. Session cache
    if _cached_item_id:
        _logger.debug("_resolve_item_id: using cached item_id → %s", _cached_item_id)
        return _cached_item_id

    # 3. Runtime lookup via GET /api/Common/searchitem (AllowAnonymous)
    base_url = getattr(config, "base_url_inventory_qa", None) or getattr(config, "base_url", None)
    if base_url:
        try:
            url = f"{base_url.rstrip('/')}/api/Common/searchitem"
            resp = requests.get(
                url,
                params={"IsEqual": "false"},
                timeout=10,
            )
            if resp.status_code == 200:
                payload = resp.json()
                # Response may be a list or a wrapped object; handle both shapes.
                items = payload if isinstance(payload, list) else payload.get("data", [])
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    item_id = (
                        item.get("itemId")
                        or item.get("ItemId")
                        or item.get("id")
                        or item.get("Id")
                    )
                    if item_id and str(item_id) != "00000000-0000-0000-0000-000000000000":
                        _cached_item_id = str(item_id)
                        _logger.info(
                            "_resolve_item_id: resolved from /api/Common/searchitem → %s",
                            _cached_item_id,
                        )
                        return _cached_item_id
                _logger.warning(
                    "_resolve_item_id: GET %s returned 200 but no valid item ID found.",
                    url,
                )
            else:
                _logger.warning(
                    "_resolve_item_id: GET %s returned status=%s.",
                    url,
                    resp.status_code,
                )
        except Exception as exc:  # noqa: BLE001
            _logger.warning(
                "_resolve_item_id: runtime lookup failed (%s: %s); falling back",
                type(exc).__name__,
                exc,
            )
    else:
        _logger.warning("_resolve_item_id: base_url_inventory_qa not configured; skipping lookup")

    # 4. Static fallback (None until DBA confirms a safe QA seed value)
    if _FALLBACK_ITEM_ID and _FALLBACK_ITEM_ID != "00000000-0000-0000-0000-000000000000":
        _logger.warning(
            "_resolve_item_id: using _FALLBACK_ITEM_ID → %s (runtime lookup unavailable)",
            _FALLBACK_ITEM_ID,
        )
        _cached_item_id = _FALLBACK_ITEM_ID
        return _FALLBACK_ITEM_ID

    # 5. No valid ID available — skip the test with a clear prerequisite message.
    #
    # NOTE: A random UUID (str(uuid4())) is intentionally NOT used as a fallback.
    # A random UUID is never a valid Inventory Item ID. Using it would silently
    # create orphaned OrderLine records that return 404 on resolution, masking the
    # real problem. Tests must not pass with invalid data (PLN-18052).
    #
    # To resolve this skip:
    #   Option A (recommended): Add AUTOMATION_ITEM_ID to the GitHub Actions workflow
    #     env section (api-order-service-tests.yml) pointing to the secret value.
    #   Option B: Set _FALLBACK_ITEM_ID in this file to a DBA-confirmed stable UUID.
    #   Option C: Ensure BASE_URL_INVENTORY_QA is configured so runtime lookup works.
    import pytest  # noqa: PLC0415
    pytest.skip(
        "TEST_DATA_PREREQUISITE (PLN-18052): No valid Inventory Item ID could be "
        "resolved for OrderLine.itemId. All resolution strategies failed:\n"
        "  1. AUTOMATION_ITEM_ID env var: not set or empty\n"
        "  2. Session cache: empty\n"
        f"  3. GET /api/Common/searchitem: unreachable or returned no valid items "
        f"(base_url_inventory_qa={base_url!r})\n"
        "  4. _FALLBACK_ITEM_ID: not configured\n"
        "To fix: set AUTOMATION_ITEM_ID env var to a confirmed QA Inventory Item UUID "
        "(add to api-order-service-tests.yml env section), or configure _FALLBACK_ITEM_ID "
        "in create_order_test_data.py. See docs/PLN-18052-fix-summary.md §D for details."
    )


class CreateOrderTestData:
    """Create Order API test data."""

    ENDPOINT_CREATE_ORDER = "/api/orders/OrderManager/ottemp"

    STATUS_CREATED = 201
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_CONFLICT = 409
    STATUS_NOT_FOUND = 404
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_INTERNAL_SERVER_ERROR = 500

    CLIENT_CUSTOMER_IDS = [
        "C1000000-0000-0000-0000-000000000001",
        "C1000000-0000-0000-0000-000000000002",
        "C1000000-0000-0000-0000-000000000003",
        "C1000000-0000-0000-0000-000000000004",
        "C1000000-0000-0000-0000-000000000005",
    ]

    @staticmethod
    def generate_order_number() -> str:
        """Generate a unique automation-owned order number."""
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S_%f")
        unique_id = str(uuid4())[:8]
        return f"ORD_{timestamp}_{unique_id}"

    @staticmethod
    def get_today_date() -> str:
        """Return today's date as YYYY-MM-DD string (used for importDate)."""
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    @staticmethod
    def get_valid_create_order_payload() -> dict:
        """
        Return a valid CREATE Order payload aligned with the confirmed QA contract.

        Structure confirmed from JMeter recording (2026-10-13) of a successful
        POST /order-api/orders/OrderManager/ottemp request.

        The username and wsid fields are included in the body because the
        backend OrderManager service reads them from the request body for
        context resolution (in addition to JWT claims).

        PLN-18052 (2026-11-25): itemId is resolved via _resolve_item_id().
        If no valid Inventory Item ID is available, the test is skipped with a
        clear prerequisite message (not silently using an invalid UUID).
        The order number (generate_order_number) still uses uuid4() — that is
        correct and intentional for uniqueness.
        """
        # Resolve a valid Inventory Item ID once per payload construction.
        # NOTE: generate_order_number() intentionally keeps str(uuid4())[:8]
        # for uniqueness — do NOT change that call.
        item_id = _resolve_item_id()

        return {
            "username": config.username,
            "wsid": config.pickpro_workstation_id,
            "id": None,
            "orderNumber": CreateOrderTestData.generate_order_number(),
            "typeId": 1,
            "sourceId": 2,  # JMeter confirmed sourceId=2 for QA
            "clientCustomerId": choice(CreateOrderTestData.CLIENT_CUSTOMER_IDS),
            "importExportJobId": "",
            "priority": 0,
            "requiredDate": None,  # JMeter used null; backend accepts null
            "orderNotes": "Created by API automation",
            "emergency": False,  # JMeter used false
            "label": False,      # JMeter used false
            "inProcess": False,  # JMeter used false
            "lines": [
                {
                    "id": None,
                    "itemId": item_id,  # PLN-18052: resolved via _resolve_item_id()
                    "requestedQuantity": 1,
                    "unitOfMeasureId": None,
                    "lotNumber": "",
                    "toteId": None,
                    "importDate": CreateOrderTestData.get_today_date(),
                    "lineSequence": "",
                    "orderLineNotes": "Created by API automation",
                    "userFields": {
                        "userField1": "AUTO_UF1",
                        "userField2": "AUTO_UF2",
                        "userField3": "AUTO_UF3",
                        "userField4": "AUTO_UF4",
                        "userField5": "AUTO_UF5",
                        "userField6": "AUTO_UF6",
                        "userField7": "AUTO_UF7",
                        "userField8": "AUTO_UF8",
                        "userField9": "AUTO_UF9",
                        "userField10": "AUTO_UF10",
                    },
                    "cell": "",
                    "batchPickID": "",
                    "description": "Automation Test Item",
                    "emergency": "",
                    "expirationDate": "",
                    "hostTransID": "",
                    "importFileName": "API Automation Create Order",
                    "importBy": config.username or "automation",
                    "unitofMeasure": "",
                    # locationClassifierId: JMeter included a valid UUID.
                    # Using a well-known QA value; configurable via env if needed.
                    "locationClassifierId": "3849491c-7fc3-4b8d-aded-e241626560f5",
                    "statusId": 1,
                }
            ],
        }

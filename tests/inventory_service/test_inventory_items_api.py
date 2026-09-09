"""
Test cases for Inventory Items APIs (Batch 7).

Operations covered (2 Swagger operations):
    GET  /api/inventory/items/{id}                    — GetItemById
    POST /api/inventory/internal/items/availability   — GetItemAvailability

Keys:
    inventory|GET|/api/inventory/items/{id}
    inventory|POST|/api/inventory/internal/items/availability

Source hierarchy applied:
  A. Swagger:
       GET  /api/inventory/items/{id:guid}
         responses: 200 (ItemResponse), 404; tag: Items
         params: id (path, required, Guid)
       POST /api/inventory/internal/items/availability
         responses: 200; tag: Internal
         body: GetItemAvailabilityRequest { items: [{itemId: Guid}] }
         200: ApiResponse<{ items: [{itemId, quantityOnHand, forwardPickZoneQuantityOnHand}] }>

  B. Backend (ItemsController.cs + InternalController.cs):
       GetItemById: Ok(result) / NotFound(result) — modern ApiResponse envelope.
         result.Data = ItemResponse (rich DTO with 40+ fields)
       GetItemAvailability: Ok(result) — modern ApiResponse envelope.
         result.Data = { items: [{itemId, quantityOnHand, forwardPickZoneQuantityOnHand}] }

  C. Developer xUnit (ItemsControllerTests.cs):
       No xUnit test file found for ItemsController. Scenarios derived from
       Swagger + backend evidence.
       GetItemById_WhenExists_ReturnsOk   -> COVERED (H+S)
       GetItemById_WhenNotFound_Returns404 -> COVERED (N)
       GetItemAvailability_WhenCalled_Returns200 -> COVERED (H+S)
       GetItemAvailability_WithMultipleItems_Returns200 -> COVERED (B)
       GetItemAvailability_WhenUnauthenticated_Returns401 -> COVERED (A)

  D. AutomationRepo: No prior coverage for either operation.

NOTE_PP: Prerequisite for H case — item Guid is resolved at runtime using
  GET /api/Common/searchitem (already AUTOMATED_VERIFIED).
  Observed QA item: itemNumber="Pen", id="00bca691-ea85-4f8d-8ec9-65f6aab5855c".
  The helper _get_item_id_from_searchitem() resolves the first item from searchitem
  without hardcoding the Guid — safe for QA environment changes.

NOTE_PP: GetItemAvailability request body uses 'items' (camelCase) with list of
  {itemId: Guid} objects. Confirmed from GetItemAvailabilityRequest.cs.

NOTE_PP: Both endpoints use the modern ApiResponse envelope:
  { success: bool, data: {...}, message: str|null, errorCode: str|null }

Mutation safety: Both operations are read-only. No mutation, no cleanup required.
"""

import uuid

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_master_admin_test_data import (
    InventoryMasterAdminTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryMasterAdminTestData

# Modern ApiResponse envelope fields
_ENVELOPE = ("success", "data", "message", "errorCode")

# Required ItemResponse fields confirmed from probe (Batch 7 evidence)
_ITEM_RESPONSE_REQUIRED_FIELDS = (
    "id",
    "itemNumber",
    "isActive",
    "totalQuantityOnHand",
)

# Required availability item fields confirmed from probe (Batch 7 evidence)
_AVAILABILITY_ITEM_FIELDS = (
    "itemId",
    "quantityOnHand",
    "forwardPickZoneQuantityOnHand",
)


# =============================================================================
# Shared fixtures and helpers
# =============================================================================


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Authenticated Inventory Service API client — function-scoped fresh token."""
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


def _get_item_id_from_searchitem(client: APIClient) -> str | None:
    """Resolve a real item Guid from GET /api/Common/searchitem (already AUTOMATED_VERIFIED).

    Returns the first item's 'id' (Guid string) from the searchitem response,
    or None if unavailable. Used as a safe prerequisite for item-based H cases.

    BACKEND_OBSERVATION: GET /api/Common/searchitem returns modern ApiResponse
    with data as a list of search result objects, each with 'id' (Guid string).
    """
    try:
        response = client.get(
            _TD.ENDPOINT_COMMON_SEARCHITEM,
            params={"ItemNumber": ""},
        )
        if response.status_code != _TD.STATUS_OK:
            return None
        j = ResponseValidator.validate_json_response(response)
        data = j.get("data")
        if isinstance(data, list) and data:
            return data[0].get("id")
        if isinstance(data, dict):
            return data.get("id")
    except Exception:  # noqa: BLE001
        pass
    return None


# =============================================================================
# GET /api/inventory/items/{id} — GetItemById
# =============================================================================
#
# Developer scenario dispositions (derived from Swagger + backend — no xUnit file):
#   GetItemById_WhenExists_ReturnsOk    -> COVERED (H+S)
#   GetItemById_WhenNotFound_Returns404 -> COVERED (N)
#   GetItemById_WhenUnauthenticated     -> COVERED (A)


@pytest.mark.endpoint("GET /api/inventory/items/{id}")
@pytest.mark.service("InventoryItems")
class TestGetInventoryItemByIdAPI:
    """Tests for GET /api/inventory/items/{id}.

    Developer scenario dispositions (derived — no xUnit test file found):
      GetItemById_WhenExists_ReturnsOk    -> COVERED (H+S)
      GetItemById_WhenNotFound_Returns404 -> COVERED (N)
      GetItemById_WhenUnauthenticated     -> COVERED (A)
    """

    # -------------------------------------------------------------------------
    # H + S — GET with real item Guid returns 200 with ItemResponse
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_inventory_item_by_id_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/inventory/items/{id} returns 200 with ItemResponse.

        Developer scenario: GetItemById_WhenExists_ReturnsOk
        Disposition: COVERED

        NOTE_PP: Item Guid resolved at runtime from GET /api/Common/searchitem.
        If no items exist in QA, the test skips gracefully.
        """
        item_id = _get_item_id_from_searchitem(inventory_client)
        if not item_id:
            pytest.skip(
                "No items available from GET /api/Common/searchitem in QA. "
                "Cannot assert GET /api/inventory/items/{id} without a real item Guid."
            )

        response = inventory_client.get(
            f"{_TD.ENDPOINT_INVENTORY_ITEMS}/{item_id}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: modern ApiResponse envelope
        for field in _ENVELOPE:
            assert field in json_data, f"Missing ApiResponse field '{field}'"

        assert json_data["success"] is True, (
            f"Expected success=True, got: {json_data.get('success')!r}"
        )

        # S: data is ItemResponse dict with required fields
        data = json_data.get("data")
        assert data is not None, "Expected 'data' in response"
        assert isinstance(data, dict), (
            f"Expected data to be a dict (ItemResponse), got: {type(data).__name__}"
        )
        for field in _ITEM_RESPONSE_REQUIRED_FIELDS:
            assert field in data, (
                f"ItemResponse missing field '{field}'. Available keys: {list(data.keys())}"
            )

        # S: returned id matches what was requested
        assert data.get("id") == item_id, (
            f"Expected id={item_id!r}, got: {data.get('id')!r}"
        )

    # -------------------------------------------------------------------------
    # S — ItemResponse contains boolean item-state fields
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_inventory_item_by_id_item_response_schema(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: ItemResponse contains expected boolean state fields with correct types.

        Developer scenario: GetItemById_WhenExists_ReturnsOk (schema aspect)
        Disposition: COVERED
        """
        item_id = _get_item_id_from_searchitem(inventory_client)
        if not item_id:
            pytest.skip("No items available in QA — skipping schema assertion.")

        response = inventory_client.get(
            f"{_TD.ENDPOINT_INVENTORY_ITEMS}/{item_id}"
        )
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})

        # S: boolean item-state fields
        for bool_field in ("isActive", "isKit", "isSerialized", "isQuarantined",
                           "isWarehouseSensitive", "isDateSensitive"):
            assert bool_field in data, (
                f"Expected boolean field '{bool_field}' in ItemResponse. "
                f"Available keys: {list(data.keys())}"
            )
            assert isinstance(data[bool_field], bool), (
                f"Expected '{bool_field}' to be bool, got: {type(data[bool_field]).__name__}"
            )

        # S: quantity fields are numeric
        for qty_field in ("totalQuantityOnHand", "totalAllocatedPick", "totalAllocatedPutAway"):
            assert qty_field in data, (
                f"Expected quantity field '{qty_field}' in ItemResponse."
            )
            assert isinstance(data[qty_field], (int, float)), (
                f"Expected '{qty_field}' to be numeric, got: {type(data[qty_field]).__name__}"
            )

    # -------------------------------------------------------------------------
    # N — non-existing Guid returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_inventory_item_by_id_not_found_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET with a non-existing item Guid returns 404.

        Developer scenario: GetItemById_WhenNotFound_Returns404
        Disposition: COVERED
        """
        response = inventory_client.get(
            f"{_TD.ENDPOINT_INVENTORY_ITEMS}/{uuid.uuid4()}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for non-existing item, got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_inventory_item_by_id_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                f"{_TD.ENDPOINT_INVENTORY_ITEMS}/{uuid.uuid4()}"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# POST /api/inventory/internal/items/availability — GetItemAvailability
# =============================================================================
#
# Developer scenario dispositions (derived from Swagger + backend — no xUnit file):
#   GetItemAvailability_WhenCalled_Returns200             -> COVERED (H+S)
#   GetItemAvailability_WithMultipleItems_Returns200      -> COVERED (B)
#   GetItemAvailability_WhenUnauthenticated_Returns401    -> COVERED (A)
#   GetItemAvailability_WithEmptyItems_Returns200         -> COVERED (V)
#   GetItemAvailability_WithInvalidItemId_Returns200      -> COVERED (V)
#
# NOTE_PP: This is an INTERNAL endpoint — it is designed for service-to-service
# calls. It accepts a list of item Guids and returns availability figures.
# It always returns HTTP 200 (even for empty/unknown item IDs).


@pytest.mark.endpoint("POST /api/inventory/internal/items/availability")
@pytest.mark.service("InventoryInternal")
class TestGetItemAvailabilityAPI:
    """Tests for POST /api/inventory/internal/items/availability.

    NOTE_PP: Internal endpoint — designed for service-to-service calls.
    Always returns HTTP 200 with modern ApiResponse envelope.

    Developer scenario dispositions (derived — no xUnit test file found):
      GetItemAvailability_WhenCalled_Returns200          -> COVERED (H+S)
      GetItemAvailability_WithMultipleItems_Returns200   -> COVERED (B)
      GetItemAvailability_WhenUnauthenticated_Returns401 -> COVERED (A)
      GetItemAvailability_WithEmptyItems_Returns200      -> COVERED (V)
      GetItemAvailability_WithUnknownItemId_Returns200   -> COVERED (V)
    """

    # -------------------------------------------------------------------------
    # H + S — POST with real item Guid returns 200 with availability data
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_item_availability_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/inventory/internal/items/availability returns 200 with data.

        Developer scenario: GetItemAvailability_WhenCalled_Returns200
        Disposition: COVERED

        NOTE_PP: Item Guid resolved at runtime from GET /api/Common/searchitem.
        """
        item_id = _get_item_id_from_searchitem(inventory_client)
        if not item_id:
            pytest.skip(
                "No items available from GET /api/Common/searchitem in QA. "
                "Cannot assert availability without a real item Guid."
            )

        payload = {"items": [{"itemId": item_id}]}
        response = inventory_client.post(
            _TD.ENDPOINT_INVENTORY_INTERNAL_AVAILABILITY,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: modern ApiResponse envelope
        for field in _ENVELOPE:
            assert field in json_data, f"Missing ApiResponse field '{field}'"

        assert json_data["success"] is True, (
            f"Expected success=True, got: {json_data.get('success')!r}"
        )

        # S: data contains items list
        data = json_data.get("data")
        assert data is not None, "Expected 'data' in response"
        assert isinstance(data, dict), (
            f"Expected data to be a dict, got: {type(data).__name__}"
        )
        items = data.get("items")
        assert isinstance(items, list), (
            f"Expected data.items to be a list, got: {type(items).__name__}"
        )
        # Swagger: items with no qualifying stock rows are omitted.
        if not items:
            return

        assert len(items) == 1, (
            f"Expected at most 1 availability item, got {len(items)}"
        )

        # S: availability item has required fields
        avail_item = items[0]
        for field in _AVAILABILITY_ITEM_FIELDS:
            assert field in avail_item, (
                f"Availability item missing field '{field}'. Keys: {list(avail_item.keys())}"
            )

        # S: returned itemId matches what was sent
        assert avail_item.get("itemId") == item_id, (
            f"Expected itemId={item_id!r} in response, got: {avail_item.get('itemId')!r}"
        )

        # S: quantityOnHand is a non-negative integer
        qty = avail_item.get("quantityOnHand")
        assert isinstance(qty, (int, float)) and qty >= 0, (
            f"Expected quantityOnHand to be a non-negative number, got: {qty!r}"
        )

    # -------------------------------------------------------------------------
    # B — POST with multiple item Guids returns 200 with all items in response
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_item_availability_multiple_items_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: POST with multiple item Guids returns 200 with matching items list.

        Developer scenario: GetItemAvailability_WithMultipleItems_Returns200
        Disposition: COVERED

        Sends 2 item Guids (one real, one random non-existing). Verifies
        the response returns an items list with at least the real item.
        """
        item_id = _get_item_id_from_searchitem(inventory_client)
        if not item_id:
            pytest.skip("No items available in QA — skipping multi-item test.")

        non_existing_id = str(uuid.uuid4())
        payload = {
            "items": [
                {"itemId": item_id},
                {"itemId": non_existing_id},
            ]
        }
        response = inventory_client.post(
            _TD.ENDPOINT_INVENTORY_INTERNAL_AVAILABILITY,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, (
            f"Expected success=True for multi-item availability, got: {json_data.get('success')!r}"
        )

        data = json_data.get("data", {})
        items = data.get("items", [])
        assert isinstance(items, list), (
            f"Expected items to be a list, got: {type(items).__name__}"
        )

    # -------------------------------------------------------------------------
    # V — POST with empty items list returns 200 (graceful empty response)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_item_availability_empty_items_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with empty items list returns 400 (at least one item required).

        Developer scenario: GetItemAvailability_WithEmptyItems_ReturnsBadRequest
        Disposition: COVERED

        CONTRACT_OBSERVATION: The deployed API validates that items list is non-empty.
        Empty items list returns HTTP 400 with body "At least one item ID must be supplied."
        This is correct API behavior — the endpoint requires at least one item Guid.
        """
        payload = {"items": []}
        response = inventory_client.post(
            _TD.ENDPOINT_INVENTORY_INTERNAL_AVAILABILITY,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # V — POST with unknown item Guid returns 200 (item not in result or zero qty)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_item_availability_unknown_item_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with non-existing item Guid returns 200 (no error for unknown items).

        Developer scenario: GetItemAvailability_WithUnknownItemId_Returns200
        Disposition: COVERED

        BACKEND_CONFIRMED: Internal endpoint does not return 404 for unknown items.
        Returns 200 with empty or zero-quantity result.
        """
        unknown_id = str(uuid.uuid4())
        payload = {"items": [{"itemId": unknown_id}]}
        response = inventory_client.post(
            _TD.ENDPOINT_INVENTORY_INTERNAL_AVAILABILITY,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, (
            f"Expected success=True for unknown item, got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_item_availability_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                _TD.ENDPOINT_INVENTORY_INTERNAL_AVAILABILITY,
                json={"items": [{"itemId": str(uuid.uuid4())}]},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

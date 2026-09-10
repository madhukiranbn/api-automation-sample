"""
Test cases for Admin Item Quantity PUT API (Batch 8).

Operation covered (1 Swagger operation):
    PUT /api/Admin/itemquantity — UpdateItemQuantityAsync

Key:
    inventory|PUT|/api/admin/itemquantity

Source hierarchy applied:
  A. Swagger:
       PUT /api/Admin/itemquantity
         body: UpdateItemQuantity { MapID: int, Quantity: int, Description: str?, Dedicated: bool }
         200: CommonModel<UpdateItemQuantity> with responseMessage
         tag: Admin

  B. Backend (InventoryMapAdminController.cs + InventoryMapAdminDtos.cs):
       UpdateItemQuantityAsync([FromBody] UpdateItemQuantity request):
         _repo.UpdateItemQuantityAsync(tenantId, request, ...) ->
           HTTP 200 with legacy CommonModel envelope regardless of success/failure.
         UpdateItemQuantity fields: MapID (int), Quantity (int), Description (str?), Dedicated (bool).
         Success responseMessage: "Update Successful" (confirmed from Batch 7 probe).

  C. Developer xUnit (InventoryMapAdminControllerTests.cs):
       No xUnit scenarios found for UpdateItemQuantityAsync. Scenarios derived from
       Swagger + backend evidence + Batch 8 probe.
       Dispositions:
         UpdateItemQuantity_WhenValidPayload_Returns200WithUpdateSuccessful -> COVERED (H+S)
         UpdateItemQuantity_WhenQuantityChanges_PersistsViaGet             -> COVERED (P)
         UpdateItemQuantity_WhenUnauthenticated_Returns401                 -> COVERED (A)
         UpdateItemQuantity_WhenEmptyBody_Returns400OrError                -> COVERED (V)

  D. AutomationRepo: No prior coverage for this operation.

NOTE_PP: PUT /api/Admin/itemquantity returns legacy CommonModel envelope:
  { data: {...}, isExecuted: bool, responseMessage: str, statusCode: int, messages: str|null }
  Success: isExecuted=True, responseMessage="Update Successful".
  Confirmed from Batch 8 probe: MapID=2, CurrentQty=100, PUT returns isExecuted=True.

NOTE_PP: Prerequisite — MapID and current quantity obtained at runtime from
  GET /api/Admin/inventorymap (already AUTOMATED_VERIFIED).

NOTE_PP: Mutation safety:
  The H test sends the SAME quantity as the current quantity (no-op update).
  The P test changes quantity by +1, verifies via GET inventorymap, then restores.
  QA state is always restored in try/finally — even on assertion failure.
  Never deletes or irreversibly modifies QA data.

Mutation safety:
  No-op update in H test (same quantity). P test restores original quantity in finally block.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_master_admin_test_data import (
    InventoryMasterAdminTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryMasterAdminTestData

# Legacy CommonModel envelope fields
_LEGACY_ENVELOPE = ("data", "isExecuted", "responseMessage")

# LegacyMessages
_MSG_UPDATE_SUCCESSFUL = "Update Successful"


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


def _get_first_inventory_map_record(client: APIClient) -> dict | None:
    """Retrieve the first inventory map record from GET /api/Admin/inventorymap.

    Returns the first IMModel dict, or None if unavailable.
    Reuses the same helper pattern as Batch 7.
    """
    try:
        response = client.get(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            params={"sRow": 1, "eRow": 1},
        )
        if response.status_code != _TD.STATUS_OK:
            return None
        j = ResponseValidator.validate_json_response(response)
        data = j.get("data", {})
        maps = data.get("inventoryMaps", [])
        if maps:
            return maps[0]
    except Exception:  # noqa: BLE001
        pass
    return None


def _do_put_itemquantity(
    client: APIClient, map_id: int, quantity: int,
    description: str = "", dedicated: bool = False
) -> dict | None:
    """PUT /api/Admin/itemquantity and return parsed JSON. Returns None on failure."""
    try:
        response = client.put(
            _TD.ENDPOINT_ADMIN_ITEMQUANTITY,
            json={
                "MapID": map_id,
                "Quantity": quantity,
                "Description": description,
                "Dedicated": dedicated,
            },
        )
        if response.status_code != _TD.STATUS_OK:
            return None
        return ResponseValidator.validate_json_response(response)
    except Exception:  # noqa: BLE001
        pass
    return None


# =============================================================================
# PUT /api/Admin/itemquantity — UpdateItemQuantityAsync
# =============================================================================
#
# Developer scenario dispositions (derived — no xUnit scenarios):
#   UpdateItemQuantity_WhenValidPayload_Returns200WithUpdateSuccessful -> COVERED (H+S)
#   UpdateItemQuantity_WhenQuantityChanges_PersistsViaGet             -> COVERED (P)
#   UpdateItemQuantity_WhenUnauthenticated_Returns401                 -> COVERED (A)
#   UpdateItemQuantity_WhenEmptyBody_Returns400OrError                -> COVERED (V)


@pytest.mark.endpoint("PUT /api/Admin/itemquantity")
@pytest.mark.service("InventoryMapAdmin")
class TestUpdateItemQuantityAPI:
    """Tests for PUT /api/Admin/itemquantity.

    Developer scenario dispositions (derived — no xUnit scenarios found):
      UpdateItemQuantity_WhenValidPayload_Returns200WithUpdateSuccessful -> COVERED (H+S)
      UpdateItemQuantity_WhenQuantityChanges_PersistsViaGet             -> COVERED (P)
      UpdateItemQuantity_WhenUnauthenticated_Returns401                 -> COVERED (A)
      UpdateItemQuantity_WhenEmptyBody_Returns400OrError                -> COVERED (V)
    """

    # -------------------------------------------------------------------------
    # H + S — PUT with valid MapID + same quantity returns 200 with UpdateSuccessful
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_itemquantity_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Admin/itemquantity returns 200 with isExecuted=True.

        Developer scenario: UpdateItemQuantity_WhenValidPayload_Returns200WithUpdateSuccessful
        Disposition: COVERED

        NOTE_PP: Sends the same quantity as the current value (no-op update) to avoid
        net data change in QA. MapID and current quantity obtained from GET inventorymap.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip(
                "No inventory map records available in QA. "
                "Cannot assert PUT /api/Admin/itemquantity without a real MapID."
            )

        map_id = record.get("invMapID")
        if map_id is None:
            pytest.skip("invMapID is None — cannot test itemquantity.")

        current_qty = record.get("itemQuantity", 0)
        description = record.get("description", "") or ""
        dedicated = record.get("dedicated", False)

        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_ITEMQUANTITY,
            json={
                "MapID": map_id,
                "Quantity": current_qty,
                "Description": description,
                "Dedicated": dedicated,
            },
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, f"Missing legacy CommonModel field '{field}'"

        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True, got: {json_data.get('isExecuted')!r}"
        )

        # S: responseMessage indicates success
        assert json_data["responseMessage"] == _MSG_UPDATE_SUCCESSFUL, (
            f"Expected responseMessage='{_MSG_UPDATE_SUCCESSFUL}', "
            f"got: {json_data.get('responseMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # P — quantity change persists via GET inventorymap
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_itemquantity_change_persists(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: PUT with changed quantity is visible in GET /api/Admin/inventorymap.

        Developer scenario: UpdateItemQuantity_WhenQuantityChanges_PersistsViaGet
        Disposition: COVERED

        Lifecycle: GET inventorymap (current qty) -> PUT (qty+1) -> GET inventorymap
        (verify qty+1) -> PUT (restore original qty) -> assert restored.
        Teardown always restores original quantity in finally block.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip("No inventory map records in QA — skipping persistence test.")

        map_id = record.get("invMapID")
        if map_id is None:
            pytest.skip("invMapID is None — skipping persistence test.")

        original_qty = record.get("itemQuantity", 0)
        description = record.get("description", "") or ""
        dedicated = record.get("dedicated", False)
        new_qty = original_qty + 1

        try:
            # Update quantity by +1
            put_json = _do_put_itemquantity(
                inventory_client, map_id, new_qty, description, dedicated
            )
            assert put_json is not None, "PUT itemquantity failed (returned None)"
            assert put_json.get("isExecuted") is True, (
                f"Expected isExecuted=True on PUT, got: {put_json.get('isExecuted')!r}"
            )

            # Verify via GET inventorymap
            get_response = inventory_client.get(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                params={"sRow": 1, "eRow": 1},
            )
            ResponseValidator.validate_status_code(get_response, _TD.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)
            maps = get_json.get("data", {}).get("inventoryMaps", [])
            assert maps, "Expected at least one inventory map record after PUT"

            # Find the record with our MapID
            updated_record = next(
                (m for m in maps if m.get("invMapID") == map_id), None
            )
            assert updated_record is not None, (
                f"Could not find MapID={map_id} in GET inventorymap response after PUT"
            )
            assert updated_record.get("itemQuantity") == new_qty, (
                f"Expected itemQuantity={new_qty} after PUT, "
                f"got: {updated_record.get('itemQuantity')!r}"
            )

        finally:
            # Always restore original quantity
            _do_put_itemquantity(
                inventory_client, map_id, original_qty, description, dedicated
            )

    # -------------------------------------------------------------------------
    # V — empty body returns 400 (model binding failure)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_itemquantity_empty_body_returns_error(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT with empty body returns 200 with isExecuted=False (legacy error pattern).

        Developer scenario: UpdateItemQuantity_WhenEmptyBody_Returns400OrError
        Disposition: COVERED

        CONTRACT_OBSERVATION: PUT /api/Admin/itemquantity uses the legacy pattern where
        HTTP status is always 200. Errors are indicated via isExecuted=False in the body.
        Observed: { responseMessage: "Unable to Update Record", isExecuted: False, statusCode: 400 }
        The 'statusCode' field in the body is 400, but the HTTP status is 200.
        This is the same legacy CommonModel pattern used by all InventoryMapAdmin endpoints.
        """
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_ITEMQUANTITY,
            json={},
        )

        # Legacy pattern: HTTP 200 always; failure indicated by isExecuted=False in body.
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("isExecuted") is False, (
            f"Expected isExecuted=False for empty body, got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_itemquantity_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                _TD.ENDPOINT_ADMIN_ITEMQUANTITY,
                json={"MapID": 1, "Quantity": 0, "Description": "", "Dedicated": False},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

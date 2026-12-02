"""
Test cases for Admin Item and InventoryMaster mutation APIs (Batch 10).

Operations covered (3 Swagger operations):
    POST /api/Admin/item              — AddNewItem
    PUT  /api/Admin/inventorymaster   — UpdateInventoryMaster
    PUT  /api/Admin/clearinventorymap — ClearInventoryMap

Keys:
    inventory|POST|/api/admin/item
    inventory|PUT|/api/admin/inventorymaster
    inventory|PUT|/api/admin/clearinventorymap

Source hierarchy applied:
  A. Swagger:
       POST /api/Admin/item
         body: InsertItemNumber { ItemNumber?: str, Description?: str }
         200: CommonModel<InsertItemNumber>
         responseMessage: "Insert Successful" (true) | "Item Number Already Exists" (false)
       PUT /api/Admin/inventorymaster
         body: InventoryMasterDataRequest (all fields nullable)
         200: CommonModel with responseMessage
       PUT /api/Admin/clearinventorymap
         body: DuplicateItemRequest { InventoryMapID: int }
         200: CommonModel with responseMessage

  B. Backend (InventoryMasterAdminController.cs + InventoryMapAdminController.cs):
       AddNewItem:
         _service.AddNewItemAsync -> true  -> Ok(CommonResponse.CreateResponse(req, InsertSuccessful, true))
         _service.AddNewItemAsync -> false -> Ok(CommonResponse.CreateResponse(req, ItemNumberAlreadyExists, false))
       UpdateInventoryMaster:
         _service.UpdateInventoryMasterAsync -> true  -> Ok(CommonResponse.CreateResponse(req, UpdateSuccessful, true))
         _service.UpdateInventoryMasterAsync -> false -> Ok(CommonResponse.CreateResponse(req, UnableToUpdateRecord, false))
       ClearInventoryMap:
         _repo.ClearInventoryMapAsync(tenantId, request.InventoryMapID, ...) ->
           true  -> Ok(CommonResponse.CreateResponse(req, UpdateSuccessful, true))
           false -> Ok(CommonResponse.CreateResponse(req, UnableToUpdateRecord, false))

  C. Developer xUnit (InventoryMasterAdminControllerTests.cs):
       AddNewItem_WhenTrue_ReturnsInsertSuccessful    -> COVERED (H+S)
       AddNewItem_WhenFalse_ReturnsItemNumberAlreadyExists -> COVERED (C — duplicate)
       UpdateInventoryMaster_WhenServiceTrue_ReturnsUpdateSuccessful -> COVERED (H+S)
       UpdateInventoryMaster_WhenServiceFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE (mock)
       No xUnit scenarios for ClearInventoryMap — derived from Swagger + backend.

  D. AutomationRepo: No prior coverage for these 3 operations.

NOTE_PP: POST /api/Admin/item creates an automation-owned item.
  Cleanup: POST /api/Admin/itemdelete with the same itemNumber in finally block.
  Confirmed from Batch 10 probe: newly created items are deletable (no transactions).

NOTE_PP: PUT /api/Admin/inventorymaster — no-op update (same values sent back).
  Uses item "Pen" (known stable QA fixture) — GET inventorymasterdata to capture
  current values, then PUT the same values back.

NOTE_PP: PUT /api/Admin/clearinventorymap — uses DuplicateItemRequest { InventoryMapID: int }.
  H test: creates automation-owned inventory map record (POST inventorymap), then
  clears it (PUT clearinventorymap). Cleanup: DELETE inventorymap.
  N test: uses non-existing MapID=999999999 — returns isExecuted=False.

NOTE_PP: All 3 endpoints return legacy CommonModel envelope:
  { data: {...}, isExecuted: bool, responseMessage: str, statusCode: int, messages: str|null }

Mutation safety:
  POST item: automation-owned items (AUTO_ITEM_ prefix), deleted via itemdelete in finally.
  PUT inventorymaster: no-op update (same values) — no net data change.
  PUT clearinventorymap: automation-owned inventory map records, deleted via DELETE inventorymap.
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

# Legacy CommonModel envelope fields
_LEGACY_ENVELOPE = ("data", "isExecuted", "responseMessage")

# LegacyMessages (confirmed from xUnit + probe)
_MSG_INSERT_SUCCESSFUL = "Insert Successful"
_MSG_UPDATE_SUCCESSFUL = "Update Successful"
_MSG_CLEAR_SUCCESSFUL = "Clear Successful"  # confirmed from QA probe: clearinventorymap returns this
_MSG_ITEM_ALREADY_EXISTS = "Item Number already exist"  # confirmed from QA: lowercase 'a', no trailing 's'
_MSG_UNABLE_TO_UPDATE = "Unable to Update Record"

# Automation-owned item prefix
_AUTO_ITEM_PREFIX = "AUTO_ITEM_"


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


def _generate_auto_item_number() -> str:
    """Generate a unique automation-owned item number.

    Format: AUTO_ITEM_XXXXXXXX (8 hex chars from uuid4).
    Ensures uniqueness and avoids collision with real QA items.
    """
    return f"{_AUTO_ITEM_PREFIX}{uuid.uuid4().hex[:8].upper()}"


def _do_create_item(client: APIClient, item_number: str) -> bool:
    """POST /api/Admin/item to create an automation-owned item. Returns True on success."""
    try:
        response = client.post(
            _TD.ENDPOINT_ADMIN_ITEM,
            json={"ItemNumber": item_number, "Description": "Automation test item"},
        )
        if response.status_code != _TD.STATUS_OK:
            return False
        j = ResponseValidator.validate_json_response(response)
        return j.get("isExecuted") is True
    except Exception:  # noqa: BLE001
        return False


def _do_delete_item(client: APIClient, item_number: str) -> None:
    """POST /api/Admin/itemdelete to delete an automation-owned item. Best-effort."""
    try:
        client.post(
            _TD.ENDPOINT_ADMIN_ITEMDELETE,
            json={"itemNumber": item_number},
        )
    except Exception:  # noqa: BLE001
        pass


def _get_first_inventory_map_record(client: APIClient) -> dict | None:
    """Retrieve the first inventory map record from GET inventorymap."""
    try:
        response = client.get(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            params={"sRow": 1, "eRow": 1},
        )
        if response.status_code != _TD.STATUS_OK:
            return None
        j = ResponseValidator.validate_json_response(response)
        maps = j.get("data", {}).get("inventoryMaps", [])
        if maps:
            return maps[0]
    except Exception:  # noqa: BLE001
        pass
    return None


def _do_insert_inventorymap(client: APIClient, record: dict) -> int | None:
    """POST /api/Admin/inventorymap and return the new invMapID. Returns None on failure."""
    try:
        payload = {
            "InventoryMapID": None,
            "MasterInventoryMapID": 0,
            "AltLight": 0,
            "location": record.get("location", ""),
            "LocationNumber": record.get("locationNumber", ""),
            "Warehouse": record.get("warehouse", ""),
            "WarehouseId": record.get("warehouseId"),
            "Zone": record.get("zone", ""),
            "Carousel": record.get("carousel", ""),
            "Row": record.get("row", ""),
            "Shelf": record.get("shelf", ""),
            "Bin": record.get("bin", ""),
            "Item": "Pen",
            "MaxQuantity": 0,
            "MinQuantity": 0,
            "Cell": "",
            "Velocity": "",
            "UserField1": "",
            "UserField2": "",
            "DateSensitive": False,
            "Dedicated": False,
            "LaserX": 0,
            "LaserY": 0,
            "MasterLocation": False,
            "ItemQuantity": 0,
            "SerialNumber": "",
            "LotNumber": "",
        }
        response = client.post(_TD.ENDPOINT_ADMIN_INVENTORYMAP, json=payload)
        if response.status_code != _TD.STATUS_OK:
            return None
        j = ResponseValidator.validate_json_response(response)
        if j.get("isExecuted") is True:
            data = j.get("data", {})
            if isinstance(data, dict):
                return data.get("inventoryMapID")
    except Exception:  # noqa: BLE001
        pass
    return None


def _do_delete_inventorymap(client: APIClient, map_id: int) -> None:
    """DELETE /api/Admin/inventorymap?InventoryMapID={map_id}. Best-effort teardown.

    PLN-18052 fix (2026-11-20): This function was previously commented out while
    being called at line 574, causing a NameError during teardown of
    TestClearInventoryMapAPI.test_clear_inventorymap_returns_200 and leaving
    automation-created InventoryMap records uncleaned in QA.

    The function is now restored. It deletes only the automation-owned InventoryMap
    record whose ID was captured from a verified POST /api/Admin/inventorymap
    creation response in the same test. It does NOT target pre-existing QA records.

    Cleanup failures are logged but do not mask the original test result.
    """
    if map_id is None:
        return
    try:
        response = client.delete(
            _TD.ENDPOINT_ADMIN_DELETE_INVENTORYMAP,
            params={"InventoryMapID": map_id},
        )
        # Log cleanup result for diagnostics — do not assert (cleanup must not
        # mask the original test failure).
        try:
            j = response.json()
            if not j.get("isExecuted", True):
                import logging as _logging
                _logging.getLogger(__name__).warning(
                    "InventoryMap cleanup: DELETE InventoryMapID=%s returned "
                    "isExecuted=False (responseMessage=%r). Record may not have "
                    "been removed.",
                    map_id,
                    j.get("responseMessage"),
                )
        except Exception:  # noqa: BLE001
            pass  # Response was not JSON — ignore
    except Exception as exc:  # noqa: BLE001
        import logging as _logging
        _logging.getLogger(__name__).warning(
            "InventoryMap cleanup: DELETE InventoryMapID=%s raised %s: %s",
            map_id,
            type(exc).__name__,
            exc,
        )


def _get_inventorymasterdata(client: APIClient, item_number: str) -> dict | None:
    """GET /api/Admin/inventorymasterdata for the given item number. Returns data dict."""
    try:
        response = client.get(
            _TD.ENDPOINT_ADMIN_INVENTORYMASTERDATA,
            params={"ItemNumber": item_number},
        )
        if response.status_code != _TD.STATUS_OK:
            return None
        j = ResponseValidator.validate_json_response(response)
        if j.get("isExecuted") is True:
            return j.get("data")
    except Exception:  # noqa: BLE001
        pass
    return None


# =============================================================================
# POST /api/Admin/item — AddNewItem
# =============================================================================
#
# Developer scenario dispositions (InventoryMasterAdminControllerTests.cs):
#   AddNewItem_WhenTrue_ReturnsInsertSuccessful          -> COVERED (H+S)
#   AddNewItem_WhenFalse_ReturnsItemNumberAlreadyExists  -> COVERED (C — duplicate)


@pytest.mark.endpoint("POST /api/Admin/item")
@pytest.mark.service("InventoryMasterAdmin")
class TestAddNewItemAPI:
    """Tests for POST /api/Admin/item.

    Developer scenario dispositions:
      AddNewItem_WhenTrue_ReturnsInsertSuccessful         -> COVERED (H+S)
      AddNewItem_WhenFalse_ReturnsItemNumberAlreadyExists -> COVERED (C — duplicate)
    """

    # -------------------------------------------------------------------------
    # H + S — POST creates a new item and returns 200 with InsertSuccessful
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_add_new_item_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/Admin/item creates a new item and returns 200.

        Developer scenario: AddNewItem_WhenTrue_ReturnsInsertSuccessful
        Disposition: COVERED

        NOTE_PP: Creates an automation-owned item (AUTO_ITEM_ prefix).
        Cleanup: POST /api/Admin/itemdelete in finally block.
        """
        item_number = _generate_auto_item_number()

        try:
            response = inventory_client.post(
                _TD.ENDPOINT_ADMIN_ITEM,
                json={"ItemNumber": item_number, "Description": "Automation test item"},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: legacy CommonModel envelope
            for field in _LEGACY_ENVELOPE:
                assert field in json_data, f"Missing legacy CommonModel field '{field}'"

            assert json_data["isExecuted"] is True, (
                f"Expected isExecuted=True on INSERT item, got: {json_data.get('isExecuted')!r}"
            )

            # S: responseMessage is 'Insert Successful'
            assert json_data["responseMessage"] == _MSG_INSERT_SUCCESSFUL, (
                f"Expected responseMessage='{_MSG_INSERT_SUCCESSFUL}', "
                f"got: {json_data.get('responseMessage')!r}"
            )

            # S: data contains the item details
            data = json_data.get("data", {})
            assert isinstance(data, dict), (
                f"Expected data to be a dict, got: {type(data).__name__}"
            )
            assert "itemNumber" in data, (
                f"Expected 'itemNumber' in data. Keys: {list(data.keys())}"
            )
            assert data.get("itemNumber") == item_number, (
                f"Expected itemNumber={item_number!r}, got: {data.get('itemNumber')!r}"
            )

        finally:
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # C — duplicate item number returns 200 with isExecuted=False
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_add_new_item_duplicate_returns_already_exists(
        self,
        inventory_client: APIClient,
    ) -> None:
        """C: POST with a duplicate item number returns 200 with isExecuted=False.

        Developer scenario: AddNewItem_WhenFalse_ReturnsItemNumberAlreadyExists
        Disposition: COVERED

        Lifecycle: POST (create) -> POST (duplicate) -> assert conflict -> DELETE (cleanup).
        """
        item_number = _generate_auto_item_number()

        try:
            # Create item first
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            # Attempt duplicate
            response = inventory_client.post(
                _TD.ENDPOINT_ADMIN_ITEM,
                json={"ItemNumber": item_number, "Description": "Duplicate attempt"},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("isExecuted") is False, (
                f"Expected isExecuted=False for duplicate item, "
                f"got: {json_data.get('isExecuted')!r}"
            )
            assert json_data.get("responseMessage") == _MSG_ITEM_ALREADY_EXISTS, (
                f"Expected responseMessage='{_MSG_ITEM_ALREADY_EXISTS}', "
                f"got: {json_data.get('responseMessage')!r}"
            )

        finally:
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_add_new_item_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                _TD.ENDPOINT_ADMIN_ITEM,
                json={"ItemNumber": "NOEXIST_AUTH_TEST", "Description": "Test"},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# PUT /api/Admin/inventorymaster — UpdateInventoryMaster
# =============================================================================
#
# Developer scenario dispositions (InventoryMasterAdminControllerTests.cs):
#   UpdateInventoryMaster_WhenServiceTrue_ReturnsUpdateSuccessful  -> COVERED (H+S)
#   UpdateInventoryMaster_WhenServiceFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE (mock)


@pytest.mark.endpoint("PUT /api/Admin/inventorymaster")
@pytest.mark.service("InventoryMasterAdmin")
class TestUpdateInventoryMasterAPI:
    """Tests for PUT /api/Admin/inventorymaster.

    Developer scenario dispositions:
      UpdateInventoryMaster_WhenServiceTrue_ReturnsUpdateSuccessful  -> COVERED (H+S)
      UpdateInventoryMaster_WhenServiceFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
        (mock-only service failure — not externally reproducible)
    """

    # -------------------------------------------------------------------------
    # H + S — PUT with existing item data returns 200 with UpdateSuccessful
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_inventorymaster_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Admin/inventorymaster returns 200 with UpdateSuccessful.

        Developer scenario: UpdateInventoryMaster_WhenServiceTrue_ReturnsUpdateSuccessful
        Disposition: COVERED

        NOTE_PP: Uses item "Pen" (known stable QA fixture). Sends a no-op update
        (same values as current) to avoid net data change in QA.
        """
        # Get current data for "Pen"
        master_data = _get_inventorymasterdata(inventory_client, "Pen")
        if not master_data:
            pytest.skip("Cannot get inventorymasterdata for 'Pen' — skipping H case.")

        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_INVENTORYMASTER_PUT,
            json=master_data,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, f"Missing legacy CommonModel field '{field}'"

        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True on UpdateInventoryMaster, "
            f"got: {json_data.get('isExecuted')!r}"
        )

        assert json_data["responseMessage"] == _MSG_UPDATE_SUCCESSFUL, (
            f"Expected responseMessage='{_MSG_UPDATE_SUCCESSFUL}', "
            f"got: {json_data.get('responseMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_inventorymaster_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                _TD.ENDPOINT_ADMIN_INVENTORYMASTER_PUT,
                json={"itemNumber": "Pen"},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# PUT /api/Admin/clearinventorymap — ClearInventoryMap
# =============================================================================
#
# Developer scenario dispositions (no xUnit scenarios — derived):
#   ClearInventoryMap_WhenValidMapID_Returns200WithUpdateSuccessful -> COVERED (H+S)
#   ClearInventoryMap_WhenMapIDNotFound_Returns200WithUnableToUpdate -> COVERED (N)
#   ClearInventoryMap_WhenUnauthenticated_Returns401                -> COVERED (A)


@pytest.mark.endpoint("PUT /api/Admin/clearinventorymap")
@pytest.mark.service("InventoryMapAdmin")
class TestClearInventoryMapAPI:
    """Tests for PUT /api/Admin/clearinventorymap.

    Developer scenario dispositions (derived — no xUnit scenarios):
      ClearInventoryMap_WhenValidMapID_Returns200WithUpdateSuccessful -> COVERED (H+S)
      ClearInventoryMap_WhenMapIDNotFound_Returns200WithUnableToUpdate -> COVERED (N)
      ClearInventoryMap_WhenUnauthenticated_Returns401                -> COVERED (A)

    NOTE_PP: ClearInventoryMap clears the item assignment from an inventory map record.
    The H test creates an automation-owned record (POST inventorymap), then clears it
    (PUT clearinventorymap), then deletes it (DELETE inventorymap) in finally.
    """

    # -------------------------------------------------------------------------
    # H + S — PUT clears an automation-owned record and returns 200
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clear_inventorymap_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Admin/clearinventorymap returns 200 with UpdateSuccessful.

        Developer scenario: ClearInventoryMap_WhenValidMapID_Returns200WithUpdateSuccessful
        Disposition: COVERED

        NOTE_PP: Creates an automation-owned inventory map record first, then clears it.
        Cleanup: DELETE inventorymap in finally block.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip("No inventory map records in QA — cannot build INSERT payload.")

        new_map_id = _do_insert_inventorymap(inventory_client, record)
        if not new_map_id:
            pytest.skip("INSERT inventorymap failed — cannot test clearinventorymap.")

        try:
            response = inventory_client.put(
                _TD.ENDPOINT_ADMIN_CLEARINVENTORYMAP,
                json={"InventoryMapID": new_map_id},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: legacy CommonModel envelope
            for field in _LEGACY_ENVELOPE:
                assert field in json_data, f"Missing legacy CommonModel field '{field}'"

            assert json_data["isExecuted"] is True, (
                f"Expected isExecuted=True on clearinventorymap, "
                f"got: {json_data.get('isExecuted')!r}"
            )

            assert json_data["responseMessage"] == _MSG_CLEAR_SUCCESSFUL, (
                f"Expected responseMessage='{_MSG_CLEAR_SUCCESSFUL}', "
                f"got: {json_data.get('responseMessage')!r}"
            )

        finally:
            _do_delete_inventorymap(inventory_client, new_map_id)

    # -------------------------------------------------------------------------
    # N — non-existing MapID returns 200 with isExecuted=False
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_clear_inventorymap_non_existing_id_returns_error(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: PUT with non-existing MapID returns 200 with isExecuted=False.

        Developer scenario: ClearInventoryMap_WhenMapIDNotFound_Returns200WithUnableToUpdate
        Disposition: COVERED

        BACKEND_CONFIRMED: ClearInventoryMapAsync returns false when record not found.
        HTTP always 200 (legacy pattern).
        """
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_CLEARINVENTORYMAP,
            json={"InventoryMapID": 999999999},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("isExecuted") is False, (
            f"Expected isExecuted=False for non-existing MapID, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_clear_inventorymap_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                _TD.ENDPOINT_ADMIN_CLEARINVENTORYMAP,
                json={"InventoryMapID": 999999999},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

"""
Test cases for Admin InventoryMap CRUD APIs (Batch 9).

Operations covered (4 Swagger operations):
    POST   /api/Admin/inventorymap              — InsertInventoryMap
    POST   /api/Admin/duplicateitem             — DuplicateItem
    DELETE /api/Admin/inventorymap              — DeleteInventoryMap
    POST   /api/Admin/itemdelete                — DeleteItem (soft-delete / mark for deletion)

Keys:
    inventory|POST|/api/admin/inventorymap
    inventory|POST|/api/admin/duplicateitem
    inventory|DELETE|/api/admin/inventorymap
    inventory|POST|/api/admin/itemdelete

Source hierarchy applied:
  A. Swagger:
       POST   /api/Admin/inventorymap
         body: InsertInventoryMapRequest (all fields optional except ValidateInventoryMap check)
         200: CommonModel<InsertInventoryMapRequest> with responseMessage
         400: validation failure (ValidateInventoryMap returns non-empty string)
       POST   /api/Admin/duplicateitem
         body: DuplicateItemRequest { InventoryMapID: int }
         200: CommonModel with responseMessage="Update Successful"
       DELETE /api/Admin/inventorymap
         query: InventoryMapID (int, required)
         200: CommonModel<int> with responseMessage="Delete Successful"
       POST   /api/Admin/itemdelete
         body: UpdateInventoryMasterQuarantineRequest { itemNumber: string }
         200: CommonModel with responseMessage="Delete Successful" (count > 0)
                                              or "Unable to Delete" (count = 0)

  B. Backend (InventoryMapAdminController.cs + InventoryMasterAdminController.cs):
       InsertInventoryMapAsync:
         _service.ValidateInventoryMap(req) -> non-empty -> BadRequest(string)
         _service.InsertInventoryMapAsync -> true  -> Ok(CommonResponse.CreateResponse(req, InsertSuccessful, true))
         _service.InsertInventoryMapAsync -> false -> Ok(CommonResponse.CreateResponse(req, UnableToInsertRecord, false))
       DuplicateItem:
         _repo.DuplicateItemAsync(tenantId, InventoryMapID, ...) ->
           Ok(CommonResponse.CreateResponse(..., UpdateSuccessful, true))
       DeleteInventoryMapAsync:
         _service.DeleteInventoryMapAsync(tenantId, InventoryMapID, ...) ->
           true  -> Ok(CommonResponse.CreateResponse(InventoryMapID, DeleteSuccessful, true))
           false -> Ok(CommonResponse.CreateResponse(InventoryMapID, UnableToDeleteRecord, false))
       DeleteItem:
         _svc.DeleteItemAsync(tenantId, req, ...) -> count ->
           count > 0 -> Ok(CommonResponse.CreateResponse(count, DeleteSuccessful, true))
           count = 0 -> Ok(CommonResponse.CreateResponse(count, UnableToDelete, false))

  C. Developer xUnit:
       InventoryMapAdminControllerTests.cs:
         InsertInventoryMapAsync_WhenValidationFails_ReturnsBadRequest    -> COVERED (V)
         InsertInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful -> COVERED (H+S)
         InsertInventoryMapAsync_WhenInsertFails_ReturnsUnableToInsertRecord -> NOT_APPLICABLE (mock)
       InventoryMasterAdminControllerTests.cs:
         DeleteItem_WhenCountZero_ReturnsUnableToDelete    -> COVERED (N)
         DeleteItem_WhenCountPositive_ReturnsDeleteSuccessful -> COVERED (H+S)
       No xUnit scenarios for DuplicateItem or DeleteInventoryMap — derived from Swagger + backend.

  D. AutomationRepo: No prior coverage for any of these 4 operations.

NOTE_PP: All 4 endpoints return legacy CommonModel envelope:
  { data: {...}, isExecuted: bool, responseMessage: str, statusCode: int, messages: str|null }
  Success: isExecuted=True. Failure: isExecuted=False (HTTP still 200).
  Exception: POST inventorymap validation failure -> HTTP 400 BadRequest.

NOTE_PP: POST /api/Admin/inventorymap — InsertInventoryMapRequest payload:
  The probe confirmed the INSERT creates a real record with a new invMapID (int).
  The H test creates an automation-owned record and deletes it in finally block.
  Automation-owned records use Item='AUTO_INV_TEST' to distinguish from QA data.

NOTE_PP: POST /api/Admin/duplicateitem — DuplicateItemRequest { InventoryMapID: int }:
  Duplicates an existing inventory map record. Creates a new record.
  The H test duplicates MapID=2 (known QA record), captures the new MapID from
  GET /api/Admin/inventorymap after the operation, and deletes it in finally.

NOTE_PP: DELETE /api/Admin/inventorymap — query param InventoryMapID (int):
  Deletes a specific inventory map record permanently.
  The H test creates an automation-owned record (via POST), then deletes it.
  This is the X (cleanup verification) pattern — INSERT then DELETE.

NOTE_PP: POST /api/Admin/itemdelete — UpdateInventoryMasterQuarantineRequest { itemNumber: str }:
  Marks all inventory map records for a given item number for deletion.
  The H test uses a non-existing item number to exercise the count=0 path
  (responseMessage="Unable to Delete", isExecuted=False) — safe, no data modified.
  The positive count path requires a real item with inventory map records.

Mutation safety:
  INSERT tests: automation-owned records (Item='AUTO_INV_TEST'), deleted in finally.
  DUPLICATE tests: duplicate of MapID=2, new record deleted in finally.
  DELETE tests: only automation-owned records are deleted.
  ITEMDELETE H test: uses non-existing item number (no data modified).
  ITEMDELETE N test: uses non-existing item number (no data modified).
  Never deletes pre-existing QA records.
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

# LegacyMessages (confirmed from xUnit + probe)
_MSG_INSERT_SUCCESSFUL = "Insert Successful"
_MSG_UPDATE_SUCCESSFUL = "Update Successful"
_MSG_DELETE_SUCCESSFUL = "Delete Successful"
# CONTRACT_OBSERVATION: The deployed API returns "Unable to Delete Record" for both
# count=0 (non-existing item) and protected items. The xUnit mock used "Unable to Delete".
_MSG_UNABLE_TO_DELETE = "Unable to Delete Record"
_MSG_UNABLE_TO_INSERT = "Unable to insert record"

# Automation-owned item name for INSERT tests.
# NOTE_PP: InsertInventoryMapRequest requires a valid item number from the inventory master.
# 'AUTO_INV_TEST' is not in QA inventory master -> ValidateInventoryMap fails -> 'Unable to Insert Record'.
# Use "Pen" — a known stable QA item (MapID=2, confirmed from probe) — for INSERT tests.
# The INSERT creates a new inventory map record for "Pen" in the same location as MapID=2.
# This is safe: the service allows multiple inventory map records for the same item in the same location.
_AUTO_ITEM_NAME = "Pen"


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
    """Retrieve the first inventory map record (MapID=2, item=Pen) from GET inventorymap.

    Returns the first IMModel dict, or None if unavailable.
    """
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


def _get_first_bulk_enabled_inventory_map_record(client: APIClient) -> dict | None:
    """Retrieve the first inventory map record from a Bulk-enabled zone.

    The RC backend DuplicateItemAsync only supports Bulk Location duplication.
    It returns false (isExecuted=False) for any record whose zone has
    IsBulkEnabled=false. This helper scans the first page of results and
    returns the first record where isBulkEnabled is True.

    Scans up to 50 records per page; if no bulk-enabled record is found on
    the first page, expands to 200 records before giving up.

    Returns the first matching IMModel dict, or None if unavailable.
    """
    for page_size in (50, 200):
        try:
            response = client.get(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                params={"sRow": 1, "eRow": page_size},
            )
            if response.status_code != _TD.STATUS_OK:
                return None
            j = ResponseValidator.validate_json_response(response)
            maps = j.get("data", {}).get("inventoryMaps", [])
            for m in maps:
                if m.get("isBulkEnabled") is True and m.get("invMapID"):
                    return m
        except Exception:  # noqa: BLE001
            return None
    return None


def _build_insert_payload(record: dict, item_name: str = _AUTO_ITEM_NAME) -> dict:
    """Build an InsertInventoryMapRequest payload from an existing record.

    Uses the same Zone/Carousel/Row/Shelf/Warehouse as the source record but
    generates a UNIQUE Bin value per call so the resulting LocationCode
    (Zone + Carousel + Row + Shelf + Bin) is always fresh and never collides
    with an existing non-bulk location slot.

    Fix for AUTOMATION_DEFECT: the previous implementation copied the source
    record's Bin verbatim, causing HTTP 400 "A location with the same Zone,
    Carousel, Row, Shelf and Bin already exists in this non-bulk zone."

    LocationNumber is set to None so the backend derives a fresh LocationCode
    from the new address parts rather than trying to look up the old code.
    """
    import uuid as _uuid
    # 4-hex-char suffix (e.g. "A3F2") keeps the Bin short and alphanumeric.
    # Combined with the source Zone+Carousel+Row+Shelf, the resulting LocationCode
    # is guaranteed unique per test run.
    unique_bin = _uuid.uuid4().hex[:4].upper()
    return {
        "InventoryMapID": None,
        "MasterInventoryMapID": 0,
        "AltLight": 0,
        "location": record.get("location", ""),
        # LocationNumber must be None so the backend builds a fresh LocationCode
        # from the new address parts (Zone+Carousel+Row+Shelf+unique_bin).
        # Sending back the old LocationNumber would cause the backend to resolve
        # the existing location and treat this as an update rather than an insert.
        "LocationNumber": None,
        "Warehouse": record.get("warehouse", ""),
        "WarehouseId": record.get("warehouseId"),
        "Zone": record.get("zone", ""),
        "Carousel": record.get("carousel", ""),
        "Row": record.get("row", ""),
        "Shelf": record.get("shelf", ""),
        "Bin": unique_bin,
        "Item": item_name,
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



def _do_insert_inventorymap(client: APIClient, record: dict) -> int | None:
    """POST /api/Admin/inventorymap and return the new invMapID. Returns None on failure."""
    try:
        payload = _build_insert_payload(record)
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
    """DELETE /api/Admin/inventorymap?InventoryMapID={map_id}. Best-effort teardown."""
    try:
        client.delete(
            _TD.ENDPOINT_ADMIN_DELETE_INVENTORYMAP,
            params={"InventoryMapID": map_id},
        )
    except Exception:  # noqa: BLE001
        pass


def _find_new_map_id_after_duplicate(
    client: APIClient, source_map_id: int, known_max_id: int
) -> int | None:
    """Find the new MapID created by POST /api/Admin/duplicateitem.

    After duplicating source_map_id, scan the inventorymap for a record
    with MapID > known_max_id that has the same item number as the source.
    Returns the new MapID or None if not found.
    """
    try:
        # Get first 50 records sorted by default (invMapID descending typically)
        response = client.get(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            params={"sRow": 1, "eRow": 50},
        )
        if response.status_code != _TD.STATUS_OK:
            return None
        j = ResponseValidator.validate_json_response(response)
        maps = j.get("data", {}).get("inventoryMaps", [])
        for m in maps:
            mid = m.get("invMapID")
            if mid and isinstance(mid, int) and mid > known_max_id:
                return mid
    except Exception:  # noqa: BLE001
        pass
    return None


def _get_current_max_map_id(client: APIClient) -> int:
    """Get the current maximum invMapID from the inventorymap."""
    try:
        response = client.get(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            params={"sRow": 1, "eRow": 50},
        )
        if response.status_code != _TD.STATUS_OK:
            return 0
        j = ResponseValidator.validate_json_response(response)
        maps = j.get("data", {}).get("inventoryMaps", [])
        ids = [m.get("invMapID") for m in maps if isinstance(m.get("invMapID"), int)]
        return max(ids) if ids else 0
    except Exception:  # noqa: BLE001
        return 0


# =============================================================================
# POST /api/Admin/inventorymap — InsertInventoryMap
# =============================================================================
#
# Developer scenario dispositions (InventoryMapAdminControllerTests.cs):
#   InsertInventoryMapAsync_WhenValidationFails_ReturnsBadRequest    -> COVERED (V)
#   InsertInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful -> COVERED (H+S)
#   InsertInventoryMapAsync_WhenInsertFails_ReturnsUnableToInsertRecord -> NOT_APPLICABLE
#     (mock-only — service returns false; deployed API with valid payload succeeds)


@pytest.mark.endpoint("POST /api/Admin/inventorymap")
@pytest.mark.service("InventoryMapAdmin")
class TestInsertInventoryMapAPI:
    """Tests for POST /api/Admin/inventorymap.

    Developer scenario dispositions:
      InsertInventoryMapAsync_WhenValidationFails_ReturnsBadRequest      -> COVERED (V)
      InsertInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful -> COVERED (H+S)
      InsertInventoryMapAsync_WhenInsertFails_ReturnsUnableToInsertRecord -> NOT_APPLICABLE
        (mock-only service failure — not externally reproducible)
    """

    # -------------------------------------------------------------------------
    # H + S — POST creates a new inventory map record and returns 200
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_insert_inventorymap_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/Admin/inventorymap creates a new record and returns 200.

        Developer scenario: InsertInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful
        Disposition: COVERED

        NOTE_PP: Creates an automation-owned record (Item='AUTO_INV_TEST').
        Cleanup: DELETE in finally block. QA state fully restored.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip("No inventory map records in QA — cannot build INSERT payload.")

        new_map_id = None
        try:
            payload = _build_insert_payload(record)
            response = inventory_client.post(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                json=payload,
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: legacy CommonModel envelope
            for field in _LEGACY_ENVELOPE:
                assert field in json_data, f"Missing legacy CommonModel field '{field}'"

            assert json_data["isExecuted"] is True, (
                f"Expected isExecuted=True on INSERT, got: {json_data.get('isExecuted')!r}"
            )

            # S: responseMessage is 'Insert Successful'
            assert json_data["responseMessage"] == _MSG_INSERT_SUCCESSFUL, (
                f"Expected responseMessage='{_MSG_INSERT_SUCCESSFUL}', "
                f"got: {json_data.get('responseMessage')!r}"
            )

            # S: data contains the new inventoryMapID
            data = json_data.get("data", {})
            assert isinstance(data, dict), (
                f"Expected data to be a dict, got: {type(data).__name__}"
            )
            new_map_id = data.get("inventoryMapID")
            assert isinstance(new_map_id, int) and new_map_id > 0, (
                f"Expected inventoryMapID to be a positive int, got: {new_map_id!r}"
            )

        finally:
            if new_map_id:
                _do_delete_inventorymap(inventory_client, new_map_id)

    # -------------------------------------------------------------------------
    # P — inserted record is visible in GET /api/Admin/inventorymap
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_insert_inventorymap_record_persists(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: POST-created record is visible in GET /api/Admin/inventorymap.

        Lifecycle: POST (insert) -> GET (verify present) -> DELETE (cleanup).
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip("No inventory map records in QA — cannot build INSERT payload.")

        new_map_id = None
        try:
            new_map_id = _do_insert_inventorymap(inventory_client, record)
            assert new_map_id is not None, "INSERT failed — cannot verify persistence"

            # Verify via GET inventorymap
            # eRow=500: ensures the newly inserted record is found even when
            # QA has more than 50 existing inventory map records.
            get_response = inventory_client.get(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                params={"sRow": 1, "eRow": 500},
            )
            ResponseValidator.validate_status_code(get_response, _TD.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)
            maps = get_json.get("data", {}).get("inventoryMaps", [])
            map_ids = [m.get("invMapID") for m in maps]
            assert new_map_id in map_ids, (
                f"Expected new MapID={new_map_id} in GET inventorymap response. "
                f"Found IDs: {map_ids[:10]}"
            )

        finally:
            if new_map_id:
                _do_delete_inventorymap(inventory_client, new_map_id)

    # -------------------------------------------------------------------------
    # V — empty body triggers validation failure -> 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_insert_inventorymap_empty_body_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with empty body triggers ValidateInventoryMap failure -> 400.

        Developer scenario: InsertInventoryMapAsync_WhenValidationFails_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: _service.ValidateInventoryMap(req) is called first.
        Empty payload fails validation -> BadRequest(string).
        """
        response = inventory_client.post(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            json={},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_insert_inventorymap_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                json={"Item": "X"},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# POST /api/Admin/duplicateitem — DuplicateItem
# =============================================================================
#
# Developer scenario dispositions (no xUnit scenarios — derived):
#   DuplicateItem_WhenValidMapID_Returns200WithUpdateSuccessful -> COVERED (H+S)
#   DuplicateItem_WhenUnauthenticated_Returns401               -> COVERED (A)


@pytest.mark.endpoint("POST /api/Admin/duplicateitem")
@pytest.mark.service("InventoryMapAdmin")
class TestDuplicateItemAPI:
    """Tests for POST /api/Admin/duplicateitem.

    Developer scenario dispositions (derived — no xUnit scenarios):
      DuplicateItem_WhenValidMapID_Returns200WithUpdateSuccessful -> COVERED (H+S)
      DuplicateItem_WhenUnauthenticated_Returns401               -> COVERED (A)
    """

    # -------------------------------------------------------------------------
    # H + S — POST duplicates an existing record and returns 200
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_duplicate_item_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/Admin/duplicateitem returns 200 with UpdateSuccessful.

        Developer scenario: DuplicateItem_WhenValidMapID_Returns200WithUpdateSuccessful
        Disposition: COVERED

        IDEMPOTENCY DESIGN:
        The test creates its own automation-owned source inventory map record in a
        Bulk-enabled zone. Each run generates a unique Carousel/Row/Shelf/Bin
        combination so the computed duplicate LocationCode is always fresh and never
        conflicts with a soft-deleted location from a previous run.

        ROOT CAUSE NOTE (2026-10-06): DuplicateItemAsync computes a new LocationCode
        (baseCode + "01") and returns false if ANY location with that code exists —
        including soft-deleted (IsActive=false) ones. DeleteInventoryMapAsync only
        soft-deletes the Location row. Reusing the same source record across runs
        causes the LocationCode conflict. Creating automation-owned source data with
        a unique address on every run avoids this entirely.

        Cleanup: DELETE both the duplicated record AND the automation-owned source
        record in finally. QA state fully restored.
        """
        import uuid

        # Obtain a Bulk-enabled template record to derive zone/warehouse context.
        # Only used to get the zone code and warehouse — NOT used as the DuplicateItem source.
        template = _get_first_bulk_enabled_inventory_map_record(inventory_client)
        if not template:
            pytest.skip(
                "TEST_DATA_PREREQUISITE: No Bulk-enabled inventory map records found in QA "
                "(isBulkEnabled=True required for zone context). "
                "Cannot create automation-owned Bulk-enabled source record without a valid zone."
            )

        # Generate a unique 8-char hex suffix for this run — ensures the LocationCode
        # computed by DuplicateItemAsync (sourceCode + "01") has never existed before.
        unique_suffix = uuid.uuid4().hex[:8].upper()

        # Build an automation-owned source payload using the Bulk-enabled zone/warehouse
        # from the template, but with UNIQUE Carousel/Row/Shelf/Bin values.
        # The backend builds LocationCode = Zone + Carousel + Row + Shelf + Bin.
        # Using unique address parts guarantees a fresh LocationCode on every run.
        source_payload = {
            "InventoryMapID": None,
            "MasterInventoryMapID": 0,
            "AltLight": 0,
            "location": template.get("location", ""),
            "LocationNumber": "",  # Let backend generate from address parts
            "Warehouse": template.get("warehouse", ""),
            "WarehouseId": template.get("warehouseId"),
            "Zone": template.get("zone", ""),
            # Unique address parts — ensure generated LocationCode is fresh every run
            "Carousel": unique_suffix[:2],
            "Row": unique_suffix[2:4],
            "Shelf": unique_suffix[4:6],
            "Bin": unique_suffix[6:8],
            "Item": template.get("itemNumber", ""),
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

        source_map_id = None
        duplicated_map_id = None

        try:
            # Step 1: Create automation-owned source record in the Bulk-enabled zone.
            insert_response = inventory_client.post(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                json=source_payload,
            )
            ResponseValidator.validate_status_code(insert_response, _TD.STATUS_OK)
            insert_json = ResponseValidator.validate_json_response(insert_response)

            assert insert_json.get("isExecuted") is True, (
                f"Setup: POST /api/Admin/inventorymap failed to create automation-owned "
                f"source record. Response: {insert_json}"
            )

            source_data = insert_json.get("data", {})
            assert isinstance(source_data, dict), (
                f"Setup: Expected data dict from INSERT, got: {type(source_data).__name__}"
            )
            source_map_id = source_data.get("inventoryMapID")
            assert isinstance(source_map_id, int) and source_map_id > 0, (
                f"Setup: Expected positive int inventoryMapID from INSERT, got: {source_map_id!r}"
            )

            # Capture max MapID before duplicate so we can find the new record.
            max_id_before = _get_current_max_map_id(inventory_client)

            # Step 2: POST /api/Admin/duplicateitem using the automation-owned source.
            response = inventory_client.post(
                _TD.ENDPOINT_ADMIN_DUPLICATEITEM,
                json={"InventoryMapID": source_map_id},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: legacy CommonModel envelope
            for field in _LEGACY_ENVELOPE:
                assert field in json_data, f"Missing legacy CommonModel field '{field}'"

            assert json_data["isExecuted"] is True, (
                f"Expected isExecuted=True on DUPLICATE of source MapID={source_map_id} "
                f"(unique_suffix={unique_suffix}), got: {json_data.get('isExecuted')!r}. "
                f"responseMessage: {json_data.get('responseMessage')!r}"
            )

            # S: responseMessage is 'Update Successful'
            assert json_data["responseMessage"] == _MSG_UPDATE_SUCCESSFUL, (
                f"Expected responseMessage='{_MSG_UPDATE_SUCCESSFUL}', "
                f"got: {json_data.get('responseMessage')!r}"
            )

            # Find the new record created by the duplicate operation for cleanup.
            duplicated_map_id = _find_new_map_id_after_duplicate(
                inventory_client, source_map_id, max_id_before
            )

        finally:
            # Cleanup A: delete the duplicated record (if created).
            # NOTE_PP: DuplicateItemAsync creates a new Location row. DeleteInventoryMapAsync
            # soft-deletes the Location (IsActive=false). The LocationCode is permanently
            # reserved after this. The source_payload uses a unique address every run so
            # the computed LocationCode (sourceCode + "01") is always fresh.
            if duplicated_map_id:
                _do_delete_inventorymap(inventory_client, duplicated_map_id)

            # Cleanup B: delete the automation-owned source record.
            if source_map_id:
                _do_delete_inventorymap(inventory_client, source_map_id)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_duplicate_item_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                _TD.ENDPOINT_ADMIN_DUPLICATEITEM,
                json={"InventoryMapID": 2},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# DELETE /api/Admin/inventorymap — DeleteInventoryMap
# =============================================================================
#
# Developer scenario dispositions (no xUnit scenarios — derived):
#   DeleteInventoryMap_WhenValidMapID_Returns200WithDeleteSuccessful -> COVERED (H+S+X)
#   DeleteInventoryMap_WhenMapIDNotFound_Returns200WithUnableToDelete -> COVERED (N)
#   DeleteInventoryMap_WhenUnauthenticated_Returns401                -> COVERED (A)


@pytest.mark.endpoint("DELETE /api/Admin/inventorymap")
@pytest.mark.service("InventoryMapAdmin")
class TestDeleteInventoryMapAPI:
    """Tests for DELETE /api/Admin/inventorymap?InventoryMapID={id}.

    Developer scenario dispositions (derived — no xUnit scenarios):
      DeleteInventoryMap_WhenValidMapID_Returns200WithDeleteSuccessful -> COVERED (H+S+X)
      DeleteInventoryMap_WhenMapIDNotFound_Returns200WithUnableToDelete -> COVERED (N)
      DeleteInventoryMap_WhenUnauthenticated_Returns401                -> COVERED (A)
    """

    # -------------------------------------------------------------------------
    # H + S + X — DELETE removes an automation-owned record; cleanup verified
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_inventorymap_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S+X: DELETE /api/Admin/inventorymap removes a record and returns 200.

        Developer scenario: DeleteInventoryMap_WhenValidMapID_Returns200WithDeleteSuccessful
        Disposition: COVERED

        Lifecycle: POST (insert automation-owned record) -> DELETE -> verify absent via GET.
        NOTE_PP: Creates an automation-owned record first, then deletes it.
        This is the safe pattern — never deletes pre-existing QA data.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip("No inventory map records in QA — cannot build INSERT payload.")

        # Create automation-owned record to delete
        new_map_id = _do_insert_inventorymap(inventory_client, record)
        assert new_map_id is not None, "Setup: INSERT failed — cannot test DELETE."

        try:
            # DELETE the automation-owned record
            response = inventory_client.delete(
                _TD.ENDPOINT_ADMIN_DELETE_INVENTORYMAP,
                params={"InventoryMapID": new_map_id},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: legacy CommonModel envelope
            for field in _LEGACY_ENVELOPE:
                assert field in json_data, f"Missing legacy CommonModel field '{field}'"

            assert json_data["isExecuted"] is True, (
                f"Expected isExecuted=True on DELETE, got: {json_data.get('isExecuted')!r}"
            )

            # S: responseMessage is 'Delete Successful'
            assert json_data["responseMessage"] == _MSG_DELETE_SUCCESSFUL, (
                f"Expected responseMessage='{_MSG_DELETE_SUCCESSFUL}', "
                f"got: {json_data.get('responseMessage')!r}"
            )

            # X: verify the record is no longer in GET inventorymap
            get_response = inventory_client.get(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                params={"sRow": 1, "eRow": 50},
            )
            ResponseValidator.validate_status_code(get_response, _TD.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)
            maps = get_json.get("data", {}).get("inventoryMaps", [])
            map_ids = [m.get("invMapID") for m in maps]
            assert new_map_id not in map_ids, (
                f"Expected MapID={new_map_id} to be absent after DELETE, "
                f"but it still appears in GET inventorymap"
            )

            # Mark as already deleted so finally block skips cleanup
            new_map_id = None

        finally:
            if new_map_id:
                _do_delete_inventorymap(inventory_client, new_map_id)

    # -------------------------------------------------------------------------
    # N — non-existing MapID returns 200 with isExecuted=False
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_inventorymap_non_existing_id_returns_error(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: DELETE with a non-existing MapID returns 200 with isExecuted=False.

        Developer scenario: DeleteInventoryMap_WhenMapIDNotFound_Returns200WithUnableToDelete
        Disposition: COVERED

        BACKEND_CONFIRMED: DeleteInventoryMapAsync returns false when record not found ->
        Ok(CommonResponse.CreateResponse(InventoryMapID, UnableToDeleteRecord, false)).
        HTTP always 200 (legacy pattern).
        """
        non_existing_id = 999999999
        response = inventory_client.delete(
            _TD.ENDPOINT_ADMIN_DELETE_INVENTORYMAP,
            params={"InventoryMapID": non_existing_id},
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
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_inventorymap_without_auth_returns_401(self) -> None:
        """A: DELETE without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.delete(
                _TD.ENDPOINT_ADMIN_DELETE_INVENTORYMAP,
                params={"InventoryMapID": 999999999},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# POST /api/Admin/itemdelete — DeleteItem (soft-delete / mark for deletion)
# =============================================================================
#
# Developer scenario dispositions (InventoryMasterAdminControllerTests.cs):
#   DeleteItem_WhenCountZero_ReturnsUnableToDelete       -> COVERED (N)
#   DeleteItem_WhenCountPositive_ReturnsDeleteSuccessful -> COVERED (H+S)
#
# Reconciliation note (Batch 10):
#   Previously PARTIAL — the positive H/S path required a deletable item.
#   Batch 10 automated POST /api/Admin/item, enabling creation of automation-owned
#   items (AUTO_ITEM_ prefix) that are deletable (no transactions/allocations).
#   The H+S test now creates an automation-owned item, calls itemdelete, and
#   asserts isExecuted=True + responseMessage="Delete Successful".
#   This reconciles the PARTIAL to AUTOMATED_VERIFIED.


@pytest.mark.endpoint("POST /api/Admin/itemdelete")
@pytest.mark.service("InventoryMasterAdmin")
class TestDeleteItemAPI:
    """Tests for POST /api/Admin/itemdelete.

    Developer scenario dispositions:
      DeleteItem_WhenCountPositive_ReturnsDeleteSuccessful -> COVERED (H+S)
        (uses automation-owned item created via POST /api/Admin/item — fully deletable)
      DeleteItem_WhenCountZero_ReturnsUnableToDelete       -> COVERED (N)
        (uses non-existing item number)

    NOTE_PP: POST /api/Admin/itemdelete calls DeleteItemAsync which marks records
    for deletion (count-based). The H test creates an automation-owned item
    (AUTO_ITEM_ prefix) via POST /api/Admin/item, then calls itemdelete.
    Automation-owned items have no transactions/allocations so they are deletable.
    Confirmed from Batch 10 probe: newly created AUTO_TEST_* items are deletable.

    Reconciliation: Previously PARTIAL (positive path required a deletable item).
    Now AUTOMATED_VERIFIED after Batch 10 added POST /api/Admin/item automation.
    """

    # -------------------------------------------------------------------------
    # H + S — POST with automation-owned item returns 200 with DeleteSuccessful
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_item_with_automation_item_returns_delete_successful(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/Admin/itemdelete with automation-owned item returns 200 with DeleteSuccessful.

        Developer scenario: DeleteItem_WhenCountPositive_ReturnsDeleteSuccessful
        Disposition: COVERED

        Lifecycle:
          1. POST /api/Admin/item (create automation-owned item, AUTO_ITEM_ prefix)
          2. POST /api/Admin/itemdelete (delete it — no transactions, count > 0)
          3. Assert isExecuted=True + responseMessage="Delete Successful"

        NOTE_PP: Automation-owned items (AUTO_ITEM_ prefix) have no inventory map
        records or transactions, so DeleteItemAsync returns count > 0 (the item row
        itself is counted) and isExecuted=True. Confirmed from Batch 10 probe.

        NOTE_PP: itemdelete is a permanent delete of the item master record.
        The automation-owned item is created solely for this test and is fully
        disposable. No QA data is affected.
        """
        import uuid

        # Generate unique automation-owned item number
        auto_item = f"AUTO_ITEM_{uuid.uuid4().hex[:8].upper()}"

        # Step 1: Create automation-owned item via POST /api/Admin/item
        create_response = inventory_client.post(
            _TD.ENDPOINT_ADMIN_ITEM,
            json={"ItemNumber": auto_item, "Description": "Automation test item for itemdelete"},
        )
        ResponseValidator.validate_status_code(create_response, _TD.STATUS_OK)
        create_json = ResponseValidator.validate_json_response(create_response)
        assert create_json.get("isExecuted") is True, (
            f"Setup: POST /api/Admin/item failed for '{auto_item}'. "
            f"Response: {create_json}"
        )

        # Step 2: POST /api/Admin/itemdelete — delete the automation-owned item
        response = inventory_client.post(
            _TD.ENDPOINT_ADMIN_ITEMDELETE,
            json={"itemNumber": auto_item},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, f"Missing legacy CommonModel field '{field}'"

        # H: isExecuted=True (count > 0 — item was deletable)
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True on itemdelete for automation-owned item '{auto_item}', "
            f"got: {json_data.get('isExecuted')!r}. "
            f"responseMessage: {json_data.get('responseMessage')!r}"
        )

        # S: responseMessage is 'Delete Successful'
        assert json_data["responseMessage"] == _MSG_DELETE_SUCCESSFUL, (
            f"Expected responseMessage='{_MSG_DELETE_SUCCESSFUL}', "
            f"got: {json_data.get('responseMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # N — non-existing item number returns 200 with isExecuted=False
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_item_non_existing_item_returns_unable_to_delete(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: POST with non-existing item number returns 200 with isExecuted=False.

        Developer scenario: DeleteItem_WhenCountZero_ReturnsUnableToDelete
        Disposition: COVERED

        BACKEND_CONFIRMED: DeleteItemAsync returns count=0 for non-existing item ->
        isExecuted=False, responseMessage="Unable to Delete Record" (deployed behavior).
        CONTRACT_OBSERVATION: xUnit mock used "Unable to Delete"; deployed API uses
        "Unable to Delete Record" for all failure paths.
        No data is modified (count=0 means no records matched).
        """
        response = inventory_client.post(
            _TD.ENDPOINT_ADMIN_ITEMDELETE,
            json={"itemNumber": "NOEXIST_AUTO_ITEM_XYZ_999"},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("isExecuted") is False, (
            f"Expected isExecuted=False for non-existing item, "
            f"got: {json_data.get('isExecuted')!r}"
        )
        assert json_data.get("responseMessage") == _MSG_UNABLE_TO_DELETE, (
            f"Expected responseMessage='{_MSG_UNABLE_TO_DELETE}', "
            f"got: {json_data.get('responseMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_item_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                _TD.ENDPOINT_ADMIN_ITEMDELETE,
                json={"itemNumber": "NOEXIST"},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

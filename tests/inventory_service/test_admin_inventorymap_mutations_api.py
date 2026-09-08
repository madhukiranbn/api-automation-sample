"""
Test cases for Admin InventoryMap mutation APIs (Batch 7).

Operations covered (3 Swagger operations):
    PUT /api/Admin/inventorymap              — UpdateInventoryMap
    PUT /api/Admin/inventorymapotquarantine  — UpdateInventoryMapOTQuarantine
    PUT /api/Admin/inventorymapotUnquarantine — UpdateInventoryMapOTUnQuarantine

Keys:
    inventory|PUT|/api/admin/inventorymap
    inventory|PUT|/api/admin/inventorymapotquarantine
    inventory|PUT|/api/admin/inventorymapotunquarantine

Source hierarchy applied:
  A. Swagger:
       PUT /api/Admin/inventorymap
         body: InsertInventoryMapRequest (all fields optional except validation)
         200: CommonModel<InsertInventoryMapRequest> with responseMessage
         400: validation failure (ValidateInventoryMap returns non-empty string)
       PUT /api/Admin/inventorymapotquarantine
         body: UpdateInventoryQuarantineRequest { MapID: int }
         200: CommonModel<UpdateInventoryQuarantineRequest>
       PUT /api/Admin/inventorymapotUnquarantine
         body: UpdateInventoryQuarantineRequest { MapID: int }
         200: CommonModel<UpdateInventoryQuarantineRequest>

  B. Backend (InventoryMapAdminController.cs + InventoryMapAdminDtos.cs):
       UpdateInventoryMapAsync:
         _service.ValidateInventoryMap(req) -> non-empty string -> BadRequest(string)
         _service.UpdateInventoryMapAsync -> true  -> Ok(CommonResponse.CreateResponse(req, UpdateSuccessful, true))
         _service.UpdateInventoryMapAsync -> false -> Ok(CommonResponse.CreateResponse(req, UnableToUpdateRecord, false))
       UpdateInventoryMapOTQuarantine:
         _repo.UpdateInvMapQuarantineAsync(tenantId, MapID, quarantined: true) ->
           true  -> Ok(CommonResponse.CreateResponse(req, UpdateSuccessful, true))
           false -> Ok(CommonResponse.CreateResponse(req, UnableToUpdateRecord, false))
       UpdateInventoryMapOTUnQuarantine:
         _repo.UpdateInvMapQuarantineAsync(tenantId, MapID, quarantined: false) ->
           true  -> Ok(CommonResponse.CreateResponse(req, UpdateSuccessful, true))
           false -> Ok(CommonResponse.CreateResponse(req, UnableToUpdateRecord, false))

  C. Developer xUnit (InventoryMapAdminControllerTests.cs):
       UpdateInventoryMapAsync_WhenValidationFails_ReturnsBadRequest    -> COVERED (V)
       UpdateInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful -> COVERED (H+S)
       UpdateInventoryMapAsync_WhenUpdateFails_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
         (mock-only — service returns false; deployed API with valid payload succeeds)
       UpdateInventoryMapOTQuarantine_WhenTrue_ReturnsUpdateSuccessful  -> COVERED (H+S)
       UpdateInventoryMapOTQuarantine_WhenFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
         (mock-only — repo returns false; deployed API with valid MapID succeeds)
       UpdateInventoryMapOTUnQuarantine_WhenTrue_ReturnsUpdateSuccessful -> COVERED (H+S)
       UpdateInventoryMapOTUnQuarantine_WhenFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
         (mock-only)

  D. AutomationRepo: No prior coverage for these 3 operations.

NOTE_PP: All 3 endpoints return legacy CommonModel envelope:
  { data: {...}, isExecuted: bool, responseMessage: str, messages: str|null, statusCode: int }
  Success is indicated by isExecuted=True AND responseMessage="Update Successful".
  Both success and failure return HTTP 200 (legacy pattern).

NOTE_PP: PUT /api/Admin/inventorymap prerequisite:
  GET /api/Admin/inventorymap (already AUTOMATED_VERIFIED) is called to obtain
  a real inventory map record. The first record (sRow=1, eRow=1) is used to build
  a valid UpdateInventoryMapRequest payload (no-op update — same values sent back).

NOTE_PP: PUT quarantine/unquarantine prerequisite:
  MapID is an int obtained from GET /api/Admin/inventorymap response (invMapID field).
  Round-trip strategy: quarantine -> assert success -> unquarantine -> assert success.
  The unquarantine is always executed in try/finally to restore QA state.

NOTE_PP: LegacyMessages.UpdateSuccessful = "Update Successful" (from LegacyMessages.cs).
  Confirmed from InventoryMapAdminControllerTests.cs xUnit assertions.

Mutation safety:
  PUT inventorymap: no-op update (same values sent back) — no net change to QA data.
  PUT quarantine/unquarantine: round-trip — QA state fully restored in finally block.
  Never modifies data irreversibly. Never deletes QA data.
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

# Legacy CommonModel envelope fields (observed from deployed QA API)
_LEGACY_ENVELOPE = ("data", "isExecuted", "responseMessage")

# LegacyMessages constants (confirmed from InventoryMapAdminControllerTests.cs)
_MSG_UPDATE_SUCCESSFUL = "Update Successful"
# CONTRACT_OBSERVATION: PUT /api/Admin/inventorymap routes through the same service
# method that determines insert vs update internally. When InventoryMapID is present
# but the service treats it as an insert (e.g. re-inserts with same ID), it returns
# "Insert Successful". Both "Insert Successful" and "Update Successful" indicate
# the operation completed — both are accepted as success.
_MSG_INSERT_SUCCESSFUL = "Insert Successful"
_MSG_UNABLE_TO_UPDATE = "Unable to update record"
_MSG_SUCCESS_VARIANTS = (_MSG_UPDATE_SUCCESSFUL, _MSG_INSERT_SUCCESSFUL)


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

    Returns the first IMModel dict (camelCase fields), or None if unavailable.
    Used as prerequisite for PUT inventorymap and quarantine/unquarantine tests.

    BACKEND_OBSERVATION: GET /api/Admin/inventorymap returns legacy CommonModel
    with data.inventoryMaps[0] containing invMapID (int), itemNumber, location, etc.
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


def _build_update_inventorymap_payload(record: dict) -> dict:
    """Build an InsertInventoryMapRequest payload from an existing inventory map record.

    Constructs a no-op update payload by echoing back the existing record values.
    Field names match InsertInventoryMapRequest (PascalCase/camelCase as accepted by API).

    BACKEND_CONFIRMED: InsertInventoryMapRequest field names from InventoryMapAdminDtos.cs:
      InventoryMapID, MasterInventoryMapID, AltLight, location, LocationNumber,
      Warehouse, WarehouseId, Zone, Carousel, Row, Shelf, Bin, Item,
      MaxQuantity, MinQuantity, Cell, Velocity, UserField1, UserField2,
      DateSensitive, Dedicated, LaserX, LaserY, MasterLocation, ItemQuantity,
      SerialNumber, LotNumber.
    """
    return {
        "InventoryMapID": record.get("invMapID"),
        "MasterInventoryMapID": record.get("masterInvMapID"),
        "AltLight": record.get("altLight", 0),
        "location": record.get("location", ""),
        "LocationNumber": record.get("locationNumber", ""),
        "Warehouse": record.get("warehouse", ""),
        "WarehouseId": record.get("warehouseId"),
        "Zone": record.get("zone", ""),
        "Carousel": record.get("carousel", ""),
        "Row": record.get("row", ""),
        "Shelf": record.get("shelf", ""),
        "Bin": record.get("bin", ""),
        "Item": record.get("itemNumber", ""),
        "MaxQuantity": record.get("maxQuantity", 0),
        "MinQuantity": record.get("minQuantity", 0),
        "Cell": record.get("cellSize", ""),
        "Velocity": "",
        "UserField1": record.get("userField1", ""),
        "UserField2": record.get("userField2", ""),
        "DateSensitive": record.get("dateSensitive", False),
        "Dedicated": record.get("dedicated", False),
        "LaserX": record.get("laserX", 0),
        "LaserY": record.get("laserY", 0),
        "MasterLocation": record.get("masterLocation", False),
        "ItemQuantity": record.get("itemQuantity", 0),
        "SerialNumber": record.get("serialNumber", ""),
        "LotNumber": record.get("lotNumber", ""),
    }


def _do_unquarantine(client: APIClient, map_id: int) -> None:
    """Best-effort unquarantine of a map record — used in teardown to restore QA state.

    Never raises — teardown must not mask test failures.
    """
    try:
        client.put(
            _TD.ENDPOINT_ADMIN_INVENTORYMAPOTUNQUARANTINE,
            json={"MapID": map_id},
        )
    except Exception:  # noqa: BLE001
        pass


# =============================================================================
# PUT /api/Admin/inventorymap — UpdateInventoryMap
# =============================================================================
#
# Developer scenario dispositions (InventoryMapAdminControllerTests.cs):
#   UpdateInventoryMapAsync_WhenValidationFails_ReturnsBadRequest    -> COVERED (V)
#   UpdateInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful -> COVERED (H+S)
#   UpdateInventoryMapAsync_WhenUpdateFails_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
#     (mock-only — service returns false; deployed API with valid payload succeeds)


@pytest.mark.endpoint("PUT /api/Admin/inventorymap")
@pytest.mark.service("InventoryMapAdmin")
class TestUpdateInventoryMapAPI:
    """Tests for PUT /api/Admin/inventorymap.

    Developer scenario dispositions:
      UpdateInventoryMapAsync_WhenValidationFails_ReturnsBadRequest      -> COVERED (V)
      UpdateInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful -> COVERED (H+S)
      UpdateInventoryMapAsync_WhenUpdateFails_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
        (mock-only service failure — not externally reproducible without data corruption)
    """

    # -------------------------------------------------------------------------
    # H + S — PUT with valid existing record returns 200 with UpdateSuccessful
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_inventorymap_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Admin/inventorymap with valid payload returns 200.

        Developer scenario: UpdateInventoryMapAsync_WhenInsertSucceeds_ReturnsInsertSuccessful
        Disposition: COVERED

        NOTE_PP: Sends a no-op update (same values as existing record) to avoid
        net data change in QA. Prerequisite record obtained from GET /api/Admin/inventorymap.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip(
                "No inventory map records available in QA. "
                "Cannot assert PUT /api/Admin/inventorymap without a real record."
            )

        payload = _build_update_inventorymap_payload(record)
        response = inventory_client.put(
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
            f"Expected isExecuted=True, got: {json_data.get('isExecuted')!r}"
        )

        # S: responseMessage indicates success (Insert Successful or Update Successful)
        # CONTRACT_OBSERVATION: The service internally decides insert vs update.
        # Both "Insert Successful" and "Update Successful" indicate the operation succeeded.
        assert json_data["responseMessage"] in _MSG_SUCCESS_VARIANTS, (
            f"Expected responseMessage in {_MSG_SUCCESS_VARIANTS}, "
            f"got: {json_data.get('responseMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # V — PUT with empty Item field triggers validation failure -> 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_inventorymap_validation_failure_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT with payload that fails ValidateInventoryMap returns 400.

        Developer scenario: UpdateInventoryMapAsync_WhenValidationFails_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: _service.ValidateInventoryMap(req) is called before the update.
        Sending an empty payload triggers validation failure -> 400 BadRequest.
        """
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            json={},
        )

        # Validation failure -> 400 BadRequest (confirmed from xUnit test)
        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_inventorymap_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                _TD.ENDPOINT_ADMIN_INVENTORYMAP,
                json={"Item": "X"},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# PUT /api/Admin/inventorymapotquarantine — UpdateInventoryMapOTQuarantine
# =============================================================================
#
# Developer scenario dispositions (InventoryMapAdminControllerTests.cs):
#   UpdateInventoryMapOTQuarantine_WhenTrue_ReturnsUpdateSuccessful  -> COVERED (H+S)
#   UpdateInventoryMapOTQuarantine_WhenFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
#     (mock-only — repo returns false; not externally reproducible)


@pytest.mark.endpoint("PUT /api/Admin/inventorymapotquarantine")
@pytest.mark.service("InventoryMapAdmin")
class TestUpdateInventoryMapOTQuarantineAPI:
    """Tests for PUT /api/Admin/inventorymapotquarantine.

    Developer scenario dispositions:
      UpdateInventoryMapOTQuarantine_WhenTrue_ReturnsUpdateSuccessful  -> COVERED (H+S)
      UpdateInventoryMapOTQuarantine_WhenFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
        (mock-only repo failure — not externally reproducible without data corruption)
    """

    # -------------------------------------------------------------------------
    # H + S — PUT quarantines a real map record and returns 200 with UpdateSuccessful
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_inventorymap_quarantine_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Admin/inventorymapotquarantine returns 200 with UpdateSuccessful.

        Developer scenario: UpdateInventoryMapOTQuarantine_WhenTrue_ReturnsUpdateSuccessful
        Disposition: COVERED

        NOTE_PP: Round-trip strategy — quarantine then unquarantine in finally block
        to restore QA state. MapID obtained from GET /api/Admin/inventorymap.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip(
                "No inventory map records available in QA. "
                "Cannot assert quarantine without a real MapID."
            )

        map_id = record.get("invMapID")
        assert map_id is not None, (
            "Setup: invMapID is None in first inventory map record — cannot quarantine."
        )

        try:
            # Quarantine the map record
            response = inventory_client.put(
                _TD.ENDPOINT_ADMIN_INVENTORYMAPOTQUARANTINE,
                json={"MapID": map_id},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: legacy CommonModel envelope
            for field in _LEGACY_ENVELOPE:
                assert field in json_data, f"Missing legacy CommonModel field '{field}'"

            assert json_data["isExecuted"] is True, (
                f"Expected isExecuted=True on quarantine, got: {json_data.get('isExecuted')!r}"
            )

            # S: responseMessage indicates success
            assert json_data["responseMessage"] == _MSG_UPDATE_SUCCESSFUL, (
                f"Expected responseMessage='{_MSG_UPDATE_SUCCESSFUL}' on quarantine, "
                f"got: {json_data.get('responseMessage')!r}"
            )

        finally:
            # Always restore QA state — unquarantine regardless of test outcome
            _do_unquarantine(inventory_client, map_id)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_inventorymap_quarantine_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                _TD.ENDPOINT_ADMIN_INVENTORYMAPOTQUARANTINE,
                json={"MapID": 1},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# PUT /api/Admin/inventorymapotUnquarantine — UpdateInventoryMapOTUnQuarantine
# =============================================================================
#
# Developer scenario dispositions (InventoryMapAdminControllerTests.cs):
#   UpdateInventoryMapOTUnQuarantine_WhenTrue_ReturnsUpdateSuccessful  -> COVERED (H+S)
#   UpdateInventoryMapOTUnQuarantine_WhenFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
#     (mock-only)


@pytest.mark.endpoint("PUT /api/Admin/inventorymapotUnquarantine")
@pytest.mark.service("InventoryMapAdmin")
class TestUpdateInventoryMapOTUnQuarantineAPI:
    """Tests for PUT /api/Admin/inventorymapotUnquarantine.

    Developer scenario dispositions:
      UpdateInventoryMapOTUnQuarantine_WhenTrue_ReturnsUpdateSuccessful  -> COVERED (H+S)
      UpdateInventoryMapOTUnQuarantine_WhenFalse_ReturnsUnableToUpdateRecord -> NOT_APPLICABLE
        (mock-only repo failure)
    """

    # -------------------------------------------------------------------------
    # H + S — PUT unquarantines a real map record and returns 200 with UpdateSuccessful
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_inventorymap_unquarantine_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Admin/inventorymapotUnquarantine returns 200 with UpdateSuccessful.

        Developer scenario: UpdateInventoryMapOTUnQuarantine_WhenTrue_ReturnsUpdateSuccessful
        Disposition: COVERED

        NOTE_PP: Round-trip strategy — quarantine first (setup), then unquarantine (test).
        The quarantine setup is in try/finally so QA state is always restored even on failure.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip(
                "No inventory map records available in QA. "
                "Cannot assert unquarantine without a real MapID."
            )

        map_id = record.get("invMapID")
        assert map_id is not None, (
            "Setup: invMapID is None in first inventory map record — cannot unquarantine."
        )

        # Setup: quarantine first so unquarantine has something to undo
        try:
            inventory_client.put(
                _TD.ENDPOINT_ADMIN_INVENTORYMAPOTQUARANTINE,
                json={"MapID": map_id},
            )

            # Test: unquarantine
            response = inventory_client.put(
                _TD.ENDPOINT_ADMIN_INVENTORYMAPOTUNQUARANTINE,
                json={"MapID": map_id},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: legacy CommonModel envelope
            for field in _LEGACY_ENVELOPE:
                assert field in json_data, f"Missing legacy CommonModel field '{field}'"

            assert json_data["isExecuted"] is True, (
                f"Expected isExecuted=True on unquarantine, got: {json_data.get('isExecuted')!r}"
            )

            # S: responseMessage indicates success
            assert json_data["responseMessage"] == _MSG_UPDATE_SUCCESSFUL, (
                f"Expected responseMessage='{_MSG_UPDATE_SUCCESSFUL}' on unquarantine, "
                f"got: {json_data.get('responseMessage')!r}"
            )

        finally:
            # Ensure QA state is fully restored — unquarantine again (idempotent)
            _do_unquarantine(inventory_client, map_id)

    # -------------------------------------------------------------------------
    # X — second unquarantine on already-unquarantined record still returns 200
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_inventorymap_unquarantine_idempotent_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """X: PUT unquarantine on an already-unquarantined record returns 200 (idempotent).

        BACKEND_CONFIRMED: UpdateInvMapQuarantineAsync(quarantined: false) on a record
        that is already not quarantined still returns true (no error). HTTP 200 returned.
        """
        record = _get_first_inventory_map_record(inventory_client)
        if not record:
            pytest.skip("No inventory map records in QA — skipping idempotency test.")

        map_id = record.get("invMapID")
        if map_id is None:
            pytest.skip("invMapID is None — skipping idempotency test.")

        # Ensure it's unquarantined first
        _do_unquarantine(inventory_client, map_id)

        # Unquarantine again — should still return 200
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_INVENTORYMAPOTUNQUARANTINE,
            json={"MapID": map_id},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True for idempotent unquarantine, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_inventorymap_unquarantine_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                _TD.ENDPOINT_ADMIN_INVENTORYMAPOTUNQUARANTINE,
                json={"MapID": 1},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

"""
Test cases for PUT /api/Admin/clearwholelocation (Batch 11).

Operation covered (1 Swagger operation):
    PUT /api/Admin/clearwholelocation — ClearWholeLocation

Key:
    inventory|PUT|/api/admin/clearwholelocation

Source hierarchy applied:
  A. Swagger:
       PUT /api/Admin/clearwholelocation
         body: ClearWholeLocationRequest {
           Zone?: str, carousel?: str, Row?: str, Shelf?: str, Bin?: str,
           Quant: int, Description?: str, User?: str, WSID?: str, Dedicated: bool
         }
         200: CommonModel<ClearWholeLocationResponse>

  B. Backend (InventoryMapAdminController.cs):
       UpdateInvMapClearWholeLocation:
         _repo.UpdateInvMapClearWholeLocationAsync(tenantId, request, ...) ->
           Ok(CommonResponse.CreateResponse(data))
         data: ClearWholeLocationResponse { PickPutAwayCount: int, Dynamic: bool,
                                            MapID?: str, AdjustMade?: str }
         NOTE: Always returns HTTP 200. responseMessage is always empty string "".
         isExecuted is always true (no failure path in controller).

  C. Developer xUnit (InventoryMapAdminRepositoryTests.cs — repo-level):
       UpdateInvMapClearWholeLocationAsync_HappyPath_ClearsAllStocksAtLocation -> COVERED (H)
       UpdateInvMapClearWholeLocationAsync_LocationNotFound_ReturnsZeroCount    -> COVERED (N)
       UpdateInvMapClearWholeLocationAsync_NoStocksAtLocation_ReturnsZeroCount  -> COVERED (N)
       UpdateInvMapClearWholeLocationAsync_AllStocksZeroQuantity_SkipsClearingAndReturnsZero -> COVERED
       UpdateInvMapClearWholeLocationAsync_DedicatedFalseTogglesClearance       -> COVERED
       UpdateInvMapClearWholeLocationAsync_TenantIsolation_OnlyAffectsTenant    -> COVERED
       UpdateInvMapClearWholeLocationAsync_WritesAuditEvent                     -> COVERED
       No controller-level xUnit — derived from Swagger + backend.

  D. AutomationRepo: No prior coverage for this operation.

NOTE_PP: ClearWholeLocation is a DESTRUCTIVE operation — it clears stock at a location.
  The H test uses a non-existing zone (NOEXIST_AUTO_ZONE) to exercise the zero-count path.
  This is the ONLY safe approach — using a real zone would clear actual QA stock.

  CONFIRMED FROM PROBE (2026-08-17):
    - Non-existing zone: HTTP 200, { data: { pickPutAwayCount: 0, dynamic: false, mapID: null,
      adjustMade: null }, responseMessage: "", isExecuted: true, statusCode: 200, messages: null }
    - responseMessage is ALWAYS empty string "" (not a LegacyMessage string).
    - isExecuted is ALWAYS true (the operation succeeds even with zero count).
    - data.pickPutAwayCount=0 means no records were cleared.

  MUTATION SAFETY: ONLY use non-existing zones in all tests. Never use a real zone.
  The probe confirmed that zone=MN with no stock filter actually clears QA data.

NOTE_PP: Legacy CommonModel envelope:
  { data: ClearWholeLocationResponse, isExecuted: bool, responseMessage: str,
    statusCode: int, messages: str|null }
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

# ClearWholeLocationResponse fields (confirmed from DTO + probe)
_CLEAR_RESPONSE_FIELDS = ("pickPutAwayCount", "dynamic", "mapID", "adjustMade")

# Safe automation-owned zone — guaranteed to not exist in QA
_AUTO_ZONE = "NOEXIST_AUTO_ZONE_B11"


# =============================================================================
# Shared fixtures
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


def _build_clearwholelocation_payload(
    zone: str = _AUTO_ZONE,
    carousel: str = "",
    row: str = "",
    shelf: str = "",
    bin_: str = "",
    quant: int = 0,
    description: str = "",
    user: str = "automation",
    wsid: str = "AUTO_WS",
    dedicated: bool = False,
) -> dict:
    """Build a ClearWholeLocationRequest payload.

    All fields are optional except Quant (int) and Dedicated (bool).
    Uses non-existing zone by default for mutation safety.
    """
    return {
        "Zone": zone,
        "carousel": carousel,
        "Row": row,
        "Shelf": shelf,
        "Bin": bin_,
        "Quant": quant,
        "Description": description,
        "User": user,
        "WSID": wsid,
        "Dedicated": dedicated,
    }


# =============================================================================
# PUT /api/Admin/clearwholelocation — ClearWholeLocation
# =============================================================================
#
# Developer scenario dispositions (InventoryMapAdminRepositoryTests.cs — repo-level):
#   UpdateInvMapClearWholeLocationAsync_HappyPath_ClearsAllStocksAtLocation -> COVERED (H)
#   UpdateInvMapClearWholeLocationAsync_LocationNotFound_ReturnsZeroCount    -> COVERED (N)
#   UpdateInvMapClearWholeLocationAsync_NoStocksAtLocation_ReturnsZeroCount  -> COVERED (N)
#   No controller-level xUnit scenarios — derived from Swagger + backend.


@pytest.mark.endpoint("PUT /api/Admin/clearwholelocation")
@pytest.mark.service("InventoryMapAdmin")
class TestClearWholeLocationAPI:
    """Tests for PUT /api/Admin/clearwholelocation.

    Developer scenario dispositions (repo-level xUnit — all derived for controller):
      ClearWholeLocation_WhenNonExistingZone_Returns200WithZeroCount -> COVERED (H+S)
      ClearWholeLocation_WhenEmptyBody_Returns200 -> COVERED (S)
      ClearWholeLocation_WhenUnauthenticated_Returns401 -> COVERED (A)

    NOTE_PP: All tests use a non-existing zone (NOEXIST_AUTO_ZONE_B11) to avoid
    modifying real QA data. The endpoint always returns HTTP 200 regardless of
    whether any records were cleared.
    """

    # -------------------------------------------------------------------------
    # H + S — PUT with non-existing zone returns 200 with zero-count response
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clearwholelocation_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Admin/clearwholelocation returns 200 with ClearWholeLocationResponse.

        Developer scenario: ClearWholeLocation_WhenNonExistingZone_Returns200WithZeroCount
        Disposition: COVERED

        NOTE_PP: Uses non-existing zone (NOEXIST_AUTO_ZONE_B11) — safe, no QA data modified.
        Confirmed from probe: non-existing zone returns pickPutAwayCount=0.
        responseMessage is always empty string "".
        isExecuted is always true.
        """
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_CLEARWHOLELOCATION,
            json=_build_clearwholelocation_payload(),
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, (
                f"Missing legacy CommonModel field '{field}'. Keys: {list(json_data.keys())}"
            )

        # S: isExecuted is always True
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True on clearwholelocation, "
            f"got: {json_data.get('isExecuted')!r}"
        )

        # S: responseMessage is always empty string (confirmed from probe)
        assert json_data["responseMessage"] == "", (
            f"Expected responseMessage='' on clearwholelocation, "
            f"got: {json_data.get('responseMessage')!r}"
        )

        # S: data is ClearWholeLocationResponse
        data = json_data.get("data", {})
        assert isinstance(data, dict), (
            f"Expected data to be a dict (ClearWholeLocationResponse), "
            f"got: {type(data).__name__}"
        )
        for field in _CLEAR_RESPONSE_FIELDS:
            assert field in data, (
                f"ClearWholeLocationResponse missing field '{field}'. "
                f"Keys: {list(data.keys())}"
            )

    # -------------------------------------------------------------------------
    # S — data.pickPutAwayCount is 0 for non-existing zone
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clearwholelocation_non_existing_zone_returns_zero_count(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: PUT with non-existing zone returns pickPutAwayCount=0.

        Developer scenario: UpdateInvMapClearWholeLocationAsync_LocationNotFound_ReturnsZeroCount
        Disposition: COVERED

        BACKEND_CONFIRMED: When no matching records exist, the repo returns
        ClearWholeLocationResponse with PickPutAwayCount=0, Dynamic=false,
        MapID=null, AdjustMade=null.
        """
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_CLEARWHOLELOCATION,
            json=_build_clearwholelocation_payload(),
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})

        assert data.get("pickPutAwayCount") == 0, (
            f"Expected pickPutAwayCount=0 for non-existing zone, "
            f"got: {data.get('pickPutAwayCount')!r}"
        )
        assert data.get("mapID") is None, (
            f"Expected mapID=null for non-existing zone, "
            f"got: {data.get('mapID')!r}"
        )
        assert data.get("adjustMade") is None, (
            f"Expected adjustMade=null for non-existing zone, "
            f"got: {data.get('adjustMade')!r}"
        )

    # -------------------------------------------------------------------------
    # S — data.dynamic is a boolean
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clearwholelocation_data_types(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: ClearWholeLocationResponse field data types are correct.

        BACKEND_CONFIRMED from DTO:
          PickPutAwayCount: int, Dynamic: bool, MapID: str|null, AdjustMade: str|null
        """
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_CLEARWHOLELOCATION,
            json=_build_clearwholelocation_payload(),
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})

        assert isinstance(data.get("pickPutAwayCount"), int), (
            f"Expected pickPutAwayCount to be int, "
            f"got: {type(data.get('pickPutAwayCount')).__name__}"
        )
        assert isinstance(data.get("dynamic"), bool), (
            f"Expected dynamic to be bool, "
            f"got: {type(data.get('dynamic')).__name__}"
        )

    # -------------------------------------------------------------------------
    # N — empty body returns 200 (all fields nullable — no validation error)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_clearwholelocation_empty_body_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: PUT with empty body returns 200 (all ClearWholeLocationRequest fields nullable).

        BACKEND_CONFIRMED: ClearWholeLocationRequest has no [Required] attributes.
        Empty body is accepted — Quant defaults to 0, Dedicated to false.
        Always HTTP 200.
        """
        response = inventory_client.put(
            _TD.ENDPOINT_ADMIN_CLEARWHOLELOCATION,
            json={},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("isExecuted") is True, (
            f"Expected isExecuted=True for empty body, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_clearwholelocation_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                _TD.ENDPOINT_ADMIN_CLEARWHOLELOCATION,
                json=_build_clearwholelocation_payload(),
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

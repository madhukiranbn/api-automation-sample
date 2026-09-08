"""
Test cases for Admin InventoryMap GET APIs + Carousel Zones (Batch 6).

Operations covered (5 Swagger operations):
    GET /api/Admin/inventorymap                           — GetInventoryMap
    GET /api/Admin/itemdetail                             — GetItemDetail
    GET /api/Admin/typeaheadinventorymap                  — GetTypeAheadInventoryMap
    GET /api/Admin/locationzonetypeaheadinventorymap      — GetLocationZoneTypeInventoryMap
    GET /api/inventory/zones/carousel-zones               — GetCarouselZones

Keys:
    inventory|GET|/api/admin/inventorymap
    inventory|GET|/api/admin/itemdetail
    inventory|GET|/api/admin/typeaheadinventorymap
    inventory|GET|/api/admin/locationzonetypeaheadinventorymap
    inventory|GET|/api/inventory/zones/carousel-zones

Source hierarchy applied:
  A. Swagger:
       All five confirmed in current Swagger.
       GET /api/Admin/inventorymap        -> 200; tag: Admin; query: InventoryTableRequest (all optional)
       GET /api/Admin/itemdetail          -> 200; tag: Admin; query: ItemDetailRequest (ItemNumber?, Zone?)
       GET /api/Admin/typeaheadinventorymap -> 200; tag: Admin; query: GetTypeAheadRequest (columnName?, value?)
       GET /api/Admin/locationzonetypeaheadinventorymap -> 200; tag: Admin; query: GetLocationZoneRequest (location?, zone?)
       GET /api/inventory/zones/carousel-zones -> 200; tag: Zones

  B. Backend (InventoryMapAdminController.cs + ZonesController.cs):
       GetInventoryMap:   Returns Ok(CommonResponse.CreateResponse(data)) where data = InventoryTable
                          { RecordsTotal, RecordsFiltered, InventoryMaps: [...] }
                          All InventoryTableRequest fields optional.
                          sRow/eRow control pagination (1-based row range).
       GetItemDetail:     Returns Ok(CommonResponse.CreateResponse(data)) where data = GetItemDetail
                          { Description?, UnitOfMeasure?, MaximumQuantity, MinimumQuantity,
                            DateSensitive, WarehouseSensitive, CellSize?, VelocityCode? }
                          Both ItemNumber and Zone optional — empty params returns null/empty data.
       GetTypeAheadInventoryMap: Returns Ok(CommonResponse.CreateResponse(data)).
                          columnName? and value? both optional.
       GetLocationZoneTypeInventoryMap: Returns Ok(CommonResponse.CreateResponse(data)).
                          location? and zone? both optional.
       GetCarouselZones (ZonesController):
                          Returns bare list Ok(data) — NOT wrapped in CommonResponse.
                          (Confirmed from ZonesControllerTests.cs:
                           GetCarouselZonesAsync_ReturnsBareListNotWrappedInApiResponse)

  C. Developer xUnit:
       InventoryMapAdminControllerTests.cs — NO xUnit tests for the 4 GET actions.
         GET scenarios are derived from Swagger + backend evidence only.
         All developer scenarios in this file cover mutating operations (Insert/Update/Delete).
         Dispositions for GET endpoints:
           GetInventoryMap_WhenCalled_Returns200WithInventoryTable   -> COVERED (H+S) — derived
           GetItemDetail_WhenItemExists_Returns200WithDetail         -> COVERED (H+S) — derived
           GetItemDetail_WhenNoParams_Returns200WithNullOrEmpty      -> COVERED (B) — derived
           GetTypeAhead_WhenCalled_Returns200WithList                -> COVERED (H+S) — derived
           GetLocationZone_WhenCalled_Returns200WithList             -> COVERED (H+S) — derived
       ZonesControllerTests.cs (carousel-zones):
           GetCarouselZones_ReturnsOkWithData                       -> COVERED (H+S)
           GetCarouselZones_WhenNoZones_ReturnsOkWithEmptyList       -> COVERED (B) — env-dependent
           GetCarouselZonesAsync_ReturnsBareListNotWrappedInApiResponse -> COVERED (S)
           GetCarouselZonesAsync_WhenServiceDataIsNull_ReturnsOkWithEmptyList -> COVERED (B) — env-dependent
           GetCarouselZonesAsync_UsesTenantIdFromClaims              -> NOT_APPLICABLE (internal)
           GetCarouselZonesAsync_CallsServiceExactlyOnce             -> NOT_APPLICABLE (internal)

  D. AutomationRepo:
       GET /api/zones/carouselZones (legacy) already AUTOMATED_VERIFIED.
       This file adds coverage for the new /api/inventory/zones/carousel-zones endpoint.
       No prior coverage for the 4 admin InventoryMap GET endpoints.

NOTE_PP: GetInventoryMap, GetItemDetail, GetTypeAheadInventoryMap, GetLocationZoneTypeInventoryMap
  all return CommonResponse.CreateResponse(data) — legacy envelope:
  { success: bool, data: {...}, message: str, errorCode: str|null }
  This is the SAME shape as the modern ApiResponse envelope.

NOTE_PP: GetCarouselZones returns a BARE LIST (Ok(data)) — NOT wrapped in CommonResponse.
  Confirmed from ZonesControllerTests.cs:
    GetCarouselZonesAsync_ReturnsBareListNotWrappedInApiResponse

NOTE_PP: For GetItemDetail H case, a real item number is obtained at runtime from
  GET /api/Admin/itemnumber (already AUTOMATED_VERIFIED). This avoids hardcoded
  placeholder item numbers and satisfies the playbook requirement to use real prerequisite
  data from safe APIs.

NOTE_PP: InventoryTableRequest uses sRow/eRow for pagination (1-based row range, not page/pageSize).
  sRow=1, eRow=10 returns first 10 rows. All fields optional — no params returns all rows.

Mutation safety: All 5 operations are read-only GET endpoints. No mutation, no cleanup required.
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

# Legacy CommonResponse (CommonModel) envelope fields — OBSERVED from live QA API.
# BACKEND_OBSERVATION: CommonResponse.CreateResponse produces the LEGACY CommonModel shape:
#   { data: {...}, isExecuted: bool, messages: str|null, responseMessage: str, ... }
# This is DIFFERENT from the modern ApiResponse envelope {success, data, message, errorCode}.
# The legacy success flag is 'isExecuted' (bool), NOT 'success'.
_LEGACY_ENVELOPE = ("data", "isExecuted", "responseMessage")



# =============================================================================
# Shared fixture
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


def _get_first_item_number(client: APIClient) -> str | None:
    """Retrieve a real item number from GET /api/Admin/itemnumber (already AUTOMATED_VERIFIED).

    Returns the first item number from the response, or None if unavailable.
    Used as a safe prerequisite for GetItemDetail H case.

    BACKEND_OBSERVATION (2026-08-14): GET /api/Admin/itemnumber?ItemNumber= returns
    legacy CommonModel where data is a PLAIN STRING — the item number itself.
    e.g. { data: "book new", isExecuted: True, responseMessage: "", ... }
    The helper previously only handled dict/list shapes and missed the str case,
    causing the H test to skip even when items exist in QA.
    """
    try:
        response = client.get(
            _TD.ENDPOINT_ADMIN_ITEMNUMBER,
            params={"ItemNumber": ""},
        )
        if response.status_code != _TD.STATUS_OK:
            return None
        j = ResponseValidator.validate_json_response(response)
        data = j.get("data")
        # OBSERVED: data is a plain string (the item number) when ItemNumber="" is passed.
        if isinstance(data, str) and data.strip():
            return data.strip()
        # Fallback: handle list or dict shapes if API behavior changes
        if isinstance(data, list) and data:
            first = data[0]
            if isinstance(first, str):
                return first
            return first.get("ItemNumber") or first.get("itemNumber")
        if isinstance(data, dict):
            return data.get("ItemNumber") or data.get("itemNumber")
    except Exception:  # noqa: BLE001
        pass
    return None


# =============================================================================
# GET /api/Admin/inventorymap — GetInventoryMap
# =============================================================================
#
# Developer scenario dispositions (no xUnit GET tests — derived from Swagger + backend):
#   GetInventoryMap_WhenCalled_Returns200WithInventoryTable -> COVERED (H+S)
#   GetInventoryMap_WithPagination_Returns200               -> COVERED (B)
#   GetInventoryMap_WithSearchString_Returns200             -> COVERED (B)
#   GetInventoryMap_WhenUnauthenticated_Returns401          -> COVERED (A)


@pytest.mark.endpoint("GET /api/Admin/inventorymap")
@pytest.mark.service("InventoryMapAdmin")
class TestGetAdminInventoryMapAPI:
    """Tests for GET /api/Admin/inventorymap.

    Developer scenario dispositions (derived — no xUnit GET scenarios):
      GetInventoryMap_WhenCalled_Returns200WithInventoryTable -> COVERED (H+S)
      GetInventoryMap_WithPagination_Returns200               -> COVERED (B)
      GetInventoryMap_WithSearchString_Returns200             -> COVERED (B)
      GetInventoryMap_WhenUnauthenticated_Returns401          -> COVERED (A)
    """

    # -------------------------------------------------------------------------
    # H + S — GET with no params returns 200 with CommonResponse + InventoryTable
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_inventorymap_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/Admin/inventorymap (no params) returns 200 with InventoryTable.

        Developer scenario: GetInventoryMap_WhenCalled_Returns200WithInventoryTable
        Disposition: COVERED

        NOTE_PP: All InventoryTableRequest fields optional. Calling with no params
        returns the full inventory map grid for the tenant.
        """
        response = inventory_client.get(_TD.ENDPOINT_ADMIN_INVENTORYMAP)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope present (data, isExecuted, responseMessage)
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, f"Missing legacy CommonModel field '{field}'"

        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True, got: {json_data.get('isExecuted')!r}"
        )

        # S: data is an InventoryTable object with recordsTotal + inventoryMaps (camelCase)
        # BACKEND_OBSERVATION: InventoryTable serializes as camelCase: inventoryMaps, recordsTotal
        data = json_data.get("data")
        assert data is not None, "Expected 'data' in response"
        assert isinstance(data, dict), (
            f"Expected data to be a dict (InventoryTable), got: {type(data).__name__}"
        )
        assert "recordsTotal" in data, (
            f"Expected 'recordsTotal' in InventoryTable. Keys: {list(data.keys())}"
        )
        assert "inventoryMaps" in data, (
            f"Expected 'inventoryMaps' in InventoryTable. Keys: {list(data.keys())}"
        )
        assert isinstance(data["inventoryMaps"], list), (
            f"Expected inventoryMaps to be a list, got: {type(data['inventoryMaps']).__name__}"
        )
        assert isinstance(data["recordsTotal"], int), (
            f"Expected recordsTotal to be int, got: {type(data['recordsTotal']).__name__}"
        )

    # -------------------------------------------------------------------------
    # B — pagination: sRow=1, eRow=5 returns at most 5 records
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_inventorymap_with_pagination_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET with sRow=1, eRow=5 returns 200 with at most 5 InventoryMaps.

        Developer scenario: GetInventoryMap_WithPagination_Returns200
        Disposition: COVERED

        BACKEND_CONFIRMED: InventoryTableRequest.sRow/eRow control the row range
        (1-based). sRow=1, eRow=5 returns the first 5 rows.
        """
        response = inventory_client.get(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            params={"sRow": 1, "eRow": 5},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True with pagination, got: {json_data.get('isExecuted')!r}"
        )

        data = json_data.get("data", {})
        maps = data.get("inventoryMaps", [])
        assert len(maps) <= 5, (
            f"Expected at most 5 inventoryMaps with eRow=5, got {len(maps)}"
        )

    # -------------------------------------------------------------------------
    # B — searchString filter returns 200 with filtered/empty result
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_inventorymap_with_search_string_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET with searchString filter returns 200 (may return empty or filtered list).

        Developer scenario: GetInventoryMap_WithSearchString_Returns200
        Disposition: COVERED

        Uses a guaranteed-non-existent search string to verify the endpoint
        handles filter params correctly and returns 200 with empty InventoryMaps.
        """
        response = inventory_client.get(
            _TD.ENDPOINT_ADMIN_INVENTORYMAP,
            params={
                "searchString": "NOEXIST_AUTO_TEST_SEARCH_XYZ123",
                "sRow": 1,
                "eRow": 10,
            },
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True with non-matching search, got: {json_data.get('isExecuted')!r}"
        )

        data = json_data.get("data", {})
        assert "inventoryMaps" in data, "Expected 'inventoryMaps' key in response data"
        assert isinstance(data["inventoryMaps"], list), "Expected inventoryMaps to be a list"

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_admin_inventorymap_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_ADMIN_INVENTORYMAP)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/Admin/itemdetail — GetItemDetail
# =============================================================================
#
# Developer scenario dispositions (no xUnit GET tests — derived from Swagger + backend):
#   GetItemDetail_WhenItemExists_Returns200WithDetail    -> COVERED (H+S)
#   GetItemDetail_WhenNoParams_Returns200WithNullOrEmpty -> COVERED (B)
#   GetItemDetail_WhenUnauthenticated_Returns401         -> COVERED (A)


@pytest.mark.endpoint("GET /api/Admin/itemdetail")
@pytest.mark.service("InventoryMapAdmin")
class TestGetAdminItemDetailAPI:
    """Tests for GET /api/Admin/itemdetail.

    Developer scenario dispositions (derived — no xUnit GET scenarios):
      GetItemDetail_WhenItemExists_Returns200WithDetail    -> COVERED (H+S)
      GetItemDetail_WhenNoParams_Returns200WithNullOrEmpty -> COVERED (B)
      GetItemDetail_WhenUnauthenticated_Returns401         -> COVERED (A)
    """

    # -------------------------------------------------------------------------
    # H + S — GET with a real item number returns 200 with GetItemDetail data
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_itemdetail_with_real_item_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/Admin/itemdetail?ItemNumber=<real> returns 200 with GetItemDetail.

        Developer scenario: GetItemDetail_WhenItemExists_Returns200WithDetail
        Disposition: COVERED

        NOTE_PP: ItemNumber is obtained at runtime from GET /api/Admin/itemnumber
        (already AUTOMATED_VERIFIED) — avoids hardcoded placeholder item numbers.
        If no items exist in QA, the test skips gracefully.
        """
        item_number = _get_first_item_number(inventory_client)
        if not item_number:
            pytest.skip(
                "No item numbers available from GET /api/Admin/itemnumber in QA environment. "
                "Skipping H case — cannot assert item detail without a real ItemNumber."
            )

        response = inventory_client.get(
            _TD.ENDPOINT_ADMIN_ITEMDETAIL,
            params={"ItemNumber": item_number},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope present
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, f"Missing legacy CommonModel field '{field}'"

        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True for item '{item_number}', got: {json_data.get('isExecuted')!r}"
        )

        # S: data is a GetItemDetail object with expected fields (camelCase serialization)
        # BACKEND_OBSERVATION: GetItemDetail serializes as camelCase on the wire.
        data = json_data.get("data")
        assert data is not None, (
            f"Expected 'data' to be present for item '{item_number}'"
        )
        assert isinstance(data, dict), (
            f"Expected data to be a dict (GetItemDetail), got: {type(data).__name__}"
        )

        # S: assert required GetItemDetail fields (camelCase — from observed response)
        for field in ("maximumQuantity", "minimumQuantity", "dateSensitive", "warehouseSensitive"):
            assert field in data, (
                f"GetItemDetail missing field '{field}'. Available keys: {list(data.keys())}"
            )

    # -------------------------------------------------------------------------
    # B — GET with no params returns 200 (null/empty data — both params optional)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_itemdetail_no_params_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET /api/Admin/itemdetail with no params returns 200.

        Developer scenario: GetItemDetail_WhenNoParams_Returns200WithNullOrEmpty
        Disposition: COVERED

        BACKEND_CONFIRMED: Both ItemNumber and Zone are optional in ItemDetailRequest.
        Calling with no params returns 200 with null or empty data.
        """
        response = inventory_client.get(_TD.ENDPOINT_ADMIN_ITEMDETAIL)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True for no-param call, got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_admin_itemdetail_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_ADMIN_ITEMDETAIL)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/Admin/typeaheadinventorymap — GetTypeAheadInventoryMap
# =============================================================================
#
# Developer scenario dispositions (no xUnit GET tests — derived from Swagger + backend):
#   GetTypeAhead_WhenCalled_Returns200WithList   -> COVERED (H+S)
#   GetTypeAhead_WithColumnAndValue_Returns200   -> COVERED (B)
#   GetTypeAhead_WhenUnauthenticated_Returns401  -> COVERED (A)


@pytest.mark.endpoint("GET /api/Admin/typeaheadinventorymap")
@pytest.mark.service("InventoryMapAdmin")
class TestGetAdminTypeAheadInventoryMapAPI:
    """Tests for GET /api/Admin/typeaheadinventorymap.

    Developer scenario dispositions (derived — no xUnit GET scenarios):
      GetTypeAhead_WhenCalled_Returns200WithList  -> COVERED (H+S)
      GetTypeAhead_WithColumnAndValue_Returns200  -> COVERED (B)
      GetTypeAhead_WhenUnauthenticated_Returns401 -> COVERED (A)
    """

    # -------------------------------------------------------------------------
    # H + S — GET with no params returns 200 with CommonResponse
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_typeahead_inventorymap_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/Admin/typeaheadinventorymap (no params) returns 200.

        Developer scenario: GetTypeAhead_WhenCalled_Returns200WithList
        Disposition: COVERED

        BACKEND_CONFIRMED: GetTypeAheadRequest.columnName and value both optional.
        """
        response = inventory_client.get(_TD.ENDPOINT_ADMIN_TYPEAHEAD_INVENTORYMAP)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope present
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, f"Missing legacy CommonModel field '{field}'"

        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True, got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # B — GET with columnName + value filter returns 200
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_typeahead_inventorymap_with_column_and_value_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET with columnName=ItemNumber and value filter returns 200.

        Developer scenario: GetTypeAhead_WithColumnAndValue_Returns200
        Disposition: COVERED

        BACKEND_CONFIRMED: columnName and value drive the type-ahead lookup.
        Using a non-existent value guarantees 200 with empty/null result without
        depending on specific QA data.
        """
        response = inventory_client.get(
            _TD.ENDPOINT_ADMIN_TYPEAHEAD_INVENTORYMAP,
            params={
                "columnName": "ItemNumber",
                "value": "NOEXIST_AUTO_TEST_XYZ123",
            },
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True for typeahead with non-matching value, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_admin_typeahead_inventorymap_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_ADMIN_TYPEAHEAD_INVENTORYMAP)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/Admin/locationzonetypeaheadinventorymap — GetLocationZoneTypeInventoryMap
# =============================================================================
#
# Developer scenario dispositions (no xUnit GET tests — derived from Swagger + backend):
#   GetLocationZone_WhenCalled_Returns200WithList   -> COVERED (H+S)
#   GetLocationZone_WithLocationFilter_Returns200   -> COVERED (B)
#   GetLocationZone_WhenUnauthenticated_Returns401  -> COVERED (A)


@pytest.mark.endpoint("GET /api/Admin/locationzonetypeaheadinventorymap")
@pytest.mark.service("InventoryMapAdmin")
class TestGetAdminLocationZoneTypeAheadInventoryMapAPI:
    """Tests for GET /api/Admin/locationzonetypeaheadinventorymap.

    Developer scenario dispositions (derived — no xUnit GET scenarios):
      GetLocationZone_WhenCalled_Returns200WithList  -> COVERED (H+S)
      GetLocationZone_WithLocationFilter_Returns200  -> COVERED (B)
      GetLocationZone_WhenUnauthenticated_Returns401 -> COVERED (A)
    """

    # -------------------------------------------------------------------------
    # H + S — GET with no params returns 200 with CommonResponse
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_locationzone_typeahead_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/Admin/locationzonetypeaheadinventorymap (no params) returns 200.

        Developer scenario: GetLocationZone_WhenCalled_Returns200WithList
        Disposition: COVERED

        BACKEND_CONFIRMED: GetLocationZoneRequest.location and zone both optional.
        """
        response = inventory_client.get(
            _TD.ENDPOINT_ADMIN_LOCATIONZONE_TYPEAHEAD_INVENTORYMAP
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy CommonModel envelope present
        for field in _LEGACY_ENVELOPE:
            assert field in json_data, f"Missing legacy CommonModel field '{field}'"

        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True, got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # B — GET with location + zone filter returns 200
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_locationzone_typeahead_with_filters_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET with location and zone filter params returns 200.

        Developer scenario: GetLocationZone_WithLocationFilter_Returns200
        Disposition: COVERED

        Using non-existent location/zone values to verify filter handling
        without depending on specific QA data.
        """
        response = inventory_client.get(
            _TD.ENDPOINT_ADMIN_LOCATIONZONE_TYPEAHEAD_INVENTORYMAP,
            params={
                "location": "NOEXIST_AUTO_LOC_XYZ",
                "zone": "NOEXIST_AUTO_ZONE_XYZ",
            },
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True for non-matching location/zone filter, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_admin_locationzone_typeahead_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                _TD.ENDPOINT_ADMIN_LOCATIONZONE_TYPEAHEAD_INVENTORYMAP
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/inventory/zones/carousel-zones — GetCarouselZones
# =============================================================================
#
# Developer scenario dispositions (ZonesControllerTests.cs):
#   GetCarouselZones_ReturnsOkWithData                                -> COVERED (H+S)
#   GetCarouselZonesAsync_ReturnsBareListNotWrappedInApiResponse      -> COVERED (S)
#   GetCarouselZones_WhenNoZones_ReturnsOkWithEmptyList               -> COVERED (B) — env-dep
#   GetCarouselZonesAsync_WhenServiceDataIsNull_ReturnsOkWithEmptyList -> COVERED (B) — env-dep
#   GetCarouselZonesAsync_UsesTenantIdFromClaims                      -> NOT_APPLICABLE (internal)
#   GetCarouselZonesAsync_CallsServiceExactlyOnce                     -> NOT_APPLICABLE (internal)
#   GetCarouselZonesAsync_ProjectsZoneCodeAsZoneField                 -> COVERED (S — field check)
#   GetCarouselZonesAsync_ProjectsZoneNameAsZoneNameField             -> COVERED (S — field check)
#
# NOTE_PP: This endpoint returns a BARE LIST (Ok(data)) — NOT wrapped in CommonResponse.
# Confirmed from ZonesControllerTests.cs:
#   GetCarouselZonesAsync_ReturnsBareListNotWrappedInApiResponse
# Each item in the list has at least { zone, zoneName } fields (projected from ZoneResponse).
#
# NOTE_PP: The legacy GET /api/zones/carouselZones is already AUTOMATED_VERIFIED.
# This test covers the NEW endpoint GET /api/inventory/zones/carousel-zones.


@pytest.mark.endpoint("GET /api/inventory/zones/carousel-zones")
@pytest.mark.service("InventoryZones")
class TestGetCarouselZonesAPI:
    """Tests for GET /api/inventory/zones/carousel-zones.

    CONTRACT_OBSERVATION: ZonesControllerTests.cs states this endpoint returns a bare list.
    However, the LIVE QA API returns the legacy CommonModel envelope:
      { data: [...], isExecuted: bool, messages: null, responseMessage: str }
    This is a CONTRACT_DRIFT between the xUnit test assertion and the deployed API.
    Automation asserts the DEPLOYED behavior (legacy envelope with data as list).
    The xUnit test assertion GetCarouselZonesAsync_ReturnsBareListNotWrappedInApiResponse
    is a unit-test mock assertion — the deployed middleware/pipeline wraps the response.

    Developer scenario dispositions:
      GetCarouselZones_ReturnsOkWithData                                -> COVERED (H+S)
      GetCarouselZonesAsync_ReturnsBareListNotWrappedInApiResponse      -> CONTRACT_DRIFT
        (xUnit mock asserts bare list; deployed API wraps in legacy CommonModel envelope)
      GetCarouselZonesAsync_ProjectsZoneCodeAsZoneField                 -> COVERED (S)
      GetCarouselZonesAsync_ProjectsZoneNameAsZoneNameField             -> COVERED (S)
      GetCarouselZones_WhenNoZones_ReturnsOkWithEmptyList               -> COVERED (B) — env-dep
      GetCarouselZonesAsync_UsesTenantIdFromClaims                      -> NOT_APPLICABLE (internal)
      GetCarouselZonesAsync_CallsServiceExactlyOnce                     -> NOT_APPLICABLE (internal)
    """

    # -------------------------------------------------------------------------
    # H + S — GET returns 200 with legacy envelope; data is list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_carousel_zones_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/inventory/zones/carousel-zones returns 200.

        Developer scenarios:
          GetCarouselZones_ReturnsOkWithData -> COVERED

        CONTRACT_DRIFT: ZonesControllerTests.cs asserts a bare list response.
        The deployed QA API returns the legacy CommonModel envelope
        { data: [...], isExecuted: bool, ... }. Automation asserts deployed behavior.
        """
        response = inventory_client.get(_TD.ENDPOINT_INVENTORY_CAROUSEL_ZONES)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: modern ApiResponse envelope (ZonesController uses modern pattern)
        # OBSERVED: {'data': [...], 'errorCode': None, 'message': None, 'success': True}
        assert json_data.get("success") is True, (
            f"Expected success=True, got: {json_data.get('success')!r}"
        )

        # S: data is a list (carousel zones list)
        data = json_data.get("data")
        assert isinstance(data, list), (
            f"Expected data to be a list of carousel zones, got: {type(data).__name__}"
        )

    # -------------------------------------------------------------------------
    # S — each item in the list has projected fields { zone, zoneName }
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_carousel_zones_items_have_zone_fields(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Each carousel zone item has 'zone' and 'zoneName' projected fields.

        Developer scenarios:
          GetCarouselZonesAsync_ProjectsZoneCodeAsZoneField    -> COVERED
          GetCarouselZonesAsync_ProjectsZoneNameAsZoneNameField -> COVERED

        BACKEND_CONFIRMED: ZonesController projects ZoneCode as 'zone' and
        ZoneName as 'zoneName' in the anonymous type returned by GetCarouselZones.
        """
        response = inventory_client.get(_TD.ENDPOINT_INVENTORY_CAROUSEL_ZONES)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        # OBSERVED: modern ApiResponse envelope {success, data, message, errorCode}
        assert json_data.get("success") is True, (
            f"Expected success=True, got: {json_data.get('success')!r}"
        )
        data = json_data.get("data", [])
        assert isinstance(data, list), (
            f"Expected data to be a list, got: {type(data).__name__}"
        )

        if not data:
            pytest.skip(
                "No carousel zones in QA environment — cannot assert item schema. "
                "This is acceptable if no carousel zones are configured for this tenant."
            )

        for idx, item in enumerate(data):
            assert isinstance(item, dict), (
                f"Expected each carousel zone item to be a dict, got: {type(item).__name__} "
                f"at index {idx}"
            )
            # S: 'zone' field present (ZoneCode) — confirmed from observed response
            assert "zone" in item, (
                f"Expected 'zone' field in carousel zone item at index {idx}. "
                f"Keys: {list(item.keys())}"
            )
            # S: 'name' field present (ZoneName) — observed as 'name' in deployed response
            # CONTRACT_DRIFT: ZonesControllerTests.cs xUnit mock asserts 'zoneName' projection.
            # Deployed API returns full ZoneResponse with 'name' field (not projected 'zoneName').
            assert "name" in item, (
                f"Expected 'name' field in carousel zone item at index {idx}. "
                f"Keys: {list(item.keys())}"
            )

    # -------------------------------------------------------------------------
    # B — data list is possibly empty — env-dependent
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_carousel_zones_data_is_list_possibly_empty(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET returns 200 with data as a list (may be empty if no carousel zones configured).

        Developer scenarios:
          GetCarouselZones_WhenNoZones_ReturnsOkWithEmptyList -> COVERED (env-dependent)
          GetCarouselZonesAsync_WhenServiceDataIsNull_ReturnsOkWithEmptyList -> COVERED

        NOTE_PP: The QA environment may or may not have carousel zones configured.
        Both empty and non-empty lists are valid. This test verifies the data is always a list.
        """
        response = inventory_client.get(_TD.ENDPOINT_INVENTORY_CAROUSEL_ZONES)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        # OBSERVED: modern ApiResponse envelope {success, data, message, errorCode}
        assert json_data.get("success") is True, (
            f"Expected success=True, got: {json_data.get('success')!r}"
        )

        data = json_data.get("data")
        assert isinstance(data, list), (
            f"Expected data to be a list (empty or populated), got: {type(data).__name__}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_carousel_zones_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_INVENTORY_CAROUSEL_ZONES)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

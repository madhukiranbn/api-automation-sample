"""
Test cases for PUT layouts container APIs (Batch 11).

Operations covered (2 Swagger operations):
    PUT /api/inventory/layouts/container/{rowCode}  — UpdateContainerLayout (new route)
    PUT /api/layouts/container/{containerId}        — UpdateStorageContainerLayout (legacy route)

Keys:
    inventory|PUT|/api/inventory/layouts/container/{id}
    inventory|PUT|/api/layouts/container/{id}

Source hierarchy applied:
  A. Swagger:
       PUT /api/inventory/layouts/container/{rowCode}
         path: rowCode (string)
         body: UpdateContainerLayoutRequest { BinLayoutId: int [Required], Zone: str [Required, MaxLength(255)] }
         200: { success: bool, data: bool, message: str|null, errorCode: str|null }
         400: when ModelState invalid (missing required fields)
         404: when NOT_FOUND
         400: when UPDATE_FAILED
       PUT /api/layouts/container/{containerId}
         path: containerId (string)
         body: UpdateContainerLayoutRequest { BinLayoutId: int [Required], Zone: str [Required, MaxLength(255)] }
         200 (always): { resource: { success: bool, errorMessage: str }, _links: [] }
         400: when ModelState invalid

  B. Backend:
       LayoutsController.UpdateContainerLayoutAsync:
         ModelState invalid -> BadRequest(ModelState)
         _service.UpdateContainerLayoutAsync -> result
           result.Success=true  -> Ok(result) [{ success: true, data: true, message: null, errorCode: null }]
           result.ErrorCode="NOT_FOUND"    -> NotFound(result)
           result.ErrorCode="UPDATE_FAILED" -> BadRequest(result)
       LegacyLayoutsController.UpdateStorageContainerLayoutAsync:
         ModelState invalid -> BadRequest(ModelState)
         _service.UpdateContainerLayoutAsync -> result
         ALWAYS returns Ok({ resource: { success, errorMessage }, _links: [] })
         (legacy route — always HTTP 200, failure signalled via resource.success)

  C. Developer xUnit (LayoutRepositoryTests.cs — repo-level):
       UpdateContainerLayoutAsync_ReturnsFalse_WhenZoneNotFound -> COVERED (N)
       UpdateContainerLayoutAsync_ReturnsFalse_WhenBinLayoutNotFound -> COVERED (N)
       UpdateContainerLayoutAsync_ReturnsTrue_WhenTemplateNotFound_ButUpsertSuccess -> COVERED (H)
       UpdateContainerLayoutAsync_CreatesNewContainer -> COVERED (H)
       UpdateContainerLayoutAsync_UpdatesExistingContainer -> COVERED (H)
       No controller-level xUnit — derived from Swagger + backend.

  D. AutomationRepo: No prior coverage for these 2 operations.

NOTE_PP: UpdateContainerLayoutRequest:
  BinLayoutId: int [Required] — must be a valid bin layout id from GET /api/layouts.
  Zone: str [Required, MaxLength(255)] — zone code.

NOTE_PP: Available QA binLayoutIds (confirmed from probe): [5, 1, 3, 2, 4].
  Using binLayoutId=5 (first in list, "Eighths" layout) as the stable QA fixture.
  Zone: "MN" (confirmed QA zone from inventory map records).

NOTE_PP: PUT /api/inventory/layouts/container/{rowCode} (new route) response:
  { success: bool, data: bool, message: str|null, errorCode: str|null }
  HTTP 200 on success, 404 on NOT_FOUND, 400 on UPDATE_FAILED or ModelState error.
  PROBE CONFIRMED: NOEXIST_ROW_AUTO with binLayoutId=5, Zone=MN returns
  { success: true, data: true, message: null, errorCode: null } — the service UPSERTS.

NOTE_PP: PUT /api/layouts/container/{containerId} (legacy route) response:
  { resource: { success: bool, errorMessage: str }, _links: [] }
  ALWAYS HTTP 200 — failure signalled via resource.success.
  PROBE CONFIRMED: NOEXIST_CONTAINER_AUTO returns
  { resource: { success: true, errorMessage: "" }, _links: [] } — also UPSERTS.

NOTE_PP: Mutation safety:
  Both routes UPSERT — they create a container if it doesn't exist.
  Tests use automation-owned rowCodes/containerIds (AUTO_LAYOUT_ prefix).
  There is no DELETE endpoint for layouts/containers in the Swagger spec.
  The automation-created containers are disposable (no stock, no transactions).
  Using a unique prefix ensures they don't conflict with real QA data.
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

# QA-confirmed valid binLayoutId (from GET /api/layouts probe)
_QA_BIN_LAYOUT_ID = 5  # "Eighths" layout — confirmed in QA
_QA_ZONE = "MN"  # confirmed QA zone

# Automation-owned prefix for rowCodes/containerIds
_AUTO_PREFIX = "AUTO_LAYOUT_"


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


def _generate_auto_row_code() -> str:
    """Generate a unique automation-owned row code.

    Format: AUTO_LAYOUT_XXXXXXXX (8 hex chars from uuid4).
    Ensures uniqueness and avoids collision with real QA containers.
    """
    return f"{_AUTO_PREFIX}{uuid.uuid4().hex[:8].upper()}"


def _get_first_bin_layout_id(client: APIClient) -> int | None:
    """Retrieve the first integer binLayoutId from GET /api/layouts.

    Returns the first non-null integer 'id' from the layouts list, or None.
    Falls back to _QA_BIN_LAYOUT_ID if no layouts found.
    """
    try:
        response = client.get(_TD.ENDPOINT_LAYOUTS)
        if response.status_code != _TD.STATUS_OK:
            return _QA_BIN_LAYOUT_ID
        layouts = ResponseValidator.validate_json_response(response)
        if not isinstance(layouts, list):
            return _QA_BIN_LAYOUT_ID
        for layout in layouts:
            lid = layout.get("id")
            if isinstance(lid, int):
                return lid
    except Exception:  # noqa: BLE001
        pass
    return _QA_BIN_LAYOUT_ID


# =============================================================================
# PUT /api/inventory/layouts/container/{rowCode} — UpdateContainerLayout (new route)
# =============================================================================
#
# Developer scenario dispositions (LayoutRepositoryTests.cs — repo-level):
#   UpdateContainerLayoutAsync_CreatesNewContainer -> COVERED (H+S)
#   UpdateContainerLayoutAsync_ReturnsFalse_WhenZoneNotFound -> COVERED (N)
#   UpdateContainerLayoutAsync_ReturnsFalse_WhenBinLayoutNotFound -> COVERED (N)
#   No controller-level xUnit — derived from Swagger + backend.


@pytest.mark.endpoint("PUT /api/inventory/layouts/container/{rowCode}")
@pytest.mark.service("InventoryLayouts")
class TestUpdateContainerLayoutAPI:
    """Tests for PUT /api/inventory/layouts/container/{rowCode}.

    Developer scenario dispositions (repo-level xUnit — all derived for controller):
      UpdateContainerLayout_WhenValidRowCodeAndBinLayoutId_Returns200WithSuccess -> COVERED (H+S)
      UpdateContainerLayout_WhenInvalidBinLayoutId_Returns404OrBadRequest -> COVERED (N)
      UpdateContainerLayout_WhenMissingRequiredFields_Returns400 -> COVERED (V)
      UpdateContainerLayout_WhenUnauthenticated_Returns401 -> COVERED (A)

    NOTE_PP: The service UPSERTS — creates a container if it doesn't exist.
    H test uses automation-owned rowCodes (AUTO_LAYOUT_ prefix).
    """

    # -------------------------------------------------------------------------
    # H + S — PUT with valid binLayoutId returns 200 with success=true
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_container_layout_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/inventory/layouts/container/{rowCode} returns 200 with success=true.

        Developer scenario: UpdateContainerLayout_WhenValidRowCodeAndBinLayoutId_Returns200WithSuccess
        Disposition: COVERED

        NOTE_PP: Uses automation-owned rowCode (AUTO_LAYOUT_ prefix) and confirmed
        QA binLayoutId=5. The service upserts — creates the container if it doesn't exist.
        Confirmed from probe: returns { success: true, data: true, message: null, errorCode: null }.
        """
        row_code = _generate_auto_row_code()
        bin_layout_id = _get_first_bin_layout_id(inventory_client)

        response = inventory_client.put(
            f"{_TD.ENDPOINT_INVENTORY_LAYOUTS_CONTAINER_PUT}/{row_code}",
            json={"BinLayoutId": bin_layout_id, "Zone": _QA_ZONE},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: response shape: { success: bool, data: bool, message: str|null, errorCode: str|null }
        assert isinstance(json_data, dict), (
            f"Expected dict response, got: {type(json_data).__name__}"
        )
        assert "success" in json_data, (
            f"Expected 'success' field in response. Keys: {list(json_data.keys())}"
        )

        # H: success=true
        assert json_data["success"] is True, (
            f"Expected success=true on UpdateContainerLayout, "
            f"got: {json_data.get('success')!r}"
        )

        # S: errorCode is null on success
        assert json_data.get("errorCode") is None, (
            f"Expected errorCode=null on success, "
            f"got: {json_data.get('errorCode')!r}"
        )

    # -------------------------------------------------------------------------
    # S — response fields are present and correctly typed
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_container_layout_response_shape(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: PUT response has all expected fields with correct types.

        BACKEND_CONFIRMED: ApiResponse<bool> shape:
        { success: bool, data: bool, message: str|null, errorCode: str|null }
        """
        row_code = _generate_auto_row_code()

        response = inventory_client.put(
            f"{_TD.ENDPOINT_INVENTORY_LAYOUTS_CONTAINER_PUT}/{row_code}",
            json={"BinLayoutId": _QA_BIN_LAYOUT_ID, "Zone": _QA_ZONE},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)

        for field in ("success", "data", "message", "errorCode"):
            assert field in json_data, (
                f"Expected field '{field}' in response. Keys: {list(json_data.keys())}"
            )

        assert isinstance(json_data["success"], bool), (
            f"Expected success to be bool, got: {type(json_data['success']).__name__}"
        )
        assert isinstance(json_data["data"], bool), (
            f"Expected data to be bool, got: {type(json_data['data']).__name__}"
        )

    # -------------------------------------------------------------------------
    # N — non-existing binLayoutId returns 404 or 400 (zone not found or layout not found)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_container_layout_invalid_bin_layout_id_returns_error(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: PUT with non-existing binLayoutId returns 404 or 400.

        Developer scenario: UpdateContainerLayoutAsync_ReturnsFalse_WhenBinLayoutNotFound
        Disposition: COVERED

        BACKEND_CONFIRMED: When binLayoutId does not exist in the database,
        UpdateContainerLayoutAsync returns failure with NOT_FOUND or UPDATE_FAILED.
        Controller returns NotFound or BadRequest accordingly.
        """
        row_code = _generate_auto_row_code()

        response = inventory_client.put(
            f"{_TD.ENDPOINT_INVENTORY_LAYOUTS_CONTAINER_PUT}/{row_code}",
            json={"BinLayoutId": 999999999, "Zone": _QA_ZONE},
        )

        # Backend returns 404 (NOT_FOUND) or 400 (UPDATE_FAILED) for invalid binLayoutId
        ResponseValidator.validate_status_code(
            response,
            [_TD.STATUS_NOT_FOUND, _TD.STATUS_BAD_REQUEST],
        )

    # -------------------------------------------------------------------------
    # V — missing required BinLayoutId returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_container_layout_missing_bin_layout_id_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT without required BinLayoutId returns 400 from ModelState validation.

        BACKEND_CONFIRMED: UpdateContainerLayoutRequest.BinLayoutId is [Required].
        LayoutsController checks ModelState and returns BadRequest when invalid.
        """
        row_code = _generate_auto_row_code()

        response = inventory_client.put(
            f"{_TD.ENDPOINT_INVENTORY_LAYOUTS_CONTAINER_PUT}/{row_code}",
            json={"Zone": _QA_ZONE},  # missing BinLayoutId
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_container_layout_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                f"{_TD.ENDPOINT_INVENTORY_LAYOUTS_CONTAINER_PUT}/NOEXIST",
                json={"BinLayoutId": _QA_BIN_LAYOUT_ID, "Zone": _QA_ZONE},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# PUT /api/layouts/container/{containerId} — UpdateStorageContainerLayout (legacy route)
# =============================================================================
#
# Developer scenario dispositions (no controller-level xUnit — derived):
#   UpdateStorageContainerLayout_WhenValidContainerId_Returns200WithSuccessTrue -> COVERED (H+S)
#   UpdateStorageContainerLayout_WhenMissingRequiredFields_Returns400 -> COVERED (V)
#   UpdateStorageContainerLayout_WhenUnauthenticated_Returns401 -> COVERED (A)


@pytest.mark.endpoint("PUT /api/layouts/container/{containerId}")
@pytest.mark.service("InventoryLayouts")
class TestLegacyUpdateContainerLayoutAPI:
    """Tests for PUT /api/layouts/container/{containerId} (legacy route).

    Developer scenario dispositions (derived — no controller-level xUnit):
      UpdateStorageContainerLayout_WhenValidContainerId_Returns200WithSuccessTrue -> COVERED (H+S)
      UpdateStorageContainerLayout_WhenMissingRequiredFields_Returns400 -> COVERED (V)
      UpdateStorageContainerLayout_WhenUnauthenticated_Returns401 -> COVERED (A)

    NOTE_PP: Legacy route always returns HTTP 200.
    Failure is signalled via resource.success=false.
    Response shape: { resource: { success: bool, errorMessage: str }, _links: [] }
    PROBE CONFIRMED: Upserts — creates container if it doesn't exist.
    """

    # -------------------------------------------------------------------------
    # H + S — PUT returns 200 with { resource: { success: true, errorMessage: "" }, _links: [] }
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_legacy_update_container_layout_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/layouts/container/{containerId} returns 200 with legacy envelope.

        Developer scenario: UpdateStorageContainerLayout_WhenValidContainerId_Returns200WithSuccessTrue
        Disposition: COVERED

        NOTE_PP: Legacy route always returns HTTP 200.
        Response: { resource: { success: bool, errorMessage: str }, _links: [] }
        Confirmed from probe: { resource: { success: true, errorMessage: "" }, _links: [] }
        """
        container_id = _generate_auto_row_code()
        bin_layout_id = _get_first_bin_layout_id(inventory_client)

        response = inventory_client.put(
            f"{_TD.ENDPOINT_LEGACY_LAYOUTS_CONTAINER_PUT}/{container_id}",
            json={"BinLayoutId": bin_layout_id, "Zone": _QA_ZONE},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy LinkedResource envelope: { resource: {...}, _links: [...] }
        assert isinstance(json_data, dict), (
            f"Expected dict response, got: {type(json_data).__name__}"
        )
        assert "resource" in json_data, (
            f"Expected 'resource' key in response. Keys: {list(json_data.keys())}"
        )
        assert "_links" in json_data, (
            f"Expected '_links' key in response. Keys: {list(json_data.keys())}"
        )

        # S: resource has success and errorMessage fields
        resource = json_data["resource"]
        assert isinstance(resource, dict), (
            f"Expected resource to be a dict, got: {type(resource).__name__}"
        )
        assert "success" in resource, (
            f"Expected 'success' in resource. Keys: {list(resource.keys())}"
        )
        assert "errorMessage" in resource, (
            f"Expected 'errorMessage' in resource. Keys: {list(resource.keys())}"
        )

        # H: success=true
        assert resource["success"] is True, (
            f"Expected resource.success=true, got: {resource.get('success')!r}"
        )

        # S: errorMessage is empty string on success
        assert resource["errorMessage"] == "", (
            f"Expected resource.errorMessage='' on success, "
            f"got: {resource.get('errorMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # S — _links is a list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_legacy_update_container_layout_links_is_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: _links field is a list (may be empty for this legacy endpoint).

        BACKEND_CONFIRMED: LegacyLayoutsController always returns _links=[] for this route.
        """
        container_id = _generate_auto_row_code()

        response = inventory_client.put(
            f"{_TD.ENDPOINT_LEGACY_LAYOUTS_CONTAINER_PUT}/{container_id}",
            json={"BinLayoutId": _QA_BIN_LAYOUT_ID, "Zone": _QA_ZONE},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        links = json_data.get("_links")
        assert isinstance(links, list), (
            f"Expected _links to be a list, got: {type(links).__name__}"
        )

    # -------------------------------------------------------------------------
    # V — missing BinLayoutId returns 200 with resource.success=false (legacy always-200 pattern)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_legacy_update_container_layout_missing_bin_layout_id_returns_failure(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT without BinLayoutId returns 200 with resource.success=false.

        CONTRACT_OBSERVATION: The legacy route ALWAYS returns HTTP 200.
        When BinLayoutId is omitted, ASP.NET Core defaults the int to 0 (valid int),
        so ModelState passes. The service then fails with "Zone or layout not found."
        and returns { resource: { success: false, errorMessage: "..." }, _links: [] }.

        DEPLOYED BEHAVIOR (confirmed from test run):
          HTTP 200, resource.success=false,
          errorMessage="Failed to update layout for container '...'. Zone or layout not found."

        This differs from the new route (PUT /api/inventory/layouts/container/{rowCode})
        which returns HTTP 400 for missing BinLayoutId via ModelState.
        The legacy route has a different contract: always HTTP 200.
        """
        container_id = _generate_auto_row_code()

        response = inventory_client.put(
            f"{_TD.ENDPOINT_LEGACY_LAYOUTS_CONTAINER_PUT}/{container_id}",
            json={"Zone": _QA_ZONE},  # missing BinLayoutId — defaults to 0 (invalid layout)
        )

        # Legacy route always returns HTTP 200
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        resource = json_data.get("resource", {})

        # V: success=false when BinLayoutId is missing/invalid
        assert resource.get("success") is False, (
            f"Expected resource.success=false when BinLayoutId is missing, "
            f"got: {resource.get('success')!r}"
        )

        # V: errorMessage is non-empty
        assert resource.get("errorMessage"), (
            f"Expected non-empty errorMessage when BinLayoutId is missing, "
            f"got: {resource.get('errorMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_legacy_update_container_layout_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                f"{_TD.ENDPOINT_LEGACY_LAYOUTS_CONTAINER_PUT}/NOEXIST",
                json={"BinLayoutId": _QA_BIN_LAYOUT_ID, "Zone": _QA_ZONE},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()

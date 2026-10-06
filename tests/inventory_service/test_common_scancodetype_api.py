"""
Test cases for Common Scan Code Type CREATE API (Batch 3).

Operations covered (1 Swagger operation):
    POST /api/Common/scancodetype — CodeTypeSave (SaveScanCodeTypeRequest)

Source hierarchy applied:
  A. Swagger:
       POST /api/Common/scancodetype — responses: 200; tag: "Common"
       Body: SaveScanCodeTypeRequest { oldScanCodeType (string?), scanCodeType (string?) }

  B. Backend (CommonController.cs + CommonAdminDtos.cs):
       Action: CodeTypeSave([FromBody] SaveScanCodeTypeRequest)
       - Delegates to ICommonAdminService.SaveScanCodeTypeAsync()
       - Insert pattern: OldScanCodeType="" (empty), ScanCodeType=<new value>
       - On success: 200 with CommonModel<SaveScanCodeTypeRequest>
           responseMessage = "Scan Code Type Saved Successfully"
           isExecuted = true
       - On failure: 200 with CommonModel<string>
           responseMessage = LegacyMessages.UnableToInsertRecord
           isExecuted = false

  C. Developer xUnit (CommonControllerCrudTests.cs):
       ScanCodeTypes_GetAndSave → COVERED (H+S — save path)

  D. AutomationRepo: No prior coverage (NOT_AUTOMATED → Batch 3).

NOTE_PP: No DELETE endpoint is documented in the current Swagger for scan code types.
Automation-owned scan code types (prefix: AUTO_SCT_) are left in place after tests.
This is the same pattern as POST /api/common/category.
Unique prefix prevents collision with real QA data.

NOTE_PP: The response uses the legacy CommonModel envelope:
  { data: ..., responseMessage, isExecuted, statusCode, messages }
NOT the modern ApiResponse envelope. isExecuted=true indicates success.

Mutation safety:
  All tests create automation-owned scan code types (prefix: AUTO_SCT_).
  No DELETE endpoint — data left in place.
  Only automation-owned data is ever created.
  Never modifies or deletes existing QA data.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.common_lookups_test_data import (
    InventoryCommonLookupsTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryCommonLookupsTestData


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Create an authenticated Inventory Service API client with a fresh token."""
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


def _get_scan_code_types(client: APIClient) -> list:
    """Return the current list of scan code types from GET /api/common/scancodetypes.

    Returns a flat list of scan code type strings (or dicts, depending on response shape).
    Returns empty list on any failure (used in verification helpers only).
    """
    try:
        response = client.get(_TD.ENDPOINT_SCAN_CODE_TYPES)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        data = ResponseValidator.validate_json_response(response).get("data", [])
        return data if isinstance(data, list) else []
    except Exception:  # noqa: BLE001 — helper must never mask a test failure
        return []


# =============================================================================
# POST /api/Common/scancodetype — CodeTypeSave
# =============================================================================
#
# Developer scenario dispositions (from CommonControllerCrudTests.cs):
#   ScanCodeTypes_GetAndSave → COVERED (H+S — save path)
#   (No negative/auth scenarios in xUnit — added here per automation standards)


@pytest.mark.endpoint("POST /api/Common/scancodetype")
@pytest.mark.service("InventoryCommon")
class TestCommonScanCodeTypeAPI:
    """Tests for POST /api/Common/scancodetype (CodeTypeSave).

    Developer scenario dispositions:
      ScanCodeTypes_GetAndSave → COVERED (H+S — save path)
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: POST inserts new scan code type; envelope asserted
    # -------------------------------------------------------------------------

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (regression 2026-09-16): POST /api/Common/scancodetype "
            "returns HTTP 500 INTERNAL_SERVER_ERROR for a Swagger-valid create payload. "
            "This endpoint was previously working (Batch 3, 2026-08-13). "
            "Backend team must investigate and fix the server-side error. "
            "Remove xfail once the endpoint returns HTTP 200 again."
        ),
    )
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_scancodetype_returns_success(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/Common/scancodetype inserts a scan code type and returns success.

        Developer scenario: ScanCodeTypes_GetAndSave
        Disposition: COVERED

        NOTE_PP: No cleanup — no DELETE endpoint for scan code types in current Swagger.
        Automation-owned type (AUTO_SCT_ prefix) is left in place after the test.
        """
        scan_code_type = _TD.unique_scan_code_type()
        payload = _TD.get_create_scancodetype_payload(scan_code_type)

        response = inventory_client.post(
            _TD.ENDPOINT_SCANCODETYPE_POST,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy envelope fields present
        for field in _TD.ENVELOPE_FIELDS:
            assert field in json_data, (
                f"Missing legacy envelope field '{field}' in POST /api/Common/scancodetype response"
            )

        # H: operation succeeded
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True on POST scancodetype, got: {json_data.get('isExecuted')!r}"
        )

        # S: success message
        assert json_data.get("responseMessage") == "Scan Code Type Saved Successfully", (
            f"Expected responseMessage='Scan Code Type Saved Successfully', "
            f"got: {json_data.get('responseMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # P — Persistence: POST-created scan code type appears in GET list
    # -------------------------------------------------------------------------

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (regression 2026-09-16): POST /api/Common/scancodetype "
            "returns HTTP 500 INTERNAL_SERVER_ERROR — persistence test cannot proceed. "
            "Remove xfail once the endpoint returns HTTP 200 again."
        ),
    )
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_post_scancodetype_persists_in_get_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: POST-created scan code type appears in GET /api/common/scancodetypes list.

        Lifecycle: POST (create) → GET (verify present).
        NOTE_PP: No cleanup — no DELETE endpoint for scan code types.
        """
        scan_code_type = _TD.unique_scan_code_type()
        payload = _TD.get_create_scancodetype_payload(scan_code_type)

        create_response = inventory_client.post(
            _TD.ENDPOINT_SCANCODETYPE_POST,
            json=payload,
        )
        ResponseValidator.validate_status_code(create_response, _TD.STATUS_OK)
        create_json = ResponseValidator.validate_json_response(create_response)
        assert create_json["isExecuted"] is True, (
            "POST should succeed before verifying persistence"
        )

        # Verify the scan code type appears in the GET list
        scan_code_types = _get_scan_code_types(inventory_client)

        # GET /api/common/scancodetypes may return strings or dicts with scanCodeType field
        if scan_code_types and isinstance(scan_code_types[0], dict):
            type_values = [
                item.get("scanCodeType", "") for item in scan_code_types
            ]
        else:
            type_values = [str(item) for item in scan_code_types]

        assert scan_code_type in type_values, (
            f"Expected scan code type '{scan_code_type}' to appear in "
            f"GET /api/common/scancodetypes after POST. "
            f"Found types (first 10): {type_values[:10]}"
        )

    # -------------------------------------------------------------------------
    # V — Validation: POST with empty scanCodeType returns non-success
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_scancodetype_with_empty_type_returns_non_success(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with empty scanCodeType field returns 200 with isExecuted=False.

        NOTE_PP: The legacy endpoint always returns HTTP 200 (never 400) because it
        uses the CommonModel envelope pattern. Validation failures are indicated by
        isExecuted=False in the response body, not by a 4xx HTTP status code.
        """
        payload = _TD.get_create_scancodetype_payload(scan_code_type="")

        response = inventory_client.post(
            _TD.ENDPOINT_SCANCODETYPE_POST,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        # V: empty scan code type should result in isExecuted=False
        assert json_data.get("isExecuted") is False, (
            f"Expected isExecuted=False for empty scanCodeType, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # B — Boundary: POST with null scanCodeType (omitted field)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_scancodetype_with_null_type_returns_non_success(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: POST with null/missing scanCodeType returns 200 with isExecuted=False.

        SaveScanCodeTypeRequest.ScanCodeType is nullable string — null is accepted by
        model binding but the service rejects it as a validation failure.
        """
        payload = {"oldScanCodeType": "", "scanCodeType": None}

        response = inventory_client.post(
            _TD.ENDPOINT_SCANCODETYPE_POST,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        # B: null scan code type should not succeed
        assert json_data.get("isExecuted") is False, (
            f"Expected isExecuted=False for null scanCodeType, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — Authorization: POST without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_scancodetype_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.post(
                _TD.ENDPOINT_SCANCODETYPE_POST,
                json=_TD.get_create_scancodetype_payload(_TD.unique_scan_code_type()),
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()

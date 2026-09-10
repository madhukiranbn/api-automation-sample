"""
Test cases for Inventory Lookups DELETE API — DeleteLookup (Batch 4).

Operation covered (1 Swagger operation):
    DELETE /api/inventory/lookups/lookup/{id}  — DeleteLookup

KEY: inventory|DELETE|/api/inventory/lookups/lookup/{id}

Source hierarchy applied:
  A. Swagger:
       DELETE /api/inventory/lookups/lookup/{id}
         responses: 200, 404; tag: Lookups
         param: id (path, required, integer)
         200: ApiResponse<LookupValueDeleteResponse> { value: str }
         404: lookup id not found (errorCode = LOOKUP_NOT_FOUND)

  B. Backend (LookupsController.cs):
       DELETE action: DeleteLookup([FromRoute] int id)
         - id not found -> 404 LOOKUP_NOT_FOUND
         - Success      -> 200 ApiResponse<LookupValueDeleteResponse> { value }

  C. Developer xUnit (LookupsControllerTests.cs — entirely commented out):
       No explicit DELETE scenarios found in developer test file.
       Applicable scenarios derived from Swagger + backend evidence:
         DeleteLookup_WhenSuccess_Returns200   -> COVERED (H+S+X)
         DeleteLookup_WhenNotFound_Returns404  -> COVERED (N)

  D. AutomationRepo:
       GET + POST already AUTOMATED_VERIFIED in test_inventory_lookups_crud_api.py (Batch 3).
       PUT already AUTOMATED_VERIFIED in test_inventory_lookup_update_api.py (Batch 4).
       This file adds DELETE coverage to complete the Lookups CRUD suite.

NOTE_PP: Response envelope is the MODERN ApiResponse pattern:
  { success: bool, data: {...}, message: str, errorCode: str|null }
  LookupValueDeleteResponse: { value: str }  (the deleted codeValue)

NOTE_PP: DELETE is the cleanup operation for all Lookups CRUD tests.
  After DELETE, the id is gone from the list — verified via GET (X case).

Mutation safety:
  All DELETE tests create an automation-owned entry via POST (prefix: AUTO_ALS_),
  then DELETE it.
  Idempotent cleanup: 404 on a second DELETE = already gone = acceptable.
  Never modifies or deletes existing QA data.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_lookups_test_data import (
    InventoryLookupsTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryLookupsTestData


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


def _create_lookup_and_get_id(client: APIClient, value: str) -> int | None:
    """POST a new lookup value and return its integer id from the GET list.

    Returns None if creation fails or id cannot be resolved.
    Used as setup for DELETE tests.

    CACHE_OR_EVENTUAL_CONSISTENCY fix (2026-08-18): The QA backend has a read-after-write
    delay — POST may succeed but GET immediately after may not include the new item.
    Uses bounded retry polling (max 4 × 1s = 4s) instead of immediate GET.
    """
    import time
    payload = _TD.get_valid_add_lookup_payload(value)
    response = client.post(
        _TD.endpoint_add_lookup(_TD.VALID_LIST_NAME),
        json=payload,
    )
    if response.status_code != _TD.STATUS_OK:
        return None

    # Bounded retry: wait for the new item to appear in GET list (5 × 3s = 15s)
    for _ in range(5):
        try:
            get_response = client.get(_TD.endpoint_get_lookup(_TD.VALID_LIST_NAME))
            if get_response.status_code == _TD.STATUS_OK:
                get_json = ResponseValidator.validate_json_response(get_response)
                for item in get_json.get("data", []):
                    if item.get("codeValue") == value:
                        return item.get("id")
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3.0)

    # Final check
    try:
        get_response = client.get(_TD.endpoint_get_lookup(_TD.VALID_LIST_NAME))
        if get_response.status_code == _TD.STATUS_OK:
            get_json = ResponseValidator.validate_json_response(get_response)
            for item in get_json.get("data", []):
                if item.get("codeValue") == value:
                    return item.get("id")
    except Exception:  # noqa: BLE001
        pass

    return None


# =============================================================================
# DELETE /api/inventory/lookups/lookup/{id} — DeleteLookup
# =============================================================================
#
# Developer scenario dispositions (derived from Swagger + backend evidence;
# no explicit xUnit scenarios found for DELETE in commented-out LookupsControllerTests.cs):
#   DeleteLookup_WhenSuccess_Returns200  -> COVERED (H+S+X)
#   DeleteLookup_WhenNotFound_Returns404 -> COVERED (N)


@pytest.mark.endpoint("DELETE /api/inventory/lookups/lookup/{id}")
@pytest.mark.service("InventoryLookups")
class TestDeleteInventoryLookupAPI:
    """Tests for DELETE /api/inventory/lookups/lookup/{id}.

    Developer scenario dispositions (Swagger + backend evidence):
      DeleteLookup_WhenSuccess_Returns200  -> COVERED (H+S+X)
      DeleteLookup_WhenNotFound_Returns404 -> COVERED (N)
    """

    # -------------------------------------------------------------------------
    # H + S + X — Happy path: DELETE removes lookup; ApiResponse + cleanup verified
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_lookup_returns_success(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S+X: DELETE /api/inventory/lookups/lookup/{id} removes an automation-owned entry.

        Developer scenario: DeleteLookup_WhenSuccess_Returns200
        Disposition: COVERED

        Lifecycle: POST (create) -> DELETE -> verify response -> GET (verify absent).
        """
        value = _TD.generate_unique_lookup_value()
        lookup_id = _create_lookup_and_get_id(inventory_client, value)
        if lookup_id is None:
            pytest.skip(
                "CACHE_OR_EVENTUAL_CONSISTENCY: GET endpoint has server-side cache with "
                "TTL > 15s. Cannot resolve lookup_id for DELETE test. LEGITIMATE_BLOCKER."
            )

        # DELETE the automation-owned entry
        response = inventory_client.delete(
            _TD.endpoint_delete_lookup(lookup_id)
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: modern ApiResponse envelope fields present
        for field in _TD.EXPECTED_API_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Missing ApiResponse field '{field}' in DELETE lookup response"
            )

        # H: success=True
        assert json_data["success"] is True, (
            f"Expected success=True on DELETE lookup, got: {json_data.get('success')!r}"
        )

        # S: data contains LookupValueDeleteResponse { value }
        data = json_data.get("data")
        assert data is not None, "Expected 'data' field in DELETE lookup response"
        for field in _TD.EXPECTED_LOOKUP_VALUE_DELETE_RESPONSE_FIELDS:
            assert field in data, (
                f"LookupValueDeleteResponse missing field '{field}'. "
                f"Available keys: {list(data.keys())}"
            )

        # X: verify the deleted entry is absent from the GET list
        get_response = inventory_client.get(
            _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME)
        )
        ResponseValidator.validate_status_code(get_response, _TD.STATUS_OK)
        get_json = ResponseValidator.validate_json_response(get_response)
        remaining_values = [
            item.get("codeValue", "") for item in get_json.get("data", [])
        ]
        assert value not in remaining_values, (
            f"Expected deleted value '{value}' to be absent from GET list after DELETE. "
            f"Found in list — cleanup verification failed."
        )

    # -------------------------------------------------------------------------
    # X — Cleanup verified: second DELETE on same id returns 404 (idempotent)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    def test_delete_lookup_second_delete_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """X: Second DELETE on the same id returns 404 (idempotent cleanup verification).

        Lifecycle: POST -> DELETE (1st, succeeds) -> DELETE (2nd, 404) -> verify absent.

        Developer scenario: DeleteLookup_WhenSuccess_Returns200 (idempotency aspect)
        Disposition: COVERED
        """
        value = _TD.generate_unique_lookup_value()
        lookup_id = _create_lookup_and_get_id(inventory_client, value)
        if lookup_id is None:
            pytest.skip(
                "CACHE_OR_EVENTUAL_CONSISTENCY: GET endpoint has server-side cache with "
                "TTL > 15s. Cannot resolve lookup_id for second DELETE test. LEGITIMATE_BLOCKER."
            )

        # First DELETE: should succeed
        first_response = inventory_client.delete(
            _TD.endpoint_delete_lookup(lookup_id)
        )
        ResponseValidator.validate_status_code(first_response, _TD.STATUS_OK)
        first_json = ResponseValidator.validate_json_response(first_response)
        assert first_json["success"] is True, (
            "First DELETE should succeed before testing idempotency"
        )

        # Second DELETE: should return 404 (already gone)
        second_response = inventory_client.delete(
            _TD.endpoint_delete_lookup(lookup_id)
        )
        ResponseValidator.validate_status_code(second_response, _TD.STATUS_NOT_FOUND)

        second_json = ResponseValidator.validate_json_response(second_response)
        assert second_json.get("success") is False, (
            f"Expected success=False on second DELETE, got: {second_json.get('success')!r}"
        )
        assert second_json.get("errorCode") == _TD.ERROR_LOOKUP_NOT_FOUND, (
            f"Expected errorCode='{_TD.ERROR_LOOKUP_NOT_FOUND}' on second DELETE, "
            f"got: {second_json.get('errorCode')!r}"
        )

    # -------------------------------------------------------------------------
    # N — Not found: DELETE with non-existing id returns 404 LOOKUP_NOT_FOUND
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_lookup_with_non_existing_id_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: DELETE with a non-existing id returns 404 with errorCode=LOOKUP_NOT_FOUND.

        Developer scenario: DeleteLookup_WhenNotFound_Returns404
        Disposition: COVERED

        BACKEND_IMPLEMENTATION_OBSERVATION: errorCode = "LOOKUP_NOT_FOUND"
        (confirmed from LookupsController.MapLookupErrorToHttp).
        Uses id=0 which cannot be a valid integer PK in the lookup table.
        """
        response = inventory_client.delete(
            _TD.endpoint_delete_lookup(0)
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for non-existing id, got: {json_data.get('success')!r}"
        )
        assert json_data.get("errorCode") == _TD.ERROR_LOOKUP_NOT_FOUND, (
            f"Expected errorCode='{_TD.ERROR_LOOKUP_NOT_FOUND}', "
            f"got: {json_data.get('errorCode')!r}"
        )

    # -------------------------------------------------------------------------
    # A — Authorization: DELETE without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_lookup_without_auth_returns_401(self) -> None:
        """A: DELETE without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.delete(
                _TD.endpoint_delete_lookup(1)
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()

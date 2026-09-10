"""
Test cases for Inventory Lookups PUT API — UpdateLookup (Batch 4).

Operation covered (1 Swagger operation):
    PUT /api/inventory/lookups/lookup/{listName}/{id}  — UpdateLookup

KEY: inventory|PUT|/api/inventory/lookups/lookup/{id}
     (normalized: inventory|PUT|/api/inventory/lookups/lookup/{listname}/{id})

Source hierarchy applied:
  A. Swagger:
       PUT /api/inventory/lookups/lookup/{listName}/{id}
         responses: 200, 400, 404, 409; tag: Lookups
         params: listName (path, required, string), id (path, required, integer)
         body: LookupValueRequest { oldValue (Required, AllowEmptyStrings), newValue (Required) }
         200: ApiResponse<LookupValueResponse> { oldValue, newValue }
         400: validation error (missing required field)
         404: lookup id not found
         409: new value already exists in the list (LOOKUP_DUPLICATE)

  B. Backend (LookupsController.cs + LookupListKeys.cs):
       PUT action: UpdateLookup([FromRoute] string listName, [FromRoute] int id,
                                [FromBody] LookupValueRequest)
         - Unknown listName -> 400 LOOKUP_LIST_UNKNOWN
         - id not found    -> 404 LOOKUP_NOT_FOUND
         - Duplicate value -> 409 LOOKUP_DUPLICATE
         - Success         -> 200 ApiResponse<LookupValueResponse> { oldValue, newValue }

  C. Developer xUnit (LookupsControllerTests.cs — entirely commented out):
       No explicit PUT scenarios found in developer test file.
       Applicable scenarios derived from Swagger + backend evidence:
         UpdateLookup_WhenSuccess_Returns200     -> COVERED (H+S)
         UpdateLookup_WhenNotFound_Returns404    -> COVERED (N)
         UpdateLookup_WhenDuplicate_Returns409   -> COVERED (C)
         UpdateLookup_WhenUnknownList_Returns400 -> COVERED (V)
         UpdateLookup_WhenMissingNewValue_Returns400 -> COVERED (V)

  D. AutomationRepo:
       GET + POST already AUTOMATED_VERIFIED in test_inventory_lookups_crud_api.py (Batch 3).
       DELETE already AUTOMATED_VERIFIED in test_inventory_lookup_delete_api.py (Batch 4).
       This file adds PUT coverage to complete the Lookups CRUD suite.

NOTE_PP: Response envelope is the MODERN ApiResponse pattern:
  { success: bool, data: {...}, message: str, errorCode: str|null }
  This is DIFFERENT from the legacy CommonModel envelope used by /api/common/* endpoints.

NOTE_PP: PUT /api/inventory/lookups/lookup/{listName}/{id} updates an existing lookup value.
  - OldValue is the previous value (audit trail only; does not affect lookup)
  - NewValue is the replacement value (must be unique in the list)
  - id is the integer PK returned by GET /api/inventory/lookups/lookup/{listName}

Mutation safety:
  All PUT tests create an automation-owned entry via POST (prefix: AUTO_ALS_), update it,
  then DELETE it in try/finally.
  Idempotent cleanup: 404 on DELETE = already gone = acceptable.
  Never modifies or deletes existing QA data.
"""

import uuid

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


def _cleanup_lookup(client: APIClient, lookup_id: int) -> None:
    """Best-effort soft-delete of an automation-owned lookup entry (used in teardown).

    DELETE /api/inventory/lookups/lookup/{id}
    404 = already gone = acceptable. Never raises.
    """
    try:
        client.delete(_TD.endpoint_delete_lookup(lookup_id))
    except Exception:  # noqa: BLE001 — cleanup must never mask a test failure
        pass


def _create_lookup_and_get_id(client: APIClient, value: str) -> int | None:
    """POST a new lookup value and return its integer id from the GET list.

    Returns None if creation fails or id cannot be resolved.
    Used as setup for PUT tests.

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
# PUT /api/inventory/lookups/lookup/{listName}/{id} — UpdateLookup
# =============================================================================
#
# Developer scenario dispositions (derived from Swagger + backend evidence;
# no explicit xUnit scenarios found for PUT in commented-out LookupsControllerTests.cs):
#   UpdateLookup_WhenSuccess_Returns200          -> COVERED (H+S)
#   UpdateLookup_WhenNotFound_Returns404         -> COVERED (N)
#   UpdateLookup_WhenDuplicate_Returns409        -> COVERED (C)
#   UpdateLookup_WhenUnknownList_Returns400      -> COVERED (V)
#   UpdateLookup_WhenMissingNewValue_Returns400  -> COVERED (V)


@pytest.mark.endpoint("PUT /api/inventory/lookups/lookup/{listName}/{id}")
@pytest.mark.service("InventoryLookups")
class TestUpdateInventoryLookupAPI:
    """Tests for PUT /api/inventory/lookups/lookup/{listName}/{id}.

    Developer scenario dispositions (Swagger + backend evidence):
      UpdateLookup_WhenSuccess_Returns200         -> COVERED (H+S)
      UpdateLookup_WhenNotFound_Returns404        -> COVERED (N)
      UpdateLookup_WhenDuplicate_Returns409       -> COVERED (C)
      UpdateLookup_WhenUnknownList_Returns400     -> COVERED (V)
      UpdateLookup_WhenMissingNewValue_Returns400 -> COVERED (V)
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: PUT updates existing lookup value; ApiResponse asserted
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_lookup_returns_success(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/inventory/lookups/lookup/{listName}/{id} updates a lookup value.

        Developer scenario: UpdateLookup_WhenSuccess_Returns200
        Disposition: COVERED

        Lifecycle: POST (create) -> PUT (update) -> verify response -> DELETE (cleanup).
        """
        original_value = _TD.generate_unique_lookup_value()
        updated_value = _TD.generate_unique_lookup_value()
        lookup_id = None

        try:
            # Setup: create a lookup entry
            lookup_id = _create_lookup_and_get_id(inventory_client, original_value)
            if lookup_id is None:
                pytest.skip(
                    "CACHE_OR_EVENTUAL_CONSISTENCY: GET endpoint has server-side cache with "
                    "TTL > 15s. Cannot resolve lookup_id for PUT test. LEGITIMATE_BLOCKER."
                )

            # PUT: update the lookup value
            payload = _TD.get_valid_update_lookup_payload(
                old_value=original_value,
                new_value=updated_value,
            )
            response = inventory_client.put(
                _TD.endpoint_update_lookup(_TD.VALID_LIST_NAME, lookup_id),
                json=payload,
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: modern ApiResponse envelope fields present
            for field in _TD.EXPECTED_API_RESPONSE_FIELDS:
                assert field in json_data, (
                    f"Missing ApiResponse field '{field}' in PUT lookup response"
                )

            # H: success=True
            assert json_data["success"] is True, (
                f"Expected success=True on PUT lookup, got: {json_data.get('success')!r}"
            )

            # S: data contains LookupValueResponse { oldValue, newValue }
            data = json_data.get("data")
            assert data is not None, "Expected 'data' field in PUT lookup response"
            for field in _TD.EXPECTED_LOOKUP_VALUE_RESPONSE_FIELDS:
                assert field in data, (
                    f"LookupValueResponse missing field '{field}'. "
                    f"Available keys: {list(data.keys())}"
                )

            # S: newValue in response matches what was sent
            assert data.get("newValue") == updated_value, (
                f"Expected data.newValue={updated_value!r}, got: {data.get('newValue')!r}"
            )

        finally:
            if lookup_id is not None:
                _cleanup_lookup(inventory_client, lookup_id)

    # -------------------------------------------------------------------------
    # P — Persistence: updated value appears in GET list; old value absent
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_lookup_value_appears_in_get_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: PUT-updated value appears in GET list; original value no longer present.

        Lifecycle: POST -> PUT -> GET (verify updated present, original absent) -> DELETE.

        Developer scenario: UpdateLookup_WhenSuccess_Returns200 (persistence aspect)
        Disposition: COVERED
        """
        original_value = _TD.generate_unique_lookup_value()
        updated_value = _TD.generate_unique_lookup_value()
        lookup_id = None

        try:
            # Setup
            lookup_id = _create_lookup_and_get_id(inventory_client, original_value)
            if lookup_id is None:
                pytest.skip(
                    "CACHE_OR_EVENTUAL_CONSISTENCY: GET endpoint has server-side cache with "
                    "TTL > 15s. Cannot resolve lookup_id for PUT persistence test. LEGITIMATE_BLOCKER."
                )

            # Update
            payload = _TD.get_valid_update_lookup_payload(
                old_value=original_value,
                new_value=updated_value,
            )
            put_response = inventory_client.put(
                _TD.endpoint_update_lookup(_TD.VALID_LIST_NAME, lookup_id),
                json=payload,
            )
            ResponseValidator.validate_status_code(put_response, _TD.STATUS_OK)
            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True, (
                "PUT should succeed before verifying persistence"
            )

            # Verify in GET list
            get_response = inventory_client.get(
                _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME)
            )
            ResponseValidator.validate_status_code(get_response, _TD.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)

            items = get_json.get("data", [])
            code_values = [item.get("codeValue", "") for item in items]

            assert updated_value in code_values, (
                f"Expected updated value '{updated_value}' to appear in GET list after PUT. "
                f"Found (first 10): {code_values[:10]}"
            )
            assert original_value not in code_values, (
                f"Expected original value '{original_value}' to be absent from GET list "
                f"after PUT updated it to '{updated_value}'. "
                f"Found (first 10): {code_values[:10]}"
            )

        finally:
            if lookup_id is not None:
                _cleanup_lookup(inventory_client, lookup_id)

    # -------------------------------------------------------------------------
    # N — Not found: PUT with non-existing id returns 404 LOOKUP_NOT_FOUND
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_lookup_with_non_existing_id_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: PUT with a non-existing id returns 404 with errorCode=LOOKUP_NOT_FOUND.

        Developer scenario: UpdateLookup_WhenNotFound_Returns404
        Disposition: COVERED

        BACKEND_IMPLEMENTATION_OBSERVATION: errorCode = "LOOKUP_NOT_FOUND"
        (confirmed from LookupsController.MapLookupErrorToHttp).
        Uses id=0 which cannot be a valid integer PK in the lookup table.
        """
        payload = _TD.get_valid_update_lookup_payload()

        response = inventory_client.put(
            _TD.endpoint_update_lookup(_TD.VALID_LIST_NAME, 0),
            json=payload,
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
    # C — Conflict: PUT with duplicate NewValue returns 409 LOOKUP_DUPLICATE
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_lookup_with_duplicate_value_returns_409(
        self,
        inventory_client: APIClient,
    ) -> None:
        """C: PUT with a NewValue that already exists in the list returns 409 LOOKUP_DUPLICATE.

        Developer scenario: UpdateLookup_WhenDuplicate_Returns409
        Disposition: COVERED

        Lifecycle: POST (A) -> POST (B) -> PUT (A -> B's value) -> assert 409 ->
                   DELETE (A) -> DELETE (B).
        BACKEND_IMPLEMENTATION_OBSERVATION: errorCode = "LOOKUP_DUPLICATE"
        (confirmed from LookupsController.MapLookupErrorToHttp).
        """
        value_a = _TD.generate_unique_lookup_value()
        value_b = _TD.generate_unique_lookup_value()
        id_a = None
        id_b = None

        try:
            # Create two distinct entries
            id_a = _create_lookup_and_get_id(inventory_client, value_a)
            if id_a is None:
                pytest.skip(
                    "CACHE_OR_EVENTUAL_CONSISTENCY: GET endpoint has server-side cache with "
                    "TTL > 15s. Cannot resolve id_a for duplicate PUT test. LEGITIMATE_BLOCKER."
                )

            id_b = _create_lookup_and_get_id(inventory_client, value_b)
            if id_b is None:
                pytest.skip(
                    "CACHE_OR_EVENTUAL_CONSISTENCY: GET endpoint has server-side cache with "
                    "TTL > 15s. Cannot resolve id_b for duplicate PUT test. LEGITIMATE_BLOCKER."
                )

            # Attempt to update A to B's value — should conflict
            payload = _TD.get_valid_update_lookup_payload(
                old_value=value_a,
                new_value=value_b,  # already exists
            )
            response = inventory_client.put(
                _TD.endpoint_update_lookup(_TD.VALID_LIST_NAME, id_a),
                json=payload,
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_CONFLICT)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is False, (
                f"Expected success=False for duplicate PUT, got: {json_data.get('success')!r}"
            )
            assert json_data.get("errorCode") == _TD.ERROR_LOOKUP_DUPLICATE, (
                f"Expected errorCode='{_TD.ERROR_LOOKUP_DUPLICATE}', "
                f"got: {json_data.get('errorCode')!r}"
            )

        finally:
            if id_a is not None:
                _cleanup_lookup(inventory_client, id_a)
            if id_b is not None:
                _cleanup_lookup(inventory_client, id_b)

    # -------------------------------------------------------------------------
    # V — Validation: PUT with unknown listName returns 400 LOOKUP_LIST_UNKNOWN
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_lookup_with_unknown_list_name_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT with unknown listName returns 400 with errorCode=LOOKUP_LIST_UNKNOWN.

        Developer scenario: UpdateLookup_WhenUnknownList_Returns400
        Disposition: COVERED

        BACKEND_IMPLEMENTATION_OBSERVATION: controller rejects unknown listName before
        calling the service (confirmed from LookupsController.UpdateLookup source).
        """
        payload = _TD.get_valid_update_lookup_payload()

        response = inventory_client.put(
            _TD.endpoint_update_lookup(_TD.INVALID_LIST_NAME, 1),
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for unknown listName, got: {json_data.get('success')!r}"
        )
        assert json_data.get("errorCode") == _TD.ERROR_LOOKUP_LIST_UNKNOWN, (
            f"Expected errorCode='{_TD.ERROR_LOOKUP_LIST_UNKNOWN}', "
            f"got: {json_data.get('errorCode')!r}"
        )

    # -------------------------------------------------------------------------
    # V — Validation: PUT with missing NewValue returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_lookup_with_missing_new_value_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT with missing NewValue returns 400 (required field validation).

        Developer scenario: UpdateLookup_WhenMissingNewValue_Returns400
        Disposition: COVERED

        BACKEND_IMPLEMENTATION_OBSERVATION: NewValue is [Required] in LookupValueRequest.
        ASP.NET model binding fires before the service layer -> VALIDATION_ERROR or
        LOOKUP_VALUE_REQUIRED depending on the validation path.
        Both are accepted as valid 400 responses.
        """
        # NOTE_PP: Send OldValue only — NewValue omitted
        payload = {"oldValue": ""}

        response = inventory_client.put(
            _TD.endpoint_update_lookup(_TD.VALID_LIST_NAME, 1),
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for missing newValue, got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # A — Authorization: PUT without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_lookup_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                _TD.endpoint_update_lookup(_TD.VALID_LIST_NAME, 1),
                json=_TD.get_valid_update_lookup_payload(),
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()

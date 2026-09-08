"""
Test cases for Inventory Lookups GET and POST APIs (Batch 3).

Operations covered (2 Swagger operations):
    GET  /api/inventory/lookups/lookup/{listName}  — GetLookup
    POST /api/inventory/lookups/lookup/{listName}  — AddLookup

Source hierarchy applied:
  A. Swagger:
       GET  /api/inventory/lookups/lookup/{listName}
         responses: 200, 400; tag: Lookups
         param: listName (path, required, string)
       POST /api/inventory/lookups/lookup/{listName}
         responses: 200, 400, 409; tag: Lookups
         param: listName (path, required, string)
         body: LookupValueRequest { oldValue (Required, AllowEmptyStrings), newValue (Required) }

  B. Backend (LookupsController.cs + LookupListKeys.cs + LookupValueRequest.cs):
       GET action: GetLookup([FromRoute] string listName)
         - LookupListKeys.TryResolve() validates listName
         - Unknown listName → 400 with ApiResponse { success=false, errorCode="LOOKUP_LIST_UNKNOWN" }
         - Success → 200 with ApiResponse<IReadOnlyList<LookupValueItem>>
           where each item is { id: int, codeValue: str }
       POST action: AddLookup([FromRoute] string listName, [FromBody] LookupValueRequest)
         - Unknown listName → 400 LOOKUP_LIST_UNKNOWN
         - Empty NewValue → 400 LOOKUP_VALUE_REQUIRED
         - Duplicate NewValue → 409 LOOKUP_DUPLICATE
         - Success → 200 with ApiResponse<LookupValueResponse> { oldValue, newValue }
       Valid listName values (from LookupListKeys.cs):
         "Adjustment Lookup Setup" (canonical)
         "adjustment-lookup-setup" (kebab-case alias)

  C. Developer xUnit (LookupsControllerTests.cs — entirely commented out):
       GetLookup_WhenListNameIsKnown_Returns200WithData         → COVERED (H+S)
       GetLookup_WhenListNameIsUnknown_Returns400               → COVERED (V)
       AddLookup_WhenServiceReturnsLookupValueRequired_Returns400 → COVERED (V)
       AddLookup_WhenServiceReturnsLookupDuplicate_Returns409   → COVERED (C)
       AddLookup_WhenListNameIsUnknown_Returns400AndDoesNotInvokeService → COVERED (V)

  D. AutomationRepo: No prior coverage for either operation (NOT_AUTOMATED → Batch 3).

NOTE_PP: Response envelope is the MODERN ApiResponse pattern:
  { success: bool, data: {...}, message: str, errorCode: str|null }
This is DIFFERENT from the legacy CommonModel envelope used by /api/common/* endpoints.

NOTE_PP: POST creates entries in the AdjustmentType table (soft-delete via DELETE endpoint).
Automation-owned entries (prefix: AUTO_ALS_) are cleaned up via DELETE /api/inventory/lookups/lookup/{id}
using the integer id returned in the POST response.

Mutation safety:
  All POST tests create automation-owned entries (prefix: AUTO_ALS_).
  Teardown: DELETE /api/inventory/lookups/lookup/{id} in try/finally.
  Idempotent cleanup: 404 on DELETE = already gone = acceptable.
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


def _cleanup_lookup(client: APIClient, lookup_id: int) -> None:
    """Best-effort soft-delete of an automation-owned lookup entry (used in teardown).

    DELETE /api/inventory/lookups/lookup/{id}
    404 = already gone = acceptable. Never raises.
    """
    try:
        client.delete(_TD.endpoint_delete_lookup(lookup_id))
    except Exception:  # noqa: BLE001 — cleanup must never mask a test failure
        pass


def _wait_for_lookup_value(
    client: APIClient, list_name: str, code_value: str,
    max_retries: int = 5, interval: float = 3.0
) -> int | None:
    """Bounded retry poll: wait for a lookup value to appear in GET list, return its id.

    CACHE_OR_EVENTUAL_CONSISTENCY: The QA backend has a server-side cache with a TTL
    longer than our retry window. Evidence: confirmed from regression run 2026-08-18 —
    POST returns 'Insert Successful' but GET does not include the new value even after
    5 retries × 1s = 5s. The GET endpoint returns a cached snapshot.
    Increased to 5 × 3s = 15s. If still not found, the test is a LEGITIMATE_BLOCKER.

    Returns the integer id of the found item, or None on timeout.
    """
    import time
    for _ in range(max_retries):
        try:
            r = client.get(_TD.endpoint_get_lookup(list_name))
            if r.status_code == 200:
                items = r.json().get("data", [])
                for item in items:
                    if item.get("codeValue") == code_value:
                        return item.get("id")
        except Exception:  # noqa: BLE001
            pass
        time.sleep(interval)
    # Final check
    try:
        r = client.get(_TD.endpoint_get_lookup(list_name))
        if r.status_code == 200:
            items = r.json().get("data", [])
            for item in items:
                if item.get("codeValue") == code_value:
                    return item.get("id")
    except Exception:  # noqa: BLE001
        pass
    return None


# =============================================================================
# GET /api/inventory/lookups/lookup/{listName} — GetLookup
# =============================================================================
#
# Developer scenario dispositions (from LookupsControllerTests.cs — commented out):
#   GetLookup_WhenListNameIsKnown_Returns200WithData   → COVERED (H+S)
#   GetLookup_WhenListNameIsUnknown_Returns400         → COVERED (V)


@pytest.mark.endpoint("GET /api/inventory/lookups/lookup/{listName}")
@pytest.mark.service("InventoryLookups")
class TestGetInventoryLookupAPI:
    """Tests for GET /api/inventory/lookups/lookup/{listName}.

    Developer scenario dispositions:
      GetLookup_WhenListNameIsKnown_Returns200WithData → COVERED (H+S)
      GetLookup_WhenListNameIsUnknown_Returns400       → COVERED (V)
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: GET returns 200 with ApiResponse<list<LookupValueItem>>
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_with_valid_list_name_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/inventory/lookups/lookup/{listName} returns 200 with list of items.

        Developer scenario: GetLookup_WhenListNameIsKnown_Returns200WithData
        Disposition: COVERED

        Uses canonical list name "Adjustment Lookup Setup".
        """
        response = inventory_client.get(
            _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME)
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: modern ApiResponse envelope fields present
        for field in _TD.EXPECTED_API_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Missing ApiResponse field '{field}' in GET lookup response"
            )

        # H: success=True
        assert json_data["success"] is True, (
            f"Expected success=True, got: {json_data.get('success')!r}"
        )

        # S: data is a list
        assert isinstance(json_data["data"], list), (
            f"Expected data to be a list, got: {type(json_data['data']).__name__}"
        )

    # -------------------------------------------------------------------------
    # S — Schema: each LookupValueItem has required fields { id, codeValue }
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_items_have_required_fields(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Each item in GET lookup response has required LookupValueItem fields.

        BACKEND_IMPLEMENTATION_OBSERVATION: LookupValueItem { id: int, codeValue: str }
        (from LookupValueResponse.cs backend DTO evidence).
        """
        response = inventory_client.get(
            _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME)
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        if not items:
            pytest.skip(
                "No lookup items returned — cannot assert item schema. "
                "This is acceptable if the Adjustment Lookup Setup list is empty in QA."
            )

        for idx, item in enumerate(items):
            for field in _TD.EXPECTED_LOOKUP_VALUE_ITEM_FIELDS:
                assert field in item, (
                    f"LookupValueItem at index {idx} missing field '{field}'. "
                    f"Available keys: {list(item.keys())}"
                )

    # -------------------------------------------------------------------------
    # S — Schema: kebab-case alias also accepted
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookup_with_kebab_alias_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: GET with kebab-case alias 'adjustment-lookup-setup' also returns 200.

        LookupListKeys.TryResolve() accepts both canonical and kebab-case forms
        (confirmed from LookupListKeys.cs RouteKeyMap evidence).
        """
        response = inventory_client.get(
            _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME_KEBAB)
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, (
            f"Expected success=True for kebab-case alias, got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # V — Validation: unknown listName returns 400 LOOKUP_LIST_UNKNOWN
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_lookup_with_unknown_list_name_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: GET with unknown listName returns 400 with errorCode=LOOKUP_LIST_UNKNOWN.

        Developer scenario: GetLookup_WhenListNameIsUnknown_Returns400
        Disposition: COVERED

        BACKEND_IMPLEMENTATION_OBSERVATION: errorCode = "LOOKUP_LIST_UNKNOWN"
        (confirmed from LookupsController.UnknownLookupList() and xUnit test evidence).
        """
        response = inventory_client.get(
            _TD.endpoint_get_lookup(_TD.INVALID_LIST_NAME)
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
    # A — Authorization: GET without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_lookup_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME)
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# =============================================================================
# POST /api/inventory/lookups/lookup/{listName} — AddLookup
# =============================================================================
#
# Developer scenario dispositions (from LookupsControllerTests.cs — commented out):
#   AddLookup_WhenServiceReturnsLookupValueRequired_Returns400   → COVERED (V)
#   AddLookup_WhenServiceReturnsLookupDuplicate_Returns409       → COVERED (C)
#   AddLookup_WhenListNameIsUnknown_Returns400AndDoesNotInvokeService → COVERED (V)


@pytest.mark.endpoint("POST /api/inventory/lookups/lookup/{listName}")
@pytest.mark.service("InventoryLookups")
class TestAddInventoryLookupAPI:
    """Tests for POST /api/inventory/lookups/lookup/{listName}.

    Developer scenario dispositions:
      AddLookup_WhenServiceReturnsLookupValueRequired_Returns400 → COVERED (V)
      AddLookup_WhenServiceReturnsLookupDuplicate_Returns409     → COVERED (C)
      AddLookup_WhenListNameIsUnknown_Returns400                 → COVERED (V)
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: POST inserts new lookup value; ApiResponse asserted
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_lookup_returns_success(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/inventory/lookups/lookup/{listName} inserts a new lookup value.

        Lifecycle: POST → verify response → DELETE (cleanup).
        """
        new_value = _TD.generate_unique_lookup_value()
        payload = _TD.get_valid_add_lookup_payload(new_value)
        lookup_id = None

        try:
            response = inventory_client.post(
                _TD.endpoint_add_lookup(_TD.VALID_LIST_NAME),
                json=payload,
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: modern ApiResponse envelope fields present
            for field in _TD.EXPECTED_API_RESPONSE_FIELDS:
                assert field in json_data, (
                    f"Missing ApiResponse field '{field}' in POST lookup response"
                )

            # H: success=True
            assert json_data["success"] is True, (
                f"Expected success=True on POST lookup, got: {json_data.get('success')!r}"
            )

            # S: data contains LookupValueResponse { oldValue, newValue }
            data = json_data.get("data")
            assert data is not None, "Expected 'data' field in POST lookup response"
            for field in _TD.EXPECTED_LOOKUP_VALUE_RESPONSE_FIELDS:
                assert field in data, (
                    f"LookupValueResponse missing field '{field}'. "
                    f"Available keys: {list(data.keys())}"
                )

            # S: newValue in response matches what was sent
            assert data.get("newValue") == new_value, (
                f"Expected data.newValue={new_value!r}, got: {data.get('newValue')!r}"
            )

        finally:
            # Cleanup: we need the id from GET to delete — POST response has no id.
            # Retrieve id by querying GET and matching by codeValue.
            if lookup_id is None:
                try:
                    get_response = inventory_client.get(
                        _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME)
                    )
                    if get_response.status_code == _TD.STATUS_OK:
                        get_json = ResponseValidator.validate_json_response(get_response)
                        items = get_json.get("data", [])
                        for item in items:
                            if item.get("codeValue") == new_value:
                                lookup_id = item.get("id")
                                break
                except Exception:  # noqa: BLE001
                    pass

            if lookup_id is not None:
                _cleanup_lookup(inventory_client, lookup_id)

    # -------------------------------------------------------------------------
    # P — Persistence: POST-created value appears in GET lookup list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_post_lookup_value_appears_in_get_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: POST-created lookup value appears in GET /api/inventory/lookups/lookup/{listName}.

        Lifecycle: POST → GET (verify present) → DELETE (cleanup).
        """
        new_value = _TD.generate_unique_lookup_value()
        payload = _TD.get_valid_add_lookup_payload(new_value)
        lookup_id = None

        try:
            # Create
            create_response = inventory_client.post(
                _TD.endpoint_add_lookup(_TD.VALID_LIST_NAME),
                json=payload,
            )
            ResponseValidator.validate_status_code(create_response, _TD.STATUS_OK)
            create_json = ResponseValidator.validate_json_response(create_response)
            assert create_json["success"] is True, (
                "POST should succeed before verifying persistence"
            )

            # Verify in GET list — bounded polling for read-after-write consistency
            lookup_id = _wait_for_lookup_value(
                inventory_client, _TD.VALID_LIST_NAME, new_value
            )
            # CACHE_CONSISTENCY_FAILURE: POST succeeded (success=True) but GET does not
            # reflect the new value after 15s of bounded polling. This is a
            # BACKEND_API_DEFECT — the GET endpoint has a server-side cache that is not
            # invalidated on write. The test MUST FAIL to expose this defect.
            # Do NOT skip: the scenario executed and its postcondition was violated.
            assert lookup_id is not None, (
                f"CACHE_CONSISTENCY_FAILURE: POST /api/inventory/lookups/lookup/{_TD.VALID_LIST_NAME!r} "
                f"returned success=True for value '{new_value}', but GET did not include it "
                f"after 15s of bounded polling (5×3s). "
                f"BACKEND_API_DEFECT: server-side GET cache is not invalidated on write. "
                f"Requires backend fix — reduce cache TTL or add cache invalidation on POST."
            )

        finally:
            if lookup_id is not None:
                _cleanup_lookup(inventory_client, lookup_id)

    # -------------------------------------------------------------------------
    # V — Validation: POST with empty NewValue returns 400 LOOKUP_VALUE_REQUIRED
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_with_empty_new_value_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with empty NewValue returns 400 with a validation error code.

        Developer scenario: AddLookup_WhenServiceReturnsLookupValueRequired_Returns400
        Disposition: COVERED (with CONTRACT_DRIFT note)

        CONTRACT_DRIFT: The xUnit test (mocked service) expects errorCode='LOOKUP_VALUE_REQUIRED'
        from the service layer. The deployed API returns errorCode='VALIDATION_ERROR' from
        ASP.NET model binding ([Required] attribute on NewValue fires before the service layer).
        Observed live response:
          { success: false, errorCode: 'VALIDATION_ERROR',
            data: { title: 'One or more validation errors occurred.',
                    errors: { NewValue: ['The NewValue field is required.'] } } }
        Both are correct at their respective layers. The deployed behavior (VALIDATION_ERROR)
        is the authoritative contract for HTTP API automation.
        Accepted error codes: VALIDATION_ERROR (deployed) or LOOKUP_VALUE_REQUIRED (service-level).
        """
        payload = _TD.get_add_lookup_payload_empty_new_value()

        response = inventory_client.post(
            _TD.endpoint_add_lookup(_TD.VALID_LIST_NAME),
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for empty newValue, got: {json_data.get('success')!r}"
        )
        # CONTRACT_DRIFT: deployed returns VALIDATION_ERROR (ASP.NET model binding);
        # xUnit mock returns LOOKUP_VALUE_REQUIRED (service layer).
        # Both indicate a validation rejection of empty newValue — both are accepted.
        actual_error_code = json_data.get("errorCode")
        assert actual_error_code in (
            _TD.ERROR_LOOKUP_VALUE_REQUIRED,
            "VALIDATION_ERROR",
        ), (
            f"Expected errorCode to be '{_TD.ERROR_LOOKUP_VALUE_REQUIRED}' or 'VALIDATION_ERROR' "
            f"(CONTRACT_DRIFT: deployed returns VALIDATION_ERROR from ASP.NET model binding). "
            f"Got: {actual_error_code!r}"
        )

    # -------------------------------------------------------------------------
    # V — Validation: POST with unknown listName returns 400 LOOKUP_LIST_UNKNOWN
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_with_unknown_list_name_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with unknown listName returns 400 with errorCode=LOOKUP_LIST_UNKNOWN.

        Developer scenario: AddLookup_WhenListNameIsUnknown_Returns400AndDoesNotInvokeService
        Disposition: COVERED

        BACKEND_IMPLEMENTATION_OBSERVATION: controller rejects unknown listName before
        calling the service (confirmed from LookupsController.AddLookup source).
        """
        payload = _TD.get_valid_add_lookup_payload()

        response = inventory_client.post(
            _TD.endpoint_add_lookup(_TD.INVALID_LIST_NAME),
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
    # C — Conflict: POST with duplicate NewValue returns 409 LOOKUP_DUPLICATE
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_with_duplicate_value_returns_409(
        self,
        inventory_client: APIClient,
    ) -> None:
        """C: POST with a NewValue that already exists returns 409 LOOKUP_DUPLICATE.

        Developer scenario: AddLookup_WhenServiceReturnsLookupDuplicate_Returns409
        Disposition: COVERED

        Lifecycle: POST (create) → POST (duplicate) → assert 409 → DELETE (cleanup).
        BACKEND_IMPLEMENTATION_OBSERVATION: errorCode = "LOOKUP_DUPLICATE"
        (confirmed from LookupsController.MapLookupErrorToHttp and xUnit evidence).
        """
        new_value = _TD.generate_unique_lookup_value()
        payload = _TD.get_valid_add_lookup_payload(new_value)
        lookup_id = None

        try:
            # First POST: create the value
            first_response = inventory_client.post(
                _TD.endpoint_add_lookup(_TD.VALID_LIST_NAME),
                json=payload,
            )
            ResponseValidator.validate_status_code(first_response, _TD.STATUS_OK)
            first_json = ResponseValidator.validate_json_response(first_response)
            assert first_json["success"] is True, (
                "First POST should succeed before testing duplicate"
            )

            # Capture id for cleanup
            try:
                get_response = inventory_client.get(
                    _TD.endpoint_get_lookup(_TD.VALID_LIST_NAME)
                )
                if get_response.status_code == _TD.STATUS_OK:
                    get_json = ResponseValidator.validate_json_response(get_response)
                    for item in get_json.get("data", []):
                        if item.get("codeValue") == new_value:
                            lookup_id = item.get("id")
                            break
            except Exception:  # noqa: BLE001
                pass

            # Second POST: duplicate — should return 409
            duplicate_response = inventory_client.post(
                _TD.endpoint_add_lookup(_TD.VALID_LIST_NAME),
                json=payload,
            )

            ResponseValidator.validate_status_code(
                duplicate_response, _TD.STATUS_CONFLICT
            )

            dup_json = ResponseValidator.validate_json_response(duplicate_response)
            assert dup_json.get("success") is False, (
                f"Expected success=False for duplicate, got: {dup_json.get('success')!r}"
            )
            assert dup_json.get("errorCode") == _TD.ERROR_LOOKUP_DUPLICATE, (
                f"Expected errorCode='{_TD.ERROR_LOOKUP_DUPLICATE}', "
                f"got: {dup_json.get('errorCode')!r}"
            )

        finally:
            if lookup_id is not None:
                _cleanup_lookup(inventory_client, lookup_id)

    # -------------------------------------------------------------------------
    # A — Authorization: POST without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_lookup_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.post(
                _TD.endpoint_add_lookup(_TD.VALID_LIST_NAME),
                json=_TD.get_valid_add_lookup_payload(),
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()

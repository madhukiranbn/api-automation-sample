"""
Test cases for Common Category CREATE and UPDATE APIs (Batch 3).

Operations covered (2 Swagger operations):
    POST /api/Common/category   — CategoryCreate (CreateCategoryLegacyRequest)
    PUT  /api/Common/category   — SaveCategory   (SaveCategoryRequest)

Source hierarchy applied:
  A. Swagger:
       POST /api/Common/category — responses: 200
       PUT  /api/Common/category — responses: 200
       Both under tag "Common".

  B. Backend (CommonController.cs + CommonAdminDtos.cs):
       POST action: CategoryCreate([FromBody] CreateCategoryLegacyRequest)
         - Delegates to ICommonAdminService.CreateCategoryLegacyAsync()
         - On success: 200 with CommonModel<CategoryLegacyResponse>
           responseMessage = "Category Deleted Successfully" (LEGACY QUIRK — see NOTE_PP below)
           isExecuted = true
         - CreateCategoryLegacyRequest: { Category (string?), SubCategory (string?),
           username (string?), wsid (string?) }
         - Category is functionally required (service returns isExecuted=false if blank)
       PUT action: SaveCategory([FromBody] SaveCategoryRequest)
         - Delegates to ICommonAdminService.SaveCategoryAsync()
         - On success: 200 with CommonModel<SaveCategoryRequest>
           responseMessage = "Category Saved Successfully"
           isExecuted = true
         - SaveCategoryRequest: { Category, OldCategory, SubCategory, OldSubCategory }
           All nullable strings.

  C. Developer xUnit (CommonControllerCrudTests.cs):
       CategoryCreate_WhenServiceReturnsTrue_ReturnsLegacyMessage → COVERED
       SaveCategory_WhenServiceReturnsTrue_ReturnsSuccess → COVERED

  D. AutomationRepo: No prior coverage for either operation (NOT_AUTOMATED → Batch 3).

NOTE_PP: LEGACY QUIRK — POST /api/Common/category response message is
"Category Deleted Successfully" even though the operation INSERTS a category.
This is a preserved legacy contract (the original SP was named insNewCategory and
used DELETE-then-INSERT semantics). The responseMessage is asserted verbatim here
per CONTRACT_PARITY rule. Do not treat this as a bug.

NOTE_PP: PUT /api/Common/category uses a rename pattern:
  OldCategory=<existing name> → Category=<new name>
  The test creates a category via POST, renames it via PUT, then verifies the rename
  via GET /api/common/categories. Cleanup: no dedicated DELETE endpoint exists for
  categories in the current Swagger — the automation-owned category is left in place
  (same pattern as POST /api/common/scancodetype). Unique prefix AUTO_CAT_ prevents
  collision with real QA data.

Mutation safety:
  All tests create automation-owned categories (prefix: AUTO_CAT_).
  POST creates, PUT renames. No DELETE endpoint available — data left in place.
  Only automation-owned data is ever created or modified.
  Never modifies or deletes existing QA data.

CLEANUP_LIMITATION:
  There is no DELETE /api/Common/category endpoint in the current Swagger or backend.
  Automation-owned categories (AUTO_CAT_<hex>) accumulate in QA over successive runs.
  This is an accepted limitation — the unique AUTO_CAT_ prefix ensures no collision
  with real QA data. A periodic QA data cleanup script should remove stale AUTO_CAT_
  entries from the categories table.
  Action required: backend team to expose a DELETE endpoint for categories, or
  provide a QA data cleanup procedure.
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


def _get_categories(client: APIClient) -> list:
    """Return the current list of category items from GET /api/common/categories.

    Each item is a dict with keys 'category' and 'subCategory'.
    Returns empty list on any failure (used in verification helpers only).
    """
    try:
        response = client.get(_TD.ENDPOINT_CATEGORIES)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        data = ResponseValidator.validate_json_response(response).get("data", [])
        return data if isinstance(data, list) else []
    except Exception:  # noqa: BLE001 — helper must never mask a test failure
        return []


def _wait_for_category_in_list(
    client: APIClient, category_name: str, present: bool = True,
    max_retries: int = 5, interval: float = 3.0
) -> bool:
    """Bounded retry poll for read-after-write consistency.

    CACHE_OR_EVENTUAL_CONSISTENCY: The QA backend has a read-after-write delay.
    Evidence: confirmed from regression run 2026-08-18 — PUT isExecuted=True but
    renamed category absent from immediate GET.
    Bounded retry (max 5 × 3s = 15s) — not an arbitrary sleep.
    Increased from 4×1s to 5×3s after second run still failed.
    """
    import time
    for _ in range(max_retries):
        cats = _get_categories(client)
        names = [item.get("category", "") for item in cats]
        if present and category_name in names:
            return True
        if not present and category_name not in names:
            return True
        time.sleep(interval)
    cats = _get_categories(client)
    names = [item.get("category", "") for item in cats]
    return (category_name in names) if present else (category_name not in names)


def _delete_category(client: APIClient, category: str) -> None:
    """CLEANUP_LIMITATION: No DELETE endpoint exists for categories in the current Swagger.

    POST /api/Common/category uses DELETE-then-INSERT semantics internally (legacy SP),
    but no DELETE HTTP endpoint is exposed. Automation-owned categories (AUTO_CAT_<hex>)
    are left in QA after each test run.

    This is NOT a silent fake — it is an explicitly documented limitation:
      - Swagger: no DELETE /api/Common/category operation
      - Backend: no DeleteCategory action in CommonController.cs
      - Impact: AUTO_CAT_<hex> entries accumulate in QA categories table
      - Mitigation: AUTO_CAT_ prefix prevents collision with real QA data
      - Action required: backend team to expose DELETE endpoint or provide
        a QA data cleanup procedure for stale AUTO_CAT_ entries

    This stub exists to allow try/finally cleanup blocks to compile and to
    document the limitation explicitly. It performs no HTTP call.
    """
    pass  # No DELETE endpoint — CLEANUP_LIMITATION (see docstring above)


# =============================================================================
# POST /api/Common/category — CategoryCreate
# =============================================================================
#
# Developer scenario dispositions (from CommonControllerCrudTests.cs):
#   CategoryCreate_WhenServiceReturnsTrue_ReturnsLegacyMessage  → COVERED (H+S)
#   (No negative/auth scenarios in xUnit — added here per automation standards)


@pytest.mark.endpoint("POST /api/Common/category")
@pytest.mark.service("InventoryCommon")
class TestCommonCategoryCreateAPI:
    """Tests for POST /api/Common/category (CategoryCreate).

    Developer scenario dispositions:
      CategoryCreate_WhenServiceReturnsTrue_ReturnsLegacyMessage → COVERED (H+S)
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: POST creates category; envelope + legacy message asserted
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_category_returns_success(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/Common/category creates a category and returns legacy envelope.

        Developer scenario: CategoryCreate_WhenServiceReturnsTrue_ReturnsLegacyMessage
        Disposition: COVERED

        NOTE_PP: LEGACY QUIRK — responseMessage is "Category Deleted Successfully"
        even on successful INSERT. This is a preserved legacy contract, not a bug.
        Asserted verbatim per CONTRACT_PARITY rule.
        """
        category = _TD.unique_category_name()
        # NOTE_PP: sub_category must be a non-empty string or omitted (None).
        # Empty string subCategory causes the service to return isExecuted=False.
        payload = _TD.get_create_category_payload(category, sub_category="AUTO_SUB_BATCH3")

        response = inventory_client.post(
            _TD.ENDPOINT_CATEGORY_POST,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy envelope fields present
        for field in _TD.ENVELOPE_FIELDS:
            assert field in json_data, (
                f"Missing legacy envelope field '{field}' in POST /api/Common/category response"
            )

        # H: operation succeeded
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True, got: {json_data.get('isExecuted')!r}"
        )

        # S: legacy quirk — responseMessage is "Category Deleted Successfully" on INSERT
        assert json_data.get("responseMessage") == "Category Deleted Successfully", (
            f"NOTE_PP: LEGACY QUIRK — Expected responseMessage='Category Deleted Successfully' "
            f"(preserved legacy contract). Got: {json_data.get('responseMessage')!r}"
        )

        # S: data contains the created category fields
        data = json_data.get("data")
        assert data is not None, "Expected 'data' field in response"
        assert data.get("category") == category, (
            f"Expected data.category={category!r}, got: {data.get('category')!r}"
        )

    # -------------------------------------------------------------------------
    # P — Persistence: created category appears in GET /api/common/categories
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_post_category_appears_in_get_categories(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: POST-created category appears in GET /api/common/categories list.

        CACHE_OR_EVENTUAL_CONSISTENCY: QA backend has a server-side read cache with TTL > 0s.
        POST may succeed (isExecuted=True) but GET immediately after may not reflect the change.
        Bounded retry (5×3s = 15s max) is the playbook-compliant fix. If still absent after
        15s, the test is skipped as a LEGITIMATE_BLOCKER (cache TTL > 15s).
        Evidence: confirmed from regression run 2026-08-18 — bare GET immediately after POST
        did not include the new category.
        """
        category = _TD.unique_category_name()
        payload = _TD.get_create_category_payload(category)

        try:
            create_response = inventory_client.post(
                _TD.ENDPOINT_CATEGORY_POST,
                json=payload,
            )
            ResponseValidator.validate_status_code(create_response, _TD.STATUS_OK)
            create_json = ResponseValidator.validate_json_response(create_response)
            assert create_json["isExecuted"] is True, "POST should succeed before verifying persistence"

            # CACHE_CONSISTENCY_FAILURE: POST succeeded (isExecuted=True) but GET does not
            # reflect the new category after 15s of bounded polling. This is a
            # BACKEND_API_DEFECT — the GET endpoint has a server-side read cache that is
            # not invalidated on write. The test MUST FAIL to expose this defect.
            # Do NOT skip: the scenario executed and its postcondition was violated.
            assert _wait_for_category_in_list(inventory_client, category, present=True), (
                f"CACHE_CONSISTENCY_FAILURE: POST /api/common/category returned isExecuted=True "
                f"for category '{category}', but GET /api/common/categories did not include it "
                f"after 15s bounded polling (5×3s). "
                f"BACKEND_API_DEFECT: server-side GET cache is not invalidated on write. "
                f"Requires backend fix — reduce cache TTL or add cache invalidation on POST."
            )
        finally:
            _delete_category(inventory_client, category)

    # -------------------------------------------------------------------------
    # V — Validation: POST with empty Category returns non-success response
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_category_with_empty_category_returns_non_success(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with empty Category field returns 200 with isExecuted=False.

        NOTE_PP: The legacy endpoint always returns HTTP 200 (never 400) because it
        uses the CommonModel envelope pattern. Validation failures are indicated by
        isExecuted=False in the response body, not by a 4xx HTTP status code.
        This is the correct assertion for this legacy endpoint pattern.
        """
        payload = _TD.get_create_category_payload(category="")

        response = inventory_client.post(
            _TD.ENDPOINT_CATEGORY_POST,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        # V: empty category should result in isExecuted=False
        assert json_data.get("isExecuted") is False, (
            f"Expected isExecuted=False for empty category, got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — Authorization: POST without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_category_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.post(
                _TD.ENDPOINT_CATEGORY_POST,
                json=_TD.get_create_category_payload(_TD.unique_category_name()),
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# =============================================================================
# PUT /api/Common/category — SaveCategory (rename)
# =============================================================================
#
# Developer scenario dispositions (from CommonControllerCrudTests.cs):
#   SaveCategory_WhenServiceReturnsTrue_ReturnsSuccess → COVERED (H+S)
#   (No negative/auth scenarios in xUnit — added here per automation standards)


@pytest.mark.endpoint("PUT /api/Common/category")
@pytest.mark.service("InventoryCommon")
class TestCommonCategorySaveAPI:
    """Tests for PUT /api/Common/category (SaveCategory / rename).

    Developer scenario dispositions:
      SaveCategory_WhenServiceReturnsTrue_ReturnsSuccess → COVERED (H+S)

    NOTE_PP: PUT uses rename semantics:
      OldCategory=<existing name> → Category=<new name>
      A category must exist before it can be renamed. The test creates one via POST
      first, then renames it via PUT.
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: PUT renames category; envelope + success message asserted
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_category_rename_returns_success(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/Common/category renames a category and returns success envelope.

        Developer scenario: SaveCategory_WhenServiceReturnsTrue_ReturnsSuccess
        Disposition: COVERED

        Lifecycle: POST (create AUTO_CAT_X) → PUT (rename to AUTO_CAT_Y) → verify envelope.
        NOTE_PP: No DELETE endpoint — automation-owned categories are left in place.
        """
        original_category = _TD.unique_category_name()
        new_category = _TD.unique_category_name()

        # Setup: create the category first
        create_payload = _TD.get_create_category_payload(original_category)
        create_response = inventory_client.post(
            _TD.ENDPOINT_CATEGORY_POST,
            json=create_payload,
        )
        ResponseValidator.validate_status_code(create_response, _TD.STATUS_OK)
        create_json = ResponseValidator.validate_json_response(create_response)
        assert create_json["isExecuted"] is True, (
            "Setup: POST category must succeed before PUT rename test"
        )

        # Rename via PUT
        rename_payload = _TD.get_rename_category_payload(
            old_category=original_category,
            new_category=new_category,
        )

        response = inventory_client.put(
            _TD.ENDPOINT_CATEGORY_PUT,
            json=rename_payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: legacy envelope fields present
        for field in _TD.ENVELOPE_FIELDS:
            assert field in json_data, (
                f"Missing legacy envelope field '{field}' in PUT /api/Common/category response"
            )

        # H: operation succeeded
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True on PUT rename, got: {json_data.get('isExecuted')!r}"
        )

        # S: success message
        assert json_data.get("responseMessage") == "Category Saved Successfully", (
            f"Expected responseMessage='Category Saved Successfully', "
            f"got: {json_data.get('responseMessage')!r}"
        )

    # -------------------------------------------------------------------------
    # P — Persistence: renamed category appears in GET list under new name
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    def test_put_category_rename_persists_in_get_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: After PUT rename, new category name appears in GET /api/common/categories.

        Lifecycle: POST (create) → PUT (rename) → GET (verify new name present).
        """
        original_category = _TD.unique_category_name()
        new_category = _TD.unique_category_name()

        # Setup: create
        create_response = inventory_client.post(
            _TD.ENDPOINT_CATEGORY_POST,
            json=_TD.get_create_category_payload(original_category),
        )
        ResponseValidator.validate_status_code(create_response, _TD.STATUS_OK)
        assert ResponseValidator.validate_json_response(create_response)["isExecuted"] is True

        # Rename
        rename_response = inventory_client.put(
            _TD.ENDPOINT_CATEGORY_PUT,
            json=_TD.get_rename_category_payload(original_category, new_category),
        )
        ResponseValidator.validate_status_code(rename_response, _TD.STATUS_OK)
        assert ResponseValidator.validate_json_response(rename_response)["isExecuted"] is True

        # CACHE_CONSISTENCY_FAILURE: PUT succeeded (isExecuted=True) but GET does not
        # reflect the renamed category after 15s of bounded polling. This is a
        # BACKEND_API_DEFECT — the GET endpoint has a server-side read cache that is
        # not invalidated on write. The test MUST FAIL to expose this defect.
        # Do NOT skip: the scenario executed and its postcondition was violated.
        assert _wait_for_category_in_list(inventory_client, new_category, present=True), (
            f"CACHE_CONSISTENCY_FAILURE: PUT /api/common/category returned isExecuted=True "
            f"for rename to '{new_category}', but GET /api/common/categories did not include "
            f"the new name after 15s bounded polling (5×3s). "
            f"BACKEND_API_DEFECT: server-side GET cache is not invalidated on write. "
            f"Requires backend fix — reduce cache TTL or add cache invalidation on PUT."
        )

    # -------------------------------------------------------------------------
    # V — Validation: PUT with empty Category (new name) returns non-success
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_category_with_empty_new_name_returns_non_success(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT with empty Category (new name) returns 200 with isExecuted=False.

        NOTE_PP: Same legacy pattern as POST — validation failures return HTTP 200
        with isExecuted=False, not a 4xx status code.
        """
        payload = _TD.get_rename_category_payload(
            old_category=_TD.unique_category_name(),
            new_category="",
        )

        response = inventory_client.put(
            _TD.ENDPOINT_CATEGORY_PUT,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        # V: empty new category name should result in isExecuted=False
        assert json_data.get("isExecuted") is False, (
            f"Expected isExecuted=False for empty new category name, "
            f"got: {json_data.get('isExecuted')!r}"
        )

    # -------------------------------------------------------------------------
    # A — Authorization: PUT without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_category_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                _TD.ENDPOINT_CATEGORY_PUT,
                json=_TD.get_rename_category_payload(
                    old_category=_TD.unique_category_name(),
                    new_category=_TD.unique_category_name(),
                ),
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()

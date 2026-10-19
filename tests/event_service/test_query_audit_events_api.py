"""
Test cases for Query Audit Events API.

GET /api/audit

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Response: PagedAuditEventResponse
  { items: AuditEventResponse[], totalCount, pageNumber, pageSize,
    totalPages, hasNextPage, hasPreviousPage }

TenantId is resolved from the JWT claim.
PageSize default = 50, max = 200 (>200 returns 400).

Developer xUnit scenarios (AuditEndpointsTests.cs):
  H: QueryAsync_WithValidParameters_ReturnsOkWithPagedResults     COVERED
  A: QueryAsync_WithMissingTenantId_Returns401Unauthorized        COVERED (auth test)
  V: QueryAsync_WithPageSizeExceeding200_ReturnsBadRequest        COVERED
  B: QueryAsync_WithNullPageSize_DefaultsTo50                     COVERED
  B: QueryAsync_WithEmptyResults_ReturnsOkEmpty                   COVERED
  B: QueryAsync_WithPageSizeAt200_Succeeds                        COVERED
  S: QueryAsync_PreservesAllFilterParameters                      COVERED
"""

import pytest
from services.auth_service import AuthService

from config.settings import config
from services.api_client import APIClient
from services.core_service_auth import CoreServiceAuthService
from test_data.event_service.event_test_data import EventTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def core_client() -> APIClient:
    """Create authenticated Core Service API client."""

    client = APIClient(
        base_url=config.base_url_core_service_qa
    )

    auth_service = AuthService(
        config.base_url_frontend_qa
    )

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)

        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def anonymous_client() -> APIClient:
    """Create unauthenticated Core Service API client."""
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()


@pytest.mark.endpoint("GET /api/audit")
@pytest.mark.service("EventService")
class TestQueryAuditEventsAPI:
    """Tests for GET /api/audit  paged query with optional filters.

    All tests are read-only. No mutations or cleanup required.
    TenantId is resolved from the JWT claim.
    """

    @staticmethod
    def _query_audit_events(client: APIClient, params: dict = None) -> dict:
        """Call GET /api/audit and return the validated JSON response."""
        response = client.get(
            EventTestData.ENDPOINT_AUDIT_QUERY,
            params=params or EventTestData.get_default_query_params(),
        )
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        return ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # H  Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: GET /api/audit with default params returns 200."""
        response = core_client.get(
            EventTestData.ENDPOINT_AUDIT_QUERY,
            params=EventTestData.get_default_query_params(),
        )
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, dict), "Response must be a JSON object"

    # ------------------------------------------------------------------ #
    # S  Schema / contract validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_response_has_paged_fields(
        self, core_client: APIClient
    ):
        """S: PagedAuditEventResponse contains all required top-level fields."""
        json_data = self._query_audit_events(core_client)
        for field in EventTestData.EXPECTED_PAGED_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Field '{field}' missing from PagedAuditEventResponse"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_items_is_array(
        self, core_client: APIClient
    ):
        """S: PagedAuditEventResponse.items is a list."""
        json_data = self._query_audit_events(core_client)
        assert isinstance(json_data["items"], list), (
            "PagedAuditEventResponse.items must be a list"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_total_count_is_non_negative(
        self, core_client: APIClient
    ):
        """S: totalCount is a non-negative integer."""
        json_data = self._query_audit_events(core_client)
        assert isinstance(json_data["totalCount"], int), (
            "totalCount must be an integer"
        )
        assert json_data["totalCount"] >= 0, "totalCount must be >= 0"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_pagination_fields_are_correct_types(
        self, core_client: APIClient
    ):
        """S: pageNumber, pageSize, totalPages are ints; hasNextPage/hasPreviousPage are bools."""
        json_data = self._query_audit_events(core_client)
        assert isinstance(json_data["pageNumber"], int), "pageNumber must be int"
        assert isinstance(json_data["pageSize"], int), "pageSize must be int"
        assert isinstance(json_data["totalPages"], int), "totalPages must be int"
        assert isinstance(json_data["hasNextPage"], bool), "hasNextPage must be bool"
        assert isinstance(json_data["hasPreviousPage"], bool), "hasPreviousPage must be bool"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_items_have_required_fields(
        self, core_client: APIClient
    ):
        """S: Each AuditEventResponse item contains all required fields."""
        json_data = self._query_audit_events(core_client)
        items = json_data["items"]
        if len(items) == 0:
            pytest.skip(
                "No audit events in the tenant  cannot validate item fields"
            )
        for item in items:
            for field in EventTestData.EXPECTED_AUDIT_EVENT_FIELDS:
                assert field in item, (
                    f"Field '{field}' missing from AuditEventResponse: {item}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_page_number_matches_request(
        self, core_client: APIClient
    ):
        """S: Response pageNumber and pageSize match the requested values."""
        params = {"PageNumber": 1, "PageSize": 5}
        json_data = self._query_audit_events(core_client, params)
        assert json_data["pageNumber"] == 1, (
            f"Expected pageNumber=1, got {json_data['pageNumber']}"
        )
        assert json_data["pageSize"] == 5, (
            f"Expected pageSize=5, got {json_data['pageSize']}"
        )

    # ------------------------------------------------------------------ #
    # B  Boundary / filter / pagination
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_with_page_size_200_succeeds(
        self, core_client: APIClient
    ):
        """B: PageSize=200 (boundary maximum) returns 200 OK.

        xUnit: QueryAsync_WithPageSizeAt200_Succeeds
        """
        params = EventTestData.get_query_params_with_page_size(200)
        response = core_client.get(
            EventTestData.ENDPOINT_AUDIT_QUERY, params=params
        )
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["pageSize"] == 200, (
            f"Expected pageSize=200, got {json_data['pageSize']}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_query_audit_events_with_trans_type_filter(
        self, core_client: APIClient
    ):
        """B: TransType filter is accepted and returns 200."""
        event_types_response = core_client.get(EventTestData.ENDPOINT_EVENT_TYPES)
        ResponseValidator.validate_status_code(
            event_types_response, EventTestData.STATUS_OK
        )
        event_types = ResponseValidator.validate_json_response(event_types_response)
        if not event_types:
            pytest.skip("No event types in catalog  cannot test TransType filter")

        trans_type = event_types[0]["name"]
        params = EventTestData.get_query_params_with_trans_type(trans_type)
        response = core_client.get(
            EventTestData.ENDPOINT_AUDIT_QUERY, params=params
        )
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert "items" in json_data, "Response must contain items"

    # ------------------------------------------------------------------ #
    # V  Validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_query_audit_events_with_page_size_201_returns_400(
        self, core_client: APIClient
    ):
        """V: PageSize=201 exceeds maximum (200) returns 400 Bad Request.

        xUnit: QueryAsync_WithPageSizeExceeding200_ReturnsBadRequest
        Backend guard: parameters.PageSize.Value > 200  Results.BadRequest
        """
        params = EventTestData.get_query_params_with_page_size(
            EventTestData.INVALID_PAGE_SIZE
        )
        response = core_client.get(
            EventTestData.ENDPOINT_AUDIT_QUERY, params=params
        )
        assert response.status_code == EventTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for PageSize=201, got {response.status_code}"
        )

    # ------------------------------------------------------------------ #
    # A  Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_query_audit_events_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403.

        xUnit: QueryAsync_WithMissingTenantId_Returns401Unauthorized
        Backend guard: TenantId == Guid.Empty  Results.Problem(401)
        """
        response = anonymous_client.get(
            EventTestData.ENDPOINT_AUDIT_QUERY,
            params=EventTestData.get_default_query_params(),
        )
        assert response.status_code in (
            EventTestData.STATUS_UNAUTHORIZED,
            EventTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )

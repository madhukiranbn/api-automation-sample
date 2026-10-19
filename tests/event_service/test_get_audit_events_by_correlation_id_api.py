"""
Test cases for GET Audit Events By Correlation ID API.

GET /api/audit/correlation/{correlationId}

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Response: Array of AuditEventResponse
  [ { tenantId, id, eventName, eventDescription, userId, userName,
      workstationId?, workstationName?, correlationId, data, createdDate }, ... ]

TenantId is resolved from the JWT claim.
Returns an empty array for non-existing correlation IDs (not 404).

Backend guard logic (AuditEndpoints.cs):
  1. TenantId == Guid.Empty     401 Problem
  2. correlationId == Guid.Empty   400 Bad Request
  3. Returns array (may be empty)

Developer xUnit scenarios (AuditEndpointsTests.cs):
  H: GetByCorrelationIdAsync_WithValidCorrelationId_ReturnsOkWithEvents   COVERED
  A: GetByCorrelationIdAsync_WithMissingTenantId_Returns401Unauthorized   COVERED
  V: GetByCorrelationIdAsync_WithEmptyCorrelationId_ReturnsBadRequest     COVERED
  B: GetByCorrelationIdAsync_WithNoResults_ReturnsOkEmpty                 COVERED
  A: GetByCorrelationIdAsync_WithEmptyCorrelationIdAndEmptyTenant_ReturnsTenantCheckFirst   COVERED
"""

import uuid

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


@pytest.fixture(scope="function")
def existing_correlation_id(core_client: APIClient) -> str:
    """
    Retrieve an existing correlationId from the audit query endpoint.

    Uses GET /api/audit with PageSize=1 to find the first available event.
    Skips if the tenant has no audit events.
    """
    response = core_client.get(
        EventTestData.ENDPOINT_AUDIT_QUERY,
        params={"PageNumber": 1, "PageSize": 1},
    )
    assert response.status_code == EventTestData.STATUS_OK, (
        f"Setup: GET /api/audit failed with {response.status_code}"
    )
    json_data = response.json()
    items = json_data.get("items", [])
    if not items:
        pytest.skip(
            "No audit events found for this tenant   "
            "cannot test GET /api/audit/correlation/{id} happy path"
        )
    return items[0]["correlationId"]


@pytest.mark.endpoint("GET /api/audit/correlation/{correlationId}")
@pytest.mark.service("EventService")
class TestGetAuditEventsByCorrelationIdAPI:
    """Tests for GET /api/audit/correlation/{correlationId}.

    Happy-path tests use a correlationId retrieved dynamically from the query endpoint.
    Negative tests use random/invalid GUIDs.
    """

    # ------------------------------------------------------------------ #
    # H   Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_audit_events_by_correlation_id_returns_200(
        self,
        core_client: APIClient,
        existing_correlation_id: str,
        performance_threshold_standard,
    ):
        """H: GET /api/audit/correlation/{id} with a valid correlationId returns 200."""
        endpoint = EventTestData.get_audit_by_correlation_id_endpoint(
            existing_correlation_id
        )
        response = core_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), "Response must be a JSON array"

    # ------------------------------------------------------------------ #
    # S   Schema / contract validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_audit_events_by_correlation_id_items_have_required_fields(
        self,
        core_client: APIClient,
        existing_correlation_id: str,
    ):
        """S: Each AuditEventResponse item contains all required fields."""
        endpoint = EventTestData.get_audit_by_correlation_id_endpoint(
            existing_correlation_id
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        items = ResponseValidator.validate_json_response(response)

        if len(items) == 0:
            pytest.skip("No events for this correlationId   cannot validate fields")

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
    def test_get_audit_events_by_correlation_id_all_share_correlation_id(
        self,
        core_client: APIClient,
        existing_correlation_id: str,
    ):
        """S: All returned events share the requested correlationId."""
        endpoint = EventTestData.get_audit_by_correlation_id_endpoint(
            existing_correlation_id
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        items = ResponseValidator.validate_json_response(response)

        if len(items) == 0:
            pytest.skip("No events returned   cannot verify correlationId consistency")

        for item in items:
            assert item["correlationId"].lower() == existing_correlation_id.lower(), (
                f"Event correlationId '{item['correlationId']}' does not match "
                f"requested '{existing_correlation_id}'"
            )

    # ------------------------------------------------------------------ #
    # B   Boundary
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_audit_events_by_correlation_id_non_existing_returns_empty_array(
        self, core_client: APIClient
    ):
        """B: Non-existing correlationId returns 200 with an empty array.

        xUnit: GetByCorrelationIdAsync_WithNoResults_ReturnsOkEmpty
        The API does NOT return 404 for missing correlationIds   it returns 200 [].
        """
        random_correlation_id = str(uuid.uuid4())
        endpoint = EventTestData.get_audit_by_correlation_id_endpoint(
            random_correlation_id
        )
        response = core_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), "Response must be a list"
        assert len(json_data) == 0, (
            f"Expected empty array for non-existing correlationId, "
            f"got {len(json_data)} items"
        )

    # ------------------------------------------------------------------ #
    # V   Validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_audit_events_by_correlation_id_empty_guid_returns_400(
        self, core_client: APIClient
    ):
        """V: Empty GUID returns 400 Bad Request.

        xUnit: GetByCorrelationIdAsync_WithEmptyCorrelationId_ReturnsBadRequest
        Backend guard: correlationId == Guid.Empty   Results.BadRequest
        """
        endpoint = EventTestData.get_audit_by_correlation_id_endpoint(
            EventTestData.NULL_GUID
        )
        response = core_client.get(endpoint)

        assert response.status_code == EventTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for empty GUID, got {response.status_code}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_audit_events_by_correlation_id_invalid_format_returns_400(
        self, core_client: APIClient
    ):
        """V: Non-UUID string returns 400 (route constraint)."""
        endpoint = EventTestData.get_audit_by_correlation_id_endpoint(
            EventTestData.INVALID_GUID_FORMAT
        )
        response = core_client.get(endpoint)

        assert response.status_code in (
            EventTestData.STATUS_BAD_REQUEST,
            EventTestData.STATUS_NOT_FOUND,
        ), (
            f"Expected 400 or 404 for invalid GUID format, got {response.status_code}"
        )

    # ------------------------------------------------------------------ #
    # A   Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_audit_events_by_correlation_id_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403.

        xUnit: GetByCorrelationIdAsync_WithMissingTenantId_Returns401Unauthorized
        Backend guard: TenantId == Guid.Empty   Results.Problem(401)
        """
        random_id = str(uuid.uuid4())
        endpoint = EventTestData.get_audit_by_correlation_id_endpoint(random_id)
        response = anonymous_client.get(endpoint)

        assert response.status_code in (
            EventTestData.STATUS_UNAUTHORIZED,
            EventTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )

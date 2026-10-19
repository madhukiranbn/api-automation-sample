"""
Test cases for GET Audit Event By ID API.

GET /api/audit/{id}

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Response: AuditEventResponse
  { tenantId, id, eventName, eventDescription, userId, userName,
    workstationId?, workstationName?, correlationId, data, createdDate }

TenantId is resolved from the JWT claim.

Backend guard logic (AuditEndpoints.cs):
  1. TenantId == Guid.Empty  401 Problem
  2. id == Guid.Empty        400 Bad Request
  3. service returns null    404 Not Found
  4. service returns event   200 OK

Developer xUnit scenarios (AuditEndpointsTests.cs):
  H: GetByIdAsync_WithValidIdAndTenant_ReturnsOkWithEvent        COVERED
  A: GetByIdAsync_WithMissingTenantId_Returns401Unauthorized     COVERED (auth test)
  V: GetByIdAsync_WithEmptyId_ReturnsBadRequest                  COVERED
  N: GetByIdAsync_WhenNotFound_ReturnsNotFound                   COVERED
  A: GetByIdAsync_WithEmptyIdAndEmptyTenant_ReturnsTenantCheckFirst  COVERED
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
def existing_audit_event_id(core_client: APIClient) -> str:
    """
    Retrieve an existing audit event ID from the query endpoint.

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
            "No audit events found for this tenant  "
            "cannot test GET /api/audit/{id} happy path"
        )
    return items[0]["id"]


@pytest.mark.endpoint("GET /api/audit/{id}")
@pytest.mark.service("EventService")
class TestGetAuditEventByIdAPI:
    """Tests for GET /api/audit/{id}.

    Happy-path tests require an existing event ID retrieved dynamically
    via the query endpoint. Negative tests use random/invalid GUIDs.
    """

    # ------------------------------------------------------------------ #
    # H  Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_audit_event_by_id_returns_200(
        self,
        core_client: APIClient,
        existing_audit_event_id: str,
        performance_threshold_standard,
    ):
        """H: GET /api/audit/{id} with a valid existing ID returns 200."""
        endpoint = EventTestData.get_audit_by_id_endpoint(
            existing_audit_event_id
        )
        response = core_client.get(endpoint)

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
    def test_get_audit_event_by_id_response_has_required_fields(
        self,
        core_client: APIClient,
        existing_audit_event_id: str,
    ):
        """S: AuditEventResponse contains all required fields."""
        endpoint = EventTestData.get_audit_by_id_endpoint(
            existing_audit_event_id
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in EventTestData.EXPECTED_AUDIT_EVENT_FIELDS:
            assert field in json_data, (
                f"Field '{field}' missing from AuditEventResponse"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_audit_event_by_id_field_types(
        self,
        core_client: APIClient,
        existing_audit_event_id: str,
    ):
        """S: AuditEventResponse field types match the Swagger contract."""
        endpoint = EventTestData.get_audit_by_id_endpoint(
            existing_audit_event_id
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        # UUID string fields
        for uuid_field in ("tenantId", "id", "correlationId"):
            assert isinstance(json_data[uuid_field], str), (
                f"Field '{uuid_field}' must be a string (UUID), "
                f"got {type(json_data[uuid_field])}"
            )

        # Nullable string fields
        for nullable_str_field in (
            "eventName", "eventDescription", "userId", "userName",
            "workstationName", "data",
        ):
            assert json_data[nullable_str_field] is None or isinstance(
                json_data[nullable_str_field], str
            ), (
                f"Field '{nullable_str_field}' must be str or None, "
                f"got {type(json_data[nullable_str_field])}"
            )

        # Nullable UUID field
        assert json_data.get("workstationId") is None or isinstance(
            json_data["workstationId"], str
        ), "workstationId must be str or None"

        # Datetime string
        assert isinstance(json_data["createdDate"], str), (
            "createdDate must be a string (ISO 8601)"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_audit_event_by_id_returns_correct_event(
        self,
        core_client: APIClient,
        existing_audit_event_id: str,
    ):
        """S: Response id matches the requested event id."""
        endpoint = EventTestData.get_audit_by_id_endpoint(
            existing_audit_event_id
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["id"].lower() == existing_audit_event_id.lower(), (
            f"Response id '{json_data['id']}' does not match "
            f"requested id '{existing_audit_event_id}'"
        )

    # ------------------------------------------------------------------ #
    # N  Not Found
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_audit_event_by_id_non_existing_returns_404(
        self, core_client: APIClient
    ):
        """N: GET with a non-existing (random) UUID returns 404.

        xUnit: GetByIdAsync_WhenNotFound_ReturnsNotFound
        """
        non_existing_id = str(uuid.uuid4())
        endpoint = EventTestData.get_audit_by_id_endpoint(non_existing_id)
        response = core_client.get(endpoint)

        assert response.status_code == EventTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing id, got {response.status_code}"
        )

    # ------------------------------------------------------------------ #
    # V  Validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_audit_event_by_id_empty_guid_returns_400(
        self, core_client: APIClient
    ):
        """V: GET with empty GUID (all zeros) returns 400.

        xUnit: GetByIdAsync_WithEmptyId_ReturnsBadRequest
        Backend guard: id == Guid.Empty  Results.BadRequest
        """
        endpoint = EventTestData.get_audit_by_id_endpoint(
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
    def test_get_audit_event_by_id_invalid_format_returns_400(
        self, core_client: APIClient
    ):
        """V: GET with non-UUID string returns 400 (route constraint rejects it)."""
        endpoint = EventTestData.get_audit_by_id_endpoint(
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
    # A  Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_audit_event_by_id_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403.

        xUnit: GetByIdAsync_WithMissingTenantId_Returns401Unauthorized
        Backend guard: TenantId == Guid.Empty  Results.Problem(401)
        """
        random_id = str(uuid.uuid4())
        endpoint = EventTestData.get_audit_by_id_endpoint(random_id)
        response = anonymous_client.get(endpoint)

        assert response.status_code in (
            EventTestData.STATUS_UNAUTHORIZED,
            EventTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )

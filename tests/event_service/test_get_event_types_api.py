"""
Test cases for GET Event Types API.

GET /api/audit/event-types

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Response: Array of EventTypeDto
  [ { id: int, name: str, description: str, isActive: bool }, ... ]

No tenant scoping  returns the global event type catalog.

Developer xUnit scenarios (AuditEndpointsTests.cs):
  H: GetAllEventTypesAsync_ReturnsOkWithEventTypes           COVERED
  B: GetAllEventTypesAsync_WithEmptyList_ReturnsOkEmpty       COVERED (graceful empty)
  S: GetAllEventTypesAsync_WithSingleItem_ReturnsOk           COVERED (field/type assertions)
"""

import pytest
from services.auth_service import AuthService

from config.settings import config
from services.api_client import APIClient
from services.core_service_auth import CoreServiceAuthService
from test_data.event_service.event_test_data import EventTestData
from utils.validators import ResponseValidator


from services.auth_service import AuthService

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
    """Create unauthenticated Core Service API client (no Bearer token)."""
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()


@pytest.mark.endpoint("GET /api/audit/event-types")
@pytest.mark.service("EventService")
class TestGetEventTypesAPI:
    """Tests for GET /api/audit/event-types.

    Returns the global event type catalog (seeded data).
    No tenant scoping, no mutation, no cleanup required.
    """

    @staticmethod
    def _get_event_types(client: APIClient) -> list:
        """Call GET /api/audit/event-types and return the response array."""
        response = client.get(EventTestData.ENDPOINT_EVENT_TYPES)
        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        # Response is a bare array (not wrapped in ApiResponse envelope)
        assert isinstance(json_data, list), (
            f"Expected response to be a list, got {type(json_data)}"
        )
        return json_data

    # ------------------------------------------------------------------ #
    # H  Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: GET /api/audit/event-types returns 200 and a non-empty array."""
        response = core_client.get(EventTestData.ENDPOINT_EVENT_TYPES)

        ResponseValidator.validate_status_code(
            response, EventTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), (
            "Response must be a JSON array"
        )
        assert len(json_data) > 0, (
            "Event types catalog must contain at least one entry"
        )

    # ------------------------------------------------------------------ #
    # S  Schema / contract validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_items_have_required_fields(
        self, core_client: APIClient
    ):
        """S: Every EventTypeDto item contains all required fields."""
        items = self._get_event_types(core_client)
        assert len(items) > 0, "Catalog must not be empty"

        for item in items:
            for field in EventTestData.EXPECTED_EVENT_TYPE_FIELDS:
                assert field in item, (
                    f"Field '{field}' missing from EventTypeDto: {item}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_id_is_integer(
        self, core_client: APIClient
    ):
        """S: EventTypeDto.id is an integer (not UUID)."""
        items = self._get_event_types(core_client)
        for item in items:
            assert isinstance(item["id"], int), (
                f"Expected id to be int, got {type(item['id'])}: {item}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_name_is_non_empty_string(
        self, core_client: APIClient
    ):
        """S: EventTypeDto.name is a non-empty string."""
        items = self._get_event_types(core_client)
        for item in items:
            assert isinstance(item["name"], str), (
                f"Expected name to be str, got {type(item['name'])}: {item}"
            )
            assert len(item["name"].strip()) > 0, (
                f"EventTypeDto.name must not be blank: {item}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_description_is_string(
        self, core_client: APIClient
    ):
        """S: EventTypeDto.description is a string."""
        items = self._get_event_types(core_client)
        for item in items:
            assert isinstance(item["description"], str), (
                f"Expected description to be str, got {type(item['description'])}: {item}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_is_active_is_boolean(
        self, core_client: APIClient
    ):
        """S: EventTypeDto.isActive is a boolean."""
        items = self._get_event_types(core_client)
        for item in items:
            assert isinstance(item["isActive"], bool), (
                f"Expected isActive to be bool, got {type(item['isActive'])}: {item}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_ids_are_unique(
        self, core_client: APIClient
    ):
        """S: All EventTypeDto.id values are unique in the catalog."""
        items = self._get_event_types(core_client)
        ids = [item["id"] for item in items]
        assert len(ids) == len(set(ids)), (
            f"Duplicate event type IDs found: {ids}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_event_types_names_are_unique(
        self, core_client: APIClient
    ):
        """S: All EventTypeDto.name values are unique (UNIQUE constraint in DB)."""
        items = self._get_event_types(core_client)
        names = [item["name"] for item in items]
        assert len(names) == len(set(names)), (
            f"Duplicate event type names found: {names}"
        )

    # ------------------------------------------------------------------ #
    # A  Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_event_types_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        response = anonymous_client.get(EventTestData.ENDPOINT_EVENT_TYPES)
        assert response.status_code in (
            EventTestData.STATUS_UNAUTHORIZED,
            EventTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )

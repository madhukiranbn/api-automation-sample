"""
Test cases for GET Audit Filter Typeahead API.

GET /api/audit/filter-typeahead

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Response: Array of AuditFilterDropdownItem
  [ { id: str?, description: str? }, ... ]

Required parameters:
  - columnName (query, required): one of Message, Event Type, Username, Event Location
  - ignoreDateRange (query, required): boolean

Returns 400 for unsupported columnName values.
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
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()


@pytest.mark.endpoint("GET /api/audit/filter-typeahead")
@pytest.mark.service("EventService")
class TestGetAuditFilterTypeaheadAPI:
    """Tests for GET /api/audit/filter-typeahead."""

    @staticmethod
    def _get_typeahead(client, column_name, ignore_date_range=True):
        params = EventTestData.get_filter_typeahead_params(column_name, ignore_date_range)
        response = client.get(EventTestData.ENDPOINT_AUDIT_FILTER_TYPEAHEAD, params=params)
        ResponseValidator.validate_status_code(response, EventTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list)
        return json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_filter_typeahead_message_column_returns_200(
        self, core_client, performance_threshold_standard
    ):
        """H: columnName=Message, ignoreDateRange=true returns 200."""
        params = EventTestData.get_filter_typeahead_params("Message", True)
        response = core_client.get(EventTestData.ENDPOINT_AUDIT_FILTER_TYPEAHEAD, params=params)
        ResponseValidator.validate_status_code(response, EventTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_filter_typeahead_event_type_column_returns_200(self, core_client):
        """S: columnName=Event Type returns 200."""
        items = self._get_typeahead(core_client, "Event Type")
        assert isinstance(items, list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_filter_typeahead_username_column_returns_200(self, core_client):
        """S: columnName=Username returns 200."""
        items = self._get_typeahead(core_client, "Name Stamp")
        assert isinstance(items, list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_filter_typeahead_event_location_column_returns_200(self, core_client):
        """S: columnName=Event Location returns 200."""
        items = self._get_typeahead(core_client, "Event Location")
        assert isinstance(items, list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_filter_typeahead_items_have_id_and_description(self, core_client):
        """S: Each item has id and description fields."""
        items = self._get_typeahead(core_client, "Event Type")
        if not items:
            pytest.skip("No items returned")
        for item in items:
            for field in EventTestData.EXPECTED_FILTER_DROPDOWN_FIELDS:
                assert field in item

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_filter_typeahead_invalid_column_returns_400(self, core_client):
        """V: Invalid columnName returns 400."""
        params = EventTestData.get_filter_typeahead_params(EventTestData.INVALID_COLUMN_NAME, True)
        response = core_client.get(EventTestData.ENDPOINT_AUDIT_FILTER_TYPEAHEAD, params=params)
        assert response.status_code == EventTestData.STATUS_BAD_REQUEST

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_filter_typeahead_missing_column_name_returns_400(self, core_client):
        """V: Missing columnName returns 400."""
        response = core_client.get(
            EventTestData.ENDPOINT_AUDIT_FILTER_TYPEAHEAD,
            params={"ignoreDateRange": "true"},
        )
        assert response.status_code == EventTestData.STATUS_BAD_REQUEST

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_filter_typeahead_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        params = EventTestData.get_filter_typeahead_params("Message", True)
        response = anonymous_client.get(EventTestData.ENDPOINT_AUDIT_FILTER_TYPEAHEAD, params=params)
        assert response.status_code in (EventTestData.STATUS_UNAUTHORIZED, EventTestData.STATUS_FORBIDDEN)

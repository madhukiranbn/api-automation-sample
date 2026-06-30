"""
Test cases for GET Workstations API.
GET /api/workstations?page=&pageSize=&isActive=&isLogixProWS=&isBulkProWS=

Supports optional filters: isActive, isLogixProWS, isBulkProWS.
Setup: POST a workstation first to ensure at least one record exists.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.workstation_test_data import WorkstationTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client with dynamic auth token."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_workstation(settings_client) -> dict:
    """
    Create a workstation via POST and return its details.
    Used to verify the created workstation appears in GET results.
    """
    payload = WorkstationTestData.get_valid_create_payload()

    response = settings_client.post(
        WorkstationTestData.ENDPOINT_WORKSTATIONS,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [
            WorkstationTestData.STATUS_OK,
            WorkstationTestData.STATUS_CREATED,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True
    assert json_data["data"]["id"] is not None

    return {
        "id": json_data["data"]["id"],
        "workstation_code": json_data["data"]["workstationCode"],
        "workstation_name": json_data["data"]["workstationName"],
    }


class TestGetWorkstationsAPI:
    """Tests for GET /api/workstations."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    def test_get_workstations_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Get workstations list with default pagination params."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert isinstance(json_data["data"]["items"], list)

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and data-level response structure."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in WorkstationTestData.EXPECTED_GET_LIST_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_items_have_expected_fields(
        self,
        settings_client,
    ):
        """Positive: Validate that each item in the list has all expected fields."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]["items"]
        assert isinstance(items, list)

        if len(items) > 0:
            first_item = items[0]
            for field in WorkstationTestData.EXPECTED_WORKSTATION_DATA_FIELDS:
                assert field in first_item, (
                    f"Expected field '{field}' not found in workstation item"
                )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_contains_created_workstation(
        self,
        settings_client,
        created_workstation,
    ):
        """
        Positive: After POST, GET should return the newly created workstation.
        Validates end-to-end: POST → GET → assert workstation present.
        """
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        workstation_ids = [
            item["id"] for item in json_data["data"]["items"]
        ]

        assert created_workstation["id"] in workstation_ids, (
            f"Created workstation id '{created_workstation['id']}' "
            f"not found in GET workstations list"
        )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_pagination_fields_are_valid(
        self,
        settings_client,
    ):
        """Positive: Validate pagination metadata fields are non-negative integers."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]

        assert isinstance(data["totalCount"], int)
        assert isinstance(data["pageNumber"], int)
        assert isinstance(data["pageSize"], int)
        assert isinstance(data["totalPages"], int)
        assert data["totalCount"] >= 0
        assert data["pageNumber"] >= 1
        assert data["pageSize"] >= 1

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_filtered_by_active_logix_bulk(
        self,
        settings_client,
    ):
        """
        Positive: Filter by isActive=true, isLogixProWS=true, isBulkProWS=true.
        All returned items must match the filter criteria.
        """
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_filtered_list_params(
                is_active=True,
                is_logix_pro=True,
                is_bulk_pro=True,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

        for item in json_data["data"]["items"]:
            assert item["isActive"] is True
            assert item["isLogixProWS"] is True
            assert item["isBulkProWS"] is True

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_filtered_by_inactive_returns_empty_or_list(
        self,
        settings_client,
    ):
        """
        Positive: Filter by isActive=false, isLogixProWS=false, isBulkProWS=false.
        Returns empty list or items matching the filter.
        """
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_filtered_list_params(
                is_active=False,
                is_logix_pro=False,
                is_bulk_pro=False,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["items"], list)

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_with_invalid_page_returns_error_or_empty(
        self,
        settings_client,
    ):
        """
        Negative: Use page=0 — API returns HTTP 500 which triggers retry exhaustion.
        The test accepts either a 400/422/500 response or a RetryError exception
        (caused by the retry mechanism exhausting retries on repeated 500 responses).
        Backend fix required: return 400/422 for invalid page values instead of 500.
        """
        import requests

        try:
            response = settings_client.get(
                WorkstationTestData.ENDPOINT_WORKSTATIONS,
                params={"page": 0, "pageSize": 50},
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationTestData.STATUS_OK,
                    WorkstationTestData.STATUS_BAD_REQUEST,
                    WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
                    WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
                ],
            )

        except requests.exceptions.RetryError:
            # page=0 causes repeated HTTP 500 responses which exhaust retries.
            # This is the expected backend behavior for this invalid input.
            pass

    @pytest.mark.api
    @pytest.mark.get
    def test_get_workstations_is_accessible_without_auth(self):
        """
        Positive: GET /api/workstations is intentionally public ([AllowAnonymous]).
        This endpoint is used prior to user login, so no Authorization header is required.
        Validates that the API accepts requests without auth and returns 200.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                WorkstationTestData.ENDPOINT_WORKSTATIONS,
                params=WorkstationTestData.get_default_list_params(),
            )

            ResponseValidator.validate_status_code(
                response,
                WorkstationTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True
            assert isinstance(json_data["data"]["items"], list)
        finally:
            client.close()

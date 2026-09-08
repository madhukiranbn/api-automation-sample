"""
Test cases for GET BulkPro Application by ID API.

GET /settings/applications/{id}

Base URL: config.base_url_bulkpro_qa
  (https://bulkpro-frontend-qa.azurewebsites.net/settings-api)

Swagger reference: GET /api/settings/applications/{id}
  (ApplicationMaster controller — accessed via BulkPro proxy)

Route verification:
  - The existing GET list (test_get_bulkpro_app_api.py) uses
    config.base_url_bulkpro_qa + /settings/applications
  - The existing PUT (test_put_bulkpro_app_api.py) uses
    config.base_url_bulkpro_qa + /settings/applications/{id}
  - The application id is an integer (confirmed from list response data types)
  - Auth: Bearer token via AuthService(config.base_url_frontend_qa)

Test flow:
  1. Call GET /settings/applications to retrieve the list.
  2. Assert the list request succeeds.
  3. Extract the integer id of the first application entry.
  4. Call GET /settings/applications/{id}.
  5. Assert the response succeeds and the returned id matches.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_test_data import BulkProTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> APIClient:
    """Create authenticated BulkPro Settings API client."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def first_app_id(bulkpro_client) -> int:
    """
    Retrieve the integer ID of the first application from the list endpoint.

    Calls GET /settings/applications?isBulkProApp=true, asserts the list
    is non-empty, and returns the id of the first entry.
    """
    response = bulkpro_client.get(
        BulkProTestData.ENDPOINT_BULKPRO_APP,
        params=BulkProTestData.BULKPRO_APP_QUERY_PARAMS,
    )

    ResponseValidator.validate_status_code(
        response,
        BulkProTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert isinstance(json_data["data"], list), "Applications list must be a list"
    assert len(json_data["data"]) > 0, "Applications list must contain at least one entry"

    return json_data["data"][0]["id"]


@pytest.mark.api
@pytest.mark.get
@pytest.mark.endpoint("GET /settings/applications/{id}")
@pytest.mark.service("BulkPro")
class TestGetBulkProAppByIdAPI:
    """Tests for GET /settings/applications/{id}."""

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_by_id_returns_200(
        self,
        bulkpro_client,
        first_app_id,
        performance_threshold_standard,
    ):
        """Smoke: GET application by integer ID returns 200 with success response."""
        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_id)

        response = bulkpro_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["errorCode"] is None

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_by_id_response_structure(
        self,
        bulkpro_client,
        first_app_id,
    ):
        """Positive: Response envelope contains all expected top-level fields."""
        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_id)

        response = bulkpro_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkProTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_by_id_data_contains_expected_fields(
        self,
        bulkpro_client,
        first_app_id,
    ):
        """Positive: Response data object contains all expected application fields."""
        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_id)

        response = bulkpro_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]

        assert isinstance(data, dict), "data must be a dict (single application object)"

        for field in BulkProTestData.EXPECTED_APP_ITEM_FIELDS:
            assert field in data, f"Missing application field: {field}"

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_by_id_returns_correct_id(
        self,
        bulkpro_client,
        first_app_id,
    ):
        """Positive: Returned application id matches the requested id."""
        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_id)

        response = bulkpro_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        returned_id = json_data["data"]["id"]

        assert returned_id == first_app_id, (
            f"Returned id {returned_id} does not match requested id {first_app_id}"
        )

    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_bulkpro_app_by_id_with_non_existing_id_returns_error(
        self,
        bulkpro_client,
    ):
        """Negative: Non-existing integer ID returns documented error response."""
        # Use a very large integer that is guaranteed not to exist
        non_existing_id = 999999999

        endpoint = BulkProTestData.get_bulkpro_app_endpoint(non_existing_id)

        response = bulkpro_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.EXPECTED_DELETE_ERROR_STATUS_CODES,
        )

    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulkpro_app_by_id_without_auth_returns_401(self):
        """Security: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        # Use a non-existing ID so no real data is exposed
        non_existing_id = 999999999
        endpoint = BulkProTestData.get_bulkpro_app_endpoint(non_existing_id)

        try:
            response = client.get(endpoint)

            ResponseValidator.validate_status_code(
                response,
                BulkProTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()

"""
Test cases for GET BulkPro Config Params API.
GET /api/settings/bulkpro/config/params

Base URL: config.base_url_bulkpro_frontend_qa
  (https://bulkpro-frontend-qa.azurewebsites.net/settings-api)

Full URL resolved:
  https://bulkpro-frontend-qa.azurewebsites.net/settings-api/settings/bulkpro/config/params

Replaces legacy PARAMLIST operation.

Response shape (expected):
  {
    "success": true,
    "data": [
      {
        "paramName":  "string",
        "paramDescr": "string",
        "paramValue": "string",
        "appName":    "string"
      }
    ],
    "message":   "string",
    "errorCode": null
  }

Key behaviours:
  - Returns 200 with a list of param entries on success.
  - Returns 401/403 when the request is unauthenticated.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_test_data import BulkProTestData
from utils.validators import ResponseValidator


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="function")
def bulkpro_client() -> APIClient:
    """
    Authenticated Settings Service API client.
    ROUTE_MIGRATION: /api/settings/params is on base_url_settings_qa
    (not base_url_bulkpro_qa which was the legacy proxy route).
    """
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


# --------------------------------------------------------------------------- #
# Test class
# --------------------------------------------------------------------------- #


class TestGetBulkProParamsAPI:
    """Tests for GET /api/settings/bulkpro/config/params."""

    # ----------------------------------------------------------------------- #
    # Positive — happy path
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_params_returns_200(
        self,
        bulkpro_client,
        performance_threshold_standard,
    ):
        """
        Positive / Smoke: GET BulkPro config params returns 200 with
        success=true and a non-null data field.
        """
        response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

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

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_params_top_level_response_structure(
        self,
        bulkpro_client,
    ):
        """
        Positive: Validate that all expected top-level envelope fields are
        present in the response: success, data, message, errorCode.
        """
        response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkProTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' missing from response"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_params_data_is_list(
        self,
        bulkpro_client,
    ):
        """
        Positive: The data field must be a list of param entries
        (may be empty if no params are configured).
        """
        response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"], list), (
            "Expected data to be a list of BulkPro param entries"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_params_items_have_expected_fields(
        self,
        bulkpro_client,
    ):
        """
        Positive: Each param entry must contain all expected fields:
        paramName, paramDescr, paramValue, appName.
        """
        response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]
        assert isinstance(items, list)

        if len(items) > 0:
            first_item = items[0]
            for field in BulkProTestData.EXPECTED_PARAM_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected field '{field}' not found in param item"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_params_items_data_types(
        self,
        bulkpro_client,
    ):
        """
        Positive: Validate data types of key fields on each param entry.
          - paramName  → str
          - paramDescr → str
          - paramValue → str
          - appName    → str
        """
        response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]

        for item in items:
            assert isinstance(item["paramName"], str), (
                f"paramName should be a string, got {type(item['paramName'])}"
            )
            # CONTRACT_CLARIFICATION: new route uses paramDescription (not paramDescr)
            assert isinstance(item["paramDescription"], (str, type(None))), (
                f"paramDescription should be str or None, got {type(item['paramDescription'])}"
            )
            assert isinstance(item["paramValue"], str), (
                f"paramValue should be a string, got {type(item['paramValue'])}"
            )
            assert isinstance(item["appName"], str), (
                f"appName should be a string, got {type(item['appName'])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_bulkpro_params_all_items_have_non_empty_param_name(
        self,
        bulkpro_client,
    ):
        """
        Positive: Each param entry must have a non-empty paramName string.
        paramName is the primary identifier used in PUT endpoint.
        """
        response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]

        for item in items:
            assert item.get("paramName"), (
                f"paramName must not be empty or null, got: {item.get('paramName')!r}"
            )

    # ----------------------------------------------------------------------- #
    # Negative / Resilience
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_bulkpro_params_with_unexpected_query_param_still_returns_200(
        self,
        bulkpro_client,
    ):
        """
        Negative / Resilience: Passing an unrecognised query param should not
        break the endpoint — expects 200 (params silently ignored).
        """
        response = bulkpro_client.get(
            BulkProTestData.ENDPOINT_BULKPRO_PARAMS,
            params={"unknownParam": "someValue"},
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

    # ----------------------------------------------------------------------- #
    # Security
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulkpro_params_without_auth_returns_401(self):
        """
        Security: No Authorization header — expects 401 Unauthorized or
        403 Forbidden. The params endpoint must be protected.
        """
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

            ResponseValidator.validate_status_code(
                response,
                BulkProTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()

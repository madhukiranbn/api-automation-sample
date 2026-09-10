"""
Test suite for GET /api/settings/params/{paramName} API.

Swagger summary:
  "Retrieves a single tenant param (setting override) by name."
  "Looks up the param in the TenantSettingDefaultValue table for the
   current tenant. If no tenant override exists, returns HTTP 404 with
   error code PARAM_NOT_FOUND."

Base URL: config.base_url_settings_qa

Path Parameter:
  paramName  string (required) — the setting key to look up

Response (200 OK):
  {
    "success":   true,
    "data": {
      "id":               "uuid",
      "moduleId":         0,
      "paramName":        "string",
      "paramDescription": "string",
      "paramValue":       "string",
      "appName":          "string"
    },
    "message":   "string",
    "errorCode": "string"
  }

Response (404):
  success=false, errorCode=PARAM_NOT_FOUND

Setup:
  Each positive test creates a param via POST, captures the returned id
  for cleanup, then GETs by paramName to validate the response.
  The created_param_ids fixture deletes all created params on teardown.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_param_test_data import (
    BulkProParamTestData,
)
from utils.validators import ResponseValidator


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="function")
def settings_client():
    """Provide an authenticated Settings Service API client."""

    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_param_ids(settings_client):
    """Track and delete parameters created during a test.

    Stores data.id from the POST response and issues DELETE by ID on
    teardown — same pattern as the POST test suite.
    """

    param_ids = []

    yield param_ids

    for param_id in param_ids:
        try:
            endpoint = BulkProParamTestData.get_delete_param_endpoint(
                param_id,
            )
            settings_client.delete(endpoint)
        except Exception:
            continue


# --------------------------------------------------------------------------- #
# Test class
# --------------------------------------------------------------------------- #


@pytest.mark.api
@pytest.mark.get
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("GET /api/settings/params/{paramName}")
class TestGetBulkProParamByNameAPI:
    """Test cases for GET /api/settings/params/{paramName}."""

    @staticmethod
    def _create_param(settings_client):
        """Create a unique param via POST and return (param_name, param_id)."""

        param_name, payload = BulkProParamTestData.get_valid_post_data()

        endpoint = BulkProParamTestData.get_param_endpoint(param_name)

        response = settings_client.post(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_CREATED,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

        param_id = json_data["data"]["id"]

        assert param_id, "POST response did not return a param ID."

        return param_name, param_id

    @staticmethod
    def _get_param_by_name(settings_client, param_name):
        """GET /api/settings/params/{paramName} and return the response."""

        endpoint = BulkProParamTestData.get_param_endpoint(param_name)

        return settings_client.get(endpoint)

    # ----------------------------------------------------------------------- #
    # Smoke
    # ----------------------------------------------------------------------- #

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_param_by_name_returns_200(
        self,
        settings_client,
        created_param_ids,
    ):
        """Smoke: GET a param that was just created returns 200 and
        success=true.
        """

        param_name, param_id = self._create_param(settings_client)
        created_param_ids.append(param_id)

        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

    # ----------------------------------------------------------------------- #
    # Positive — response structure
    # ----------------------------------------------------------------------- #

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_param_by_name_response_envelope_structure(
        self,
        settings_client,
        created_param_ids,
    ):
        """Positive: Response envelope contains success, data, message,
        errorCode.
        """

        param_name, param_id = self._create_param(settings_client)
        created_param_ids.append(param_id)

        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        expected_fields = set(
            BulkProParamTestData.EXPECTED_TOP_LEVEL_FIELDS,
        )
        actual_fields = set(json_data.keys())

        assert expected_fields <= actual_fields, (
            "Response envelope is missing fields. "
            f"Expected {expected_fields}, received {actual_fields}."
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_param_by_name_data_contains_expected_fields(
        self,
        settings_client,
        created_param_ids,
    ):
        """Positive: data object contains all expected param fields:
        id, moduleId, paramName, paramDescription, paramValue, appName.
        """

        param_name, param_id = self._create_param(settings_client)
        created_param_ids.append(param_id)

        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"], dict), (
            f"Expected data to be a dict, got {type(json_data['data'])}"
        )

        expected_fields = set(
            BulkProParamTestData.EXPECTED_PARAM_FIELDS,
        )
        actual_fields = set(json_data["data"].keys())

        assert expected_fields <= actual_fields, (
            "data is missing expected fields. "
            f"Expected {expected_fields}, received {actual_fields}."
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_param_by_name_data_reflects_created_param(
        self,
        settings_client,
        created_param_ids,
    ):
        """Positive: data fields match the values used during POST creation."""

        param_name, payload = BulkProParamTestData.get_valid_post_data()
        post_endpoint = BulkProParamTestData.get_param_endpoint(param_name)

        post_response = settings_client.post(post_endpoint, json=payload)

        ResponseValidator.validate_status_code(
            post_response,
            BulkProParamTestData.STATUS_CREATED,
        )

        post_json = ResponseValidator.validate_json_response(post_response)
        created_param_ids.append(post_json["data"]["id"])

        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        assert data["paramName"] == param_name, (
            f"Expected paramName='{param_name}', got '{data['paramName']}'"
        )
        assert data["paramValue"] == payload["paramValue"], (
            f"Expected paramValue='{payload['paramValue']}', "
            f"got '{data['paramValue']}'"
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_param_by_name_data_types(
        self,
        settings_client,
        created_param_ids,
    ):
        """Positive: data fields have the expected types."""

        param_name, param_id = self._create_param(settings_client)
        created_param_ids.append(param_id)

        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        for field_name, expected_type in (
            BulkProParamTestData.EXPECTED_PARAM_TYPES.items()
        ):
            if field_name not in data:
                continue

            assert isinstance(data[field_name], expected_type), (
                f"Unexpected type for '{field_name}'. "
                f"Expected {expected_type}, "
                f"received {type(data[field_name])}."
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_param_by_name_error_code_is_null(
        self,
        settings_client,
        created_param_ids,
    ):
        """Positive: errorCode is null on a successful GET."""

        param_name, param_id = self._create_param(settings_client)
        created_param_ids.append(param_id)

        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["errorCode"] is None, (
            f"Expected errorCode=null, got {json_data['errorCode']!r}"
        )

    # ----------------------------------------------------------------------- #
    # Negative
    # ----------------------------------------------------------------------- #

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_param_by_name_non_existing_returns_404(
        self,
        settings_client,
    ):
        """Negative: GET with a non-existing paramName returns 404 and
        errorCode=PARAM_NOT_FOUND.
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )

        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == (
            BulkProParamTestData.ERROR_CODE_PARAM_NOT_FOUND
        ), (
            f"Expected errorCode='{BulkProParamTestData.ERROR_CODE_PARAM_NOT_FOUND}', "
            f"got '{json_data['errorCode']}'"
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_param_by_name_after_delete_returns_404(
        self,
        settings_client,
    ):
        """Negative: GET after the param has been deleted returns 404.
        Verifies the endpoint correctly reflects the deleted state.

        AUTOMATION_DEFECT fix: the POST response id and the persisted
        tenant-override id can differ. DELETE by id requires the persisted
        id returned by GET-by-name, not the POST response id.
        """

        param_name, _post_id = self._create_param(settings_client)

        # Capture the persisted id via GET-by-name (POST id may differ).
        get_response = self._get_param_by_name(settings_client, param_name)
        ResponseValidator.validate_status_code(
            get_response,
            BulkProParamTestData.STATUS_OK,
        )
        stored_id = ResponseValidator.validate_json_response(
            get_response
        )["data"]["id"]

        # Delete the created param using the persisted id
        delete_endpoint = BulkProParamTestData.get_delete_param_endpoint(
            stored_id,
        )
        settings_client.delete(delete_endpoint)

        # Now GET should return 404
        response = self._get_param_by_name(settings_client, param_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False

    # ----------------------------------------------------------------------- #
    # Security
    # ----------------------------------------------------------------------- #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_param_by_name_without_auth_returns_401(self):
        """Security: GET with no Authorization header — expects 401/403."""

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        try:
            param_name = (
                BulkProParamTestData.generate_non_existing_param_name()
            )

            response = self._get_param_by_name(
                unauthenticated_client,
                param_name,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            unauthenticated_client.close()

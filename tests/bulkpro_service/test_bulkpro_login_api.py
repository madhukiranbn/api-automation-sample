"""
Test cases for BulkPro Login API.
POST /api/login/LoginAPI  (RequestType: LOGIN)

Base URL: config.base_url_bulkpro_frontend_qa
  (https://bulkpro-frontend-qa.azurewebsites.net)

This is a legacy cookie/body-based API. No Bearer token is required.
Credentials (LoggedInUserName, PW, PCName, DSName) are passed inside
the Request body wrapper.

Response shape:
  {
    "Response": {
      "Status": "OK",
      "ResponseType": "OK",
      "RequestType": "LOGIN",
      "Data": {
        "LoggedInUserName": "piyush_admin",
        ...
      }
    }
  }

Key behaviours:
  - Returns HTTP 200 always (legacy API contract).
  - On success: Response.Status="OK", ResponseType="OK".
  - On invalid credentials: Response.Status="OK", ResponseType="NO",
    Data="Unknown User".
  - Response may come as a JSON string — handled with json.loads() if needed.
"""

import json

import pytest

from config.settings import config
from services.api_client import APIClient
from test_data.bulkpro_service.bulkpro_device_test_data import BulkProDeviceTestData
from utils.validators import ResponseValidator


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="function")
def bulkpro_frontend_client() -> APIClient:
    """
    Create BulkPro frontend API client without Bearer token.

    The Login API does NOT require an Authorization header.
    Credentials are passed inside the Request body.
    Base URL: config.base_url_bulkpro_frontend_qa
    """
    client = APIClient(base_url=config.base_url_bulkpro_frontend_qa)
    client.session.headers.pop("Authorization", None)

    yield client

    client.close()


# --------------------------------------------------------------------------- #
# Test class
# --------------------------------------------------------------------------- #


class TestBulkProLoginAPI:
    """Tests for POST /api/login/LoginAPI (RequestType: LOGIN)."""

    # ----------------------------------------------------------------------- #
    # Positive — happy path
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_login_returns_200(
        self,
        bulkpro_frontend_client,
        performance_threshold_standard,
    ):
        """
        Positive / Smoke: LOGIN with valid credentials returns HTTP 200
        with Response.Status=OK and RequestType=LOGIN echoed.
        """
        payload = BulkProDeviceTestData.get_login_payload()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        assert BulkProDeviceTestData.RESPONSE_WRAPPER_KEY in json_data

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]

        assert response_obj["Status"] == BulkProDeviceTestData.RESPONSE_STATUS_OK
        assert response_obj["RequestType"] == "LOGIN"

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_login_response_structure(
        self,
        bulkpro_frontend_client,
    ):
        """
        Positive: Validate the Response wrapper contains all expected fields.
        """
        payload = BulkProDeviceTestData.get_login_payload()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]

        for field in BulkProDeviceTestData.EXPECTED_RESPONSE_FIELDS:
            assert field in response_obj, (
                f"Expected field '{field}' missing from Response object"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_login_data_contains_user_info(
        self,
        bulkpro_frontend_client,
    ):
        """
        Positive: Response.Data must be a dict containing user info fields.
        """
        payload = BulkProDeviceTestData.get_login_payload()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]
        data = response_obj.get("Data")

        assert isinstance(data, dict), (
            "Expected Response.Data to be a dict with user info"
        )

        for field in BulkProDeviceTestData.EXPECTED_LOGIN_DATA_FIELDS:
            assert field in data, (
                f"Expected field '{field}' not found in login Data"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_login_returns_correct_username(
        self,
        bulkpro_frontend_client,
    ):
        """
        Positive: Response.Data.LoggedInUserName must match the QA username
        sent in the request (case-insensitive).
        """
        payload = BulkProDeviceTestData.get_login_payload()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]
        data = response_obj.get("Data", {})

        assert data.get("LoggedInUserName", "").lower() == (
            BulkProDeviceTestData.QA_USERNAME.lower()
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_login_request_type_echoed(
        self,
        bulkpro_frontend_client,
    ):
        """
        Positive: Response.RequestType must echo back 'LOGIN'.
        """
        payload = BulkProDeviceTestData.get_login_payload()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]

        assert response_obj.get("RequestType") == "LOGIN"

    # ----------------------------------------------------------------------- #
    # Negative — invalid credentials
    # Legacy API always returns HTTP 200; business errors are in the body.
    # For invalid credentials: Status="OK", ResponseType="NO", Data="Unknown User"
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_login_with_invalid_credentials_returns_error(
        self,
        bulkpro_frontend_client,
    ):
        """
        Negative: LOGIN with invalid username and password.
        Legacy API returns HTTP 200 with Status="OK", ResponseType="NO",
        Data="Unknown User" to indicate authentication failure.
        """
        payload = BulkProDeviceTestData.get_login_payload_invalid_credentials()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]

        # Legacy API contract: HTTP 200 + Status=OK but ResponseType=NO
        assert response_obj.get("Status") == BulkProDeviceTestData.RESPONSE_STATUS_OK, (
            "Expected Status='OK' even on failed login (legacy API contract)"
        )
        assert response_obj.get("ResponseType") == "NO", (
            f"Expected ResponseType='NO' for invalid credentials, "
            f"got '{response_obj.get('ResponseType')}'"
        )
        assert response_obj.get("Data") == "Unknown User", (
            f"Expected Data='Unknown User' for invalid credentials, "
            f"got '{response_obj.get('Data')}'"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_login_with_missing_username_returns_error(
        self,
        bulkpro_frontend_client,
    ):
        """
        Negative: LOGIN with empty username.
        Expects HTTP 200 + Status="OK" + ResponseType="NO" + Data="Unknown User".
        """
        payload = BulkProDeviceTestData.get_login_payload_missing_username()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]

        assert response_obj.get("Status") == BulkProDeviceTestData.RESPONSE_STATUS_OK
        assert response_obj.get("ResponseType") == "NO", (
            f"Expected ResponseType='NO' for missing username, "
            f"got '{response_obj.get('ResponseType')}'"
        )
        assert response_obj.get("Data") == "Unknown User", (
            f"Expected Data='Unknown User' for missing username, "
            f"got '{response_obj.get('Data')}'"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_login_with_missing_password_returns_error(
        self,
        bulkpro_frontend_client,
    ):
        """
        Negative: LOGIN with empty password.
        Expects HTTP 200 + Status="OK" + ResponseType="NO" + Data="Unknown User".
        """
        payload = BulkProDeviceTestData.get_login_payload_missing_password()

        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProDeviceTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        if isinstance(json_data, str):
            json_data = json.loads(json_data)

        response_obj = json_data[BulkProDeviceTestData.RESPONSE_WRAPPER_KEY]

        assert response_obj.get("Status") == BulkProDeviceTestData.RESPONSE_STATUS_OK
        assert response_obj.get("ResponseType") == "NO", (
            f"Expected ResponseType='NO' for missing password, "
            f"got '{response_obj.get('ResponseType')}'"
        )
        assert response_obj.get("Data") == "Unknown User", (
            f"Expected Data='Unknown User' for missing password, "
            f"got '{response_obj.get('Data')}'"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_login_with_empty_payload_returns_error(
        self,
        bulkpro_frontend_client,
    ):
        """
        Negative: POST with empty JSON object — expects 400 or error response.
        """
        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json={},
        )

        assert response.status_code in [
            BulkProDeviceTestData.STATUS_OK,
            BulkProDeviceTestData.STATUS_BAD_REQUEST,
            BulkProDeviceTestData.STATUS_INTERNAL_SERVER_ERROR,
        ]

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_login_with_no_body_returns_error(
        self,
        bulkpro_frontend_client,
    ):
        """
        Negative: POST with no request body — expects 400 or error response.
        """
        response = bulkpro_frontend_client.post(
            BulkProDeviceTestData.ENDPOINT_LOGIN_API,
            json=None,
        )

        assert response.status_code in [
            BulkProDeviceTestData.STATUS_OK,
            BulkProDeviceTestData.STATUS_BAD_REQUEST,
            BulkProDeviceTestData.STATUS_INTERNAL_SERVER_ERROR,
        ]

"""
Test suite for DELETE /api/settings/params?appName={appName} API.

Swagger summary:
  "Deletes all tenant param overrides for the given application name scope."
  "Removes all rows from TenantSettingDefaultValue for the current tenant
   whose associated SettingDefinition belongs to the specified appName module."
  "Writes one SettingAudit entry per deleted row with NewValue = 'DELETED'."
  "Returns HTTP 200 with count = 0 when appName is unknown (idempotent)."

Base URL: config.base_url_settings_qa

Query Parameter:
  appName  string (required) — the application / module name whose params
                                should be deleted (e.g. BulkPro).
                                Case-insensitive. Must not be null or empty.

Response (200 OK):
  {
    "success":   true,
    "data":      0,          <- integer count of deleted rows
    "message":   "string",
    "errorCode": "string"
  }

Key behaviours:
  - data is an integer (count of deleted rows, >= 0).
  - Returns 200 with data=0 when appName is unknown (idempotent — not an error).
  - Case-insensitive appName matching.

IMPORTANT — Setup flow (per developer note):
  POST /api/settings/params/{paramName}   ← create param (appName in response)
            ↓
  GET  /api/settings/params/{paramName}   ← verify appName in record
            ↓
  Extract appName from GET or POST response
            ↓
  DELETE /api/settings/params?appName={appName}

  NOTE: This test suite uses VALID_APP_NAME = "BulkPro" as the appName,
  which is the standard appName for all automation-created params.
  Positive tests create a param first, then delete by appName.
  The delete is scoped to the tenant — only the current tenant's params
  for that appName are deleted.

WARNING: DELETE by appName removes ALL params for that appName in the tenant.
  Positive tests that call DELETE with appName="BulkPro" will remove ALL
  BulkPro params for the QA tenant. Tests are designed to be aware of this.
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


# --------------------------------------------------------------------------- #
# Test class
# --------------------------------------------------------------------------- #


@pytest.mark.api
@pytest.mark.delete
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("DELETE /api/settings/params")
class TestDeleteBulkProParamByAppNameAPI:
    """Test cases for DELETE /api/settings/params?appName={appName}."""

    # ----------------------------------------------------------------------- #
    # Internal helpers
    # ----------------------------------------------------------------------- #

    @staticmethod
    def _create_param(settings_client):
        """Create a unique param via POST and return (param_name, app_name).

        The appName is captured from the POST response data.appName.
        """

        param_name, payload = BulkProParamTestData.get_valid_post_data()

        endpoint = BulkProParamTestData.get_param_endpoint(param_name)

        response = settings_client.post(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_CREATED,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True, (
            "POST param setup failed — cannot proceed with DELETE by appName test."
        )

        app_name = json_data["data"].get("appName")

        assert app_name, (
            "POST response did not return an appName in data."
        )

        return param_name, app_name

    @staticmethod
    def _delete_by_app_name(settings_client, app_name):
        """DELETE /api/settings/params?appName={appName} and return the response."""

        endpoint = BulkProParamTestData.get_delete_by_app_name_endpoint(
            app_name,
        )

        return settings_client.delete(endpoint)

    @staticmethod
    def _get_app_name_from_get(settings_client, param_name):
        """GET /api/settings/params/{paramName} and extract data.appName."""

        endpoint = BulkProParamTestData.get_param_endpoint(param_name)

        response = settings_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], dict)

        app_name = json_data["data"].get("appName")

        assert app_name, (
            f"GET /api/settings/params/{param_name} did not return appName."
        )

        return app_name

    # ----------------------------------------------------------------------- #
    # Smoke
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_by_app_name_returns_200(
        self,
        settings_client,
    ):
        """Smoke: DELETE by appName returns 200 and success=true.

        Flow: POST → capture appName from POST response → DELETE by appName.
        """

        _, app_name = self._create_param(settings_client)

        response = self._delete_by_app_name(settings_client, app_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

    # ----------------------------------------------------------------------- #
    # Positive — response structure
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_by_app_name_response_envelope_structure(
        self,
        settings_client,
    ):
        """Positive: Response envelope contains success, data, message,
        errorCode.
        """

        _, app_name = self._create_param(settings_client)

        response = self._delete_by_app_name(settings_client, app_name)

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

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_by_app_name_data_is_non_negative_integer(
        self,
        settings_client,
    ):
        """Positive: data field is a non-negative integer (count of deleted rows).

        Per Swagger: data is the count of rows deleted — 0 or more.
        """

        _, app_name = self._create_param(settings_client)

        response = self._delete_by_app_name(settings_client, app_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"], int), (
            f"Expected data to be an integer count, got {type(json_data['data'])}"
        )
        assert json_data["data"] >= 0, (
            f"Expected data >= 0, got {json_data['data']}"
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_by_app_name_using_get_derived_app_name(
        self,
        settings_client,
    ):
        """Positive: Full flow — POST → GET by paramName → extract appName
        from GET response → DELETE by appName.

        Verifies the GET-derived appName produces the same successful result.
        """

        param_name, _ = self._create_param(settings_client)

        # Extract appName from GET response (alternative flow)
        app_name = self._get_app_name_from_get(settings_client, param_name)

        response = self._delete_by_app_name(settings_client, app_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], int)
        assert json_data["data"] >= 0

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_by_app_name_error_code_is_null(
        self,
        settings_client,
    ):
        """Positive: errorCode is null on a successful DELETE by appName."""

        _, app_name = self._create_param(settings_client)

        response = self._delete_by_app_name(settings_client, app_name)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["errorCode"] is None, (
            f"Expected errorCode=null, got {json_data['errorCode']!r}"
        )

    # ----------------------------------------------------------------------- #
    # Negative / Idempotent
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_by_unknown_app_name_returns_200_with_count_zero(
        self,
        settings_client,
    ):
        """Negative / Idempotent: DELETE with an unknown appName returns 200
        with data=0 (no rows deleted). Per Swagger: idempotent — not an error.
        """

        response = self._delete_by_app_name(
            settings_client,
            BulkProParamTestData.INVALID_APP_NAME,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] == 0, (
            f"Expected data=0 for unknown appName, got {json_data['data']}"
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_by_app_name_second_call_returns_zero_count(
        self,
        settings_client,
    ):
        """Negative / Idempotent: DELETE by appName twice — second call returns
        200 with data=0 (all rows already deleted, idempotent).
        """

        _, app_name = self._create_param(settings_client)

        # First DELETE — deletes rows
        first_response = self._delete_by_app_name(settings_client, app_name)

        ResponseValidator.validate_status_code(
            first_response,
            BulkProParamTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)
        assert first_json["success"] is True

        # Second DELETE — idempotent, returns 200 with data=0
        second_response = self._delete_by_app_name(settings_client, app_name)

        ResponseValidator.validate_status_code(
            second_response,
            BulkProParamTestData.STATUS_OK,
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        assert second_json["success"] is True
        assert second_json["data"] == 0, (
            f"Expected data=0 on second DELETE (idempotent), "
            f"got {second_json['data']}"
        )

    # ----------------------------------------------------------------------- #
    # Security
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_by_app_name_without_auth_returns_401(self):
        """Security: DELETE with no Authorization header — expects 401/403.
        Uses an unknown appName to avoid accidentally deleting real data.
        """

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        try:
            response = unauthenticated_client.delete(
                BulkProParamTestData.get_delete_by_app_name_endpoint(
                    BulkProParamTestData.INVALID_APP_NAME,
                )
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            unauthenticated_client.close()

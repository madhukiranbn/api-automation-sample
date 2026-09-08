"""
Test suite for DELETE /api/settings/params/{id} API.

Swagger summary:
  "Deletes a tenant-specific param override (setting value) by its primary key."
  "Removes the row from the TenantSettingDefaultValue table for the current
   tenant identified by id."

Base URL: config.base_url_settings_qa

Path Parameter:
  id  string($uuid) (required) — the primary key of the TenantSettingDefaultValue
                                  row to delete.

Response (200 OK):
  {
    "success":   true,
    "data":      true,
    "message":   "string",
    "errorCode": "string"
  }

IMPORTANT — Setup flow (per developer note):
  The id returned by POST is different from the id in the GET response.
  The correct id for DELETE must be obtained from:

    POST /api/settings/params/{paramName}
          ↓
    GET  /api/settings/params/{paramName}
          ↓
    Extract id from GET response data.id
          ↓
    DELETE /api/settings/params/{id}

Tests cover:
- Smoke: DELETE using GET-derived id returns 200 and data=true
- Positive: response envelope structure
- Positive: data field is boolean True
- Positive: error code is null on success
- Positive: GET after DELETE returns 404 (record is gone)
- Negative: DELETE same id twice returns 404
- Negative: DELETE with non-existing id returns 404
- Negative: DELETE with invalid id format returns 400
- Negative: DELETE with null GUID returns 400/404
- Security: no auth returns 401/403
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
@pytest.mark.endpoint("DELETE /api/settings/params/{id}")
class TestDeleteBulkProParamAPI:
    """Test cases for DELETE /api/settings/params/{id}."""

    # ----------------------------------------------------------------------- #
    # Internal helpers
    # ----------------------------------------------------------------------- #

    @staticmethod
    def _create_param(settings_client):
        """Create a unique param via POST and return the param_name.

        NOTE: The id in the POST response is NOT the correct id for DELETE.
        Use _get_id_from_get() after creation to obtain the correct id.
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
            "POST param setup failed — cannot proceed with DELETE test."
        )

        return param_name

    @staticmethod
    def _get_id_from_get(settings_client, param_name):
        """GET /api/settings/params/{paramName} and extract data.id.

        Per developer note: the id returned by GET is the correct id
        to use for DELETE — it differs from the id in the POST response.
        """

        endpoint = BulkProParamTestData.get_param_endpoint(param_name)

        response = settings_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], dict)

        param_id = json_data["data"].get("id")

        assert param_id, (
            f"GET /api/settings/params/{param_name} did not return an id."
        )

        return param_id

    @staticmethod
    def _setup_param_for_delete(settings_client):
        """Full setup: POST → GET by paramName → return (param_name, get_id).

        This is the correct 2-step flow required before calling DELETE.
        """

        param_name = TestDeleteBulkProParamAPI._create_param(settings_client)
        param_id = TestDeleteBulkProParamAPI._get_id_from_get(
            settings_client,
            param_name,
        )

        return param_name, param_id

    @staticmethod
    def _delete_param(settings_client, param_id):
        """DELETE /api/settings/params/{id} and return the response."""

        endpoint = BulkProParamTestData.get_delete_param_endpoint(param_id)

        return settings_client.delete(endpoint)

    # ----------------------------------------------------------------------- #
    # Smoke
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_param_returns_200(
        self,
        settings_client,
    ):
        """Smoke: DELETE using the GET-derived id returns 200 and success=true.

        Flow: POST → GET by paramName → extract id → DELETE.
        """

        _, param_id = self._setup_param_for_delete(settings_client)

        response = self._delete_param(settings_client, param_id)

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
    def test_delete_param_response_envelope_structure(
        self,
        settings_client,
    ):
        """Positive: Response envelope contains success, data, message,
        errorCode.
        """

        _, param_id = self._setup_param_for_delete(settings_client)

        response = self._delete_param(settings_client, param_id)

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
    def test_delete_param_data_field_is_true(
        self,
        settings_client,
    ):
        """Positive: data field is boolean True on a successful DELETE."""

        _, param_id = self._setup_param_for_delete(settings_client)

        response = self._delete_param(settings_client, param_id)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"] is True, (
            f"Expected data=True on successful DELETE, got {json_data['data']!r}"
        )
        assert isinstance(json_data["data"], bool)

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_param_error_code_is_null(
        self,
        settings_client,
    ):
        """Positive: errorCode is null on a successful DELETE."""

        _, param_id = self._setup_param_for_delete(settings_client)

        response = self._delete_param(settings_client, param_id)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["errorCode"] is None, (
            f"Expected errorCode=null, got {json_data['errorCode']!r}"
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_param_record_is_no_longer_accessible(
        self,
        settings_client,
    ):
        """Positive: GET by paramName after DELETE returns 404 — the record
        is permanently removed.
        """

        param_name, param_id = self._setup_param_for_delete(settings_client)

        # Delete the param
        delete_response = self._delete_param(settings_client, param_id)

        ResponseValidator.validate_status_code(
            delete_response,
            BulkProParamTestData.STATUS_OK,
        )

        # Verify GET now returns 404
        get_endpoint = BulkProParamTestData.get_param_endpoint(param_name)
        get_response = settings_client.get(get_endpoint)

        ResponseValidator.validate_status_code(
            get_response,
            BulkProParamTestData.STATUS_NOT_FOUND,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        assert get_json["success"] is False

    # ----------------------------------------------------------------------- #
    # Negative
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_param_twice_returns_404(
        self,
        settings_client,
    ):
        """Negative: DELETE the same id twice — second call returns 404."""

        _, param_id = self._setup_param_for_delete(settings_client)

        # First DELETE — should succeed
        first_response = self._delete_param(settings_client, param_id)

        ResponseValidator.validate_status_code(
            first_response,
            BulkProParamTestData.STATUS_OK,
        )

        # Second DELETE — record is gone
        second_response = self._delete_param(settings_client, param_id)

        ResponseValidator.validate_status_code(
            second_response,
            BulkProParamTestData.STATUS_NOT_FOUND,
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        assert second_json["success"] is False

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_param_non_existing_id_returns_404(
        self,
        settings_client,
    ):
        """Negative: DELETE with a valid UUID that does not exist in the
        database returns 404 and success=false.
        """

        non_existing_id = BulkProParamTestData.INVALID_UUID

        response = self._delete_param(settings_client, non_existing_id)

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_param_invalid_id_format_returns_400(
        self,
        settings_client,
    ):
        """Negative: DELETE with a non-UUID string in the id path param
        returns 400 Bad Request.
        """

        response = self._delete_param(
            settings_client,
            BulkProParamTestData.INVALID_ID_PLAINTEXT,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProParamTestData.STATUS_BAD_REQUEST,
                BulkProParamTestData.STATUS_NOT_FOUND,
                BulkProParamTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_param_null_guid_returns_400_or_404(
        self,
        settings_client,
    ):
        """Negative: DELETE with the null UUID
        (00000000-0000-0000-0000-000000000000) returns 400 or 404 — no
        valid record can have a null primary key.
        """

        null_guid = "00000000-0000-0000-0000-000000000000"

        response = self._delete_param(settings_client, null_guid)

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProParamTestData.STATUS_BAD_REQUEST,
                BulkProParamTestData.STATUS_NOT_FOUND,
            ],
        )

    # ----------------------------------------------------------------------- #
    # Security
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_param_without_auth_returns_401(self):
        """Security: DELETE with no Authorization header — expects 401/403.
        Uses a non-existing id to avoid accidentally deleting real data.
        """

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        try:
            response = unauthenticated_client.delete(
                BulkProParamTestData.get_delete_param_endpoint(
                    BulkProParamTestData.INVALID_UUID,
                )
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            unauthenticated_client.close()

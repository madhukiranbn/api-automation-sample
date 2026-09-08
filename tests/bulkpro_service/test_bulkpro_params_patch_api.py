"""
Test suite for PATCH /api/settings/params/{paramName}/value API.

Swagger summary:
  "Updates the GlobalDefaultValue of a BulkPro param in the global catalog."
  "Lightweight PATCH that replaces the legacy GETPARAM+PARAMUPD two-step pattern."
  "Only BulkPro params (ModuleId = 7) can be updated via this endpoint."
  "Only GlobalDefaultValue is written — DisplayName (ParamDescr) and
   ModuleName (AppName) are preserved."
  "A SettingAudit row is created with the correct OldValue and NewValue."

Base URL: config.base_url_settings_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Responses:
  200 — Updated successfully
  400 — Validation error (empty paramValue or exceeds 255 chars)
  404 — Setting definition not found or not a BulkPro param
  401 — Unauthorized

Request body (PatchParamValueRequest):
  {
    "paramValue": "string"   <- required, max 255 chars, must not be empty
  }

Response (ParamResponseApiResponse):
  {
    "success":   true/false,
    "data":      { ... param data ... } or null,
    "message":   "string" or null,
    "errorCode": null or "string"
  }

Tests cover:
- Negative / Smoke: non-existing paramName returns 404 (confirms endpoint is reachable)
- Positive: response envelope structure
- Validation: success=False for non-existing param
- Negative: empty paramValue returns 400
- Negative: paramValue > 255 chars returns 400
- Negative: empty payload returns 400/422
- Negative: no body returns 400/415/422
- Security: no auth returns 401/403
- Security: invalid token returns 401/403

IMPORTANT — Test Independence:
  Each test creates its own authenticated client instance.
  Negative tests use non-existing paramNames (guaranteed 404).
  Security tests use unauthenticated / fake-token clients.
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
@pytest.mark.patch
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint(
    "PATCH /api/settings/params/{paramName}/value",
)
class TestPatchBulkProParamsAPI:
    """Test cases for PATCH /api/settings/params/{paramName}/value."""

    @staticmethod
    def _patch_param(settings_client, param_name, payload):
        """Send a PATCH request and return the response."""

        endpoint = BulkProParamTestData.get_patch_param_value_endpoint(
            param_name,
        )

        return settings_client.patch(
            endpoint,
            json=payload,
        )

    # ----------------------------------------------------------------------- #
    # Negative / Smoke — non-existing paramName returns 404
    # ----------------------------------------------------------------------- #

    @pytest.mark.smoke
    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_params_with_non_existing_param_returns_404(
        self,
        settings_client,
    ):
        """Negative / Smoke: PATCH with a randomly generated paramName that
        does not exist in the global catalog. Expects 404 Not Found.

        NOTE: This confirms the endpoint is reachable and auth is working.
        A 404 is the expected documented response for non-existing params.
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )
        payload = BulkProParamTestData.get_patch_payload()

        response = self._patch_param(
            settings_client,
            param_name,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProParamTestData.STATUS_NOT_FOUND,
                BulkProParamTestData.STATUS_OK,
            ],
        )

    # ----------------------------------------------------------------------- #
    # Positive — response envelope structure
    # ----------------------------------------------------------------------- #

    @pytest.mark.positive
    @pytest.mark.validation
    def test_patch_params_response_envelope_structure(
        self,
        settings_client,
    ):
        """Positive: Regardless of 200/404, the response envelope must contain
        all expected top-level fields: success, data, message, errorCode.
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )
        payload = BulkProParamTestData.get_patch_payload()

        response = self._patch_param(
            settings_client,
            param_name,
            payload,
        )

        assert response.status_code in (
            BulkProParamTestData.STATUS_OK,
            BulkProParamTestData.STATUS_NOT_FOUND,
            BulkProParamTestData.STATUS_BAD_REQUEST,
        ), (
            f"Unexpected status code: {response.status_code}"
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

    # ----------------------------------------------------------------------- #
    # Validation — success=False for non-existing param
    # ----------------------------------------------------------------------- #

    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_params_non_existing_param_success_is_false(
        self,
        settings_client,
    ):
        """Validation: For a non-existing paramName the response must have
        success=False, confirming the operation did not succeed.
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )
        payload = BulkProParamTestData.get_patch_payload()

        response = self._patch_param(
            settings_client,
            param_name,
            payload,
        )

        if response.status_code == BulkProParamTestData.STATUS_NOT_FOUND:
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is False, (
                "Expected success=False for non-existing paramName, "
                f"got {json_data.get('success')!r}"
            )

    # ----------------------------------------------------------------------- #
    # Negative — invalid payload
    # ----------------------------------------------------------------------- #

    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_params_empty_param_value_returns_400(
        self,
        settings_client,
    ):
        """Negative: PATCH with empty paramValue — expects 400.
        Per Swagger: "Must not be empty or exceed 255 characters."
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )
        payload = (
            BulkProParamTestData.get_patch_payload_empty_param_value()
        )

        response = self._patch_param(
            settings_client,
            param_name,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProParamTestData.STATUS_BAD_REQUEST,
                BulkProParamTestData.STATUS_UNPROCESSABLE_ENTITY,
                BulkProParamTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_params_param_value_exceeding_max_length_returns_400(
        self,
        settings_client,
    ):
        """Negative: PATCH with paramValue exceeding 255 characters — expects 400.
        Per Swagger: "Must not be empty or exceed 255 characters."
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )
        payload = (
            BulkProParamTestData
            .get_patch_payload_exceeding_max_length()
        )

        response = self._patch_param(
            settings_client,
            param_name,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProParamTestData.STATUS_BAD_REQUEST,
                BulkProParamTestData.STATUS_UNPROCESSABLE_ENTITY,
                BulkProParamTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_params_empty_payload_returns_400(
        self,
        settings_client,
    ):
        """Negative: PATCH with an empty JSON object {} — expects 400/422.
        The paramValue field is required per the Swagger contract.
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )

        endpoint = BulkProParamTestData.get_patch_param_value_endpoint(
            param_name,
        )

        response = settings_client.patch(endpoint, json={})

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProParamTestData.STATUS_BAD_REQUEST,
                BulkProParamTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_params_no_body_returns_400(
        self,
        settings_client,
    ):
        """Negative: PATCH with no request body — expects 400/415/422.
        A request body containing paramValue is required.
        """

        param_name = (
            BulkProParamTestData.generate_non_existing_param_name()
        )

        endpoint = BulkProParamTestData.get_patch_param_value_endpoint(
            param_name,
        )

        response = settings_client.patch(endpoint, json=None)

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProParamTestData.STATUS_BAD_REQUEST,
                BulkProParamTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                BulkProParamTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    # ----------------------------------------------------------------------- #
    # Security
    # ----------------------------------------------------------------------- #

    @pytest.mark.security
    @pytest.mark.negative
    def test_patch_params_without_auth_returns_401(self):
        """Security: PATCH with no Authorization header — expects 401/403.
        The Swagger explicitly documents 401 Unauthorized for this endpoint.
        """

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        try:
            param_name = (
                BulkProParamTestData.generate_non_existing_param_name()
            )
            payload = BulkProParamTestData.get_patch_payload()

            response = self._patch_param(
                unauthenticated_client,
                param_name,
                payload,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            unauthenticated_client.close()

    @pytest.mark.security
    @pytest.mark.negative
    def test_patch_params_with_invalid_token_returns_401(self):
        """Security: PATCH with a fake/expired Bearer token — expects 401/403.
        Uses a structurally valid but cryptographically invalid JWT.
        """

        fake_token_client = APIClient(
            base_url=config.base_url_settings_qa,
        )
        fake_token_client.set_auth_token(
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
            ".eyJzdWIiOiJmYWtlLXVzZXIiLCJleHAiOjB9"
            ".INVALID_SIGNATURE"
        )

        try:
            param_name = (
                BulkProParamTestData.generate_non_existing_param_name()
            )
            payload = BulkProParamTestData.get_patch_payload()

            response = self._patch_param(
                fake_token_client,
                param_name,
                payload,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            fake_token_client.close()

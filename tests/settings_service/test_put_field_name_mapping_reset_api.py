"""
Test cases for PUT Field Name Mapping Reset-to-Default API.

PUT /api/settings/system/field-name-mapping/reset-to-default

Base URL: config.base_url_settings_qa

Request:  No body required (no request DTO)
Response: ApiResponse<FieldNameMappingResponse>
  - success=true
  - data: FieldNameMappingResponse with 24 fields at their GlobalDefaultValues
  - message: "Reset to defaults."

Backend contract (SystemPreferenceServiceTests.cs — PLN-7212):
  ResetFieldNameMappingAsync:
    H: WithTenantOverrides_DeletesOverridesAndReturnsDefaults → COVERED
    H: WithNoTenantOverrides_IsNoOpAndReturnsDefaults          → COVERED
    H: MissingDefinitions_ReturnsEmptyStringsForMissingKeys   → NOT_APPLICABLE (infra)
    H: OnlyDeletesFieldNameMappingKeys_NotOtherSettings       → NOT_APPLICABLE (infra)

Data integrity:
  The reset test first captures the current values via GET, then calls reset,
  then restores the original values via PUT in a try/finally block.
  This prevents the reset from permanently altering the QA environment.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.field_name_mapping_test_data import (
    FieldNameMappingTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create authenticated Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.mark.endpoint("PUT /api/settings/system/field-name-mapping/reset-to-default")
@pytest.mark.service("Settings")
class TestPutFieldNameMappingResetAPI:
    """Tests for PUT /api/settings/system/field-name-mapping/reset-to-default."""

    @staticmethod
    def _get_current_mapping(settings_client: APIClient) -> dict:
        """GET current field name mapping data for capture/restore."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
        )
        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        return json_data["data"]

    @staticmethod
    def _restore_mapping(settings_client: APIClient, original_data: dict) -> None:
        """PUT original values back to restore QA environment state."""
        restore_payload = FieldNameMappingTestData.get_restore_payload(
            original_data,
        )
        settings_client.put(
            FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
            json=restore_payload,
        )

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_field_name_mapping_reset_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: Reset returns 200, success=true, data is a FieldNameMappingResponse."""
        original = self._get_current_mapping(settings_client)

        try:
            response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING_RESET,
            )

            ResponseValidator.validate_status_code(
                response,
                FieldNameMappingTestData.STATUS_OK,
            )
            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True
            assert json_data["data"] is not None
            assert json_data["errorCode"] is None

        finally:
            self._restore_mapping(settings_client, original)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_field_name_mapping_reset_response_envelope_structure(
        self,
        settings_client,
    ):
        """S: Response envelope contains success, data, message, errorCode."""
        original = self._get_current_mapping(settings_client)

        try:
            response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING_RESET,
            )
            ResponseValidator.validate_status_code(
                response,
                FieldNameMappingTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)

            for field in FieldNameMappingTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, (
                    f"Expected envelope field '{field}' missing from reset response."
                )
        finally:
            self._restore_mapping(settings_client, original)

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_field_name_mapping_reset_data_contains_all_24_fields(
        self,
        settings_client,
    ):
        """S: Reset response data contains all 24 FieldNameMappingResponse fields."""
        original = self._get_current_mapping(settings_client)

        try:
            response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING_RESET,
            )
            ResponseValidator.validate_status_code(
                response,
                FieldNameMappingTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]

            for field in FieldNameMappingTestData.EXPECTED_FIELD_NAME_MAPPING_FIELDS:
                assert field in data, (
                    f"Expected field '{field}' missing from reset response data."
                )
        finally:
            self._restore_mapping(settings_client, original)

    # ------------------------------------------------------------------ #
    # P — Persistence: reset returns global defaults
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_field_name_mapping_reset_returns_global_defaults(
        self,
        settings_client,
    ):
        """P: Reset response data contains the known GlobalDefaultValues.

        Developer xUnit: ResetFieldNameMappingAsync_WithTenantOverrides_DeletesOverridesAndReturnsDefaults
        The reset endpoint deletes tenant overrides and returns GlobalDefaultValues.
        """
        original = self._get_current_mapping(settings_client)

        try:
            response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING_RESET,
            )
            ResponseValidator.validate_status_code(
                response,
                FieldNameMappingTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]

            # Verify a representative set of global defaults
            assert data["itemNumber"] == "Item Number", (
                "itemNumber should be reset to global default 'Item Number'."
            )
            assert data["bin"] == "Bin", (
                "bin should be reset to global default 'Bin'."
            )
            assert data["routeId"] == "Route Id", (
                "routeId should be reset to global default 'Route Id'."
            )
            assert data["conHeaderList"] == "Con. Header List", (
                "conHeaderList should be reset to global default 'Con. Header List'."
            )

        finally:
            self._restore_mapping(settings_client, original)

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_field_name_mapping_reset_verified_via_get(
        self,
        settings_client,
    ):
        """P: After reset, GET returns global default values.

        Developer xUnit: ResetFieldNameMappingAsync_WithNoTenantOverrides_IsNoOpAndReturnsDefaults
        Confirms reset is idempotent — even with no overrides, GET returns defaults.
        """
        original = self._get_current_mapping(settings_client)

        try:
            # Call reset
            reset_response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING_RESET,
            )
            ResponseValidator.validate_status_code(
                reset_response,
                FieldNameMappingTestData.STATUS_OK,
            )
            reset_json = ResponseValidator.validate_json_response(reset_response)
            assert reset_json["success"] is True

            # Verify via GET that defaults are now in place
            get_response = settings_client.get(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
            )
            ResponseValidator.validate_status_code(
                get_response,
                FieldNameMappingTestData.STATUS_OK,
            )
            get_json = ResponseValidator.validate_json_response(get_response)
            data = get_json["data"]

            assert data["itemNumber"] == "Item Number"
            assert data["unitOfMeasure"] == "Unit of Measure"
            assert data["bin"] == "Bin"

        finally:
            self._restore_mapping(settings_client, original)

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_field_name_mapping_reset_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING_RESET,
            )
            ResponseValidator.validate_status_code(
                response,
                [
                    FieldNameMappingTestData.STATUS_UNAUTHORIZED,
                    FieldNameMappingTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

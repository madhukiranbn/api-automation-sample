"""
Test cases for PUT Field Name Mapping API.

PUT /api/settings/system/field-name-mapping

Base URL: config.base_url_settings_qa

Request:  UpdateFieldNameMappingRequest — 24 optional string fields, StringLength(100)
Response: ApiResponse<bool> { success=true, data=true, message, errorCode=null }

Backend contract (FieldNameMappingServiceTests.cs — PLN-7208):
  - HasAnyValue() guard: empty payload → 400 EMPTY_REQUEST
  - StringLength(100) validation: field > 100 chars → 400 VALIDATION_ERROR
  - Null/empty field → falls back to GlobalDefaultValue (no error)
  - Valid request → upserts all provided fields, returns success=true, data=true
  - Values are persisted: subsequent GET reflects the updated values

Data integrity:
  Every test that modifies data captures the current values via GET first,
  then restores them in a try/finally block.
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


@pytest.mark.endpoint("PUT /api/settings/system/field-name-mapping")
@pytest.mark.service("Settings")
class TestPutFieldNameMappingAPI:
    """Tests for PUT /api/settings/system/field-name-mapping."""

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
    def test_put_field_name_mapping_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: Valid PUT returns 200, success=true, data=true."""
        original = self._get_current_mapping(settings_client)

        try:
            payload = FieldNameMappingTestData.get_valid_put_payload()

            response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
                json=payload,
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
            assert json_data["data"] is True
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
    def test_put_field_name_mapping_response_envelope_structure(
        self,
        settings_client,
    ):
        """S: PUT response envelope contains success, data, message, errorCode."""
        original = self._get_current_mapping(settings_client)

        try:
            payload = FieldNameMappingTestData.get_valid_put_payload()
            response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
                json=payload,
            )
            ResponseValidator.validate_status_code(
                response,
                FieldNameMappingTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)

            for field in FieldNameMappingTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, (
                    f"Expected envelope field '{field}' missing from PUT response."
                )
        finally:
            self._restore_mapping(settings_client, original)

    # ------------------------------------------------------------------ #
    # P — Persistence: PUT then GET verifies values updated
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_field_name_mapping_persists_via_get(
        self,
        settings_client,
    ):
        """P: After PUT, subsequent GET returns the updated field values."""
        original = self._get_current_mapping(settings_client)

        try:
            # Use distinct automation-owned values to verify persistence
            put_payload = {
                "itemNumber": "AUTO_PartNumber",
                "bin": "AUTO_StorageBin",
            }

            put_response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
                json=put_payload,
            )
            ResponseValidator.validate_status_code(
                put_response,
                FieldNameMappingTestData.STATUS_OK,
            )
            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True

            # Verify persistence via GET
            get_response = settings_client.get(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
            )
            ResponseValidator.validate_status_code(
                get_response,
                FieldNameMappingTestData.STATUS_OK,
            )
            get_json = ResponseValidator.validate_json_response(get_response)
            data = get_json["data"]

            assert data["itemNumber"] == "AUTO_PartNumber", (
                "itemNumber was not persisted by PUT."
            )
            assert data["bin"] == "AUTO_StorageBin", (
                "bin was not persisted by PUT."
            )

        finally:
            self._restore_mapping(settings_client, original)

    # ------------------------------------------------------------------ #
    # V — Validation: StringLength(100) boundary
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_field_name_mapping_field_exceeding_100_chars_returns_400(
        self,
        settings_client,
    ):
        """V: Field value > 100 characters returns 400 VALIDATION_ERROR.

        Developer xUnit: UpdateFieldNameMappingAsync_FieldExceeds100Chars_ReturnsValidationError_NoUpsert
        """
        payload = FieldNameMappingTestData.get_put_payload_exceeding_max_length()

        response = settings_client.put(
            FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                FieldNameMappingTestData.STATUS_BAD_REQUEST,
                FieldNameMappingTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_field_name_mapping_empty_payload_returns_400(
        self,
        settings_client,
    ):
        """N: Empty payload {} returns 400 — HasAnyValue() guard fires.

        Developer xUnit: UpdateFieldNameMappingRequest_HasAnyValue_ReturnsFalse_WhenAllPropertiesAreNull
        Backend: if (!request.HasAnyValue()) return BadRequest(EMPTY_REQUEST)
        """
        response = settings_client.put(
            FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_field_name_mapping_no_body_returns_error(
        self,
        settings_client,
    ):
        """N: Request with no body returns 400/415/422."""
        response = settings_client.put(
            FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                FieldNameMappingTestData.STATUS_BAD_REQUEST,
                415,
                FieldNameMappingTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: null field falls back to global default
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_field_name_mapping_null_field_falls_back_to_global_default(
        self,
        settings_client,
    ):
        """B: Null field value falls back to GlobalDefaultValue — no error.

        Developer xUnit: UpdateFieldNameMappingAsync_NullField_FallsBackToGlobalDefault
        Backend: null/empty → resolves to def.GlobalDefaultValue
        """
        original = self._get_current_mapping(settings_client)

        try:
            # Send itemNumber=null, bin with a custom value
            payload = FieldNameMappingTestData.get_put_payload_with_null_field()

            response = settings_client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                FieldNameMappingTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["data"] is True

            # Verify: itemNumber should resolve to global default "Item Number"
            get_response = settings_client.get(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
            )
            get_json = ResponseValidator.validate_json_response(get_response)
            assert get_json["data"]["itemNumber"] == (
                FieldNameMappingTestData.GLOBAL_DEFAULTS["itemNumber"]
            ), (
                "Null itemNumber should resolve to global default 'Item Number'."
            )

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
    def test_put_field_name_mapping_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            payload = FieldNameMappingTestData.get_valid_put_payload()
            response = client.put(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
                json=payload,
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

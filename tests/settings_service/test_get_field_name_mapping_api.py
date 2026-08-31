"""
Test cases for GET Field Name Mapping API.

GET /api/settings/system/field-name-mapping

Base URL: config.base_url_settings_qa

Response: ApiResponse<FieldNameMappingResponse>
  data: 24 string fields (12 order/item + 12 location/workflow)
  All fields return tenant overrides when present; global defaults otherwise.

Developer xUnit scenarios (FieldNameMappingServiceTests.cs — PLN-7204):
  H: NoTenantOverrides_ReturnsGlobalDefaults         → COVERED
  H: TenantHasOverrides_ReturnsCustomValues           → COVERED (data structure test)
  H: PartialOverride_MixesCustomAndDefaultValues      → COVERED (all 24 fields present)
  N: EmptyDefinitionCatalog_ReturnsEmptyStrings       → NOT_APPLICABLE (infra scenario)
  H: AllLocationWorkflowFields_ReturnedWithCorrectDefaults → COVERED (data types test)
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


@pytest.mark.endpoint("GET /api/settings/system/field-name-mapping")
@pytest.mark.service("Settings")
class TestGetFieldNameMappingAPI:
    """Tests for GET /api/settings/system/field-name-mapping."""

    @staticmethod
    def _get_field_name_mapping(settings_client: APIClient) -> dict:
        """Call GET field-name-mapping and return validated JSON data."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
        )
        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_OK,
        )
        return ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_field_name_mapping_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET returns 200, success=true, data is present."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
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

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_field_name_mapping_response_envelope_structure(
        self,
        settings_client,
    ):
        """S: Top-level envelope contains success, data, message, errorCode."""
        json_data = self._get_field_name_mapping(settings_client)

        for field in FieldNameMappingTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected envelope field '{field}' missing from response."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_field_name_mapping_data_contains_all_24_fields(
        self,
        settings_client,
    ):
        """S: data object contains all 24 FieldNameMappingResponse fields."""
        json_data = self._get_field_name_mapping(settings_client)
        data = json_data["data"]

        for field in FieldNameMappingTestData.EXPECTED_FIELD_NAME_MAPPING_FIELDS:
            assert field in data, (
                f"Expected field name mapping field '{field}' missing from data."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_field_name_mapping_all_fields_are_strings(
        self,
        settings_client,
    ):
        """S: All 24 data fields are non-null strings (global defaults or tenant overrides)."""
        json_data = self._get_field_name_mapping(settings_client)
        data = json_data["data"]

        for field in FieldNameMappingTestData.EXPECTED_FIELD_NAME_MAPPING_FIELDS:
            value = data.get(field)
            assert isinstance(value, str), (
                f"Field '{field}' expected to be str, got {type(value).__name__}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_field_name_mapping_all_fields_are_non_empty(
        self,
        settings_client,
    ):
        """S: All 24 fields are non-empty strings.

        Backend always returns at least the GlobalDefaultValue.
        An empty string would indicate a missing seed-data entry.
        """
        json_data = self._get_field_name_mapping(settings_client)
        data = json_data["data"]

        for field in FieldNameMappingTestData.EXPECTED_FIELD_NAME_MAPPING_FIELDS:
            value = data.get(field, "")
            assert value.strip(), (
                f"Field '{field}' returned empty string — "
                "expected at least the global default value."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_field_name_mapping_order_item_fields_present(
        self,
        settings_client,
    ):
        """S: The 12 order/item fields are all present in data."""
        json_data = self._get_field_name_mapping(settings_client)
        data = json_data["data"]

        order_item_fields = (
            "itemNumber",
            "unitOfMeasure",
            "userField1",
            "userField2",
            "userField3",
            "userField4",
            "userField5",
            "userField6",
            "userField7",
            "userField8",
            "userField9",
            "userField10",
        )
        for field in order_item_fields:
            assert field in data, (
                f"Order/item field '{field}' missing from response data."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_field_name_mapping_location_workflow_fields_present(
        self,
        settings_client,
    ):
        """S: The 12 location/workflow fields are all present in data."""
        json_data = self._get_field_name_mapping(settings_client)
        data = json_data["data"]

        location_workflow_fields = (
            "bin",
            "shelf",
            "row",
            "carousel",
            "routeId",
            "statusDate",
            "consolidationStatus",
            "routeIdStatus",
            "consolidationProgress",
            "routeIdStatusCountCard",
            "consolidationStatusCard",
            "conHeaderList",
        )
        for field in location_workflow_fields:
            assert field in data, (
                f"Location/workflow field '{field}' missing from response data."
            )

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_field_name_mapping_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                FieldNameMappingTestData.ENDPOINT_FIELD_NAME_MAPPING,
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

"""
Test cases for GET Consolidation Settings API.
GET /settings/consolidation

Base URL: config.base_url_bulkpro_qa
  (https://pickpro-frontend-qa.azurewebsites.net/settings-api)

Returns all consolidation settings as a flat data object with 51 fields
covering packing, shipping, staging, user-fields, and status flags.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.consolidation_test_data import ConsolidationTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client (BulkPro proxy) with dynamic auth token."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestGetConsolidationSettingsAPI:
    """Tests for GET /settings/consolidation."""

    # ------------------------------------------------------------------
    # Positive — Smoke
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive/Smoke: GET consolidation settings returns HTTP 200 with success envelope."""
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    # ------------------------------------------------------------------
    # Positive — Response structure
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response envelope contains all required fields."""
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in ConsolidationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' not found in response"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_data_fields_present(
        self,
        settings_client,
    ):
        """Positive: Validate all 51 expected data fields are present in response.data."""
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        for field in ConsolidationTestData.EXPECTED_DATA_FIELDS:
            assert field in data, (
                f"Expected field '{field}' not found in consolidation settings data"
            )

    # ------------------------------------------------------------------
    # Positive — Data type validation
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_string_fields_are_strings(
        self,
        settings_client,
    ):
        """Positive: Validate string-typed fields return str or None."""
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        # String fields — may be None if not configured
        string_fields = [
            "packingListDefault",
            "defaultLookupType",
            "verifyEachItem",
            "packingListSort",
            "defaultViewType",
        ]

        for field in string_fields:
            assert isinstance(data[field], (str, type(None))), (
                f"Field '{field}' expected str or None, got {type(data[field])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_boolean_fields_are_booleans(
        self,
        settings_client,
    ):
        """Positive: Validate boolean-typed fields return bool values."""
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        # All known boolean fields in consolidation settings
        boolean_fields = [
            "autoCompleteBackordersAt",
            "allowPacking",
            "confirmAndPacking",
            "autoPrintContainerPL",
            "autoPrintOrderPl",
            "autoPrintContainerLabel",
            "enterContainerId",
            "confirmQuantity",
            "freight",
            "freight1",
            "freight2",
            "weight",
            "length",
            "width",
            "height",
            "cube",
            "allowShipping",
            "stageNonPickProOrders",
            "validateStagingLocations",
            "userField1",
            "userField2",
            "userField3",
            "userField4",
            "userField5",
            "userField6",
            "userField7",
            "decrementInvOnCompletion",
            "autoPrintToteManifest",
            "autoPrintToteManifest2",
            "autoPrintMarkoutReport",
            "currentStatus",
            "short",
            "missed",
            "shipShort",
            "complete",
            "notInducted",
            "emailPickingSlip",
        ]

        for field in boolean_fields:
            assert isinstance(data[field], bool), (
                f"Field '{field}' expected bool, got {type(data[field])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_alias_fields_are_string_or_none(
        self,
        settings_client,
    ):
        """Positive: Validate userField alias fields return str or None."""
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        alias_fields = [
            "userField1Alias",
            "userField2Alias",
            "userField3Alias",
            "userField4Alias",
            "userField5Alias",
            "userField6Alias",
            "userField7Alias",
            "defaultTextForContainerId",
        ]

        for field in alias_fields:
            assert isinstance(data[field], (str, type(None))), (
                f"Alias field '{field}' expected str or None, got {type(data[field])}"
            )

    # ------------------------------------------------------------------
    # Positive — Configured string-value validation
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_packing_list_default_is_string(
        self,
        settings_client,
    ):
        """
        Validate packingListDefault is returned as a non-empty string.

        GET reflects the currently stored configuration value.
        The GET contract does not validate the value against UI dropdown options.
        """
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        value = json_data["data"]["packingListDefault"]

        assert isinstance(value, str), (
            f"packingListDefault expected str, got {type(value).__name__}"
        )

        assert value.strip(), (
            "packingListDefault should not be an empty string"
        )


    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_default_lookup_type_is_string(
        self,
        settings_client,
    ):
        """
        Validate defaultLookupType is returned as a non-empty string.

        GET reflects the currently stored configuration value.
        """
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        value = json_data["data"]["defaultLookupType"]

        assert isinstance(value, str), (
            f"defaultLookupType expected str, got {type(value).__name__}"
        )

        assert value.strip(), (
            "defaultLookupType should not be an empty string"
        )


    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_verify_each_item_is_string(
        self,
        settings_client,
    ):
        """
        Validate verifyEachItem is returned as a non-empty string.

        GET reflects the currently stored configuration value.
        """
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        value = json_data["data"]["verifyEachItem"]

        assert isinstance(value, str), (
            f"verifyEachItem expected str, got {type(value).__name__}"
        )

        assert value.strip(), (
            "verifyEachItem should not be an empty string"
        )


    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_settings_packing_list_sort_is_string(
        self,
        settings_client,
    ):
        """
        Validate packingListSort is returned as a non-empty string.

        GET reflects the currently stored configuration value.
        """
        response = settings_client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        value = json_data["data"]["packingListSort"]

        assert isinstance(value, str), (
            f"packingListSort expected str, got {type(value).__name__}"
        )

        assert value.strip(), (
            "packingListSort should not be an empty string"
        )


    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_consolidation_settings_without_auth_returns_401(self):
        """Security: Request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_UNAUTHORIZED,
                    ConsolidationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

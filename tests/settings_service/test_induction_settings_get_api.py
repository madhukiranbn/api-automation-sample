"""
Test cases for GET Induction Settings API.
GET /api/settings/induction

Returns all induction settings grouped into 8 sections:
  - systemSettings
  - pickSettings
  - putAwaySettings
  - printSettings
  - miscSettings
  - reelTracking
  - pickToteInductionSettings
  - autoPrintPutAway
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.induction_settings_test_data import (
    InductionSettingsTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client with dynamic auth token."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestGetInductionSettingsAPI:
    """Tests for GET /api/settings/induction."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Get all induction settings — validates success response."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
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

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response structure fields."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in InductionSettingsTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_data_sections_present(
        self,
        settings_client,
    ):
        """Positive: Validate all 8 data sections are present in the response."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for section in InductionSettingsTestData.EXPECTED_DATA_SECTIONS:
            assert section in json_data["data"], (
                f"Expected section '{section}' not found in induction settings data"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_system_settings_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in systemSettings section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        system_settings = json_data["data"]["systemSettings"]

        for field in InductionSettingsTestData.EXPECTED_SYSTEM_SETTINGS_FIELDS:
            assert field in system_settings, (
                f"Expected field '{field}' not found in systemSettings"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_pick_settings_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in pickSettings section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        pick_settings = json_data["data"]["pickSettings"]

        for field in InductionSettingsTestData.EXPECTED_PICK_SETTINGS_FIELDS:
            assert field in pick_settings, (
                f"Expected field '{field}' not found in pickSettings"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_putaway_settings_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in putAwaySettings section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        putaway_settings = json_data["data"]["putAwaySettings"]

        for field in InductionSettingsTestData.EXPECTED_PUTAWAY_SETTINGS_FIELDS:
            assert field in putaway_settings, (
                f"Expected field '{field}' not found in putAwaySettings"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_print_settings_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in printSettings section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        print_settings = json_data["data"]["printSettings"]

        for field in InductionSettingsTestData.EXPECTED_PRINT_SETTINGS_FIELDS:
            assert field in print_settings, (
                f"Expected field '{field}' not found in printSettings"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_misc_settings_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in miscSettings section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        misc_settings = json_data["data"]["miscSettings"]

        for field in InductionSettingsTestData.EXPECTED_MISC_SETTINGS_FIELDS:
            assert field in misc_settings, (
                f"Expected field '{field}' not found in miscSettings"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_reel_tracking_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in reelTracking section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        reel_tracking = json_data["data"]["reelTracking"]

        for field in InductionSettingsTestData.EXPECTED_REEL_TRACKING_FIELDS:
            assert field in reel_tracking, (
                f"Expected field '{field}' not found in reelTracking"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_pick_tote_induction_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in pickToteInductionSettings section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        pick_tote = json_data["data"]["pickToteInductionSettings"]

        for field in InductionSettingsTestData.EXPECTED_PICK_TOTE_INDUCTION_FIELDS:
            assert field in pick_tote, (
                f"Expected field '{field}' not found in pickToteInductionSettings"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_auto_print_putaway_structure(
        self,
        settings_client,
    ):
        """Positive: Validate all fields in autoPrintPutAway section."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        auto_print = json_data["data"]["autoPrintPutAway"]

        for field in InductionSettingsTestData.EXPECTED_AUTO_PRINT_PUTAWAY_FIELDS:
            assert field in auto_print, (
                f"Expected field '{field}' not found in autoPrintPutAway"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_induction_settings_data_types(
        self,
        settings_client,
    ):
        """Positive: Validate data types of key fields across all sections."""
        response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]

        # systemSettings
        system = data["systemSettings"]
        assert isinstance(system["useDefaultFilter"], bool)
        assert isinstance(system["useDefaultZone"], bool)
        assert isinstance(system["defaultBatchQty"], int)
        assert isinstance(system["defaultCells"], int)
        assert isinstance(system["shortMethod"], str)
        assert isinstance(system["selectIfOne"], bool)
        assert isinstance(system["validateTotes"], bool)
        assert isinstance(system["autoForwardReplenish"], bool)
        assert isinstance(system["createItemMaster"], bool)
        assert isinstance(system["sapLocationTransactions"], bool)
        assert isinstance(system["stripScan"], bool)
        assert isinstance(system["stripSide"], str)
        assert isinstance(system["stripNumber"], int)

        # pickSettings
        pick = data["pickSettings"]
        assert isinstance(pick["autoSelectPickOrders"], bool)
        assert isinstance(pick["pickOrderSort"], str)
        assert isinstance(pick["autoPickToteIds"], bool)
        assert isinstance(pick["carouselPickToteIds"], bool)
        assert isinstance(pick["offCarouselPickToteIds"], bool)
        assert isinstance(pick["usePickBatchManager"], bool)
        assert isinstance(pick["carouselBatchIdsPicks"], bool)
        assert isinstance(pick["offCarouselBatchIdsPicks"], bool)
        assert isinstance(pick["useInZonePickScreen"], bool)
        assert isinstance(pick["autoPrintCaseLabel"], bool)
        assert isinstance(pick["excludeOrdersInReprocess"], bool)

        # putAwaySettings
        putaway = data["putAwaySettings"]
        assert isinstance(putaway["autoPutAwayToteIds"], bool)
        assert isinstance(putaway["defaultPutAwayPriority"], int)
        assert isinstance(putaway["defaultPutAwayQuantity"], int)
        assert isinstance(putaway["splitShortPutAway"], bool)
        assert isinstance(putaway["defaultPutAwayShortQuantity"], str)
        assert isinstance(putaway["carouselBatchIdsPutAways"], bool)
        assert isinstance(putaway["offCarouselBatchIdsPutAways"], bool)
        assert isinstance(putaway["createPutAwayAdjustments"], bool)
        assert isinstance(putaway["defaultPutAwayScanType"], str)
        assert isinstance(putaway["dontAllowOverReceipt"], bool)
        assert isinstance(putaway["autoAssignAllZones"], bool)
        assert isinstance(putaway["purchaseOrderRequired"], bool)
        assert isinstance(putaway["newPutAwayForSameSku"], bool)

        # printSettings
        prnt = data["printSettings"]
        assert isinstance(prnt["autoPrintCrossDockLabel"], bool)
        assert isinstance(prnt["autoPrintPickLabels"], bool)
        assert isinstance(prnt["pickLabelsOnePerQty"], bool)
        assert isinstance(prnt["autoPrintPickToteLabels"], bool)
        assert isinstance(prnt["autoPrintPutAwayToteLabels"], bool)
        assert isinstance(prnt["autoPrintOffCarouselPickList"], bool)
        assert isinstance(prnt["autoPrintOffCarouselPutAwayList"], bool)
        assert isinstance(prnt["requestNumberOfPutAwayLabels"], bool)
        assert isinstance(prnt["autoPrintPutAwayLabel"], bool)
        assert isinstance(prnt["maxNumberOfPutAwayLabels"], int)
        assert isinstance(prnt["printDirectlyToPrinter"], bool)
        assert isinstance(prnt["autoPrintPickBatchList"], bool)

        # miscSettings
        misc = data["miscSettings"]
        assert isinstance(misc["trackInductionLocation"], bool)
        assert isinstance(misc["inductionLocation"], str)
        assert isinstance(misc["stageUsingBulkPro"], bool)
        assert isinstance(misc["stageVelocityCode"], str)
        assert isinstance(misc["defaultSuperBatchSize"], int)
        assert isinstance(misc["confirmSuperBatch"], bool)
        assert isinstance(misc["superBatchFilter"], str)

        # reelTracking
        reel = data["reelTracking"]
        assert isinstance(reel["userField1"], str)
        assert isinstance(reel["userField10"], str)
        assert isinstance(reel["orderNumberPrefix"], str)

        # pickToteInductionSettings
        pick_tote = data["pickToteInductionSettings"]
        assert isinstance(pick_tote["maxQuantityPerToteNonSuperBatch"], int)
        assert isinstance(pick_tote["maxQuantityPerToteSuperBatch"], int)
        assert isinstance(pick_tote["defaultZoneGroup"], str)
        assert isinstance(pick_tote["displayToastMessages"], bool)

        # autoPrintPutAway
        auto_print = data["autoPrintPutAway"]
        assert isinstance(auto_print["autoPrintPutAwayLabel"], bool)
        assert isinstance(auto_print["autoPrintPutAwayLabelsFilterField"], str)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_induction_settings_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                InductionSettingsTestData.ENDPOINT_INDUCTION,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    InductionSettingsTestData.STATUS_UNAUTHORIZED,
                    InductionSettingsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

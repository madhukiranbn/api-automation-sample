"""
Test cases for GET Workstation Setup API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.workstation_preferences_test_data import (
    WorkstationPreferencesTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestWorkstationSetupAPI:
    """Tests for GET /api/settings/workstations/setup."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_setup_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] is None
        assert json_data["errorCode"] is None
        assert "data" in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_setup_response_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "success" in json_data
        assert "data" in json_data
        assert "message" in json_data
        assert "errorCode" in json_data

        assert "workstationSettings" in json_data["data"]
        assert "toteManagement" in json_data["data"]
        assert "locationAssignmentFunctions" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_setup_workstation_settings_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        workstation_settings = json_data["data"]["workstationSettings"]

        expected_fields = [
            "printReportLocation",
            "printLabelLocation",
            "scanVerifyPicks",
            "scanVerifyPutAways",
            "scanVerifyCounts",
            "podNumberConnectedTo",
            "storageContainerControl",
            "addInventoryMapLocation",
            "cartonFlowZoneConnectedTo",
        ]

        for field in expected_fields:
            assert field in workstation_settings

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_setup_tote_management_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        tote_management = json_data["data"]["toteManagement"]

        expected_fields = [
            "carouselPickToteManifest",
            "pickToTotes",
            "putAwayFromTotes",
            "autoPrintToteLabels",
            "batchCarouselPutAway",
            "batchHotPutAway",
            "offCarouselPickToteManifest",
            "autoPrintOffCarouselPickToteManifest",
        ]

        for field in expected_fields:
            assert field in tote_management

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_setup_location_assignment_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        location_assignment = json_data["data"]["locationAssignmentFunctions"]

        expected_fields = [
            "locationAssignSingleOrderSelection",
            "printReprocessReportAfterAllocation",
            "printPickLabelForEachPick",
            "printPickLabelBatch",
            "pickLocationsAssignedBy",
            "displayBulkCountsQuantity",
            "autoCompleteBackOrder",
            "createSapLocationChangeTransactions",
        ]

        for field in expected_fields:
            assert field in location_assignment

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_setup_data_types(
        self,
        settings_client,
    ):
        response = settings_client.get(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        workstation_settings = json_data["data"]["workstationSettings"]
        tote_management = json_data["data"]["toteManagement"]
        location_assignment = json_data["data"]["locationAssignmentFunctions"]

        assert isinstance(workstation_settings["printReportLocation"], str)
        assert isinstance(workstation_settings["printLabelLocation"], str)
        assert isinstance(workstation_settings["scanVerifyPicks"], bool)
        assert isinstance(workstation_settings["scanVerifyPutAways"], bool)
        assert isinstance(workstation_settings["scanVerifyCounts"], bool)
        assert isinstance(workstation_settings["podNumberConnectedTo"], int)
        assert isinstance(workstation_settings["storageContainerControl"], bool)
        assert isinstance(workstation_settings["addInventoryMapLocation"], bool)
        assert isinstance(workstation_settings["cartonFlowZoneConnectedTo"], str)

        assert isinstance(tote_management["carouselPickToteManifest"], bool)
        assert isinstance(tote_management["pickToTotes"], bool)
        assert isinstance(tote_management["putAwayFromTotes"], bool)
        assert isinstance(tote_management["autoPrintToteLabels"], bool)
        assert isinstance(tote_management["batchCarouselPutAway"], bool)
        assert isinstance(tote_management["batchHotPutAway"], str)
        assert isinstance(tote_management["offCarouselPickToteManifest"], bool)
        assert isinstance(
            tote_management["autoPrintOffCarouselPickToteManifest"],
            bool,
        )

        assert isinstance(
            location_assignment["locationAssignSingleOrderSelection"],
            bool,
        )
        assert isinstance(
            location_assignment["printReprocessReportAfterAllocation"],
            bool,
        )
        assert isinstance(location_assignment["printPickLabelForEachPick"], bool)
        assert isinstance(location_assignment["printPickLabelBatch"], bool)
        assert isinstance(location_assignment["pickLocationsAssignedBy"], str)
        assert isinstance(location_assignment["displayBulkCountsQuantity"], str)
        assert isinstance(location_assignment["autoCompleteBackOrder"], bool)
        assert isinstance(
            location_assignment["createSapLocationChangeTransactions"],
            bool,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstation_setup_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationPreferencesTestData.STATUS_UNAUTHORIZED,
                    WorkstationPreferencesTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
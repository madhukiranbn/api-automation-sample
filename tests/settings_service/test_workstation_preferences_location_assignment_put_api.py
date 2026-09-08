"""
Test cases for Location Assignment APIs.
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


class TestLocationAssignmentAPI:
    """Tests for Location Assignment APIs."""


    @pytest.mark.api
    @pytest.mark.put
    def test_update_location_assignment_and_verify_using_get(
        self,
        settings_client,
    ):
        payload = WorkstationPreferencesTestData.VALID_LOCATION_ASSIGNMENT_PAYLOAD

        put_response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_LOCATION_ASSIGNMENT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        get_response = settings_client.get(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            get_response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        location_assignment = get_json["data"]["locationAssignmentFunctions"]

        assert (
            location_assignment["locationAssignSingleOrderSelection"]
            == payload["locationAssignSingleOrderSelection"]
        )
        assert (
            location_assignment["printReprocessReportAfterAllocation"]
            == payload["printReprocessReportAfterAllocation"]
        )
        assert (
            location_assignment["printPickLabelForEachPick"]
            == payload["printPickLabelForEachPick"]
        )
        # assert (
        #     location_assignment["printPickLabelBatch"]
        #     == payload["printPickLabelBatch"]
        # )
        assert (
            location_assignment["pickLocationsAssignedBy"]
            == payload["pickLocationsAssignedBy"]
        )
        assert (
            location_assignment["displayBulkCountsQuantity"]
            == payload["displayBulkCountsQuantity"]
        )
        assert (
            location_assignment["autoCompleteBackOrder"]
            == payload["autoCompleteBackOrder"]
        )
        assert (
            location_assignment["createSapLocationChangeTransactions"]
            == payload["createSapLocationChangeTransactions"]
        )



    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_location_assignment_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        payload = WorkstationPreferencesTestData.VALID_LOCATION_ASSIGNMENT_PAYLOAD

        response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_LOCATION_ASSIGNMENT,
            json=payload,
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
        assert json_data["data"] is True
        assert json_data["message"] == "Location assignment functions updated."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_location_assignment_response_structure(
        self,
        settings_client,
    ):
        payload = WorkstationPreferencesTestData.VALID_LOCATION_ASSIGNMENT_PAYLOAD

        response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_LOCATION_ASSIGNMENT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationPreferencesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationPreferencesTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_location_assignment_with_empty_payload_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_LOCATION_ASSIGNMENT,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationPreferencesTestData.STATUS_OK,
                WorkstationPreferencesTestData.STATUS_BAD_REQUEST,
                422,
                WorkstationPreferencesTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_location_assignment_with_no_body_returns_400(
        self,
        settings_client,
    ):
        response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_LOCATION_ASSIGNMENT,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationPreferencesTestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_location_assignment_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = WorkstationPreferencesTestData.VALID_LOCATION_ASSIGNMENT_PAYLOAD

        try:
            response = client.put(
                WorkstationPreferencesTestData.ENDPOINT_LOCATION_ASSIGNMENT,
                json=payload,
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
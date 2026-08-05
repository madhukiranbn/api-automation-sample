"""
Test cases for Workstation Preferences Settings APIs.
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


class TestWorkstationPreferencesAPI:
    """Tests for Workstation Preferences APIs."""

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
        assert "data" in json_data
        assert "workstationSettings" in json_data["data"]
        assert "toteManagement" in json_data["data"]
        assert "locationAssignmentFunctions" in json_data["data"]
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_workstation_settings_returns_success(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        payload = WorkstationPreferencesTestData.VALID_WORKSTATION_PAYLOAD

        response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATIONS,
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
        assert json_data["message"] == "Workstation settings updated."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_update_workstation_settings_and_verify_using_get(
        self,
        settings_client,
    ):
        payload = WorkstationPreferencesTestData.VALID_WORKSTATION_PAYLOAD

        put_response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATIONS,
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

        workstation_settings = get_json["data"]["workstationSettings"]

        assert (
            workstation_settings["printReportLocation"]
            == payload["printReportLocation"]
        )
        assert (
            workstation_settings["printLabelLocation"]
            == payload["printLabelLocation"]
        )
        assert workstation_settings["scanVerifyPicks"] == payload["scanVerifyPicks"]
        assert (
            workstation_settings["scanVerifyPutAways"]
            == payload["scanVerifyPutAways"]
        )
        assert workstation_settings["scanVerifyCounts"] == payload["scanVerifyCounts"]
        assert (
            workstation_settings["podNumberConnectedTo"]
            == payload["podNumberConnectedTo"]
        )
        assert (
            workstation_settings["storageContainerControl"]
            == payload["storageContainerControl"]
        )
        assert (
            workstation_settings["addInventoryMapLocation"]
            == payload["addInventoryMapLocation"]
        )
        assert (
            workstation_settings["cartonFlowZoneConnectedTo"]
            == payload["cartonFlowZoneConnectedTo"]
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_workstation_settings_with_empty_payload_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATIONS,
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
    def test_update_workstation_settings_with_no_body_returns_400(
        self,
        settings_client,
    ):
        response = settings_client.put(
            WorkstationPreferencesTestData.ENDPOINT_WORKSTATIONS,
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

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_workstation_settings_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = WorkstationPreferencesTestData.VALID_WORKSTATION_PAYLOAD

        try:
            response = client.put(
                WorkstationPreferencesTestData.ENDPOINT_WORKSTATIONS,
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
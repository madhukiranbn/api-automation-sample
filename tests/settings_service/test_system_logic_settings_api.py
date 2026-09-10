"""
Test cases for System Logic Settings APIs.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.system_logic_settings_test_data import (
    SystemLogicSettingsTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client."""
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


class TestSystemLogicSettingsAPI:
    """Tests for PUT /api/settings/system/system-logic-settings."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_system_logic_settings_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        payload = (
            SystemLogicSettingsTestData
            .VALID_SYSTEM_LOGIC_SETTINGS_PAYLOAD
        )

        response = settings_client.put(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemLogicSettingsTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = (
            ResponseValidator
            .validate_json_response(response)
        )

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert (
            json_data["message"]
            == "System logic preferences updated successfully."
        )
        assert json_data["errorCode"] is None

class TestSystemLogicSettingsVerificationAPI:
    @pytest.mark.api
    @pytest.mark.put
    def test_update_system_logic_settings_and_verify_using_get(
        self,
        settings_client,
    ):
        payload = (
            SystemLogicSettingsTestData
            .VALID_SYSTEM_LOGIC_SETTINGS_PAYLOAD
        )

        # PUT API
        put_response = settings_client.put(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            SystemLogicSettingsTestData.STATUS_OK,
        )

        # GET API
        get_response = settings_client.get(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
        )

        ResponseValidator.validate_status_code(
            get_response,
            SystemLogicSettingsTestData.STATUS_OK,
        )

        get_json = (
            ResponseValidator
            .validate_json_response(get_response)
        )

        logic_settings = get_json["data"]

        assert (
            logic_settings["fifoPickAcrossWarehouse"]
            == payload["fifoPickAcrossWarehouse"]
        )

        assert (
            logic_settings["replenishDedicatedOnly"]
            == payload["replenishDedicatedOnly"]
        )

        assert (
            logic_settings["otTempToOtPending"]
            == payload["otTempToOtPending"]
        )

        assert (
            logic_settings["zeroLocationQuantityCheck"]
            == payload["zeroLocationQuantityCheck"]
        )

        assert (
            logic_settings["requireHotReasons"]
            == payload["requireHotReasons"]
        )

        assert (
            logic_settings["distinctKitOrders"]
            == payload["distinctKitOrders"]
        )

        assert (
            logic_settings["bulkBatchId"]
            == payload["bulkBatchId"]
        )

        assert (
            logic_settings["carouselBatchId"]
            == payload["carouselBatchId"]
        )

        assert (
            logic_settings["printReplenPutLabels"]
            == payload["printReplenPutLabels"]
        )

        assert (
            logic_settings["generateQuarantineTransactions"]
            == payload["generateQuarantineTransactions"]
        )

        assert (
            logic_settings["shortPickFindNewLocation"]
            == payload["shortPickFindNewLocation"]
        )

        assert (
            logic_settings["quickPicks"]
            == payload["quickPicks"]
        )

        assert (
            logic_settings["defaultQuickPicks"]
            == payload["defaultQuickPicks"]
        )

        assert (
            logic_settings["printReprocessReportAfterAllocation"]
            == payload["printReprocessReportAfterAllocation"]
        )

        assert (
            logic_settings["pickType"]
            == payload["pickType"]
        )

        assert (
            logic_settings["nextToteId"]
            == payload["nextToteId"]
        )

        assert (
            logic_settings["nextSerialNumber"]
            == payload["nextSerialNumber"]
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_system_logic_settings_response_structure(
        self,
        settings_client,
    ):
        payload = (
            SystemLogicSettingsTestData
            .VALID_SYSTEM_LOGIC_SETTINGS_PAYLOAD
        )

        response = settings_client.put(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemLogicSettingsTestData.STATUS_OK,
        )

        json_data = (
            ResponseValidator
            .validate_json_response(response)
        )

        for field in (
            SystemLogicSettingsTestData
            .EXPECTED_TOP_LEVEL_FIELDS
        ):
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_system_logic_settings_with_empty_payload_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.put(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                SystemLogicSettingsTestData.STATUS_OK,
                SystemLogicSettingsTestData.STATUS_BAD_REQUEST,
                SystemLogicSettingsTestData.STATUS_UNPROCESSABLE_ENTITY,
                SystemLogicSettingsTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_system_logic_settings_with_no_body_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.put(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                SystemLogicSettingsTestData.STATUS_BAD_REQUEST,
                SystemLogicSettingsTestData.STATUS_UNPROCESSABLE_ENTITY,
                415,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_system_logic_settings_without_auth_returns_401(
        self,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        payload = (
            SystemLogicSettingsTestData
            .VALID_SYSTEM_LOGIC_SETTINGS_PAYLOAD
        )

        try:
            response = client.put(
                SystemLogicSettingsTestData
                .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    SystemLogicSettingsTestData.STATUS_UNAUTHORIZED,
                    SystemLogicSettingsTestData.STATUS_FORBIDDEN,
                ],
            )

        finally:
            client.close()
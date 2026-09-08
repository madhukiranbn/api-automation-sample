"""
Test cases for GET System Logic Settings API.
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


class TestGetSystemLogicSettingsAPI:
    """Tests for GET /api/settings/system/system-logic-settings."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_system_logic_settings_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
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
        assert "data" in json_data
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_system_logic_settings_response_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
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
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_system_logic_settings_data_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemLogicSettingsTestData.STATUS_OK,
        )

        json_data = (
            ResponseValidator
            .validate_json_response(response)
        )

        logic_settings = json_data["data"]

        for field in (
            SystemLogicSettingsTestData
            .EXPECTED_SYSTEM_LOGIC_FIELDS
        ):
            assert field in logic_settings

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_system_logic_settings_data_types(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemLogicSettingsTestData.STATUS_OK,
        )

        json_data = (
            ResponseValidator
            .validate_json_response(response)
        )

        logic_settings = json_data["data"]

        assert isinstance(
            logic_settings["fifoPickAcrossWarehouse"],
            bool,
        )

        assert isinstance(
            logic_settings["replenishDedicatedOnly"],
            bool,
        )

        assert isinstance(
            logic_settings["otTempToOtPending"],
            bool,
        )

        assert isinstance(
            logic_settings["zeroLocationQuantityCheck"],
            bool,
        )

        assert isinstance(
            logic_settings["requireHotReasons"],
            bool,
        )

        assert isinstance(
            logic_settings["distinctKitOrders"],
            bool,
        )

        assert isinstance(
            logic_settings["bulkBatchId"],
            bool,
        )

        assert isinstance(
            logic_settings["carouselBatchId"],
            bool,
        )

        assert isinstance(
            logic_settings["printReplenPutLabels"],
            bool,
        )

        assert isinstance(
            logic_settings["generateQuarantineTransactions"],
            bool,
        )

        assert isinstance(
            logic_settings["shortPickFindNewLocation"],
            bool,
        )

        assert isinstance(
            logic_settings["quickPicks"],
            bool,
        )

        assert isinstance(
            logic_settings["defaultQuickPicks"],
            bool,
        )

        assert isinstance(
            logic_settings["printReprocessReportAfterAllocation"],
            bool,
        )

        assert isinstance(
            logic_settings["pickType"],
            str,
        )

        assert isinstance(
            logic_settings["nextToteId"],
            int,
        )

        assert isinstance(
            logic_settings["nextSerialNumber"],
            int,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.performance
    def test_get_system_logic_settings_performance(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            SystemLogicSettingsTestData
            .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemLogicSettingsTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_system_logic_settings_without_auth_returns_401(
        self,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = client.get(
                SystemLogicSettingsTestData
                .ENDPOINT_SYSTEM_LOGIC_SETTINGS,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    SystemLogicSettingsTestData
                    .STATUS_UNAUTHORIZED,

                    SystemLogicSettingsTestData
                    .STATUS_FORBIDDEN,
                ],
            )

        finally:
            client.close()
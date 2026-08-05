"""
Test cases for PUT Induction Reel Tracking Settings API.
PUT /api/settings/induction/reel-tracking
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


class TestPutInductionReelTrackingSettingsAPI:
    """Tests for PUT /api/settings/induction/reel-tracking."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_induction_reel_tracking_settings_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Update induction reel tracking settings with valid payload."""
        payload = InductionSettingsTestData.get_valid_reel_tracking_payload()

        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_REEL_TRACKING,
            json=payload,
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
        assert json_data["data"] is True
        assert json_data["message"] == InductionSettingsTestData.PUT_REEL_TRACKING_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_induction_reel_tracking_settings_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response structure fields."""
        payload = InductionSettingsTestData.get_valid_reel_tracking_payload()

        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_REEL_TRACKING,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in InductionSettingsTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_induction_reel_tracking_settings_persists_via_get(
        self,
        settings_client,
    ):
        """Positive: After PUT, GET should reflect the updated reel tracking settings."""
        payload = InductionSettingsTestData.get_valid_reel_tracking_payload()

        put_response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_REEL_TRACKING,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            InductionSettingsTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(put_response)
        assert put_json["success"] is True

        get_response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            get_response,
            InductionSettingsTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        reel = get_json["data"]["reelTracking"]

        assert reel["userField1"] == payload["userField1"]
        assert reel["userField10"] == payload["userField10"]
        assert reel["orderNumberPrefix"] == payload["orderNumberPrefix"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_induction_reel_tracking_settings_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_REEL_TRACKING,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InductionSettingsTestData.STATUS_BAD_REQUEST,
                InductionSettingsTestData.STATUS_UNPROCESSABLE_ENTITY,
                InductionSettingsTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_induction_reel_tracking_settings_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send request with no body — expects 400/415/422."""
        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_REEL_TRACKING,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InductionSettingsTestData.STATUS_BAD_REQUEST,
                415,
                InductionSettingsTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_induction_reel_tracking_settings_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = InductionSettingsTestData.get_valid_reel_tracking_payload()

        try:
            response = client.put(
                InductionSettingsTestData.ENDPOINT_INDUCTION_REEL_TRACKING,
                json=payload,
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

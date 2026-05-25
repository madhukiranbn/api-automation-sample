"""
Test cases for Tote Management APIs.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.tote_management_test_data import (
    ToteManagementTestData,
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


class TestToteManagementAPI:
    """Tests for Tote Management APIs."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    def test_update_tote_management_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        payload = ToteManagementTestData.VALID_TOTE_MANAGEMENT_PAYLOAD

        response = settings_client.put(
            ToteManagementTestData.ENDPOINT_TOTE_MANAGEMENT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ToteManagementTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == "Tote management updated."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_update_tote_management_and_verify_using_get(
        self,
        settings_client,
    ):
        payload = ToteManagementTestData.VALID_TOTE_MANAGEMENT_PAYLOAD

        put_response = settings_client.put(
            ToteManagementTestData.ENDPOINT_TOTE_MANAGEMENT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            ToteManagementTestData.STATUS_OK,
        )

        get_response = settings_client.get(
            ToteManagementTestData.ENDPOINT_WORKSTATION_SETUP,
        )

        ResponseValidator.validate_status_code(
            get_response,
            ToteManagementTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        tote_management = get_json["data"]["toteManagement"]

        assert tote_management["pickToTotes"] == payload["pickToTotes"]
        assert tote_management["putAwayFromTotes"] == payload["putAwayFromTotes"]
        assert (
            tote_management["autoPrintToteLabels"]
            == payload["autoPrintToteLabels"]
        )
        assert (
            tote_management["batchCarouselPutAway"]
            == payload["batchCarouselPutAway"]
        )
        assert tote_management["batchHotPutAway"] == payload["batchHotPutAway"]
        assert (
            tote_management["carouselPickToteManifest"]
            == payload["carouselPickToteManifest"]
        )
        assert (
            tote_management["offCarouselPickToteManifest"]
            == payload["offCarouselPickToteManifest"]
        )
        assert (
            tote_management["autoPrintOffCarouselPickToteManifest"]
            == payload["autoPrintOffCarouselPickToteManifest"]
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_tote_management_response_structure(
        self,
        settings_client,
    ):
        payload = ToteManagementTestData.VALID_TOTE_MANAGEMENT_PAYLOAD

        response = settings_client.put(
            ToteManagementTestData.ENDPOINT_TOTE_MANAGEMENT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ToteManagementTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in ToteManagementTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    def test_update_tote_management_with_empty_payload(
        self,
        settings_client,
    ):
        response = settings_client.put(
            ToteManagementTestData.ENDPOINT_TOTE_MANAGEMENT,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ToteManagementTestData.STATUS_OK,
                ToteManagementTestData.STATUS_BAD_REQUEST,
                422,
                ToteManagementTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_tote_management_with_no_body_returns_400(
        self,
        settings_client,
    ):
        response = settings_client.put(
            ToteManagementTestData.ENDPOINT_TOTE_MANAGEMENT,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ToteManagementTestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    def test_update_tote_management_without_auth_returns_401(self):
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop("Authorization", None)

        payload = ToteManagementTestData.VALID_TOTE_MANAGEMENT_PAYLOAD

        try:
            response = client.put(
                ToteManagementTestData.ENDPOINT_TOTE_MANAGEMENT,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    ToteManagementTestData.STATUS_UNAUTHORIZED,
                    ToteManagementTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
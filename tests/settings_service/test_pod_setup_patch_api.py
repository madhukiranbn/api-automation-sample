"""
Test cases for PATCH Pod Setup API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.pod_setup_test_data import PodSetupTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestPatchPodSetupAPI:
    """Tests for PATCH /api/settings/system/pod-setup."""

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_patch_pod_setup_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        payload = PodSetupTestData.VALID_PATCH_POD_SETUP_PAYLOAD

        response = settings_client.patch(
            PodSetupTestData.ENDPOINT_POD_SETUP,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, PodSetupTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_fast)

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == "POD setup (OS-filter) updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT: PATCH /api/settings/system/pod-setup returns "
            "success=True but GET does not reflect the updated field values. "
            "Field name mismatch between request (redField) and response "
            "(osFieldNameRed) indicates persistence is broken on the backend."
        ),
    )
    def test_patch_pod_setup_and_verify_using_get(
        self,
        settings_client,
    ):
        payload = PodSetupTestData.VALID_PATCH_POD_SETUP_PAYLOAD

        patch_response = settings_client.patch(
            PodSetupTestData.ENDPOINT_POD_SETUP,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            patch_response,
            PodSetupTestData.STATUS_OK,
        )

        get_response = settings_client.get(PodSetupTestData.ENDPOINT_POD_SETUP)

        ResponseValidator.validate_status_code(
            get_response,
            PodSetupTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)
        pod_setup = get_json["data"]

        assert pod_setup["orderSort"] == payload["orderSort"]
        assert pod_setup["cartonFlowDisplay"] == payload["cartonFlowDisplay"]
        assert pod_setup["autoDisplayImage"] == payload["autoDisplayImage"]
        assert pod_setup["osFieldNameRed"] == payload["redField"]
        assert pod_setup["osTextRed"] == payload["redCriteria"]
        assert pod_setup["osFieldNameGreen"] == payload["greenField"]
        assert pod_setup["osTextGreen"] == payload["greenCriteria"]
        assert pod_setup["osFieldNameBlue"] == payload["blueField"]
        assert pod_setup["osTextBlue"] == payload["blueCriteria"]

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_pod_setup_with_empty_payload_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.patch(
            PodSetupTestData.ENDPOINT_POD_SETUP,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PodSetupTestData.STATUS_OK,
                PodSetupTestData.STATUS_BAD_REQUEST,
                PodSetupTestData.STATUS_UNPROCESSABLE_ENTITY,
                PodSetupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_pod_setup_with_no_body_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.patch(
            PodSetupTestData.ENDPOINT_POD_SETUP,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PodSetupTestData.STATUS_BAD_REQUEST,
                PodSetupTestData.STATUS_UNPROCESSABLE_ENTITY,
                415,
            ],
        )

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.security
    @pytest.mark.negative
    def test_patch_pod_setup_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.patch(
                PodSetupTestData.ENDPOINT_POD_SETUP,
                json=PodSetupTestData.VALID_PATCH_POD_SETUP_PAYLOAD,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    PodSetupTestData.STATUS_UNAUTHORIZED,
                    PodSetupTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
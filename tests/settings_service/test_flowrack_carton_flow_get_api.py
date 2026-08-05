"""
API tests for retrieving the current FlowRack workstation setting.

Endpoint:
    GET /api/settings/workstations/carton-flow

Base URL:
    config.base_url_settings_qa

Expected successful response:

{
    "success": true,
    "data": {
        "cartonFlowId": ""
    },
    "message": null,
    "errorCode": null
}
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.flowrack_settings_test_data import (
    FlowRackSettingsTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="class")
def get_flowrack_client() -> APIClient:
    """Create an authenticated Settings Service API client."""
    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.mark.endpoint(
    "GET /api/settings/workstations/carton-flow"
)
@pytest.mark.service("FlowRackSettings")
class TestGetFlowRackCartonFlowAPI:
    """Tests for GET /api/settings/workstations/carton-flow."""

    # ------------------------------------------------------------------ #
    # Internal helper
    # ------------------------------------------------------------------ #

    @staticmethod
    def _get_flowrack_response(
        settings_client: APIClient,
    ) -> dict:
        """Call the FlowRack endpoint and return validated JSON."""
        response = settings_client.get(
            FlowRackSettingsTestData
            .ENDPOINT_GET_FLOWRACK_CARTON_FLOW,
        )

        ResponseValidator.validate_status_code(
            response,
            FlowRackSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert isinstance(json_data, dict), (
            f"Expected response JSON to be a dictionary, "
            f"got {type(json_data).__name__}."
        )

        return json_data

    # ------------------------------------------------------------------ #
    # Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_returns_200(
        self,
        get_flowrack_client,
        performance_threshold_standard,
    ):
        """FlowRack GET should return HTTP 200."""
        response = get_flowrack_client.get(
            FlowRackSettingsTestData
            .ENDPOINT_GET_FLOWRACK_CARTON_FLOW,
        )

        ResponseValidator.validate_status_code(
            response,
            FlowRackSettingsTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

    # ------------------------------------------------------------------ #
    # Response envelope
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_response_structure(
        self,
        get_flowrack_client,
    ):
        """Validate top-level response fields."""
        json_data = self._get_flowrack_response(
            get_flowrack_client,
        )

        expected_fields = set(
            FlowRackSettingsTestData.EXPECTED_TOP_LEVEL_FIELDS
        )
        actual_fields = set(json_data.keys())

        assert expected_fields <= actual_fields, (
            "FlowRack GET response is missing expected fields. "
            f"Expected at least {expected_fields}, "
            f"received {actual_fields}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_success_is_true(
        self,
        get_flowrack_client,
    ):
        """Validate success=True."""
        json_data = self._get_flowrack_response(
            get_flowrack_client,
        )

        assert json_data.get("success") is True, (
            f"Expected success=True, "
            f"got {json_data.get('success')}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_data_structure(
        self,
        get_flowrack_client,
    ):
        """Validate the FlowRack data object structure."""
        json_data = self._get_flowrack_response(
            get_flowrack_client,
        )

        data = json_data.get("data")

        assert isinstance(data, dict), (
            f"Expected data to be a dictionary, "
            f"got {type(data).__name__}."
        )

        expected_fields = set(
            FlowRackSettingsTestData
            .EXPECTED_CARTON_FLOW_DATA_FIELDS
        )
        actual_fields = set(data.keys())

        assert expected_fields <= actual_fields, (
            "FlowRack data is missing expected fields. "
            f"Expected at least {expected_fields}, "
            f"received {actual_fields}."
        )

    # ------------------------------------------------------------------ #
    # cartonFlowId validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_id_is_string(
        self,
        get_flowrack_client,
    ):
        """Validate cartonFlowId is returned as a string."""
        json_data = self._get_flowrack_response(
            get_flowrack_client,
        )

        carton_flow_id = json_data["data"].get("cartonFlowId")

        assert isinstance(carton_flow_id, str), (
            f"Expected cartonFlowId to be a string, "
            f"got {type(carton_flow_id).__name__}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_id_allows_empty_string(
        self,
        get_flowrack_client,
    ):
        """
        Validate cartonFlowId may be an empty string.

        Current QA response returns:
            "cartonFlowId": ""
        """
        json_data = self._get_flowrack_response(
            get_flowrack_client,
        )

        carton_flow_id = json_data["data"]["cartonFlowId"]

        assert isinstance(carton_flow_id, str), (
            "cartonFlowId should be a string, including when empty."
        )

    # ------------------------------------------------------------------ #
    # Message and error code
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_message_is_null_or_string(
        self,
        get_flowrack_client,
    ):
        """Validate the message field type."""
        json_data = self._get_flowrack_response(
            get_flowrack_client,
        )

        message = json_data.get("message")

        assert message is None or isinstance(message, str), (
            f"Expected message to be a string or None, "
            f"got {type(message).__name__}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_error_code_is_null_or_string(
        self,
        get_flowrack_client,
    ):
        """Validate the errorCode field type."""
        json_data = self._get_flowrack_response(
            get_flowrack_client,
        )

        error_code = json_data.get("errorCode")

        assert error_code is None or isinstance(error_code, str), (
            f"Expected errorCode to be a string or None, "
            f"got {type(error_code).__name__}."
        )

    # ------------------------------------------------------------------ #
    # Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_flowrack_without_auth_is_rejected(self):
        """Unauthenticated FlowRack GET should return 401 or 403."""
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = client.get(
                FlowRackSettingsTestData
                .ENDPOINT_GET_FLOWRACK_CARTON_FLOW,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    FlowRackSettingsTestData.STATUS_UNAUTHORIZED,
                    FlowRackSettingsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
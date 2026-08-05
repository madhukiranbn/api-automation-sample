"""
API tests for creating or updating the FlowRack workstation setting.

PUT endpoint:
PUT /api/settings/workstations/carton-flow

GET endpoint:
GET /api/settings/workstations/carton-flow

The PUT API accepts a nullable string cartonFlowId. After updating the
setting, the GET endpoint is used to verify that the value was persisted.
The original setting is restored after every modifying test.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from utils.validators import ResponseValidator

from test_data.settings_service.flowrack_settings_test_data import (
    FlowRackSettingsTestData,
)


@pytest.fixture(scope="function")
def put_flowrack_client():
    """Create an authenticated Settings API client."""

    settings_client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    settings_client.set_auth_token(token)

    yield settings_client

    settings_client.close()
    auth_service.close()


@pytest.mark.endpoint(
    "PUT /api/settings/workstations/carton-flow"
)
@pytest.mark.service("FlowRackSettings")
class TestPutFlowRackCartonFlowAPI:
    """Tests for creating or updating the FlowRack setting."""

    TEST_CARTON_FLOW_ID = "ABCD123"
    ALTERNATE_CARTON_FLOW_ID = "FLOWRACK-TEST-456"

    @staticmethod
    def _get_current_flowrack_response(settings_client):
        """Return the validated current FlowRack setting response."""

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

        assert json_data["success"] is True
        assert "data" in json_data

        return json_data

    @classmethod
    def _get_current_flowrack_id(cls, settings_client):
        """Return the currently configured cartonFlowId."""

        json_data = cls._get_current_flowrack_response(
            settings_client,
        )

        data = json_data.get("data")

        if data is None:
            return None

        return data.get("cartonFlowId")

    @staticmethod
    def _update_flowrack(settings_client, carton_flow_id):
        """Create or update the FlowRack workstation setting."""

        payload = {
            "cartonFlowId": carton_flow_id,
        }

        return settings_client.put(
            FlowRackSettingsTestData
            .ENDPOINT_PUT_FLOWRACK_CARTON_FLOW,
            json=payload,
        )

    @classmethod
    def _restore_original_flowrack(
        cls,
        settings_client,
        original_carton_flow_id,
    ):
        """Restore the original FlowRack setting."""

        response = cls._update_flowrack(
            settings_client,
            original_carton_flow_id,
        )

        ResponseValidator.validate_status_code(
            response,
            FlowRackSettingsTestData.STATUS_OK,
        )

        restored_id = cls._get_current_flowrack_id(
            settings_client,
        )

        assert restored_id == original_carton_flow_id, (
            "Failed to restore the original FlowRack setting. "
            f"Expected {original_carton_flow_id!r}, "
            f"received {restored_id!r}."
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_put_flowrack_carton_flow_returns_200(
        self,
        put_flowrack_client,
    ):
        """Smoke: PUT should accept a string cartonFlowId."""

        settings_client = put_flowrack_client

        original_id = self._get_current_flowrack_id(
            settings_client,
        )

        try:
            response = self._update_flowrack(
                settings_client,
                self.TEST_CARTON_FLOW_ID,
            )

            ResponseValidator.validate_status_code(
                response,
                FlowRackSettingsTestData.STATUS_OK,
            )
        finally:
            self._restore_original_flowrack(
                settings_client,
                original_id,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_flowrack_carton_flow_response_structure(
        self,
        put_flowrack_client,
    ):
        """Validate the PUT response structure."""

        settings_client = put_flowrack_client

        original_id = self._get_current_flowrack_id(
            settings_client,
        )

        try:
            response = self._update_flowrack(
                settings_client,
                self.TEST_CARTON_FLOW_ID,
            )

            ResponseValidator.validate_status_code(
                response,
                FlowRackSettingsTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            expected_fields = {
                "success",
                "data",
                "message",
                "errorCode",
            }

            assert expected_fields <= set(json_data.keys()), (
                "FlowRack PUT response is missing expected fields. "
                f"Expected {expected_fields}, "
                f"received {set(json_data.keys())}."
            )
        finally:
            self._restore_original_flowrack(
                settings_client,
                original_id,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_flowrack_carton_flow_success_is_true(
        self,
        put_flowrack_client,
    ):
        """Validate success=True after a valid PUT request."""

        settings_client = put_flowrack_client

        original_id = self._get_current_flowrack_id(
            settings_client,
        )

        try:
            response = self._update_flowrack(
                settings_client,
                self.TEST_CARTON_FLOW_ID,
            )

            ResponseValidator.validate_status_code(
                response,
                FlowRackSettingsTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data["success"] is True
        finally:
            self._restore_original_flowrack(
                settings_client,
                original_id,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_flowrack_carton_flow_data_is_true(
        self,
        put_flowrack_client,
    ):
        """Validate the PUT response data indicates success."""

        settings_client = put_flowrack_client

        original_id = self._get_current_flowrack_id(
            settings_client,
        )

        try:
            response = self._update_flowrack(
                settings_client,
                self.TEST_CARTON_FLOW_ID,
            )

            ResponseValidator.validate_status_code(
                response,
                FlowRackSettingsTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data["data"] is True
        finally:
            self._restore_original_flowrack(
                settings_client,
                original_id,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_flowrack_accepts_empty_string(
        self,
        put_flowrack_client,
    ):
        """
        Validate an empty cartonFlowId is accepted.

        The backend treats an empty string as an unchanged value.
        """

        settings_client = put_flowrack_client

        original_id = self._get_current_flowrack_id(
            settings_client,
        )

        try:
            response = self._update_flowrack(
                settings_client,
                "",
            )

            ResponseValidator.validate_status_code(
                response,
                FlowRackSettingsTestData.STATUS_OK,
            )

            json_data = (
                ResponseValidator.validate_json_response(
                    response,
                )
            )

            assert json_data["success"] is True
            assert json_data["data"] is True

        finally:
            self._restore_original_flowrack(
                settings_client,
                original_id,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_flowrack_carton_flow_persists_selected_id(
        self,
        put_flowrack_client,
    ):
        """Validate PUT persists the supplied cartonFlowId."""

        settings_client = put_flowrack_client

        original_id = self._get_current_flowrack_id(
            settings_client,
        )

        try:
            response = self._update_flowrack(
                settings_client,
                self.TEST_CARTON_FLOW_ID,
            )

            ResponseValidator.validate_status_code(
                response,
                FlowRackSettingsTestData.STATUS_OK,
            )

            saved_id = self._get_current_flowrack_id(
                settings_client,
            )

            assert saved_id == self.TEST_CARTON_FLOW_ID, (
                "FlowRack PUT did not persist cartonFlowId. "
                f"Expected {self.TEST_CARTON_FLOW_ID!r}, "
                f"received {saved_id!r}."
            )
        finally:
            self._restore_original_flowrack(
                settings_client,
                original_id,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "carton_flow_id",
        [
            "ABCD123",
            "FLOWRACK-001",
            "3491",
            "carton-flow-test-value",
        ],
    )
    def test_put_flowrack_accepts_valid_string_values(
        self,
        put_flowrack_client,
        carton_flow_id,
    ):
        """Validate different string cartonFlowId values are persisted."""

        settings_client = put_flowrack_client

        original_id = self._get_current_flowrack_id(
            settings_client,
        )

        try:
            response = self._update_flowrack(
                settings_client,
                carton_flow_id,
            )

            ResponseValidator.validate_status_code(
                response,
                FlowRackSettingsTestData.STATUS_OK,
            )

            saved_id = self._get_current_flowrack_id(
                settings_client,
            )

            assert saved_id == carton_flow_id, (
                "FlowRack PUT did not persist cartonFlowId. "
                f"Expected {carton_flow_id!r}, "
                f"received {saved_id!r}."
            )
        finally:
            self._restore_original_flowrack(
                settings_client,
                original_id,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_flowrack_with_null_id_is_rejected(
        self,
        put_flowrack_client,
    ):
        """Validate null cartonFlowId is rejected."""

        settings_client = put_flowrack_client

        response = settings_client.put(
            FlowRackSettingsTestData
            .ENDPOINT_PUT_FLOWRACK_CARTON_FLOW,
            json={
                "cartonFlowId": None,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            FlowRackSettingsTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False
        assert json_data["errorCode"] == "VALIDATION_ERROR"
        assert "CartonFlowId" in json_data["data"]["errors"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "invalid_value",
        [
            123,
            True,
            [],
            {},
        ],
    )
    def test_put_flowrack_with_invalid_type_is_rejected(
        self,
        put_flowrack_client,
        invalid_value,
    ):
        """Validate non-string and non-null cartonFlowId values fail."""

        settings_client = put_flowrack_client

        payload = {
            "cartonFlowId": invalid_value,
        }

        response = settings_client.put(
            FlowRackSettingsTestData
            .ENDPOINT_PUT_FLOWRACK_CARTON_FLOW,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                FlowRackSettingsTestData.STATUS_BAD_REQUEST,
                FlowRackSettingsTestData
                .STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_flowrack_without_required_field_is_rejected(
        self,
        put_flowrack_client,
    ):
        """Validate cartonFlowId is required."""

        settings_client = put_flowrack_client

        response = settings_client.put(
            FlowRackSettingsTestData
            .ENDPOINT_PUT_FLOWRACK_CARTON_FLOW,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            FlowRackSettingsTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False
        assert json_data["errorCode"] == "VALIDATION_ERROR"
        assert "CartonFlowId" in json_data["data"]["errors"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_flowrack_without_auth_is_rejected(self):
        """Security: unauthenticated FlowRack PUT should be rejected."""

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        try:
            response = unauthenticated_client.put(
                FlowRackSettingsTestData
                .ENDPOINT_PUT_FLOWRACK_CARTON_FLOW,
                json={
                    "cartonFlowId": self.TEST_CARTON_FLOW_ID,
                },
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    FlowRackSettingsTestData.STATUS_UNAUTHORIZED,
                    FlowRackSettingsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            unauthenticated_client.close()
"""
Test cases for PUT Consolidation Shipping Settings API.

PUT /settings/consolidation/shipping

Persistence is verified using:
GET /settings/consolidation
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.consolidation_test_data import (
    ConsolidationTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create authenticated Settings Service client."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.mark.endpoint("PUT /settings/consolidation/shipping")
class TestPutConsolidationShippingAPI:
    """Tests for PUT /settings/consolidation/shipping."""

    @staticmethod
    def _get_current_settings(client: APIClient) -> dict:
        """Fetch the current complete consolidation settings."""
        response = client.get(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], dict)

        return json_data["data"]

    @staticmethod
    def _restore_shipping_settings(
        client: APIClient,
        original_data: dict,
    ) -> None:
        """Restore the original shipping settings."""
        restore_payload = (
            ConsolidationTestData.build_shipping_payload_from_get_data(
                original_data,
            )
        )

        response = client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
            json=restore_payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_shipping_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Valid shipping payload returns a successful response."""
        original_data = self._get_current_settings(settings_client)
        payload = ConsolidationTestData.get_valid_shipping_payload()

        try:
            response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ConsolidationTestData.STATUS_OK,
            )

            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True
            assert json_data["data"] is True
            assert (
                json_data["message"]
                == ConsolidationTestData.SHIPPING_PUT_SUCCESS_MESSAGE
            )
            assert json_data["errorCode"] is None

        finally:
            self._restore_shipping_settings(
                settings_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_shipping_response_structure(
        self,
        settings_client,
    ):
        """Validate the successful response envelope."""
        original_data = self._get_current_settings(settings_client)
        payload = ConsolidationTestData.get_valid_shipping_payload()

        try:
            response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ConsolidationTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            for field in ConsolidationTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, (
                    f"Expected response field '{field}' is missing"
                )

            assert isinstance(json_data["success"], bool)
            assert isinstance(json_data["data"], bool)
            assert isinstance(json_data["message"], str)
            assert json_data["errorCode"] is None

        finally:
            self._restore_shipping_settings(
                settings_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_shipping_values_persist_via_get(
        self,
        settings_client,
    ):
        """Update shipping values and verify them using GET consolidation."""
        original_data = self._get_current_settings(settings_client)
        payload = ConsolidationTestData.get_alternate_shipping_payload()

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(
                put_response,
            )

            assert put_json["success"] is True
            assert put_json["data"] is True

            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(
                get_response,
            )

            persisted_data = get_json["data"]

            for field, expected_value in payload.items():
                actual_value = persisted_data.get(field)

                # Backend may normalize empty string aliases to null.
                if expected_value == "" and actual_value is None:
                    continue

                assert actual_value == expected_value, (
                    f"Shipping field '{field}' was not persisted. "
                    f"Expected {expected_value!r}, got {actual_value!r}"
                )

        finally:
            self._restore_shipping_settings(
                settings_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "field_name",
        [
            "allowShipping",
            "allowPacking",
            "confirmAndPacking",
            "confirmQuantity",
            "autoPrintContainerPL",
            "autoPrintOrderPl",
            "autoPrintContainerLabel",
            "enterContainerId",
            "freight",
            "freight1",
            "freight2",
            "weight",
            "length",
            "width",
            "height",
            "cube",
            "userField1",
            "userField2",
            "userField3",
            "userField4",
            "userField5",
            "userField6",
            "userField7",
        ],
    )
    def test_put_consolidation_shipping_boolean_fields_accept_values(
        self,
        settings_client,
        field_name,
    ):
        """Each shipping boolean field accepts and persists a changed value."""
        original_data = self._get_current_settings(settings_client)

        payload = (
            ConsolidationTestData.build_shipping_payload_from_get_data(
                original_data,
            )
        )

        current_value = bool(payload[field_name])
        payload[field_name] = not current_value

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(
                get_response,
            )

            assert get_json["data"][field_name] == payload[field_name], (
                f"Field '{field_name}' was not persisted correctly"
            )

        finally:
            self._restore_shipping_settings(
                settings_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_shipping_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Empty request payload should be rejected."""
        response = settings_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ConsolidationTestData.STATUS_BAD_REQUEST,
                ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
                ConsolidationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_shipping_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Request without a JSON body should be rejected."""
        response = settings_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ConsolidationTestData.STATUS_BAD_REQUEST,
                ConsolidationTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_shipping_invalid_boolean_returns_error(
        self,
        settings_client,
    ):
        """Invalid data type for a boolean field should be rejected."""
        payload = (
            ConsolidationTestData
            .get_shipping_payload_with_invalid_boolean()
        )

        response = settings_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
            json=payload,
        )

        if response.status_code == ConsolidationTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data["success"] is False, (
                "Backend accepted a string value for allowShipping"
            )
        else:
            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_BAD_REQUEST,
                    ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
                ],
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_consolidation_shipping_without_auth_returns_401(self):
        """Request without Authorization must return 401 or 403."""
        client = APIClient(
            base_url=config.base_url_bulkpro_qa,
        )
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_SHIPPING,
                json=ConsolidationTestData.get_valid_shipping_payload(),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_UNAUTHORIZED,
                    ConsolidationTestData.STATUS_FORBIDDEN,
                ],
            )

        finally:
            client.close()
"""
Test cases for PUT Consolidation Markout Settings API.

PUT /settings/consolidation/markout

The direct GET Markout API is used to verify persistence:

GET /api/settings/consolidation/markout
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
def markout_clients() -> dict:
    """
    Create authenticated clients for:

    - PUT through the frontend settings-api proxy
    - GET directly through Settings Service
    """
    put_client = APIClient(
        base_url=config.base_url_bulkpro_qa,
    )

    get_client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )
    token = auth_service.generate_token()

    put_client.set_auth_token(token)
    get_client.set_auth_token(token)

    yield {
        "put": put_client,
        "get": get_client,
    }

    put_client.close()
    get_client.close()
    auth_service.close()


@pytest.mark.endpoint(
    "PUT /settings/consolidation/markout"
)
class TestPutConsolidationMarkoutAPI:
    """Tests for PUT /settings/consolidation/markout."""

    @staticmethod
    def _get_current_markout_settings(
        get_client: APIClient,
    ) -> dict:
        """Fetch and return the current Markout settings."""
        response = get_client.get(
            ConsolidationTestData.ENDPOINT_GET_CONSOLIDATION_MARKOUT,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], dict)

        return json_data["data"]

    @staticmethod
    def _restore_markout_settings(
        put_client: APIClient,
        original_data: dict,
    ) -> None:
        """Restore the original Markout settings after a test."""
        restore_payload = (
            ConsolidationTestData
            .build_markout_payload_from_get_data(
                original_data,
            )
        )

        response = put_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
            json=restore_payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True, (
            "Failed to restore original Markout settings"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_markout_returns_success(
        self,
        markout_clients,
        performance_threshold_standard,
    ):
        """Positive/Smoke: Valid payload returns success."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )
        payload = (
            ConsolidationTestData.get_valid_markout_payload()
        )

        try:
            response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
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

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data["success"] is True
            assert json_data["data"] is True
            assert (
                json_data["message"]
                == ConsolidationTestData.MARKOUT_PUT_SUCCESS_MESSAGE
            )
            assert json_data["errorCode"] is None

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_markout_response_structure(
        self,
        markout_clients,
    ):
        """Validate the successful PUT response envelope."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )
        payload = (
            ConsolidationTestData.get_valid_markout_payload()
        )

        try:
            response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ConsolidationTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            for field in ConsolidationTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, (
                    f"Expected response field '{field}' is missing"
                )

            assert isinstance(json_data["success"], bool)
            assert isinstance(json_data["data"], bool)
            assert isinstance(json_data["message"], str)
            assert json_data["errorCode"] is None

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "view_type",
        ConsolidationTestData.MARKOUT_DEFAULT_VIEW_TYPE_VALUES,
    )
    def test_put_consolidation_markout_view_types_persist(
        self,
        markout_clients,
        view_type,
    ):
        """Both supported defaultViewType values should persist."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )

        payload = (
            ConsolidationTestData
            .get_markout_payload_for_view_type(
                view_type,
            )
        )

        try:
            put_response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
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

            get_response = get_client.get(
                ConsolidationTestData
                .ENDPOINT_GET_CONSOLIDATION_MARKOUT,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(
                get_response,
            )

            assert (
                get_json["data"]["defaultViewType"]
                == view_type
            ), (
                "defaultViewType was not persisted. "
                f"Expected {view_type!r}, got "
                f"{get_json['data']['defaultViewType']!r}"
            )

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.backend_bug
    def test_put_consolidation_markout_all_values_persist_via_get(
        self,
        markout_clients,
    ):
        """Update all Markout fields and verify persistence through GET."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )
        payload = (
            ConsolidationTestData
            .get_alternate_markout_payload()
        )

        try:
            put_response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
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

            get_response = get_client.get(
                ConsolidationTestData
                .ENDPOINT_GET_CONSOLIDATION_MARKOUT,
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

                assert actual_value == expected_value, (
                    f"Markout field '{field}' was not persisted. "
                    f"Expected {expected_value!r}, "
                    f"got {actual_value!r}"
                )

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.backend_bug
    @pytest.mark.parametrize(
        "field_name",
        ConsolidationTestData.MARKOUT_BOOLEAN_FIELDS,
    )
    def test_put_consolidation_markout_boolean_fields_persist(
        self,
        markout_clients,
        field_name,
    ):
        """Each Markout boolean field accepts a changed value."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )

        payload = (
            ConsolidationTestData
            .build_markout_payload_from_get_data(
                original_data,
            )
        )

        original_value = payload[field_name]
        payload[field_name] = not original_value

        try:
            put_response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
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

            get_response = get_client.get(
                ConsolidationTestData
                .ENDPOINT_GET_CONSOLIDATION_MARKOUT,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(
                get_response,
            )

            assert (
                get_json["data"][field_name]
                == payload[field_name]
            ), (
                f"Markout field '{field_name}' was not persisted. "
                f"Expected {payload[field_name]!r}, got "
                f"{get_json['data'][field_name]!r}"
            )

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_markout_with_empty_payload_returns_error(
        self,
        markout_clients,
    ):
        """Negative: Empty JSON payload should be rejected."""
        put_client = markout_clients["put"]

        response = put_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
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
    def test_put_consolidation_markout_with_no_body_returns_error(
        self,
        markout_clients,
    ):
        """Negative: Request without body should be rejected."""
        put_client = markout_clients["put"]

        response = put_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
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
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_markout_without_default_view_type_preserves_existing_value(
        self,
        markout_clients,
    ):
        """Positive: Omitting defaultViewType should preserve its existing value."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )
        original_view_type = original_data["defaultViewType"]

        payload = (
            ConsolidationTestData
            .get_markout_payload_missing_view_type()
        )

        try:
            assert "defaultViewType" not in payload, (
                "Test payload should not contain defaultViewType."
            )

            response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ConsolidationTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data["success"] is True, (
                "Expected the request to succeed when defaultViewType "
                "is omitted."
            )
            assert json_data["data"] is True, (
                "Expected data to be True after updating Markout settings."
            )

            get_response = get_client.get(
                ConsolidationTestData.ENDPOINT_GET_CONSOLIDATION_MARKOUT,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json_data = ResponseValidator.validate_json_response(
                get_response,
            )
            updated_data = get_json_data["data"]

            assert updated_data["defaultViewType"] == original_view_type, (
                "defaultViewType should remain unchanged when it is omitted "
                "from the PUT payload. "
                f"Expected '{original_view_type}', but received "
                f"'{updated_data['defaultViewType']}'."
            )

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_markout_invalid_view_type_returns_setting_not_found(
        self,
        markout_clients,
    ):
        """Negative: Unsupported defaultViewType should return SETTING_NOT_FOUND."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )
        payload = (
            ConsolidationTestData
            .get_markout_payload_with_invalid_view_type()
        )

        try:
            response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_BAD_REQUEST,
                    ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
                    ConsolidationTestData.STATUS_FAILED_DEPENDENCY,
                ],
            )

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data["success"] is False, (
                "Expected success to be False for an unsupported "
                "defaultViewType."
            )
            assert json_data["data"] is None, (
                "Expected data to be None for an unsupported "
                "defaultViewType."
            )
            assert json_data["errorCode"] == "SETTING_NOT_FOUND", (
                "Expected errorCode to be SETTING_NOT_FOUND, "
                f"but received {json_data['errorCode']}."
            )

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_markout_invalid_boolean_returns_error(
        self,
        markout_clients,
    ):
        """Negative: String supplied for boolean field should fail."""
        put_client = markout_clients["put"]
        get_client = markout_clients["get"]

        original_data = self._get_current_markout_settings(
            get_client,
        )
        payload = (
            ConsolidationTestData
            .get_markout_payload_with_invalid_boolean()
        )

        try:
            response = put_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
                json=payload,
            )

            if response.status_code == ConsolidationTestData.STATUS_OK:
                json_data = ResponseValidator.validate_json_response(
                    response,
                )

                assert json_data["success"] is False, (
                    "Backend accepted a string for "
                    "autoPrintMarkoutReport"
                )
            else:
                ResponseValidator.validate_status_code(
                    response,
                    [
                        ConsolidationTestData.STATUS_BAD_REQUEST,
                        ConsolidationTestData
                        .STATUS_UNPROCESSABLE_ENTITY,
                    ],
                )

        finally:
            self._restore_markout_settings(
                put_client,
                original_data,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_consolidation_markout_without_auth_returns_401(
        self,
    ):
        """Security: Request without authentication returns 401/403."""
        client = APIClient(
            base_url=config.base_url_bulkpro_qa,
        )
        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION_MARKOUT,
                json=ConsolidationTestData.get_valid_markout_payload(),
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
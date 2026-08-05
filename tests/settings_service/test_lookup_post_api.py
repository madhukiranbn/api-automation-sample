"""
Test cases for POST Settings Lookup API.
POST /api/settings/lookup/{listName}

Supported listName values: "userfield1", "userfield2"
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.lookup_test_data import LookupTestData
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


# ======================================================================
# POST /api/settings/lookup/userfield1
# ======================================================================

class TestPostLookupUserfield1API:
    """Tests for POST /api/settings/lookup/userfield1."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_lookup_userfield1_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Create a lookup entry for userfield1 — validates success response."""
        payload = LookupTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_OK,
                LookupTestData.STATUS_CREATED,
            ],
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == LookupTestData.POST_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_lookup_userfield1_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and data-level response structure."""
        payload = LookupTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_OK,
                LookupTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in LookupTestData.EXPECTED_POST_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.post
    def test_post_lookup_userfield1_new_value_matches_payload(
        self,
        settings_client,
    ):
        """Positive: Validate that newValue in response matches the payload newValue."""
        payload = LookupTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_OK,
                LookupTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["newValue"] == payload["newValue"]
        assert json_data["data"]["oldValue"] == ""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_userfield1_with_blank_new_value_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send blank newValue — expects 400/422."""
        payload = LookupTestData.get_post_payload_with_blank_new_value()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_userfield1_with_null_new_value_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send null newValue — expects 400/422."""
        payload = LookupTestData.get_post_payload_with_null_new_value()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_userfield1_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_userfield1_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send request with no body — expects 400/415/422."""
        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                LookupTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_with_invalid_list_name_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use an unsupported listName — expects 400/404."""
        payload = LookupTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupTestData.get_post_endpoint("invalidlistname"),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_lookup_userfield1_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = LookupTestData.get_valid_post_payload()

        try:
            response = client.post(
                LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    LookupTestData.STATUS_UNAUTHORIZED,
                    LookupTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()


# ======================================================================
# POST /api/settings/lookup/userfield2
# ======================================================================

class TestPostLookupUserfield2API:
    """Tests for POST /api/settings/lookup/userfield2."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_lookup_userfield2_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Create a lookup entry for userfield2 — validates success response."""
        payload = LookupTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_OK,
                LookupTestData.STATUS_CREATED,
            ],
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == LookupTestData.POST_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_lookup_userfield2_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and data-level response structure."""
        payload = LookupTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_OK,
                LookupTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in LookupTestData.EXPECTED_POST_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.post
    def test_post_lookup_userfield2_new_value_matches_payload(
        self,
        settings_client,
    ):
        """Positive: Validate that newValue in response matches the payload newValue."""
        payload = LookupTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_OK,
                LookupTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["newValue"] == payload["newValue"]
        assert json_data["data"]["oldValue"] == ""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_lookup_userfield2_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = LookupTestData.get_valid_post_payload()

        try:
            response = client.post(
                LookupTestData.get_post_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    LookupTestData.STATUS_UNAUTHORIZED,
                    LookupTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

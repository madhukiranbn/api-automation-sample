"""
Test cases for GET Settings Lookup API.
GET /api/settings/lookup/{listName}

Supported listName values: "userfield1", "userfield2"

Setup pattern for tests that require an existing entry:
  POST /api/settings/lookup/{listName} → capture newValue
  GET  /api/settings/lookup/{listName} → validate entry appears in list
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


@pytest.fixture(scope="function")
def created_userfield1_entry(settings_client) -> dict:
    """
    Create a lookup entry for userfield1 via POST and return its details.
    Used to verify the entry appears in the GET response.
    """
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

    assert json_data["success"] is True

    return {
        "new_value": payload["newValue"],
        "response_data": json_data["data"],
    }


@pytest.fixture(scope="function")
def created_userfield2_entry(settings_client) -> dict:
    """
    Create a lookup entry for userfield2 via POST and return its details.
    Used to verify the entry appears in the GET response.
    """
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

    assert json_data["success"] is True

    return {
        "new_value": payload["newValue"],
        "response_data": json_data["data"],
    }


# ======================================================================
# GET /api/settings/lookup/userfield1
# ======================================================================

class TestGetLookupUserfield1API:
    """Tests for GET /api/settings/lookup/userfield1."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_userfield1_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Get all lookup entries for userfield1."""
        response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == LookupTestData.GET_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_userfield1_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response structure and item fields."""
        response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        assert isinstance(json_data["data"], list)

        if len(json_data["data"]) > 0:
            first_item = json_data["data"][0]
            for field in LookupTestData.EXPECTED_GET_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected field '{field}' not found in lookup item"
                )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_lookup_userfield1_returns_list_of_items(
        self,
        settings_client,
    ):
        """Positive: Validate that data is a non-empty list with valid item types."""
        response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"], list)
        assert len(json_data["data"]) > 0

        for item in json_data["data"]:
            assert isinstance(item["id"], str)
            assert len(item["id"]) > 0
            assert isinstance(item["codeValue"], str)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_userfield1_contains_created_entry(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """
        Positive: After POST, GET should return the newly created entry.
        Validates end-to-end: POST → GET → assert entry present.
        """
        response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        code_values = [item["codeValue"] for item in json_data["data"]]

        assert created_userfield1_entry["new_value"] in code_values, (
            f"Created entry '{created_userfield1_entry['new_value']}' "
            f"not found in userfield1 lookup list"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_lookup_with_invalid_list_name_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use an unsupported listName — expects 400/404."""
        response = settings_client.get(
            LookupTestData.get_get_endpoint("invalidlistname"),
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
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_lookup_userfield1_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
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
# GET /api/settings/lookup/userfield2
# ======================================================================

class TestGetLookupUserfield2API:
    """Tests for GET /api/settings/lookup/userfield2."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_userfield2_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Get all lookup entries for userfield2."""
        response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == LookupTestData.GET_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_userfield2_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response structure and item fields."""
        response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        assert isinstance(json_data["data"], list)

        if len(json_data["data"]) > 0:
            first_item = json_data["data"][0]
            for field in LookupTestData.EXPECTED_GET_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected field '{field}' not found in lookup item"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_userfield2_contains_created_entry(
        self,
        settings_client,
        created_userfield2_entry,
    ):
        """
        Positive: After POST, GET should return the newly created entry.
        Validates end-to-end: POST → GET → assert entry present.
        """
        response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        code_values = [item["codeValue"] for item in json_data["data"]]

        assert created_userfield2_entry["new_value"] in code_values, (
            f"Created entry '{created_userfield2_entry['new_value']}' "
            f"not found in userfield2 lookup list"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_lookup_userfield2_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD2),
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

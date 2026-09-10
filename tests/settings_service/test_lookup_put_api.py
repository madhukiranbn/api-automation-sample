"""
Test cases for PUT Settings Lookup API.
PUT /api/settings/lookup/{listName}/{id}

The entry id is obtained at runtime via a 2-step setup chain:
  1. POST /api/settings/lookup/{listName} → create entry, capture newValue
  2. GET  /api/settings/lookup/{listName} → find the created entry, capture its id

Key behaviour:
  - The id must belong to the correct listName.
  - Using an id from userfield1 in a userfield2 PUT returns LOOKUP_NOT_FOUND.
  - oldValue in the payload must match the current codeValue of the entry.
"""

from uuid import uuid4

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


def create_and_fetch_entry(settings_client, list_name: str) -> dict:
    """
    Step 1: Create a lookup entry via POST.
    Step 2: GET the list and find the created entry by codeValue.

    Returns dict with:
        - entry_id:    GUID of the created entry
        - code_value:  current codeValue (used as oldValue in PUT payload)
        - list_name:   the listName the entry belongs to
    """
    # Step 1 — Create entry
    payload = LookupTestData.get_valid_post_payload()
    new_value = payload["newValue"]

    post_response = settings_client.post(
        LookupTestData.get_post_endpoint(list_name),
        json=payload,
    )

    ResponseValidator.validate_status_code(
        post_response,
        [
            LookupTestData.STATUS_OK,
            LookupTestData.STATUS_CREATED,
        ],
    )

    post_json = ResponseValidator.validate_json_response(post_response)
    assert post_json["success"] is True

    # Step 2 — GET list and find the created entry
    get_response = settings_client.get(
        LookupTestData.get_get_endpoint(list_name),
    )

    ResponseValidator.validate_status_code(
        get_response,
        LookupTestData.STATUS_OK,
    )

    get_json = ResponseValidator.validate_json_response(get_response)

    entry = next(
        (item for item in get_json["data"] if item["codeValue"] == new_value),
        None,
    )

    assert entry is not None, (
        f"Created entry '{new_value}' not found in {list_name} list"
    )

    return {
        "entry_id": entry["id"],
        "code_value": entry["codeValue"],
        "list_name": list_name,
    }


@pytest.fixture(scope="function")
def created_userfield1_entry(settings_client) -> dict:
    """Create and fetch a userfield1 entry for PUT tests."""
    return create_and_fetch_entry(settings_client, LookupTestData.LIST_NAME_USERFIELD1)


@pytest.fixture(scope="function")
def created_userfield2_entry(settings_client) -> dict:
    """Create and fetch a userfield2 entry for PUT tests."""
    return create_and_fetch_entry(settings_client, LookupTestData.LIST_NAME_USERFIELD2)


# ======================================================================
# PUT /api/settings/lookup/userfield1/{id}
# ======================================================================

class TestPutLookupUserfield1API:
    """Tests for PUT /api/settings/lookup/userfield1/{id}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_lookup_userfield1_returns_success(
        self,
        settings_client,
        created_userfield1_entry,
        performance_threshold_standard,
    ):
        """
        Positive: Update a userfield1 entry using its id and correct listName.
        Setup: POST → GET list → capture id and codeValue → PUT.
        """
        payload = LookupTestData.get_valid_put_payload(
            created_userfield1_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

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
        assert json_data["message"] == LookupTestData.PUT_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_lookup_userfield1_response_structure(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """Positive: Validate top-level and data-level response structure."""
        payload = LookupTestData.get_valid_put_payload(
            created_userfield1_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in LookupTestData.EXPECTED_PUT_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.put
    def test_put_lookup_userfield1_new_value_matches_payload(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """Positive: Validate that response data reflects the updated values."""
        payload = LookupTestData.get_valid_put_payload(
            created_userfield1_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["oldValue"] == payload["oldValue"]
        assert json_data["data"]["newValue"] == payload["newValue"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_userfield1_with_id_from_wrong_list_returns_not_found(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """
        Negative: Use a userfield1 entry id in a userfield2 PUT request.
        API returns LOOKUP_NOT_FOUND because the id does not belong to userfield2.
        """
        payload = LookupTestData.get_valid_put_payload(
            created_userfield1_entry["code_value"],
        )

        # Use userfield1 id but in userfield2 endpoint
        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD2,
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        # If 200 is returned, success must be False with LOOKUP_NOT_FOUND
        if response.status_code == LookupTestData.STATUS_OK:
            assert json_data["success"] is False
            assert json_data["errorCode"] == "LOOKUP_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_userfield1_with_non_existing_id_returns_not_found(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent entry id — expects 404/400."""
        payload = LookupTestData.get_valid_put_payload("some_old_value")

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            str(uuid4()),
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        if response.status_code == LookupTestData.STATUS_OK:
            assert json_data["success"] is False
            assert json_data["errorCode"] == "LOOKUP_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_userfield1_with_blank_new_value_returns_error(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """Negative: Send blank newValue — expects 400/422."""
        payload = LookupTestData.get_put_payload_with_blank_new_value(
            created_userfield1_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_userfield1_with_empty_payload_returns_error(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json={})

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_with_invalid_list_name_returns_error(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """Negative: Use an unsupported listName — expects 400/404."""
        payload = LookupTestData.get_valid_put_payload(
            created_userfield1_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            "invalidlistname",
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_lookup_userfield1_without_auth_returns_401(
        self,
        created_userfield1_entry,
    ):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = LookupTestData.get_valid_put_payload(
            created_userfield1_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            created_userfield1_entry["entry_id"],
        )

        try:
            response = client.put(endpoint, json=payload)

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
# PUT /api/settings/lookup/userfield2/{id}
# ======================================================================

class TestPutLookupUserfield2API:
    """Tests for PUT /api/settings/lookup/userfield2/{id}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_lookup_userfield2_returns_success(
        self,
        settings_client,
        created_userfield2_entry,
        performance_threshold_standard,
    ):
        """
        Positive: Update a userfield2 entry using its id and correct listName.
        Setup: POST → GET list → capture id and codeValue → PUT.
        """
        payload = LookupTestData.get_valid_put_payload(
            created_userfield2_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD2,
            created_userfield2_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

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
        assert json_data["message"] == LookupTestData.PUT_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_put_lookup_userfield2_new_value_matches_payload(
        self,
        settings_client,
        created_userfield2_entry,
    ):
        """Positive: Validate that response data reflects the updated values."""
        payload = LookupTestData.get_valid_put_payload(
            created_userfield2_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD2,
            created_userfield2_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["oldValue"] == payload["oldValue"]
        assert json_data["data"]["newValue"] == payload["newValue"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_userfield2_with_id_from_wrong_list_returns_not_found(
        self,
        settings_client,
        created_userfield2_entry,
    ):
        """
        Negative: Use a userfield2 entry id in a userfield1 PUT request.
        API returns LOOKUP_NOT_FOUND because the id does not belong to userfield1.
        """
        payload = LookupTestData.get_valid_put_payload(
            created_userfield2_entry["code_value"],
        )

        # Use userfield2 id but in userfield1 endpoint
        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD1,
            created_userfield2_entry["entry_id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        if response.status_code == LookupTestData.STATUS_OK:
            assert json_data["success"] is False
            assert json_data["errorCode"] == "LOOKUP_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_lookup_userfield2_without_auth_returns_401(
        self,
        created_userfield2_entry,
    ):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = LookupTestData.get_valid_put_payload(
            created_userfield2_entry["code_value"],
        )

        endpoint = LookupTestData.get_put_endpoint(
            LookupTestData.LIST_NAME_USERFIELD2,
            created_userfield2_entry["entry_id"],
        )

        try:
            response = client.put(endpoint, json=payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    LookupTestData.STATUS_UNAUTHORIZED,
                    LookupTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

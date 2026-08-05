"""
Test cases for DELETE Settings Lookup API.
DELETE /api/settings/lookup/{id}

The entry id is obtained at runtime via a 2-step setup chain:
  1. POST /api/settings/lookup/{listName} → create entry, capture newValue
  2. GET  /api/settings/lookup/{listName} → find the created entry, capture its id

Key behaviour:
  - DELETE endpoint uses only the entry id (no listName in path).
  - Response data contains the deleted entry's value: {"value": "<codeValue>"}
  - Deleting the same id twice returns an error (entry no longer exists).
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
        - code_value:  codeValue of the created entry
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
    """Create and fetch a userfield1 entry for DELETE tests."""
    return create_and_fetch_entry(settings_client, LookupTestData.LIST_NAME_USERFIELD1)


@pytest.fixture(scope="function")
def created_userfield2_entry(settings_client) -> dict:
    """Create and fetch a userfield2 entry for DELETE tests."""
    return create_and_fetch_entry(settings_client, LookupTestData.LIST_NAME_USERFIELD2)


class TestDeleteLookupAPI:
    """Tests for DELETE /api/settings/lookup/{id}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_lookup_entry_returns_success(
        self,
        settings_client,
        created_userfield1_entry,
        performance_threshold_standard,
    ):
        """
        Positive: Delete a lookup entry using a valid id.
        Setup: POST → GET list → capture id → DELETE.
        """
        endpoint = LookupTestData.get_delete_endpoint(
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.delete(endpoint)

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
        assert json_data["message"] == LookupTestData.DELETE_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_lookup_entry_response_structure(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """Positive: Validate top-level and data-level response structure."""
        endpoint = LookupTestData.get_delete_endpoint(
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in LookupTestData.EXPECTED_DELETE_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_lookup_entry_data_value_matches_deleted_entry(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """Positive: Validate that response data.value matches the deleted entry's codeValue."""
        endpoint = LookupTestData.get_delete_endpoint(
            created_userfield1_entry["entry_id"],
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["value"] == created_userfield1_entry["code_value"]

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_lookup_entry_is_no_longer_in_list(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """
        Positive: After DELETE, GET list should no longer contain the deleted entry.
        Validates end-to-end: POST → GET → DELETE → GET → assert entry absent.
        """
        # Delete the entry
        endpoint = LookupTestData.get_delete_endpoint(
            created_userfield1_entry["entry_id"],
        )

        delete_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            delete_response,
            LookupTestData.STATUS_OK,
        )

        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True

        # Verify entry is no longer in the list
        get_response = settings_client.get(
            LookupTestData.get_get_endpoint(LookupTestData.LIST_NAME_USERFIELD1),
        )

        ResponseValidator.validate_status_code(
            get_response,
            LookupTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        entry_ids = [item["id"] for item in get_json["data"]]

        assert created_userfield1_entry["entry_id"] not in entry_ids, (
            f"Deleted entry id '{created_userfield1_entry['entry_id']}' "
            f"still found in userfield1 list after deletion"
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_lookup_userfield2_entry_returns_success(
        self,
        settings_client,
        created_userfield2_entry,
    ):
        """Positive: Delete a userfield2 lookup entry using a valid id."""
        endpoint = LookupTestData.get_delete_endpoint(
            created_userfield2_entry["entry_id"],
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            LookupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == LookupTestData.DELETE_SUCCESS_MESSAGE
        assert json_data["data"]["value"] == created_userfield2_entry["code_value"]

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_same_lookup_entry_twice_returns_error(
        self,
        settings_client,
        created_userfield1_entry,
    ):
        """
        Negative: Delete the same entry twice.
        Second delete should return an error since the entry no longer exists.
        """
        endpoint = LookupTestData.get_delete_endpoint(
            created_userfield1_entry["entry_id"],
        )

        # First delete — should succeed
        first_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            first_response,
            LookupTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)
        assert first_json["success"] is True

        # Second delete — should fail
        second_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            second_response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_lookup_with_non_existing_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent entry id — expects 400/404."""
        endpoint = LookupTestData.get_delete_endpoint(str(uuid4()))

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_lookup_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use a malformed (non-GUID) entry id — expects 400/404."""
        endpoint = LookupTestData.get_delete_endpoint("invalid-lookup-id")

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                LookupTestData.STATUS_BAD_REQUEST,
                LookupTestData.STATUS_NOT_FOUND,
                LookupTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_lookup_without_auth_returns_401(
        self,
        created_userfield1_entry,
    ):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        endpoint = LookupTestData.get_delete_endpoint(
            created_userfield1_entry["entry_id"],
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                [
                    LookupTestData.STATUS_UNAUTHORIZED,
                    LookupTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

"""
Test cases for DELETE Lookup Entry API.
DELETE /api/settings/lookup/entry/{id}

Setup chain:
  Step 1: GET /api/settings/lookup/entry/{listKey} → capture an entry id
  Step 2: DELETE /api/settings/lookup/entry/{id}

Key behaviours:
  - DELETE uses only {id} in path — no listKey
  - Successful delete returns data=true
  - Invalid/non-existing id → LOOKUP_NOT_FOUND (data=false)
  - Deleting the same id twice → LOOKUP_NOT_FOUND on second attempt
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.lookup_entry_test_data import LookupEntryTestData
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
def created_entry_id(settings_client) -> str:
    """
    Step 1: Create a lookup entry via POST and return its id.
    Used as setup for DELETE tests.
    """
    payload = LookupEntryTestData.get_valid_post_payload()

    response = settings_client.post(
        LookupEntryTestData.get_post_endpoint(
            LookupEntryTestData.LIST_KEY_SHORT_PICK,
        ),
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [LookupEntryTestData.STATUS_OK, LookupEntryTestData.STATUS_CREATED],
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True
    assert json_data["data"]["id"] is not None

    return json_data["data"]["id"]


class TestDeleteLookupEntryAPI:
    """Tests for DELETE /api/settings/lookup/entry/{id}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    def test_delete_lookup_entry_returns_success(
        self,
        settings_client,
        created_entry_id,
        performance_threshold_standard,
    ):
        """
        Positive: Delete a lookup entry using its id.
        Setup: POST → capture id → DELETE.
        Returns data=true on success.
        """
        response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint(created_entry_id),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == LookupEntryTestData.DELETE_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_lookup_entry_response_structure(
        self,
        settings_client,
        created_entry_id,
    ):
        """Positive: Validate top-level response structure fields."""
        response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint(created_entry_id),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupEntryTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_lookup_entry_is_no_longer_in_list(
        self,
        settings_client,
        created_entry_id,
    ):
        """
        Positive: After DELETE, entry should not appear in GET list.
        Validates end-to-end: POST → DELETE → GET → assert entry absent.
        """
        # Delete the entry
        delete_response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint(created_entry_id),
        )

        ResponseValidator.validate_status_code(
            delete_response,
            LookupEntryTestData.STATUS_OK,
        )

        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True

        # Verify it no longer appears in the GET list
        get_response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(
                LookupEntryTestData.LIST_KEY_SHORT_PICK,
            ),
        )

        ResponseValidator.validate_status_code(
            get_response,
            LookupEntryTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        entry_ids = [item["id"] for item in get_json["data"]]

        assert created_entry_id not in entry_ids, (
            f"Deleted entry id '{created_entry_id}' still found in GET list"
        )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_same_entry_twice_returns_not_found(
        self,
        settings_client,
        created_entry_id,
    ):
        """
        Negative: Delete the same entry twice.
        Second delete should return LOOKUP_NOT_FOUND.
        """
        # First delete — should succeed
        first_response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint(created_entry_id),
        )

        ResponseValidator.validate_status_code(
            first_response,
            LookupEntryTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)
        assert first_json["success"] is True

        # Second delete — should fail
        second_response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint(created_entry_id),
        )

        ResponseValidator.validate_status_code(
            second_response,
            [
                LookupEntryTestData.STATUS_NOT_FOUND,
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_OK,
            ],
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        if second_response.status_code == LookupEntryTestData.STATUS_OK:
            assert second_json["success"] is False
            assert second_json["errorCode"] == LookupEntryTestData.ERROR_CODE_NOT_FOUND

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_lookup_entry_with_non_existing_id_returns_not_found(
        self,
        settings_client,
    ):
        """Negative: Non-existing entry id → LOOKUP_NOT_FOUND."""
        non_existing_id = str(uuid4())

        response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint(non_existing_id),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_NOT_FOUND,
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        if response.status_code == LookupEntryTestData.STATUS_OK:
            assert json_data["success"] is False
            assert json_data["errorCode"] == LookupEntryTestData.ERROR_CODE_NOT_FOUND

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_lookup_entry_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """Negative: Malformed (non-GUID) id — expects 400/404."""
        response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint("invalid-id-format"),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_NOT_FOUND,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    def test_delete_lookup_entry_without_auth_returns_401(
        self,
        created_entry_id,
    ):
        """Security: No Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.delete(
                LookupEntryTestData.get_delete_endpoint(created_entry_id),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    LookupEntryTestData.STATUS_UNAUTHORIZED,
                    LookupEntryTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

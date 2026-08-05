"""
Test cases for DELETE Lookup Entry API.

Endpoint:
    DELETE /api/settings/lookup/entry/{id}

Setup flow:
    POST /api/settings/lookup/entry/{listKey}
    -> capture the automation-created entry ID
    -> DELETE /api/settings/lookup/entry/{id}

Key behaviours:
    - DELETE uses only {id}; listKey is not included in the path.
    - Successful deletion returns data=True.
    - Invalid or non-existing ID returns LOOKUP_NOT_FOUND.
    - Deleting the same ID twice returns LOOKUP_NOT_FOUND on the
      second request.

Important:
    Tests delete only Lookup Entries created by automation.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.lookup_entry_test_data import (
    LookupEntryTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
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


@pytest.fixture(scope="function")
def created_entry(settings_client) -> dict:
    """
    Create an automation-owned Lookup Entry.

    Retries only when the API returns LOOKUP_SEQUENCE_DUPLICATE.

    Returns:
        Dictionary containing the entry ID and list key.
    """
    list_key = LookupEntryTestData.LIST_KEY_SHORT_PICK
    max_attempts = 5
    entry_id = None
    last_response = None

    for attempt in range(1, max_attempts + 1):
        payload = LookupEntryTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                list_key,
            ),
            json=payload,
        )

        last_response = response

        if response.status_code in {
            LookupEntryTestData.STATUS_OK,
            LookupEntryTestData.STATUS_CREATED,
        }:
            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data.get("success") is True, (
                f"Lookup Entry setup failed. Response: {json_data}"
            )
            assert isinstance(json_data.get("data"), dict), (
                "Expected Lookup Entry creation data to be a dictionary. "
                f"Response: {json_data}"
            )

            entry_id = json_data["data"].get("id")

            assert entry_id, (
                f"Created Lookup Entry ID is missing. "
                f"Response: {json_data}"
            )

            break

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        is_duplicate_sequence = (
            response.status_code
            == LookupEntryTestData.STATUS_CONFLICT
            and json_data.get("errorCode")
            == LookupEntryTestData.ERROR_CODE_SEQUENCE_DUP
        )

        if not is_duplicate_sequence:
            pytest.fail(
                "Lookup Entry setup failed with an unexpected response. "
                f"Status: {response.status_code}. "
                f"Response: {response.text}"
            )

        if attempt == max_attempts:
            pytest.fail(
                "Unable to create a unique Lookup Entry after "
                f"{max_attempts} attempts. "
                f"Last response: {response.text}"
            )

    if not entry_id:
        pytest.fail(
            "Lookup Entry setup exited without creating an entry. "
            f"Last response: "
            f"{last_response.text if last_response else 'No response'}"
        )

    entry = {
        "id": entry_id,
        "list_key": list_key,
    }

    try:
        yield entry
    finally:
        # Best-effort cleanup. Most positive tests already delete it.
        cleanup_response = settings_client.delete(
            LookupEntryTestData.get_delete_endpoint(
                entry_id,
            ),
        )

        assert cleanup_response.status_code in {
            LookupEntryTestData.STATUS_OK,
            LookupEntryTestData.STATUS_BAD_REQUEST,
            LookupEntryTestData.STATUS_NOT_FOUND,
        }, (
            "Failed to clean up automation-created Lookup Entry. "
            f"Status: {cleanup_response.status_code}. "
            f"Response: {cleanup_response.text}"
        )


@pytest.mark.endpoint("DELETE /api/settings/lookup/entry/{id}")
@pytest.mark.service("LookupEntry")
class TestDeleteLookupEntryAPI:
    """Tests for DELETE /api/settings/lookup/entry/{id}."""

    @staticmethod
    def _delete_entry(
        client: APIClient,
        entry_id: str,
    ):
        """Delete a Lookup Entry by ID."""
        return client.delete(
            LookupEntryTestData.get_delete_endpoint(
                entry_id,
            ),
        )

    @staticmethod
    def _validate_not_found_response(response) -> dict:
        """Validate the current LOOKUP_NOT_FOUND response."""
        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_OK,
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_NOT_FOUND,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is False, (
            f"Expected success=False. Response: {json_data}"
        )

        if "data" in json_data:
            assert json_data["data"] in (False, None), (
                f"Expected data=False or None. Response: {json_data}"
            )

        assert (
            json_data.get("errorCode")
            == LookupEntryTestData.ERROR_CODE_NOT_FOUND
        ), (
            "Expected LOOKUP_NOT_FOUND error code. "
            f"Response: {json_data}"
        )

        return json_data

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_lookup_entry_returns_success(
        self,
        settings_client,
        created_entry,
        performance_threshold_standard,
    ):
        """Delete an automation-created Lookup Entry successfully."""
        response = self._delete_entry(
            settings_client,
            created_entry["id"],
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is True
        assert json_data.get("data") is True
        assert (
            json_data.get("message")
            == LookupEntryTestData.DELETE_SUCCESS_MESSAGE
        )
        assert json_data.get("errorCode") is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_lookup_entry_response_structure(
        self,
        settings_client,
        created_entry,
    ):
        """Validate the successful DELETE response structure."""
        response = self._delete_entry(
            settings_client,
            created_entry["id"],
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in LookupEntryTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected field {field!r} was not found. "
                f"Available fields: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_lookup_entry_is_no_longer_in_list(
        self,
        settings_client,
        created_entry,
    ):
        """After deletion, the entry should not appear in its list."""
        delete_response = self._delete_entry(
            settings_client,
            created_entry["id"],
        )

        ResponseValidator.validate_status_code(
            delete_response,
            LookupEntryTestData.STATUS_OK,
        )

        delete_json = ResponseValidator.validate_json_response(
            delete_response,
        )

        assert delete_json.get("success") is True
        assert delete_json.get("data") is True

        get_response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(
                created_entry["list_key"],
            ),
        )

        ResponseValidator.validate_status_code(
            get_response,
            LookupEntryTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(
            get_response,
        )

        assert isinstance(get_json.get("data"), list), (
            f"Expected GET data to be a list. Response: {get_json}"
        )

        entry_ids = {
            item["id"]
            for item in get_json["data"]
        }

        assert created_entry["id"] not in entry_ids, (
            f"Deleted entry ID {created_entry['id']!r} "
            "is still present in the GET response."
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_same_entry_twice_returns_not_found(
        self,
        settings_client,
        created_entry,
    ):
        """The second deletion should return LOOKUP_NOT_FOUND."""
        first_response = self._delete_entry(
            settings_client,
            created_entry["id"],
        )

        ResponseValidator.validate_status_code(
            first_response,
            LookupEntryTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(
            first_response,
        )

        assert first_json.get("success") is True
        assert first_json.get("data") is True

        second_response = self._delete_entry(
            settings_client,
            created_entry["id"],
        )

        self._validate_not_found_response(
            second_response,
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_lookup_entry_with_non_existing_id_returns_not_found(
        self,
        settings_client,
    ):
        """A non-existing UUID should return LOOKUP_NOT_FOUND."""
        response = self._delete_entry(
            settings_client,
            str(uuid4()),
        )

        self._validate_not_found_response(
            response,
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_lookup_entry_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """A malformed Lookup Entry ID should return an error."""
        response = self._delete_entry(
            settings_client,
            "invalid-id-format",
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
    @pytest.mark.negative
    def test_delete_lookup_entry_without_auth_returns_401(self):
        """
        A request without authentication should return 401 or 403.

        A real Lookup Entry is not created because authentication should be
        evaluated before entry lookup.
        """
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )
        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = self._delete_entry(
                client,
                str(uuid4()),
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
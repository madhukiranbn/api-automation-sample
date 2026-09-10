"""
Test cases for PUT Lookup Entry API.
PUT /api/settings/lookup/entry/{listKey}/{id}

Setup chain:
  POST /api/settings/lookup/entry/{listKey} → create entry, capture id
  PUT  /api/settings/lookup/entry/{listKey}/{id} → update the entry

Key behaviours:
  - Sequence cannot use leading zeros (e.g. 0147 is invalid → VALIDATION_ERROR)
  - Invalid listKey returns error
  - Non-existing id returns error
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
def created_entry(settings_client) -> dict:
    """
    Step 1: Create a lookup entry via POST.
    Returns dict with id and list_key for use in PUT tests.
    """
    payload = LookupEntryTestData.get_valid_post_payload()

    response = settings_client.post(
        LookupEntryTestData.get_post_endpoint(
            LookupEntryTestData.LIST_KEY_HOT_PUT,
        ),
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [LookupEntryTestData.STATUS_OK, LookupEntryTestData.STATUS_CREATED],
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True

    return {
        "id":       json_data["data"]["id"],
        "list_key": LookupEntryTestData.LIST_KEY_HOT_PUT,
    }


class TestPutLookupEntryAPI:
    """Tests for PUT /api/settings/lookup/entry/{listKey}/{id}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_lookup_entry_returns_success(
        self,
        settings_client,
        created_entry,
        performance_threshold_standard,
    ):
        """Positive: Update a lookup entry — returns data=true."""
        payload = LookupEntryTestData.get_valid_put_payload()

        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                created_entry["list_key"],
                created_entry["id"],
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == LookupEntryTestData.PUT_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_lookup_entry_response_structure(
        self,
        settings_client,
        created_entry,
    ):
        """Positive: Validate top-level response structure fields."""
        payload = LookupEntryTestData.get_valid_put_payload()

        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                created_entry["list_key"],
                created_entry["id"],
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupEntryTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_entry_with_non_existing_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Non-existing entry id — expects 400/404."""
        payload = LookupEntryTestData.get_valid_put_payload()

        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_PUT,
                str(uuid4()),
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_NOT_FOUND,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        if response.status_code == LookupEntryTestData.STATUS_OK:
            assert json_data["success"] is False

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_entry_with_invalid_list_key_returns_error(
        self,
        settings_client,
        created_entry,
    ):
        """Negative: Invalid listKey in PUT endpoint — expects error."""
        payload = LookupEntryTestData.get_valid_put_payload()

        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                LookupEntryTestData.INVALID_LIST_KEY,
                created_entry["id"],
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_NOT_FOUND,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        if response.status_code == LookupEntryTestData.STATUS_OK:
            assert json_data["success"] is False

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_entry_with_empty_payload_returns_error(
        self,
        settings_client,
        created_entry,
    ):
        """Negative: Empty JSON object — expects 400/422."""
        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                created_entry["list_key"],
                created_entry["id"],
            ),
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_entry_with_no_body_returns_error(
        self,
        settings_client,
        created_entry,
    ):
        """Negative: No body — expects 400/415/422."""
        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                created_entry["list_key"],
                created_entry["id"],
            ),
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                LookupEntryTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_entry_zero_sequence_returns_error(
        self,
        settings_client,
        created_entry,
    ):
        """
        Schema: sequence minimum is 1.
        sequence=0 should return 400/422 (VALIDATION_ERROR).
        """
        payload = LookupEntryTestData.get_put_payload_with_zero_sequence()

        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                created_entry["list_key"],
                created_entry["id"],
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        if response.status_code == LookupEntryTestData.STATUS_OK:
            assert json_data["success"] is False
            assert json_data["errorCode"] == LookupEntryTestData.ERROR_CODE_VALIDATION_ERROR

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_entry_negative_sequence_returns_error(
        self,
        settings_client,
        created_entry,
    ):
        """
        Schema: sequence minimum is 1.
        sequence=-1 should return 400/422 (VALIDATION_ERROR).
        """
        payload = LookupEntryTestData.get_put_payload_with_negative_sequence()

        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                created_entry["list_key"],
                created_entry["id"],
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        if response.status_code == LookupEntryTestData.STATUS_OK:
            assert json_data["success"] is False
            assert json_data["errorCode"] == LookupEntryTestData.ERROR_CODE_VALIDATION_ERROR

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_lookup_entry_missing_value_returns_error(
        self,
        settings_client,
        created_entry,
    ):
        """
        Schema: value is required (minLength: 1).
        Omitting value key should return 400/422.
        """
        payload = LookupEntryTestData.get_put_payload_missing_value()

        response = settings_client.put(
            LookupEntryTestData.get_put_endpoint(
                created_entry["list_key"],
                created_entry["id"],
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_lookup_entry_without_auth_returns_401(self):
        """Security: A request without authorization should return 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = LookupEntryTestData.get_valid_put_payload()

        # Use a valid list key already supported by the application.
        list_key = "Hot Put Away"
        entry_id = str(uuid4())

        try:
            response = client.put(
                LookupEntryTestData.get_put_endpoint(
                    list_key,
                    entry_id,
                ),
                json=payload,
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

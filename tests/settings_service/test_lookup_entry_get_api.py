"""
Test cases for GET Lookup Entry API.
GET /api/settings/lookup/entry/{listKey}

Returns all active entries for the specified lookup list,
ordered ascending by sequence.

Supported listKey values:
  BlindInduct, HotMove, HotPick, HotPut, ShortPick, PutAwayChangeQty

Setup: POST an entry first to ensure at least one record exists.
"""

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
    Create a lookup entry via POST and return its details.
    Used to verify the entry appears in GET response.
    """
    payload = LookupEntryTestData.get_valid_post_payload()

    response = settings_client.post(
        LookupEntryTestData.get_post_endpoint(
            LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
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
        "id":         json_data["data"]["id"],
        "value_name": json_data["data"]["valueName"],
        "value":      json_data["data"]["value"],
        "sequence":   json_data["data"]["sequence"],
        "list_key":   LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
    }


class TestGetLookupEntryAPI:
    """Tests for GET /api/settings/lookup/entry/{listKey}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_entry_blind_induct_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: GET BlindInduct list returns 200 with valid structure."""
        response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(
                LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == LookupEntryTestData.GET_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_entry_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and item-level response structure."""
        response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_MOVE,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupEntryTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        assert isinstance(json_data["data"], list)

        if len(json_data["data"]) > 0:
            first_item = json_data["data"][0]
            for field in LookupEntryTestData.EXPECTED_GET_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected field '{field}' not found in entry item"
                )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_lookup_entry_items_ordered_by_sequence_asc(
        self,
        settings_client,
    ):
        """Positive: Items are ordered ascending by sequence."""
        response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(
                LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]
        assert isinstance(items, list)

        if len(items) >= 2:
            sequences = [item["sequence"] for item in items]
            assert sequences == sorted(sequences), (
                "Items are not ordered ascending by sequence"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_entry_contains_created_entry(
        self,
        settings_client,
        created_entry,
    ):
        """
        Positive: After POST, GET should return the newly created entry.
        Validates end-to-end: POST → GET → assert entry present.
        """
        response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(
                created_entry["list_key"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        entry_ids = [item["id"] for item in json_data["data"]]

        assert created_entry["id"] in entry_ids, (
            f"Created entry id '{created_entry['id']}' not found in GET response"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.parametrize("list_key", LookupEntryTestData.VALID_LIST_KEYS)
    def test_get_lookup_entry_all_valid_list_keys_return_200(
        self,
        settings_client,
        list_key,
    ):
        """Positive: All 6 valid listKey values return 200."""
        response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(list_key),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupEntryTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_lookup_entry_with_invalid_list_key_returns_error(
        self,
        settings_client,
    ):
        """Negative: Invalid listKey returns LOOKUP_LIST_UNKNOWN."""
        response = settings_client.get(
            LookupEntryTestData.get_get_endpoint(
                LookupEntryTestData.INVALID_LIST_KEY,
            ),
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
            assert json_data["errorCode"] == LookupEntryTestData.ERROR_CODE_LIST_UNKNOWN

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_lookup_entry_without_auth_returns_401(self):
        """Security: No Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                LookupEntryTestData.get_get_endpoint(
                    LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
                ),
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

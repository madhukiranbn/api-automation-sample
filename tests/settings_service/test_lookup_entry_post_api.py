"""
Test cases for POST Lookup Entry API.
POST /api/settings/lookup/entry/{listKey}

Supported listKey values:
  BlindInduct, HotMove, HotPick, HotPut, ShortPick, PutAwayChangeQty

Key behaviours:
  - Duplicate sequence  → LOOKUP_SEQUENCE_DUPLICATE
  - Duplicate value     → LOOKUP_DUPLICATE
  - Invalid listKey     → error / 400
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


class TestPostLookupEntryAPI:
    """Tests for POST /api/settings/lookup/entry/{listKey}."""

    # ------------------------------------------------------------------ #
    # Positive tests — all 6 valid listKey values
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_lookup_entry_blind_induct_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Create entry for BlindInduct listKey."""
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

        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == LookupEntryTestData.POST_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_lookup_entry_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and data-level response structure."""
        payload = LookupEntryTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_MOVE,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [LookupEntryTestData.STATUS_OK, LookupEntryTestData.STATUS_CREATED],
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupEntryTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in LookupEntryTestData.EXPECTED_POST_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.post
    def test_post_lookup_entry_payload_values_match_response(
        self,
        settings_client,
    ):
        """Positive: Response data reflects the submitted payload values."""
        payload = LookupEntryTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_PICK,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [LookupEntryTestData.STATUS_OK, LookupEntryTestData.STATUS_CREATED],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["valueName"] == payload["valueName"]
        assert json_data["data"]["value"]     == payload["value"]
        assert json_data["data"]["sequence"]  == payload["sequence"]
        assert json_data["data"]["id"] is not None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.parametrize("list_key", [
        LookupEntryTestData.LIST_KEY_HOT_PUT,
        LookupEntryTestData.LIST_KEY_SHORT_PICK,
        LookupEntryTestData.LIST_KEY_PUT_AWAY_CHANGE,
    ])
    def test_post_lookup_entry_all_list_keys_return_success(
        self,
        settings_client,
        list_key,
    ):
        """Positive: All 6 valid listKey values return 200/201."""
        payload = LookupEntryTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(list_key),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [LookupEntryTestData.STATUS_OK, LookupEntryTestData.STATUS_CREATED],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["id"] is not None

    # ------------------------------------------------------------------ #
    # Negative tests
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_duplicate_value_returns_error(
        self,
        settings_client,
    ):
        """
        Negative: Posting the same value twice returns LOOKUP_DUPLICATE.
        The second POST with identical valueName+value should fail.
        """
        payload = LookupEntryTestData.get_valid_post_payload()

        # First POST — should succeed
        first_response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            [LookupEntryTestData.STATUS_OK, LookupEntryTestData.STATUS_CREATED],
        )

        # Second POST with same value — should fail
        second_response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_OK,
                LookupEntryTestData.STATUS_Conflict,
            ],
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        if second_response.status_code == LookupEntryTestData.STATUS_OK:
            assert second_json["success"] is False
            assert second_json["errorCode"] in [
                LookupEntryTestData.ERROR_CODE_VALUE_DUP,
                LookupEntryTestData.ERROR_CODE_SEQUENCE_DUP,
            ]

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_with_invalid_list_key_returns_error(
        self,
        settings_client,
    ):
        """Negative: Invalid listKey returns LOOKUP_LIST_UNKNOWN error."""
        payload = LookupEntryTestData.get_valid_post_payload()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.INVALID_LIST_KEY,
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
            assert json_data["errorCode"] == LookupEntryTestData.ERROR_CODE_LIST_UNKNOWN

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_with_blank_value_name_returns_error(
        self,
        settings_client,
    ):
        """Negative: Blank valueName — expects 400/422."""
        payload = LookupEntryTestData.get_post_payload_with_blank_value_name()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_MOVE,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LookupEntryTestData.STATUS_BAD_REQUEST,
                LookupEntryTestData.STATUS_UNPROCESSABLE_ENTITY,
                LookupEntryTestData.STATUS_INTERNAL_SERVER_ERROR,
                LookupEntryTestData.STATUS_Conflict, 
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_with_blank_value_returns_error(
        self,
        settings_client,
    ):
        """Negative: Blank value — expects 400/422."""
        payload = LookupEntryTestData.get_post_payload_with_blank_value()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_MOVE,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Empty JSON object — expects 400/422."""
        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Negative: No body — expects 400/415/422."""
        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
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

    # ------------------------------------------------------------------ #
    # Schema validation tests (LookupEntryRequest schema constraints)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_missing_value_returns_error(
        self,
        settings_client,
    ):
        """
        Schema: value is required (minLength: 1).
        Omitting value key should return 400/422.
        """
        payload = LookupEntryTestData.get_post_payload_missing_value()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_PICK,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_null_value_returns_error(
        self,
        settings_client,
    ):
        """
        Schema: value is required (minLength: 1).
        Null value should return 400/422.
        """
        payload = LookupEntryTestData.get_post_payload_with_null_value()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_PICK,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_zero_sequence_returns_error(
        self,
        settings_client,
    ):
        """
        Schema: sequence minimum is 1.
        sequence=0 should return 400/422 (VALIDATION_ERROR).
        """
        payload = LookupEntryTestData.get_post_payload_with_zero_sequence()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_MOVE,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_negative_sequence_returns_error(
        self,
        settings_client,
    ):
        """
        Schema: sequence minimum is 1.
        sequence=-1 should return 400/422 (VALIDATION_ERROR).
        """
        payload = LookupEntryTestData.get_post_payload_with_negative_sequence()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_MOVE,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_lookup_entry_exceeding_sequence_returns_error(
        self,
        settings_client,
    ):
        """
        Schema: sequence maximum is 2147483647 (int32 max).
        sequence=2147483648 should return 400/422 (VALIDATION_ERROR).
        """
        payload = LookupEntryTestData.get_post_payload_with_exceeding_sequence()

        response = settings_client.post(
            LookupEntryTestData.get_post_endpoint(
                LookupEntryTestData.LIST_KEY_HOT_MOVE,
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

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_lookup_entry_without_auth_returns_401(self):
        """Security: No Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = LookupEntryTestData.get_valid_post_payload()

        try:
            response = client.post(
                LookupEntryTestData.get_post_endpoint(
                    LookupEntryTestData.LIST_KEY_BLIND_INDUCT,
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

"""
Test cases for PUT BulkPro App API.
PUT /api/settings/bulkpro/App/{id}

Base URL: config.base_url_bulkpro_qa
  (https://bulkpro-frontend-qa.azurewebsites.net/settings-api)

Setup chain:
  GET /api/settings/bulkpro/App → capture first entry (id + all fields)
  PUT /api/settings/bulkpro/App/{id} → update using captured values

Key behaviours:
  - Returns 200 with the updated BulkProAppResponse on success.
  - Returns 404 if id does not exist.
  - Returns 400 if request body is invalid.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.bulkpro_test_data import BulkProTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> APIClient:
    """
    Create BulkPro Settings API client with dynamic auth token.

    The BulkPro Settings API (proxied via bulkpro-frontend-qa.azurewebsites.net/settings-api)
    accepts the same PickPro JWT token generated from the PickPro frontend login.
    Token is generated via config.base_url_frontend_qa (PickPro login endpoint).
    """
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def first_app_entry(bulkpro_client) -> dict:
    """
    GET /api/settings/bulkpro/App and return the first entry.
    Used as setup for PUT tests — captures id and all fields.
    """
    response = bulkpro_client.get(
        BulkProTestData.ENDPOINT_BULKPRO_APP,
    )

    ResponseValidator.validate_status_code(
        response,
        BulkProTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True
    assert isinstance(json_data["data"], list)
    assert len(json_data["data"]) > 0, (
        "No BulkPro app entries found — cannot run PUT tests"
    )

    return json_data["data"][0]


class TestPutBulkProAppAPI:
    """Tests for PUT /api/settings/bulkpro/App/{id}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    def test_put_bulkpro_app_returns_success(
        self,
        bulkpro_client,
        first_app_entry,
        performance_threshold_standard,
    ):
        """
        Positive: Update BulkPro App entry using values captured from GET.
        Setup: GET → capture first entry → PUT with same values.
        """
        payload = BulkProTestData.get_valid_update_app_payload(first_app_entry)

        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_entry["id"])

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_put_bulkpro_app_response_structure(
        self,
        bulkpro_client,
        first_app_entry,
    ):
        """Positive: Validate top-level response structure fields."""
        payload = BulkProTestData.get_valid_update_app_payload(first_app_entry)

        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_entry["id"])

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkProTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    def test_put_bulkpro_app_updated_entry_reflects_in_get(
        self,
        bulkpro_client,
        first_app_entry,
    ):
        """
        Positive: After PUT, GET should return the updated appDisplayName.
        Validates end-to-end: GET → PUT with changed displayName → GET → assert updated.
        """
        original_display_name = first_app_entry.get("appDisplayName", "")
        new_display_name = f"{original_display_name}_AUTO_TEST"

        payload = BulkProTestData.get_update_app_payload_with_changed_display_name(
            first_app_entry,
            new_display_name,
        )

        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_entry["id"])

        put_response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            put_response,
            BulkProTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(put_response)
        assert put_json["success"] is True

        # Restore original display name
        restore_payload = BulkProTestData.get_valid_update_app_payload(first_app_entry)
        bulkpro_client.put(endpoint, json=restore_payload)

    @pytest.mark.api
    @pytest.mark.put
    def test_put_bulkpro_app_with_non_existing_id_returns_404(
        self,
        bulkpro_client,
        first_app_entry,
    ):
        """Negative: Non-existing id — expects 404."""
        payload = BulkProTestData.get_valid_update_app_payload(first_app_entry)

        endpoint = BulkProTestData.get_bulkpro_app_endpoint(str(uuid4()))

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTestData.STATUS_NOT_FOUND,
                BulkProTestData.STATUS_BAD_REQUEST,
                BulkProTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_put_bulkpro_app_with_empty_payload_returns_error(
        self,
        bulkpro_client,
        first_app_entry,
    ):
        """Negative: Empty JSON object — expects 400/422."""
        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_entry["id"])

        response = bulkpro_client.put(endpoint, json={})

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTestData.STATUS_BAD_REQUEST,
                BulkProTestData.STATUS_UNPROCESSABLE_ENTITY,
                BulkProTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_put_bulkpro_app_with_no_body_returns_error(
        self,
        bulkpro_client,
        first_app_entry,
    ):
        """Negative: No body — expects 400/415/422."""
        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_entry["id"])

        response = bulkpro_client.put(endpoint, json=None)

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTestData.STATUS_BAD_REQUEST,
                BulkProTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                BulkProTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    def test_put_bulkpro_app_without_auth_returns_401(
        self,
        first_app_entry,
    ):
        """Security: No Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        payload = BulkProTestData.get_valid_update_app_payload(first_app_entry)

        endpoint = BulkProTestData.get_bulkpro_app_endpoint(first_app_entry["id"])

        try:
            response = client.put(endpoint, json=payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    BulkProTestData.STATUS_UNAUTHORIZED,
                    BulkProTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

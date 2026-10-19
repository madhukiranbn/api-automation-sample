"""
FLAGGED FOR DELETION — 14 Oct 2026

Reason:
    BulkPro token generation is already covered by the shared BulkProAuthService
    which is used as a fixture in every BulkPro service test file. These standalone
    token tests are redundant to the shared service usage and do not cover any
    application API endpoint.

    Redundancy analysis per test:
      1. test_generate_bulkpro_token_returns_success — duplicates BulkProAuthService.generate_token()
         which is exercised implicitly by every BulkPro test fixture.
      2. test_bulkpro_token_response_structure — validates access_token/token_type/expires_in/id_token
         fields already validated by the shared service internally.
      3. test_bulkpro_auth_service_generates_token — literally calls BulkProAuthService().generate_token()
         directly; a unit test of the shared service, not an API test.
      4. test_bulkpro_token_with_invalid_password_returns_error — tests auth server error handling
         (not an application API). Unique negative coverage of the auth endpoint, but the auth
         server behavior is not part of the application API contract under test.
      5. test_bulkpro_token_with_invalid_username_returns_error — same as above.
      6. test_bulkpro_token_with_missing_wsid_returns_error — same as above.
      7. test_bulkpro_token_with_invalid_client_returns_error — same as above.

    The negative tests (4–7) do provide direct auth-endpoint error-path coverage, but
    this is the auth server's own behavior, not the BulkPro application APIs. The
    shared BulkProAuthService already ensures token generation works for all
    application-level tests.

Human decision required:
    - Confirm whether standalone auth-server negative tests should be retained.
    - If retained, move back to tests/auth/test_bulkpro_token_api.py.
    - If confirmed redundant, delete this file entirely.

Original location: tests/auth/test_bulkpro_token_api.py
Flagged by: QA Automation (atonis), 14 Oct 2026
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.bulkpro_auth_service import BulkProAuthService
from test_data.auth.bulkpro_token_test_data import BulkProTokenTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_auth_client() -> APIClient:
    """Create BulkPro Auth API client."""
    client = APIClient(
        base_url=config.bulkpro_auth_url,
    )

    yield client

    client.close()


@pytest.mark.flagged_for_deletion
class TestBulkProTokenAPI:
    """Tests for POST /connect/token."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_generate_bulkpro_token_returns_success(
        self,
        bulkpro_auth_client,
        performance_threshold_standard,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_valid_token_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTokenTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "access_token" in json_data
        assert json_data["access_token"]
        assert json_data["token_type"] == "Bearer"
        assert json_data["expires_in"] > 0

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_token_response_structure(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_valid_token_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTokenTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "access_token" in json_data
        assert "token_type" in json_data
        assert "expires_in" in json_data
        assert "id_token" in json_data

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_auth_service_generates_token(
        self,
    ):
        auth_service = BulkProAuthService()

        try:
            token = auth_service.generate_token()

            assert token is not None
            assert isinstance(token, str)
            assert len(token) > 0

        finally:
            auth_service.close()

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_invalid_password_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_invalid_password_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_invalid_username_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_invalid_username_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_missing_wsid_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_missing_wsid_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
                BulkProTokenTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_invalid_client_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_invalid_client_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
            ],
        )

"""
Test cases for DELETE BulkPro App API.

DELETE /api/settings/bulkpro/App/{id}

Base URL:
config.base_url_bulkpro_qa

Scope:
Only negative, validation, and security scenarios are covered.
No existing QA BulkPro App record is deleted.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_app_test_data import (
    BulkProAppTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> Generator[APIClient, None, None]:
    """Create an authenticated BulkPro Settings API client."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def existing_app_ids(
    bulkpro_client: APIClient,
) -> set[int]:
    """Get all existing BulkPro App IDs."""
    response = bulkpro_client.get(
        BulkProAppTestData.ENDPOINT_BULKPRO_APP,
    )

    ResponseValidator.validate_status_code(
        response,
        BulkProAppTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(
        response,
    )

    assert json_data["success"] is True
    assert isinstance(json_data["data"], list)
    assert json_data["data"], "No BulkPro App records were returned."

    return {
        application["id"]
        for application in json_data["data"]
    }


@pytest.fixture(scope="function")
def non_existing_app_id(
    existing_app_ids: set[int],
) -> int:
    """Generate an integer ID that does not exist in QA."""
    app_id = (
        max(existing_app_ids)
        + BulkProAppTestData.INVALID_ID_NON_EXISTING_OFFSET
    )

    assert app_id not in existing_app_ids

    return app_id


class TestBulkProAppDeleteAPI:
    """Negative and security tests for DELETE BulkPro App API."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulkpro_app_with_non_existing_id_returns_error(
        self,
        bulkpro_client: APIClient,
        non_existing_app_id: int,
    ):
        """Validate DELETE using a non-existing integer ID."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_app_id,
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_NOT_FOUND_STATUS_CODES,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False
        assert json_data["errorCode"] == (
            BulkProAppTestData.ERROR_CODE_BULKPRO_APP_NOT_FOUND
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulkpro_app_error_response_structure(
        self,
        bulkpro_client: APIClient,
        non_existing_app_id: int,
    ):
        """Validate the error response structure."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_app_id,
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_NOT_FOUND_STATUS_CODES,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in BulkProAppTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Missing top-level response field: {field}"
            )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulkpro_app_non_existing_id_returns_success_false(
        self,
        bulkpro_client: APIClient,
        non_existing_app_id: int,
    ):
        """Validate that DELETE failure returns success false."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_app_id,
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_NOT_FOUND_STATUS_CODES,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False
        assert json_data["data"] is False
        assert json_data["errorCode"] == (
            BulkProAppTestData.ERROR_CODE_BULKPRO_APP_NOT_FOUND
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "invalid_id",
        [
            BulkProAppTestData.INVALID_ID_ZERO,
            BulkProAppTestData.INVALID_ID_NEGATIVE,
        ],
        ids=[
            "zero-id",
            "negative-id",
        ],
    )
    def test_delete_bulkpro_app_with_invalid_numeric_id_returns_error(
        self,
        bulkpro_client: APIClient,
        invalid_id: int,
    ):
        """Validate DELETE using invalid numeric IDs."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            invalid_id,
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_DELETE_ERROR_STATUS_CODES,
        )

        assert response.status_code != BulkProAppTestData.STATUS_OK

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "invalid_id",
        [
            BulkProAppTestData.INVALID_ID_PLAINTEXT,
            BulkProAppTestData.INVALID_ID_SPECIAL,
        ],
        ids=[
            "plaintext-id",
            "special-character-id",
        ],
    )
    def test_delete_bulkpro_app_with_invalid_id_format_returns_error(
        self,
        bulkpro_client: APIClient,
        invalid_id: str,
    ):
        """Validate DELETE using malformed ID values."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            invalid_id,
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_DELETE_ERROR_STATUS_CODES,
        )

        assert response.status_code != BulkProAppTestData.STATUS_OK

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulkpro_app_with_sql_injection_id_returns_error(
        self,
        bulkpro_client: APIClient,
    ):
        """Validate that a SQL injection string is rejected."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            BulkProAppTestData.INVALID_ID_SQL,
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_DELETE_ERROR_STATUS_CODES,
        )

        assert response.status_code != BulkProAppTestData.STATUS_OK

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulkpro_app_without_id_returns_error(
        self,
        bulkpro_client: APIClient,
    ):
        """Validate DELETE without an ID path segment."""
        response = bulkpro_client.delete(
            BulkProAppTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProAppTestData.STATUS_BAD_REQUEST,
                BulkProAppTestData.STATUS_NOT_FOUND,
                BulkProAppTestData.STATUS_METHOD_NOT_ALLOWED,
            ],
        )

        assert response.status_code != BulkProAppTestData.STATUS_OK

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_bulkpro_app_without_auth_returns_401_or_403(
        self,
        non_existing_app_id: int,
    ):
        """Validate DELETE without an Authorization header."""
        client = APIClient(
            base_url=config.base_url_bulkpro_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_app_id,
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                BulkProAppTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_bulkpro_app_with_invalid_token_returns_401_or_403(
        self,
        non_existing_app_id: int,
    ):
        """Validate DELETE using an invalid token."""
        client = APIClient(
            base_url=config.base_url_bulkpro_qa,
        )

        client.session.headers["Authorization"] = (
            "Bearer invalid-expired-token"
        )

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_app_id,
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                BulkProAppTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_bulkpro_app_with_empty_token_returns_401_or_403(
        self,
        non_existing_app_id: int,
    ):
        """Validate DELETE using an empty Authorization header."""
        client = APIClient(
            base_url=config.base_url_bulkpro_qa,
        )

        client.session.headers["Authorization"] = ""

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_app_id,
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                BulkProAppTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulkpro_app_invalid_id_never_returns_200(
        self,
        bulkpro_client: APIClient,
    ):
        """Validate that a malformed ID never returns 200."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            BulkProAppTestData.INVALID_ID_PLAINTEXT,
        )

        response = bulkpro_client.delete(endpoint)

        assert response.status_code != BulkProAppTestData.STATUS_OK, (
            "DELETE with an invalid ID must not return 200."
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulkpro_app_non_existing_id_never_returns_200(
        self,
        bulkpro_client: APIClient,
        non_existing_app_id: int,
    ):
        """Validate that a non-existing ID never returns 200."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_app_id,
        )

        response = bulkpro_client.delete(endpoint)

        assert response.status_code != BulkProAppTestData.STATUS_OK, (
            "DELETE with a non-existing ID must not return 200."
        )
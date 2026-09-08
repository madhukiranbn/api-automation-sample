"""
Test cases for DELETE BulkPro Config Menus API.
DELETE /api/settings/bulkpro/config/menus/{menuName}

Base URL:
config.base_url_settings_qa

IMPORTANT

There is no POST endpoint for creating menu records.

As per framework policy:

- Never delete production/shared data.
- Only delete automation-created records.
- Since no safe test data can be created, the successful DELETE
  scenario is intentionally skipped.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_test_data import BulkProTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> APIClient:
    """Create authenticated BulkPro Settings API client."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestDeleteBulkProMenusAPI:
    """Tests for DELETE /api/settings/bulkpro/config/menus/{menuName}."""

    @pytest.mark.skip(
        reason=(
            "No POST endpoint exists to create disposable test data. "
            "Framework policy prohibits deleting shared QA data."
        )
    )
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_delete_bulkpro_menu_returns_200(
        self,
    ):
        """
        Intentionally skipped.

        Successful DELETE is not automated because there is
        no safe automation-created record available.
        """

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_non_existing_menu_returns_error(
        self,
        bulkpro_client,
    ):
        """
        DELETE using a random menu name.

        Expected:
            400 or 404
        """
        menu_name = f"AUTO_DELETE_{uuid4().hex[:8]}"

        endpoint = (
            BulkProTestData.get_delete_menu_endpoint(
                menu_name,
            )
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTestData.STATUS_BAD_REQUEST,
                BulkProTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_empty_menu_name_returns_error(
        self,
        bulkpro_client,
    ):
        """
        DELETE using an empty menu name.

        Expected:
            404 or 405
        """
        endpoint = (
            BulkProTestData.get_delete_menu_endpoint("")
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTestData.STATUS_NOT_FOUND,
                BulkProTestData.STATUS_METHOD_NOT_ALLOWED,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_invalid_menu_name_returns_error(
        self,
        bulkpro_client,
    ):
        """
        DELETE using invalid characters.

        Expected:
            400 or 404
        """
        endpoint = (
            BulkProTestData.get_delete_menu_endpoint(
                BulkProTestData.INVALID_MENU_NAME_SPECIAL,
            )
        )

        response = bulkpro_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTestData.STATUS_BAD_REQUEST,
                BulkProTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_menu_without_auth_returns_401(
        self,
    ):
        """
        DELETE without Authorization header.

        Expected:
            401 or 403
        """
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        endpoint = (
            BulkProTestData.get_delete_menu_endpoint(
                f"AUTO_DELETE_{uuid4().hex[:8]}",
            )
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                BulkProTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )

        finally:
            client.close()
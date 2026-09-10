"""
Test cases for GET BulkPro Config Menus API.

Endpoint:
GET /api/settings/bulkpro/config/menus

Base URL:
config.base_url_settings_qa
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_user_menus_test_data import (
    BulkProMenusTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> Generator[APIClient, None, None]:
    """Create an authenticated BulkPro Settings API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth_service.close()


class TestBulkProMenusGetAPI:
    """Tests for GET /api/settings/bulkpro/config/menus."""

    @staticmethod
    def get_menus_response(
        client: APIClient,
    ) -> tuple[object, dict, list]:
        """Call the endpoint and return response, JSON body and menus."""
        response = client.get(
            BulkProMenusTestData.ENDPOINT_BULKPRO_MENUS
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProMenusTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response
        )
        menus = json_data.get("data", {}).get("menus", [])

        return response, json_data, menus

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_menus_returns_200(
        self,
        bulkpro_client,
        performance_threshold_standard,
    ):
        response, json_data, _ = self.get_menus_response(
            bulkpro_client
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        assert json_data.get("success") is True
        assert json_data.get("data") is not None
        assert json_data.get("errorCode") is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_menus_top_level_response_structure(
        self,
        bulkpro_client,
    ):
        _, json_data, _ = self.get_menus_response(
            bulkpro_client
        )

        for field in (
            BulkProMenusTestData.EXPECTED_TOP_LEVEL_FIELDS
        ):
            assert field in json_data, (
                f"Expected top-level field '{field}' "
                "missing from response"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_menus_data_contains_menus_key(
        self,
        bulkpro_client,
    ):
        _, json_data, _ = self.get_menus_response(
            bulkpro_client
        )

        data = json_data.get("data")

        assert isinstance(data, dict), (
            "Expected 'data' to be a dictionary"
        )

        for field in (
            BulkProMenusTestData.EXPECTED_MENUS_DATA_FIELDS
        ):
            assert field in data, (
                f"Expected field '{field}' missing from data"
            )

        assert isinstance(data["menus"], list), (
            "Expected data.menus to be a list"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_menus_items_have_expected_fields(
        self,
        bulkpro_client,
    ):
        _, _, menus = self.get_menus_response(
            bulkpro_client
        )

        for index, item in enumerate(menus):
            assert isinstance(item, dict), (
                f"Menu item at index {index} must be a dictionary"
            )

            for field in (
                BulkProMenusTestData.EXPECTED_MENU_ITEM_FIELDS
            ):
                assert field in item, (
                    f"Expected field '{field}' missing from "
                    f"menu item at index {index}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_menus_items_data_types(
        self,
        bulkpro_client,
    ):
        _, _, menus = self.get_menus_response(
            bulkpro_client
        )

        for index, item in enumerate(menus):
            for field, expected_type in (
                BulkProMenusTestData.EXPECTED_MENU_ITEM_TYPES.items()
            ):
                assert isinstance(item[field], expected_type), (
                    f"Field '{field}' at index {index} has invalid type "
                    f"{type(item[field]).__name__}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_menus_have_non_empty_menu_names(
        self,
        bulkpro_client,
    ):
        _, _, menus = self.get_menus_response(
            bulkpro_client
        )

        for index, item in enumerate(menus):
            menu_name = item.get("menuName")

            assert isinstance(menu_name, str), (
                f"menuName at index {index} must be a string"
            )
            assert menu_name.strip(), (
                f"menuName at index {index} must not be empty"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_menus_display_order_is_non_negative(
        self,
        bulkpro_client,
    ):
        _, _, menus = self.get_menus_response(
            bulkpro_client
        )

        for item in menus:
            display_order = item.get("displayOrder")

            assert isinstance(display_order, int), (
                "displayOrder must be an integer"
            )
            assert display_order >= 0, (
                f"displayOrder must be non-negative for menu "
                f"'{item.get('menuName')}', got {display_order}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_bulkpro_menus_with_unexpected_query_param(
        self,
        bulkpro_client,
    ):
        response = bulkpro_client.get(
            BulkProMenusTestData.ENDPOINT_BULKPRO_MENUS,
            params=(
                BulkProMenusTestData.UNEXPECTED_QUERY_PARAMS
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProMenusTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response
        )

        assert json_data.get("success") is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulkpro_menus_without_auth_returns_unauthorized(
        self,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa
        )

        try:
            client.session.headers.pop(
                "Authorization",
                None,
            )

            response = client.get(
                BulkProMenusTestData.ENDPOINT_BULKPRO_MENUS
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProMenusTestData
                .EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()
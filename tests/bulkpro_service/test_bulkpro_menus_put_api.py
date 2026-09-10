"""
Test cases for PUT BulkPro Config Menus API.

PUT /api/settings/bulkpro/config/menus/{menuName}

Application Master:
GET /api/settings/applications
"""

from collections.abc import Generator
from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_application_master_test_data import (
    ApplicationMasterTestData,
)
from test_data.bulkpro_service.bulkpro_test_data import BulkProTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> Generator[APIClient, None, None]:
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def selected_menu_entry(bulkpro_client: APIClient) -> dict:
    response = bulkpro_client.get(
        BulkProTestData.ENDPOINT_BULKPRO_MENUS
    )

    ResponseValidator.validate_status_code(
        response,
        BulkProTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)
    menus = json_data.get("data", {}).get("menus", [])

    assert isinstance(menus, list)
    assert menus, "No BulkPro menu entries found."

    workstation_menu = next(
        (
            menu
            for menu in menus
            if menu.get("menuName") == "Workstations"
        ),
        None,
    )

    return workstation_menu or menus[0]


@pytest.fixture(scope="function")
def application_entries(bulkpro_client: APIClient) -> list:
    response = bulkpro_client.get(
        ApplicationMasterTestData.ENDPOINT_APPLICATIONS,
        params=ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
    )

    ResponseValidator.validate_status_code(
        response,
        ApplicationMasterTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)
    applications = json_data.get("data")

    assert isinstance(applications, list)
    assert applications, "No BulkPro application entries found."

    return applications


class TestBulkProMenusPutAPI:

    @staticmethod
    def get_application_id(
        menu_entry: dict,
        applications: list,
    ) -> int:
        app_name = menu_entry.get("appName")

        application = next(
            (
                item
                for item in applications
                if item.get("appName") == app_name
            ),
            None,
        )

        assert application is not None, (
            f"No Application Master record found for appName "
            f"{app_name!r}."
        )

        app_id = application.get("id")

        assert isinstance(app_id, int), (
            f"Application ID for {app_name!r} must be an integer."
        )

        return app_id

    @staticmethod
    def build_menu_payload(
        menu_entry: dict,
        applications: list,
    ) -> dict:
        app_id = TestBulkProMenusPutAPI.get_application_id(
            menu_entry,
            applications,
        )

        return {
            "appID": app_id,
            "menuDisplayName": menu_entry.get(
                "menuDisplayName",
                "",
            ),
            "menuUrl": menu_entry.get("menuUrl"),
            "parentMenuName": menu_entry.get(
                "parentMenuName"
            ),
            "status": menu_entry.get("status"),
            "displayOrder": menu_entry.get(
                "displayOrder",
                0,
            ),
            "userSecurity": menu_entry.get(
                "userSecurity",
                False,
            ),
        }

    @staticmethod
    def get_menu_by_name(
        client: APIClient,
        menu_name: str,
    ) -> dict:
        response = client.get(
            BulkProTestData.ENDPOINT_BULKPRO_MENUS
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        menus = json_data.get("data", {}).get("menus", [])

        menu_entry = next(
            (
                menu
                for menu in menus
                if menu.get("menuName") == menu_name
            ),
            None,
        )

        assert menu_entry is not None, (
            f"Menu {menu_name!r} not found."
        )

        return menu_entry

    @staticmethod
    def validate_restored_menu(
        restored_menu: dict,
        original_menu: dict,
        original_app_id: int,
    ) -> None:
        expected_values = {
            "appID": original_app_id,
            "menuDisplayName": original_menu.get(
                "menuDisplayName"
            ),
            "menuUrl": original_menu.get("menuUrl"),
            "parentMenuName": original_menu.get(
                "parentMenuName"
            ),
            "status": original_menu.get("status"),
            "displayOrder": original_menu.get(
                "displayOrder"
            ),
            "userSecurity": original_menu.get(
                "userSecurity"
            ),
        }

        for field, expected_value in expected_values.items():
            assert restored_menu.get(field) == expected_value, (
                f"Field {field!r} was not restored. "
                f"Expected {expected_value!r}, "
                f"got {restored_menu.get(field)!r}."
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_menu_returns_success(
        self,
        bulkpro_client,
        selected_menu_entry,
        application_entries,
        performance_threshold_standard,
    ):
        menu_name = selected_menu_entry["menuName"]
        endpoint = BulkProTestData.get_bulkpro_menu_endpoint(
            menu_name
        )

        payload = self.build_menu_payload(
            selected_menu_entry,
            application_entries,
        )

        response = bulkpro_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True
        assert json_data.get("data") is True
        assert json_data.get("errorCode") is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_menu_uses_application_master_id(
        self,
        bulkpro_client,
        selected_menu_entry,
        application_entries,
    ):
        app_id = self.get_application_id(
            selected_menu_entry,
            application_entries,
        )

        payload = self.build_menu_payload(
            selected_menu_entry,
            application_entries,
        )

        assert payload["appID"] == app_id
        assert payload["appID"] == selected_menu_entry["appID"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_menu_update_persists_and_restores(
        self,
        bulkpro_client,
        selected_menu_entry,
        application_entries,
    ):
        menu_name = selected_menu_entry["menuName"]
        endpoint = BulkProTestData.get_bulkpro_menu_endpoint(
            menu_name
        )

        original_payload = self.build_menu_payload(
            selected_menu_entry,
            application_entries,
        )

        original_app_id = original_payload["appID"]
        original_display_name = original_payload[
            "menuDisplayName"
        ]

        suffix = f"_AUTO_{uuid4().hex[:8]}"
        maximum_length = 255 - len(suffix)

        updated_display_name = (
            f"{original_display_name[:maximum_length]}{suffix}"
        )

        updated_payload = original_payload.copy()
        updated_payload["menuDisplayName"] = (
            updated_display_name
        )

        try:
            update_response = bulkpro_client.put(
                endpoint,
                json=updated_payload,
            )

            ResponseValidator.validate_status_code(
                update_response,
                BulkProTestData.STATUS_OK,
            )

            update_json = ResponseValidator.validate_json_response(
                update_response
            )

            assert update_json.get("success") is True
            assert update_json.get("data") is True
            assert update_json.get("errorCode") is None

            updated_menu = self.get_menu_by_name(
                bulkpro_client,
                menu_name,
            )

            assert (
                updated_menu.get("menuDisplayName")
                == updated_display_name
            )

            assert updated_menu.get("appID") == original_app_id

        finally:
            restore_response = bulkpro_client.put(
                endpoint,
                json=original_payload,
            )

            ResponseValidator.validate_status_code(
                restore_response,
                BulkProTestData.STATUS_OK,
            )

            restore_json = ResponseValidator.validate_json_response(
                restore_response
            )

            assert restore_json.get("success") is True
            assert restore_json.get("data") is True
            assert restore_json.get("errorCode") is None

            restored_menu = self.get_menu_by_name(
                bulkpro_client,
                menu_name,
            )

            self.validate_restored_menu(
                restored_menu,
                selected_menu_entry,
                original_app_id,
            )
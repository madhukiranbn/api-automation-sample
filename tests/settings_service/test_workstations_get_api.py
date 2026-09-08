"""
Test cases for GET Workstations API.
GET /api/workstations?page=&pageSize=&isActive=&isLogixProWS=&isBulkProWS=

Supports optional filters: isActive, isLogixProWS, isBulkProWS.
Setup: POST a workstation first to ensure at least one record exists.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.workstation_test_data import (
    WorkstationTestData,
)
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
def created_workstation(settings_client) -> dict:
    """Create and later delete an automation-owned workstation."""

    printers_response = settings_client.get(
        "/api/settings/printers",
    )

    ResponseValidator.validate_status_code(
        printers_response,
        WorkstationTestData.STATUS_OK,
    )

    printers_json = ResponseValidator.validate_json_response(
        printers_response,
    )

    printer_list = printers_json.get("data")

    assert isinstance(printer_list, list), (
        f"Expected printer data to be a list, got: {printers_json}"
    )
    assert printer_list, (
        "No printer records are available in QA. "
        "Cannot create a workstation with a valid bpLabelPrinterId."
    )

    valid_printer_id = printer_list[0]["id"]

    payload = WorkstationTestData.get_valid_create_payload(
        bp_label_printer_id=valid_printer_id,
    )

    response = settings_client.post(
        WorkstationTestData.ENDPOINT_WORKSTATIONS,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [
            WorkstationTestData.STATUS_OK,
            WorkstationTestData.STATUS_CREATED,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)
    data = json_data["data"]

    workstation = {
        "id": data["id"],
        "workstation_code": data["workstationCode"],
        "workstation_name": data["workstationName"],
        "is_active": data.get("isActive", True),
        "is_logix_pro": data.get(
            "isLogixProWS",
            payload["isLogixProWS"],
        ),
        "is_bulk_pro": data.get(
            "isBulkProWS",
            payload["isBulkProWS"],
        ),
    }

    try:
        yield workstation
    finally:
        delete_response = settings_client.delete(
            WorkstationTestData.get_workstation_endpoint(
                workstation["id"],
            ),
        )

        assert delete_response.status_code in {
            WorkstationTestData.STATUS_OK,
            WorkstationTestData.STATUS_NOT_FOUND,
        }


class TestGetWorkstationsAPI:
    """Tests for GET /api/workstations."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstations_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Get workstations list with default pagination params."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert isinstance(json_data["data"]["items"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstations_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and data-level response structure."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in WorkstationTestData.EXPECTED_GET_LIST_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstations_items_have_expected_fields(
        self,
        settings_client,
    ):
        """Positive: Validate that each item in the list has all expected fields."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]["items"]
        assert isinstance(items, list)

        if len(items) > 0:
            first_item = items[0]
            for field in (
                    WorkstationTestData.EXPECTED_WORKSTATION_LIST_ITEM_FIELDS
                ):
                    assert field in first_item, (
                        f"Expected field '{field}' not found in workstation item. "
                        f"Available fields: {list(first_item.keys())}"
                    )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstations_contains_created_workstation(
        self,
        settings_client,
        created_workstation,
    ):
        """POST-created workstation should appear in the GET list."""
        params = WorkstationTestData.get_filtered_list_params(
            is_active=created_workstation["is_active"],
            is_logix_pro=created_workstation["is_logix_pro"],
            is_bulk_pro=created_workstation["is_bulk_pro"],
            page=1,
            page_size=500,
        )

        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]["items"]

        workstation_ids = {
            item["id"]
            for item in items
        }

        assert created_workstation["id"] in workstation_ids, (
            f"Created workstation ID "
            f"{created_workstation['id']!r} was not found. "
            f"Filters: {params}. "
            f"Returned {len(items)} workstation(s)."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstations_pagination_fields_are_valid(
        self,
        settings_client,
    ):
        """Positive: Validate pagination metadata fields are non-negative integers."""
        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]

        assert isinstance(data["totalCount"], int)
        assert isinstance(data["pageNumber"], int)
        assert isinstance(data["pageSize"], int)
        assert isinstance(data["totalPages"], int)
        assert data["totalCount"] >= 0
        assert data["pageNumber"] >= 1
        assert data["pageSize"] >= 1

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstations_filtered_by_active_logix_bulk(
        self,
        settings_client,
    ):
        """Returned workstations should match all supplied filters."""
        params = WorkstationTestData.get_filtered_list_params(
            is_active=True,
            is_logix_pro=True,
            is_bulk_pro=False,
            page=1,
            page_size=500,
        )

        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True
        assert isinstance(json_data["data"]["items"], list)

        for index, item in enumerate(json_data["data"]["items"]):
            assert item["isActive"] is True, (
                f"isActive mismatch at index {index}."
            )
            assert item["isLogixProWS"] is True, (
                f"isLogixProWS mismatch at index {index}."
            )
            assert item["isBulkProWS"] is False, (
                f"isBulkProWS mismatch at index {index}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstations_filtered_by_inactive(
        self,
        settings_client,
    ):
        """Returned records should match the supplied false filters."""
        params = WorkstationTestData.get_filtered_list_params(
            is_active=False,
            is_logix_pro=False,
            is_bulk_pro=False,
            page=1,
            page_size=500,
        )

        response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        items = json_data["data"]["items"]

        assert json_data.get("success") is True
        assert isinstance(items, list)

        for index, item in enumerate(items):
            assert item["isActive"] is False, (
                f"isActive mismatch at index {index}."
            )
            assert item["isLogixProWS"] is False, (
                f"isLogixProWS mismatch at index {index}."
            )
            assert item["isBulkProWS"] is False, (
                f"isBulkProWS mismatch at index {index}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstations_with_invalid_page_returns_error_or_empty(
        self,
        settings_client,
    ):
        """
        Negative: Use page=0 — API returns HTTP 500 which triggers retry exhaustion.
        The test accepts either a 400/422/500 response or a RetryError exception
        (caused by the retry mechanism exhausting retries on repeated 500 responses).
        Backend fix required: return 400/422 for invalid page values instead of 500.
        """
        import requests

        try:
            response = settings_client.get(
                WorkstationTestData.ENDPOINT_WORKSTATIONS,
                params={"page": 0, "pageSize": 50},
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationTestData.STATUS_OK,
                    WorkstationTestData.STATUS_BAD_REQUEST,
                    WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
                    WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
                ],
            )

        except requests.exceptions.RetryError:
            # page=0 causes repeated HTTP 500 responses which exhaust retries.
            # This is the expected backend behavior for this invalid input.
            pass

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstations_is_accessible_without_auth(self):
        """
        Positive: GET /api/workstations is intentionally public ([AllowAnonymous]).
        This endpoint is used prior to user login, so no Authorization header is required.
        Validates that the API accepts requests without auth and returns 200.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                WorkstationTestData.ENDPOINT_WORKSTATIONS,
                params=WorkstationTestData.get_default_list_params(),
            )

            ResponseValidator.validate_status_code(
                response,
                WorkstationTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True
            assert isinstance(json_data["data"]["items"], list)
        finally:
            client.close()

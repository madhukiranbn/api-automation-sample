"""
Test cases for GET /api/orders/ManualTransaction/locations API.

Current Swagger KEY: order|GET|/api/orders/manualtransaction/locations
Backend: OrderManualTransactionsController.GetLocations()
  -> IManualTransactionService.GetLocationsAsync(request, claims)
  -> LegacyCommonResponse<List<InventoryMapItemQtyResponse>>

Request: GetLocationsRequest { ItemNumber:str? } (optional query param)
Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Data Available", isExecuted:true, statusCode, messages }
data: List[{ itemQty:int, locationNumber:str, invMapID:guid, quarantine:bool }]
  (InventoryMapItemQtyResponse — inventory-map lookup for a given item)

Business intent: Inventory-map lookup for a given item number. Returns all inventory locations
  carrying that item with qty, location code, invMapID, and quarantine flag.
  QA data — list may be empty if no inventory for the given item.
  Non-existing ItemNumber returns an empty list (not an error).

Developer scenario reconciliation:
  - No developer controller test for this endpoint found.
    NOT_APPLICABLE: No developer scenario available.

Coverage: H (happy path + envelope), S (schema/contract), B (non-existing ItemNumber returns empty list), A (auth).
Read-only — no mutation, no cleanup required.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.order_manager_test_data import OrderManagerTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
    """Create Order Service API client with a dynamic bearer token."""
    client = APIClient(base_url=config.base_url)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestGetManualTransactionLocationsAPI:
    """Tests for GET /api/orders/ManualTransaction/locations."""

    ENDPOINT = OrderManagerTestData.ENDPOINT_MANUAL_TRANSACTION_LOCATIONS

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_manual_transaction_locations_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: happy path returns 200 with a valid LegacyCommonResponse envelope."""
        response = order_service_client.get(
            self.ENDPOINT,
            params=OrderManagerTestData.get_locations_no_filter_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["isExecuted"] is True
        assert json_data["responseMessage"] == OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_DATA_AVAILABLE
        # data is a list — may be empty if no inventory in QA.
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_manual_transaction_locations_response_structure(
        self,
        order_service_client,
    ):
        """S: LegacyCommonResponse envelope fields match the Swagger contract."""
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in OrderManagerTestData.EXPECTED_LEGACY_ENVELOPE_FIELDS:
            assert field in json_data

        assert json_data["isExecuted"] is True
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_manual_transaction_locations_item_schema_when_data_present(
        self,
        order_service_client,
    ):
        """S: when data list is non-empty, each item has the expected fields and types."""
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: QA may have no inventory data — schema only checked when present.
        if len(json_data["data"]) > 0:
            first_item = json_data["data"][0]
            for field in OrderManagerTestData.EXPECTED_LOCATION_ITEM_FIELDS:
                assert field in first_item

            assert isinstance(first_item["itemQty"], int)
            assert isinstance(first_item["quarantine"], bool)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_manual_transaction_locations_non_existing_item_returns_empty_list(
        self,
        order_service_client,
    ):
        """B: non-existing ItemNumber returns empty list (not an error)."""
        response = order_service_client.get(
            self.ENDPOINT,
            params=OrderManagerTestData.get_locations_non_existing_item_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["isExecuted"] is True
        assert isinstance(json_data["data"], list)
        assert len(json_data["data"]) == 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_manual_transaction_locations_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(self.ENDPOINT)

            ResponseValidator.validate_status_code(
                response,
                [
                    OrderManagerTestData.STATUS_UNAUTHORIZED,
                    OrderManagerTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

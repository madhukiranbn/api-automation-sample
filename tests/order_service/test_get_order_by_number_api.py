"""
Test cases for Get Order By Number API.

Covered scenarios:
- Valid Pending order lookup
- Dynamic orderNumber
- Dynamic orderType
- Dynamic sourceId
- Response structure
- Invalid order number
- Missing orderType
- Missing sourceId
- Invalid orderType
- No-auth security case
- Released order should not be found under Pending
- Released order should be found under Completed
"""





import pytest

# NOTE_PP: GET /api/orders/by-number/{orderNumber} IS present in current Swagger catalog
# (order|GET|/api/orders/by-number/{ordernumber}). This file tests that active route.
# The legacy_dead_route / flagged_for_deletion markers were applied in error during
# the bulk legacy-classification pass (2026-08-19). Corrected 2026-08-19.
# NOTE_PP: GET /api/orders/by-number/{orderNumber} is present in current Swagger.
# Fixture creates an automation-owned order through the current ottemp endpoint.
# No legacy GET /api/orders/{id} dependency remains.
pytestmark = [
    pytest.mark.order_service,
]

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import CreateOrderTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
    """Create Order Service API client."""
    client = APIClient(base_url=config.base_url)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_order_details(order_service_client) -> dict:
    """
    Create an automation-owned Pending order and yield the details
    required by GET /api/orders/by-number/{orderNumber}.

    Cleanup: best-effort bulk-delete of automation-owned order only.
    """
    payload = CreateOrderTestData.get_valid_create_order_payload()

    payload["sourceId"] = 3
    payload["orderNotes"] = "Order_Notes_1"

    create_response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        create_response,
        CreateOrderTestData.STATUS_CREATED,
    )

    create_json = ResponseValidator.validate_json_response(create_response)

    order_data = create_json["data"]
    assert isinstance(order_data, dict)
    assert order_data.get("id")

    order_id = order_data["id"]

    yield {
        "order_id": order_id,
        "order_number": payload["orderNumber"],
        "order_type": "Pending",
        "source_id": payload["sourceId"],
    }

    # Best-effort cleanup of automation-owned data only.
    try:
        order_service_client.delete(
            "/api/orders/bulk-delete",
            json={
                "items": [
                    {
                        "orderId": order_id,
                        "orderLineIds": [],
                    }
                ]
            },
        )
    except Exception:
        pass


class TestGetOrderByNumberAPI:
    """Tests for GET /api/orders/by-number/{orderNumber}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_by_number_with_pending_order_returns_200(
        self,
        order_service_client,
        created_order_details,
        performance_threshold_standard,
    ):
        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
            params={
                "orderType": created_order_details["order_type"],
                "sourceId": created_order_details["source_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["id"] == created_order_details["order_id"]
        assert (
            json_data["data"]["orderNumber"]
            == created_order_details["order_number"]
        )
        assert json_data["data"]["sourceId"] == created_order_details["source_id"]
        assert json_data["data"]["subStateDescription"] == "Pending"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_by_number_response_structure(
        self,
        order_service_client,
        created_order_details,
    ):
        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
            params={
                "orderType": created_order_details["order_type"],
                "sourceId": created_order_details["source_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "success" in json_data
        assert "data" in json_data
        assert "message" in json_data
        assert "errorCode" in json_data

        assert "id" in json_data["data"]
        assert "orderNumber" in json_data["data"]
        assert "sourceId" in json_data["data"]
        assert "subStateDescription" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_by_number_with_invalid_order_number_returns_404(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            "/api/orders/by-number/INVALID_ORDER_NUMBER",
            params={
                "orderType": "Pending",
                "sourceId": 3,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["message"] == "Order 'INVALID_ORDER_NUMBER' not found."
        assert json_data["errorCode"] == "ORDER_NOT_FOUND"

    

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_by_number_without_order_type_returns_200(
        self,
        order_service_client,
        created_order_details,
    ):
        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
            params={
                "sourceId": created_order_details["source_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert (
            json_data["data"]["orderNumber"]
            == created_order_details["order_number"]
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_by_number_without_source_id_returns_200(
        self,
        order_service_client,
        created_order_details,
    ):
        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
            params={
                "orderType": created_order_details["order_type"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert (
            json_data["data"]["orderNumber"]
            == created_order_details["order_number"]
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_by_number_without_order_type_and_source_id_returns_200(
        self,
        order_service_client,
        created_order_details,
    ):
        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert (
            json_data["data"]["orderNumber"]
            == created_order_details["order_number"]
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_by_number_with_invalid_order_type_returns_404(
        self,
        order_service_client,
        created_order_details,
    ):
        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
            params={
                "orderType": "InvalidType",
                "sourceId": created_order_details["source_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["errorCode"] == "ORDER_NOT_FOUND"
        assert (
            json_data["message"]
            == f"Order '{created_order_details['order_number']}' not found."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_order_by_number_without_auth_returns_401(
        self,
        created_order_details,
    ):
        client = APIClient(
            base_url=config.base_url,
            headers={"Authorization": ""},
        )

        try:
            response = client.get(
                f"/api/orders/by-number/{created_order_details['order_number']}",
                params={
                    "orderType": created_order_details["order_type"],
                    "sourceId": created_order_details["source_id"],
                },
            )

            ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_UNAUTHORIZED,
        )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_released_order_by_number_with_pending_status_returns_404(
        self,
        order_service_client,
        created_order_details,
    ):
        release_payload = {
            "allowPartialRelease": True,
            "orderNumber": created_order_details["order_number"],
        }

        release_response = order_service_client.post(
            "/api/orders/release",
            json=release_payload,
        )

        ResponseValidator.validate_status_code(
            release_response,
            CreateOrderTestData.STATUS_OK,
        )

        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
            params={
                "orderType": "Pending",
                "sourceId": created_order_details["source_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["errorCode"] == "ORDER_NOT_FOUND"
        assert (
            json_data["message"]
            == f"Order '{created_order_details['order_number']}' not found."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_released_order_by_number_with_completed_status_returns_200(
        self,
        order_service_client,
        created_order_details,
    ):
        release_payload = {
            "allowPartialRelease": True,
            "orderNumber": created_order_details["order_number"],
        }

        release_response = order_service_client.post(
            "/api/orders/release",
            json=release_payload,
        )

        ResponseValidator.validate_status_code(
            release_response,
            CreateOrderTestData.STATUS_OK,
        )

        response = order_service_client.get(
            f"/api/orders/by-number/{created_order_details['order_number']}",
            params={
                "orderType": "Completed",
                "sourceId": created_order_details["source_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert (
            json_data["data"]["orderNumber"]
            == created_order_details["order_number"]
        )
        assert json_data["data"]["sourceId"] == created_order_details["source_id"]
        assert json_data["data"]["stateDescription"] == "In Progress"
        assert json_data["data"]["subStateDescription"] == "Open"
        assert len(json_data["data"]["lines"]) > 0
        assert json_data["data"]["lines"][0]["statusName"] == "Open"
        assert json_data["data"]["lines"][0]["statusId"] == 2
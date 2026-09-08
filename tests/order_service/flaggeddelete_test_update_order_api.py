"""
Test cases for Update Order API.
"""

import pytest

pytestmark = [
    pytest.mark.order_service,
    pytest.mark.legacy_dead_route,
    pytest.mark.flagged_for_deletion,
]

from uuid import uuid4

import pytest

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
def created_order_id(order_service_client) -> str:
    """Create order and return order ID."""
    payload = CreateOrderTestData.get_valid_create_order_payload()

    response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [
            CreateOrderTestData.STATUS_CREATED,
            CreateOrderTestData.STATUS_OK,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)
    # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
    # Extract only the UUID string — never interpolate a dict into a URL path param.
    order_data = json_data["data"]
    if isinstance(order_data, dict):
        return order_data["id"]
    return order_data


class TestUpdateOrderAPI:
    """Tests for PUT /api/orders/{id}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_returns_success(
        self,
        order_service_client,
        created_order_id,
        performance_threshold_standard,
    ):
        payload = {
            "typeId": 1,
            "sourceId": 1,
            "clientCustomerId": "C1000000-0000-0000-0000-000000000001",
            "importExportJobId": "12",
            "priority": 0,
            "requiredDate": "2026-05-12",
            "orderNotes": "Order_Notes",
            "emergency": True,
            "label": True,
            "inProcess": True,
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_id}",
            json=payload,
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
        assert json_data["data"]["id"] == created_order_id
        assert json_data["data"]["importExportJobId"] == "12"
        assert json_data["data"]["orderNotes"] == "Order_Notes"
        assert json_data["message"] == "Order updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_response_structure(
        self,
        order_service_client,
        created_order_id,
    ):
        payload = {
            "typeId": 1,
            "sourceId": 1,
            "clientCustomerId": "C1000000-0000-0000-0000-000000000001",
            "importExportJobId": "12",
            "priority": 0,
            "requiredDate": "2026-05-12",
            "orderNotes": "Order_Notes",
            "emergency": True,
            "label": True,
            "inProcess": True,
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_id}",
            json=payload,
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

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_with_invalid_order_id_returns_404(
        self,
        order_service_client,
    ):
        payload = {
            "typeId": 1,
            "sourceId": 1,
            "clientCustomerId": "C1000000-0000-0000-0000-000000000001",
            "importExportJobId": "12",
            "priority": 0,
            "requiredDate": "2026-05-12",
            "orderNotes": "Order_Notes",
            "emergency": True,
            "label": True,
            "inProcess": True,
        }

        response = order_service_client.put(
            "/api/orders/invalid-order-id",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_NOT_FOUND,
                CreateOrderTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_with_non_existing_order_id_returns_404_or_400(
        self,
        order_service_client,
    ):
        payload = {
            "typeId": 1,
            "sourceId": 1,
            "clientCustomerId": "C1000000-0000-0000-0000-000000000001",
            "importExportJobId": "12",
            "priority": 0,
            "requiredDate": "2026-05-12",
            "orderNotes": "Order_Notes",
            "emergency": True,
            "label": True,
            "inProcess": True,
        }

        response = order_service_client.put(
            f"/api/orders/{str(uuid4())}",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_NOT_FOUND,
                CreateOrderTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_without_payload_returns_422(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.put(
            f"/api/orders/{created_order_id}",
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            422,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == "FOREIGN_KEY_VIOLATION"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.put(
            f"/api/orders/{created_order_id}",
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["status"] == 400
        assert "errors" in json_data
        assert "A non-empty request body is required." in json_data["errors"][""]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_with_empty_json_body_returns_422(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.put(
            f"/api/orders/{created_order_id}",
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            422,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == "FOREIGN_KEY_VIOLATION"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_order_without_auth_returns_401(
        self,
        created_order_id,
    ):
        client = APIClient(
            base_url=config.base_url,
            headers={"Authorization": ""},
        )

        payload = {
            "typeId": 1,
            "sourceId": 1,
            "clientCustomerId": "C1000000-0000-0000-0000-000000000001",
            "importExportJobId": "12",
            "priority": 0,
            "requiredDate": "2026-05-12",
            "orderNotes": "Order_Notes",
            "emergency": True,
            "label": True,
            "inProcess": True,
        }

        try:
            response = client.put(
                f"/api/orders/{created_order_id}",
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    CreateOrderTestData.STATUS_UNAUTHORIZED,
                    CreateOrderTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

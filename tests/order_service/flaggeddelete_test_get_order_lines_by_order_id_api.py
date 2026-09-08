"""
Test cases for Get Order Lines API.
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
from test_data.order_service.add_order_line_test_data import AddOrderLineTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
        """Create Order Service API client."""
        client = APIClient(
            base_url=config.base_url,
        )

        auth_service = AuthService(
            config.base_url_frontend_qa,
        )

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

        assert json_data.get("data"), "Created order ID should be present"

        # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
        # Extract only the UUID string -- never interpolate a dict into a URL path param.
        order_data = json_data["data"]
        if isinstance(order_data, dict):
            return order_data["id"]
        return order_data


@pytest.fixture(scope="function")
def order_with_line_id(created_order_id) -> str:
        """Return order ID because create order payload already creates one line."""
        return created_order_id


class TestGetOrderLinesAPI:
    """Tests for GET /api/orders/{orderId}/lines."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_lines_returns_200(
        self,
        order_service_client,
        order_with_line_id,
        performance_threshold_standard,
    ):
        response = order_service_client.get(
            AddOrderLineTestData.get_endpoint(order_with_line_id),
        )

        ResponseValidator.validate_status_code(
            response,
            AddOrderLineTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_lines_response_structure(
        self,
        order_service_client,
        order_with_line_id,
    ):
        response = order_service_client.get(
            AddOrderLineTestData.get_endpoint(order_with_line_id),
        )

        ResponseValidator.validate_status_code(
            response,
            AddOrderLineTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "success" in json_data
        assert "data" in json_data
        assert "message" in json_data
        assert "errorCode" in json_data
        assert isinstance(json_data["success"], bool)
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_lines_contains_order_id(
        self,
        order_service_client,
        order_with_line_id,
    ):
        response = order_service_client.get(
            AddOrderLineTestData.get_endpoint(order_with_line_id),
        )

        ResponseValidator.validate_status_code(
            response,
            AddOrderLineTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert len(json_data["data"]) > 0, "Order lines should be returned"

        for line in json_data["data"]:
            assert line["orderId"] == order_with_line_id

    @pytest.mark.api
    @pytest.mark.get
    def test_get_order_lines_field_validation(
        self,
        order_service_client,
        order_with_line_id,
    ):
        response = order_service_client.get(
            AddOrderLineTestData.get_endpoint(order_with_line_id),
        )

        ResponseValidator.validate_status_code(
            response,
            AddOrderLineTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert len(json_data["data"]) > 0, "Order line list should not be empty"

        first_line = json_data["data"][0]

        expected_fields = [
            "id",
            "orderId",
            "orderNumber",
            "lineNumber",
            "statusName",
            "itemId",
            "requestedQuantity",
            "completedQuantity",
            "unitOfMeasureId",
            "lotNumber",
            "orderLineNotes",
            "toteId",
            "createdDate",
            "completedDate",
            "userFields",
            "statusId",
        ]

        for field in expected_fields:
            assert field in first_line, f"Missing field: {field}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_lines_with_invalid_order_id_returns_404(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            AddOrderLineTestData.get_endpoint("invalid-order-id"),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_NOT_FOUND,
                AddOrderLineTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_lines_with_non_existing_order_id_returns_404_or_empty(
        self,
        order_service_client,
    ):
        non_existing_order_id = str(uuid4())

        response = order_service_client.get(
            AddOrderLineTestData.get_endpoint(non_existing_order_id),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_OK,
                AddOrderLineTestData.STATUS_NOT_FOUND,
                AddOrderLineTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_order_lines_without_auth_returns_401(
        self,
        order_with_line_id,
    ):
        client = APIClient(
            base_url=config.base_url,
        )

        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                AddOrderLineTestData.get_endpoint(order_with_line_id),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    AddOrderLineTestData.STATUS_UNAUTHORIZED,
                    AddOrderLineTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
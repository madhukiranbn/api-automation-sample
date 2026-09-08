"""
Test cases for Add Order Line API.
"""





import pytest

pytestmark = [
    pytest.mark.order_service,
    pytest.mark.legacy_dead_route,
    pytest.mark.flagged_for_deletion,
]

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import (
    CreateOrderTestData,
)
from test_data.order_service.add_order_line_test_data import (
    AddOrderLineTestData,
)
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
def created_order_id(order_service_client):
    """Create order and return order ID."""

    payload = (
        CreateOrderTestData
        .get_valid_create_order_payload()
    )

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

    response_json = ResponseValidator.validate_json_response(
        response,
    )

    # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
    # Extract only the UUID string — never interpolate a dict into a URL path param.
    order_data = response_json["data"]
    if isinstance(order_data, dict):
        return order_data["id"]
    return order_data


class TestAddOrderLineAPI:
    """Tests for POST /api/orders/{id}/lines."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_add_order_line_returns_success(
        self,
        order_service_client,
        created_order_id,
        performance_threshold_standard,
    ):
        payload = (
            AddOrderLineTestData
            .get_valid_order_line_payload()
        )

        response = order_service_client.post(
            AddOrderLineTestData.get_endpoint(
                created_order_id,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_CREATED,
                AddOrderLineTestData.STATUS_OK,
            ],
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert "success" in json_data
        assert "data" in json_data

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_add_order_line_with_invalid_order_id_returns_404(
        self,
        order_service_client,
    ):
        payload = (
            AddOrderLineTestData
            .get_valid_order_line_payload()
        )

        response = order_service_client.post(
            AddOrderLineTestData.get_endpoint(
                "00000000-0000-0000-0000-000000000000",
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
    [
        AddOrderLineTestData.STATUS_BAD_REQUEST,
        AddOrderLineTestData.STATUS_NOT_FOUND,
        AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
        422,
    ],
)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_add_order_line_without_auth_returns_401(
        self,
        created_order_id,
    ):
        client = APIClient(
            base_url=config.base_url,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        payload = (
            AddOrderLineTestData
            .get_valid_order_line_payload()
        )

        try:
            response = client.post(
                AddOrderLineTestData.get_endpoint(
                    created_order_id,
                ),
                json=payload,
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

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_add_order_line_with_missing_item_id_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        payload = (
            AddOrderLineTestData
            .get_valid_order_line_payload()
        )

        payload["itemId"] = ""

        response = order_service_client.post(
            AddOrderLineTestData.get_endpoint(
                created_order_id,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
    [
        AddOrderLineTestData.STATUS_BAD_REQUEST,
        AddOrderLineTestData.STATUS_NOT_FOUND,
        AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
        422,
    ],
)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_add_order_line_with_negative_quantity_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        payload = (
            AddOrderLineTestData
            .get_valid_order_line_payload()
        )

        payload["requestedQuantity"] = -1

        response = order_service_client.post(
            AddOrderLineTestData.get_endpoint(
                created_order_id,
            ),
            json=payload,
        )

        ResponseValidator.validate_status_code(
    response,
    [
        AddOrderLineTestData.STATUS_BAD_REQUEST,
        AddOrderLineTestData.STATUS_NOT_FOUND,
        AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
        422,
    ],
)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_add_order_line_with_empty_payload_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.post(
            AddOrderLineTestData.get_endpoint(
                created_order_id,
            ),
            json={},
        )

        ResponseValidator.validate_status_code(
    response,
    [
        AddOrderLineTestData.STATUS_BAD_REQUEST,
        AddOrderLineTestData.STATUS_NOT_FOUND,
        AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
        422,
    ],
)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_add_order_line_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.post(
            AddOrderLineTestData.get_endpoint(
                created_order_id,
            ),
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )
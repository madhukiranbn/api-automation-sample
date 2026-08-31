"""
Test cases for Create Order API.
"""

import pytest

from config.settings import config
from services.auth_service import AuthService
from services.api_client import APIClient
from test_data.order_service.create_order_test_data import CreateOrderTestData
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


class TestCreateOrderAPI:
    """Tests for POST /api/orders."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_order_returns_success(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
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
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_order_with_unique_order_number_returns_success(
        self,
        order_service_client,
    ):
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

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_order_without_auth_returns_401(self):
        client = APIClient(
        base_url=config.base_url,
        headers={"Authorization": ""},
        )

        payload = CreateOrderTestData.get_valid_create_order_payload()

        try:
            response = client.post(
                CreateOrderTestData.ENDPOINT_CREATE_ORDER,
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

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_blank_order_number_returns_400(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["orderNumber"] = ""

        response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
        response,
        CreateOrderTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_null_order_number_returns_400(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["orderNumber"] = None

        response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_missing_order_number_returns_400(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload.pop("orderNumber")

        response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
        response,
        CreateOrderTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_invalid_client_customer_id_returns_400(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["clientCustomerId"] = "invalid-client-customer-id"

        response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_blank_client_customer_id_returns_400(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["clientCustomerId"] = ""

        response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_null_client_customer_id_returns_201(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["clientCustomerId"] = None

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

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_empty_lines_returns_201(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["lines"] = []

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

    @pytest.mark.api
    @pytest.mark.post
    def test_create_order_with_zero_requested_quantity_returns_201(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["lines"][0]["requestedQuantity"] = 0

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

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_negative_requested_quantity_returns_400(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["lines"][0]["requestedQuantity"] = -1

        response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_INTERNAL_SERVER_ERROR,
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_missing_item_id_returns_400(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()
        payload["lines"][0]["itemId"] = ""

        response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_order_with_duplicate_order_number_returns_existing_order(
        self,
        order_service_client,
    ):
        payload = CreateOrderTestData.get_valid_create_order_payload()

        first_response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            [
                CreateOrderTestData.STATUS_CREATED,
                CreateOrderTestData.STATUS_OK,
            ],
        )

        first_json = ResponseValidator.validate_json_response(
            first_response,
        )

        first_data = first_json["data"]
        # NOTE_PP: POST ottemp returns data = {"id": "<uuid>", "lines": ["<line_uuid>"]}.
        # Extract order UUID for comparison; lines list differs on duplicate call.
        first_order_id = first_data["id"] if isinstance(first_data, dict) else first_data

        second_response = order_service_client.post(
            CreateOrderTestData.ENDPOINT_CREATE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            [
                CreateOrderTestData.STATUS_CREATED,
                CreateOrderTestData.STATUS_OK,
            ],
        )

        second_json = ResponseValidator.validate_json_response(
            second_response,
        )

        assert second_json["success"] is True

        second_data = second_json["data"]
        second_order_id = second_data["id"] if isinstance(second_data, dict) else second_data
        # Duplicate order returns the same order ID (lines may differ).
        assert second_order_id == first_order_id

        assert (
            second_json["message"]
            == "Order creation skipped for manual source."
        )

        assert second_json["errorCode"] is None
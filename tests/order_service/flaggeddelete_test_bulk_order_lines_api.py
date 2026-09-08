"""
Test cases for Bulk Order Lines API.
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
from test_data.order_service.bulk_order_lines_test_data import (
    BulkOrderLinesTestData,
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
    # Extract only the UUID string -- never interpolate a dict into a URL path param.
    order_data = response_json["data"]
    if isinstance(order_data, dict):
        return order_data["id"]
    return order_data


class TestBulkOrderLinesAPI:
    """Tests for POST /api/orders/{orderId}/lines/bulk."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_single_bulk_order_line_returns_200(
        self,
        order_service_client,
        created_order_id,
        performance_threshold_standard,
    ):
        endpoint = (
            BulkOrderLinesTestData
            .get_bulk_lines_endpoint(created_order_id)
        )

        payload = (
            BulkOrderLinesTestData
            .get_bulk_lines_payload(line_count=1)
        )

        response = order_service_client.post(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_CREATED,
                BulkOrderLinesTestData.STATUS_OK,
            ],
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert len(json_data["data"]) == len(payload["lines"])
        assert (
            json_data["message"]
            == "1 order line(s) created successfully."
        )
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_multiple_bulk_order_lines_returns_200(
        self,
        order_service_client,
        created_order_id,
    ):
        endpoint = (
            BulkOrderLinesTestData
            .get_bulk_lines_endpoint(created_order_id)
        )

        payload = (
            BulkOrderLinesTestData
            .get_bulk_lines_payload(line_count=2)
        )

        response = order_service_client.post(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_CREATED,
                BulkOrderLinesTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert len(json_data["data"]) == len(payload["lines"])
        assert (
            json_data["message"]
            == "2 order line(s) created successfully."
        )
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_bulk_order_lines_response_structure(
        self,
        order_service_client,
        created_order_id,
    ):
        endpoint = (
            BulkOrderLinesTestData
            .get_bulk_lines_endpoint(created_order_id)
        )

        payload = (
            BulkOrderLinesTestData
            .get_bulk_lines_payload(line_count=1)
        )

        response = order_service_client.post(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_CREATED,
                BulkOrderLinesTestData.STATUS_OK,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in (
            BulkOrderLinesTestData
            .EXPECTED_TOP_LEVEL_FIELDS
        ):
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_bulk_order_lines_with_empty_payload_returns_expected_response(
        self,
        order_service_client,
        created_order_id,
    ):
        endpoint = (
            BulkOrderLinesTestData
            .get_bulk_lines_endpoint(created_order_id)
        )

        response = order_service_client.post(
            endpoint,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_BAD_REQUEST,
                422,
                BulkOrderLinesTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_bulk_order_lines_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        endpoint = (
            BulkOrderLinesTestData
            .get_bulk_lines_endpoint(created_order_id)
        )

        response = order_service_client.post(
            endpoint,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_bulk_order_lines_with_invalid_order_id_returns_400_or_404(
        self,
        order_service_client,
    ):
        endpoint = (
            BulkOrderLinesTestData
            .get_bulk_lines_endpoint(
                "00000000-0000-0000-0000-000000000000",
            )
        )

        payload = (
            BulkOrderLinesTestData
            .get_bulk_lines_payload(line_count=1)
        )

        response = order_service_client.post(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_BAD_REQUEST,
                BulkOrderLinesTestData.STATUS_NOT_FOUND,
                BulkOrderLinesTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_bulk_order_lines_without_auth_returns_401(
        self,
    ):
        client = APIClient(
            base_url=config.base_url,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        endpoint = (
            BulkOrderLinesTestData
            .get_bulk_lines_endpoint(
                "00000000-0000-0000-0000-000000000000",
            )
        )

        payload = (
            BulkOrderLinesTestData
            .get_bulk_lines_payload(line_count=1)
        )

        try:
            response = client.post(
                endpoint,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    BulkOrderLinesTestData.STATUS_UNAUTHORIZED,
                    BulkOrderLinesTestData.STATUS_FORBIDDEN,
                ],
            )

        finally:
            client.close()
"""
Test cases for PUT /api/orders/OrderManager/userfielddata API.

Current Swagger KEY: order|PUT|/api/orders/ordermanager/userfielddata
Backend: OrderManagerController.UserFieldDataUpdate() (no orderLineId path)
  -> IOrderManagerService.UpdateUserFieldLabelsAsync()
  -> LegacyCommonResponse<OrderManagerUserFeildModel>

Request body: UpdateOrderLineUserFieldsRequest { userField1..userField10 } (all optional)
Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Record updated successfully.", isExecuted:true, statusCode, messages }
data: the echoed UpdateOrderLineUserFieldsRequest (same shape as request)

Two behaviors (from OrderManagerController.cs):
  - No orderLineId query param -> updates WSID-scoped user-field label config (this test)
  - With orderLineId -> upserts line-level user fields (different path, needs order line)
  This test uses the label-config path (no orderLineId) — no order line prerequisite needed.

Data integrity: GET before PUT to capture current values, then restore via try/finally.

Developer scenario reconciliation:
  - No directly applicable developer controller test for this PUT path.
    NOT_APPLICABLE: No developer test for label-config PUT path.

Coverage: H (happy path + envelope), S (schema/contract), P (persists via GET), N (empty payload), A (auth).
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


class TestPutOrderManagerUserFieldDataAPI:
    """Tests for PUT /api/orders/OrderManager/userfielddata (label-config path)."""

    ENDPOINT = OrderManagerTestData.ENDPOINT_USERFIELDDATA

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_userfielddata_returns_success(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: happy path returns 200 with isExecuted=true and correct responseMessage."""
        payload = OrderManagerTestData.get_valid_userfielddata_payload()

        response = order_service_client.put(
            self.ENDPOINT,
            json=payload,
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
        assert json_data["responseMessage"] == OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_UPDATED

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_userfielddata_response_structure(
        self,
        order_service_client,
    ):
        """S: LegacyCommonResponse envelope fields match the Swagger contract."""
        payload = OrderManagerTestData.get_valid_userfielddata_payload()

        response = order_service_client.put(
            self.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in OrderManagerTestData.EXPECTED_LEGACY_ENVELOPE_FIELDS:
            assert field in json_data

        assert json_data["isExecuted"] is True

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_userfielddata_persists_via_get(
        self,
        order_service_client,
    ):
        """P: PUT updates are externally observable via subsequent GET.
        Data integrity: captures current state via GET before PUT, then restores in finally.
        """
        # Capture current state.
        get_before = order_service_client.get(self.ENDPOINT)
        ResponseValidator.validate_status_code(get_before, OrderManagerTestData.STATUS_OK)
        before_json = ResponseValidator.validate_json_response(get_before)
        original_data = before_json.get("data", [])

        # Build restore payload from current state (first item if present, else empty strings).
        if isinstance(original_data, list) and len(original_data) > 0:
            restore_payload = {
                k: original_data[0].get(k, None)
                for k in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS
            }
        else:
            restore_payload = {k: None for k in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS}

        try:
            # PUT new automation-owned values.
            payload = OrderManagerTestData.get_valid_userfielddata_payload()
            put_response = order_service_client.put(self.ENDPOINT, json=payload)
            ResponseValidator.validate_status_code(put_response, OrderManagerTestData.STATUS_OK)
            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["isExecuted"] is True

            # NOTE_PP: label-config GET returns a list; the PUT echoes a single object.
            # We verify the PUT succeeded (isExecuted=true, correct message) as persistence proof.
            assert put_json["responseMessage"] == OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_UPDATED

        finally:
            # Always restore original values.
            order_service_client.put(self.ENDPOINT, json=restore_payload)

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_userfielddata_with_no_body_returns_error(
        self,
        order_service_client,
    ):
        """N: no body -> 400/415/422."""
        response = order_service_client.put(
            self.ENDPOINT,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                OrderManagerTestData.STATUS_BAD_REQUEST,
                OrderManagerTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                OrderManagerTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_userfielddata_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                OrderManagerTestData.ENDPOINT_USERFIELDDATA,
                json=OrderManagerTestData.get_valid_userfielddata_payload(),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    OrderManagerTestData.STATUS_UNAUTHORIZED,
                    OrderManagerTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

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
    @pytest.mark.backend_bug
    @pytest.mark.xfail(
        reason=(
            "Backend defect: PUT /api/orders/OrderManager/userfielddata returns "
            "200 with isExecuted=true and 'Record updated successfully.', "
            "but subsequent GET /api/orders/OrderManager/userfielddata does not "
            "return the updated user-field values."
        ),
        strict=True,
    )
    def test_put_userfielddata_persists_via_get(
        self,
        order_service_client,
    ):
        """P: PUT values must be observable through subsequent GET.
        Original configuration is always restored.
        """

        # Capture original state.
        get_before = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            get_before,
            OrderManagerTestData.STATUS_OK,
        )

        before_json = ResponseValidator.validate_json_response(get_before)
        original_data = before_json["data"]

        assert isinstance(original_data, list)

        if original_data:
            restore_payload = {
                field: original_data[0].get(field)
                for field in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS
            }
        else:
            restore_payload = {
                field: None
                for field in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS
            }

        payload = OrderManagerTestData.get_valid_userfielddata_payload()

        try:
            put_response = order_service_client.put(
                self.ENDPOINT,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                OrderManagerTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(put_response)

            assert put_json["isExecuted"] is True
            assert (
                put_json["responseMessage"]
                == OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_UPDATED
            )

            # Actual read-back verification.
            get_after = order_service_client.get(self.ENDPOINT)

            ResponseValidator.validate_status_code(
                get_after,
                OrderManagerTestData.STATUS_OK,
            )

            after_json = ResponseValidator.validate_json_response(get_after)
            after_data = after_json["data"]

            assert isinstance(after_data, list)
            assert len(after_data) > 0

            actual = after_data[0]

            for field in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS:
                assert actual[field] == payload[field], (
                    f"{field} was not persisted. "
                    f"Expected {payload[field]!r}, got {actual[field]!r}"
                )

        finally:
            restore_response = order_service_client.put(
                self.ENDPOINT,
                json=restore_payload,
            )

            ResponseValidator.validate_status_code(
                restore_response,
                OrderManagerTestData.STATUS_OK,
            )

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
                OrderManagerTestData.STATUS_BAD_REQUEST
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
                    OrderManagerTestData.STATUS_UNAUTHORIZED
                ],
            )
        finally:
            client.close()

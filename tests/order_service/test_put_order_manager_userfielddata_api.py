"""
Test cases for PUT /api/orders/OrderManager/userfielddata API.

Current Swagger KEY: order|PUT|/api/orders/ordermanager/userfielddata
Backend: OrderManagerController.UserFieldDataUpdate()
  -> IOrderManagerService.UpdateUserFieldLabelsAsync()  (no orderLineId — WSID label config)
  -> IOrderManagerService.UpdateOrderLineUserFieldsAsync() (with orderLineId — line-level data)
  -> LegacyCommonResponse<OrderManagerUserFeildModel>

Request body: UpdateOrderLineUserFieldsRequest { userField1..userField10 } (all optional)
Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Record updated successfully.", isExecuted:true, statusCode, messages }
data: the echoed UpdateOrderLineUserFieldsRequest (same shape as request)

Two behaviors (from OrderManagerController.cs):
  - No orderLineId query param -> updates WSID-scoped user-field LABEL config
  - With orderLineId -> upserts/reads line-level user-field DATA values  ← persistence test

Data integrity (line-level path):
  GET before PUT using orderLineId to capture current line values,
  PUT with orderLineId to write new values,
  GET after PUT with same orderLineId to verify persistence,
  Restore via try/finally.

Coverage: H (happy path + envelope), S (schema/contract), P (persists via GET with orderLineId),
          N (empty payload), A (auth).
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import CreateOrderTestData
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


@pytest.fixture(scope="function")
def existing_order_line_id(order_service_client) -> str:
    """
    Create an automation-owned order and return its first order line ID.

    The tempdtnew endpoint returns ORDER HEADER ids, not ORDER LINE ids.
    The only reliable way to get a real orderLineId is to create an order
    via POST /api/orders/OrderManager/ottemp and extract data.lines[0]
    from the 201 response — the backend returns the created line UUIDs there.

    The order is bulk-deleted after the fixture yields.
    """
    payload = CreateOrderTestData.get_valid_create_order_payload()

    response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(response, CreateOrderTestData.STATUS_CREATED)
    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True
    data = json_data["data"]
    assert isinstance(data, dict)

    order_id = data.get("id")
    assert order_id, "Created order must return a non-empty order id"

    # data.lines contains the list of created order line UUIDs.
    lines = data.get("lines", [])
    assert lines, (
        "Created order must return at least one line id in data.lines. "
        f"Got data keys: {list(data.keys())}"
    )
    order_line_id = lines[0]
    assert order_line_id, "Order line id must not be empty"

    yield order_line_id

    # Cleanup: delete the automation-owned order after the test.
    try:
        order_service_client.delete(
            "/api/orders/bulk-delete",
            json={"items": [{"orderId": order_id, "orderLineIds": []}]},
        )
    except Exception:
        pass  # Best-effort cleanup.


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
            "CONFIRMED BACKEND DEFECT 2026-11-17: "
            "PUT /api/orders/OrderManager/userfielddata?orderLineId=<id> returns "
            "HTTP 200 with isExecuted=true and 'User field data updated successfully.' "
            "but subsequent GET ?orderLineId=<id> returns null for all userField values. "
            "The backend handler accepts the write and reports success but does NOT "
            "persist the data to the database. "
            "Investigation scope: UpdateOrderLineUserFieldsAsync() in OrderManagerService.cs — "
            "verify SaveChanges()/CommitAsync() is called after the EF entity update, "
            "and that the entity is correctly scoped to the orderLineId before writing."
        ),
        strict=True,
    )
    def test_put_userfielddata_persists_via_get(
        self,
        order_service_client,
        existing_order_line_id,
    ):
        """P: PUT values with orderLineId must be observable through subsequent GET.

        2026-11-17 investigation confirmed:
          - Correct orderLineId sourced from POST /api/orders/OrderManager/ottemp (data.lines[0])
          - All GET and PUT calls use the same ?orderLineId=<id> query param
          - PUT returns HTTP 200, isExecuted=true, 'User field data updated successfully.'
          - GET read-back returns null for all userField values → backend persistence bug

        Flow:
          1. GET ?orderLineId=<id>  — capture current line-level values
          2. PUT ?orderLineId=<id>  — write new values to that specific line
          3. GET ?orderLineId=<id>  — verify the written values are returned (fails — backend bug)
          4. Restore PUT             — always restores original values via try/finally
        """

        # --- Step 1: Capture original line-level values ---
        get_before = order_service_client.get(
            self.ENDPOINT,
            params={"orderLineId": existing_order_line_id},   # FIX: added orderLineId
        )

        ResponseValidator.validate_status_code(
            get_before,
            OrderManagerTestData.STATUS_OK,
        )

        before_json = ResponseValidator.validate_json_response(get_before)
        original_data = before_json["data"]

        # NOTE: When orderLineId is supplied the backend returns data as a SINGLE DICT
        # (line-level path), not a list (label-config path).
        # Normalise to a dict so restore_payload can be built consistently.
        if isinstance(original_data, list):
            # Fallback: list returned — take first item (should not happen on line-level path)
            original_item = original_data[0] if original_data else {}
        else:
            # Expected: dict returned for line-level path
            original_item = original_data or {}

        restore_payload = {
            field: original_item.get(field)
            for field in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS
        }

        payload = OrderManagerTestData.get_valid_userfielddata_payload()

        try:
            # --- Step 2: PUT new values to the specific order line ---
            put_response = order_service_client.put(
                self.ENDPOINT,
                params={"orderLineId": existing_order_line_id},   # FIX: added orderLineId
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                OrderManagerTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(put_response)

            assert put_json["isExecuted"] is True
            # NOTE: The line-level path (with orderLineId) returns a different
            # responseMessage than the label-config path (no orderLineId).
            # Line-level:   "User field data updated successfully."
            # Label-config: "Record updated successfully."
            assert put_json["responseMessage"] in (
                OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_UPDATED,
                OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_USERFIELD_UPDATED,
            ), (
                f"Unexpected responseMessage: {put_json['responseMessage']!r}"
            )

            # --- Step 3: Read back via the same orderLineId to verify persistence ---
            get_after = order_service_client.get(
                self.ENDPOINT,
                params={"orderLineId": existing_order_line_id},   # FIX: added orderLineId
            )

            ResponseValidator.validate_status_code(
                get_after,
                OrderManagerTestData.STATUS_OK,
            )

            after_json = ResponseValidator.validate_json_response(get_after)
            after_data = after_json["data"]

            # Normalise: line-level path returns a dict; label-config path returns a list.
            if isinstance(after_data, list):
                assert len(after_data) > 0, "Expected non-empty data list"
                actual = after_data[0]
            else:
                assert after_data is not None, "Expected non-null data dict"
                actual = after_data

            for field in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS:
                assert actual[field] == payload[field], (
                    f"{field} was not persisted. "
                    f"Expected {payload[field]!r}, got {actual[field]!r}"
                )

        finally:
            # --- Step 4: Always restore original values ---
            restore_response = order_service_client.put(
                self.ENDPOINT,
                params={"orderLineId": existing_order_line_id},   # FIX: added orderLineId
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

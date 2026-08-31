"""
Test cases for GET /api/orders/OrderManager/userfielddata API.

Current Swagger KEY: order|GET|/api/orders/ordermanager/userfielddata
Backend: OrderManagerController.UserFieldData() (no orderLineId path)
  -> IOrderManagerService.GetUserFieldLabelsAsync()
  -> LegacyCommonResponse<List<OrderManagerUserFeildModel>>

Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Data Available", isExecuted:true, statusCode, messages }
data: List[{ userField1..userField10 }] (WSID-scoped user-field label configuration)
  NOTE_PP: "Feild" typo in DTO class name preserved from legacy backend.

Two behaviors (from OrderManagerController.cs):
  - No orderLineId query param -> returns WSID-scoped user-field label config (this test)
  - With orderLineId -> returns actual UserField values for that order line (different path)
  This test uses the label-config path (no orderLineId) — no order line prerequisite needed.

Developer scenario reconciliation:
  - No directly applicable developer controller test found for this specific path.
    OrderManagerControllerTests.cs only tests menuindex, not userfielddata.
    NOT_APPLICABLE: No developer test for label-config path.

Coverage: H (happy path + envelope), S (schema/contract), A (auth).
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


class TestGetOrderManagerUserFieldDataAPI:
    """Tests for GET /api/orders/OrderManager/userfielddata (label-config path)."""

    ENDPOINT = OrderManagerTestData.ENDPOINT_USERFIELDDATA

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_userfielddata_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: happy path returns 200 with a valid LegacyCommonResponse envelope."""
        response = order_service_client.get(
            self.ENDPOINT,
            params=OrderManagerTestData.get_userfielddata_no_orderline_params(),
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
        # data is a list of user-field label config entries.
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_userfielddata_response_structure(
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
    def test_get_userfielddata_item_schema_when_data_present(
        self,
        order_service_client,
    ):
        """S: when data list is non-empty, each item has the expected userField fields."""
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: QA may have no WSID-scoped label config — schema only checked when present.
        if len(json_data["data"]) > 0:
            first_item = json_data["data"][0]
            for field in OrderManagerTestData.EXPECTED_USERFIELD_ITEM_FIELDS:
                assert field in first_item

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_userfielddata_without_auth_returns_401(self):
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

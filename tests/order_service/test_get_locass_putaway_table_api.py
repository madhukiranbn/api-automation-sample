"""
Test cases for GET /api/Admin/locassputawaytable API.

Current Swagger KEY: order|GET|/api/admin/locassputawaytable
Backend: LocationAssignmentController.GetLocAssPutAwayTable()
  -> ILocationAssignmentService.GetLocAssPutAwayTableAsync()
  -> LegacyCommonResponse<List<TransactionTypeTableResponse>>

Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Data Available", isExecuted:true, statusCode, messages }
Each item in data: { orderNumber:str, itemCount:int, priority:int?, requiredDate:str }
  (TransactionTypeTableResponse — same shape as LocationAssignmentCountResponse)

Business intent: Returns open Put-Away-type transactions grouped by order number with
  ItemCount, Priority, and RequiredDate. QA data — list may be empty if no open put-aways.

Developer scenario reconciliation:
  - LocationAssignmentClassifierTests -> NOT_APPLICABLE (internal classification algorithm).
  - Controller returns Ok() on success -> ALREADY_COVERED by H test.

Coverage: H (happy path + envelope), S (schema/contract), A (auth).
Read-only — no mutation, no cleanup required.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.location_assignment_test_data import LocationAssignmentTestData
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


class TestGetLocAssPutAwayTableAPI:
    """Tests for GET /api/Admin/locassputawaytable."""

    ENDPOINT = LocationAssignmentTestData.ENDPOINT_LOCASS_PUTAWAY_TABLE

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_locass_putaway_table_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: happy path returns 200 with a valid LegacyCommonResponse envelope."""
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            LocationAssignmentTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["isExecuted"] is True
        assert json_data["responseMessage"] == LocationAssignmentTestData.EXPECTED_RESPONSE_MESSAGE
        # data is a list — may be empty if no open Put-Away transactions in QA.
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_locass_putaway_table_response_structure(
        self,
        order_service_client,
    ):
        """S: LegacyCommonResponse envelope fields match the Swagger contract."""
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            LocationAssignmentTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LocationAssignmentTestData.EXPECTED_LEGACY_ENVELOPE_FIELDS:
            assert field in json_data

        assert json_data["isExecuted"] is True
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_locass_putaway_table_item_schema_when_data_present(
        self,
        order_service_client,
    ):
        """S: when data list is non-empty, each item has the expected fields and types."""
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            LocationAssignmentTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: QA may have no open Put-Away transactions — schema only checked when present.
        if len(json_data["data"]) > 0:
            first_item = json_data["data"][0]
            for field in LocationAssignmentTestData.EXPECTED_LOCASS_TABLE_ITEM_FIELDS:
                assert field in first_item

            assert isinstance(first_item["itemCount"], int)
            assert first_item["itemCount"] >= 0
            assert first_item["priority"] is None or isinstance(first_item["priority"], int)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_locass_putaway_table_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(self.ENDPOINT)

            ResponseValidator.validate_status_code(
                response,
                [
                    LocationAssignmentTestData.STATUS_UNAUTHORIZED,
                    LocationAssignmentTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

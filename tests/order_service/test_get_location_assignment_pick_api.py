"""
Test cases for GET /api/Admin/locationassignmentpick API.

Current Swagger KEY: order|GET|/api/admin/locationassignmentpick
Backend: LocationAssignmentController.GetLocationAssignmentPickTable()
  -> ILocationAssignmentService.GetLocationAssignmentPickTableAsync(request, claims)
  -> LegacyCommonResponse<LocationAssignmentPickResponse>

Request: GetLocationAssignmentPickTableRequest { OrderNumber:str? } (optional query param)
  NOTE_PP: FE also sends username/wsid query params — accepted and silently ignored by ASP.NET Core.

Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Data Available", isExecuted:true, statusCode, messages }
data: LocationAssignmentPickResponse
  { transactionTypes:[], shortList:[], allShortList:[], fpzList:[] }
Each transactionTypes item: TransactionTypeTableResponse { orderNumber, itemCount, priority, requiredDate }

Business intent: Returns open Pick-type transactions grouped by order number, plus
  ShortList / AllShortList / FpzList for location assignment. Optional OrderNumber filter.

Developer scenario reconciliation:
  - LocationAssignmentClassifierTests -> NOT_APPLICABLE (internal ShortList/AllShortList/FpzList
    classification algorithm; no externally observable HTTP contract from classifier alone).
  - Controller returns Ok() on success -> ALREADY_COVERED by H test.

Coverage: H (happy path + envelope), S (schema/contract), B (OrderNumber filter boundary), A (auth).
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


class TestGetLocationAssignmentPickAPI:
    """Tests for GET /api/Admin/locationassignmentpick."""

    ENDPOINT = LocationAssignmentTestData.ENDPOINT_LOCATION_ASSIGNMENT_PICK

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (ENVIRONMENT): GET /api/Admin/locationassignmentpick returns HTTP 500 "
            "when open Pick orders exist in QA. "
            "Root cause: LocationAssignmentService.GetLocationAssignmentPickTableAsync calls "
            "InventoryService.GetItemAvailabilityAsync which calls response.EnsureSuccessStatusCode() "
            "and re-throws on non-2xx. The Inventory Service QA deployment is currently returning "
            "HTTP 500 on its own endpoints (confirmed: GET /api/Admin/inventorymap -> HTTP 500). "
            "DevOps action required: (1) fix Inventory Service QA deployment, "
            "(2) set InventoryServiceUrl in Order Service QA configuration. "
            "RCA: reports/failed-8-tests-rca-2026-10-15.md Cluster C."
        ),
    )
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_assignment_pick_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: happy path returns 200 with a valid LegacyCommonResponse envelope."""

        response = order_service_client.get(
            self.ENDPOINT,
            params=LocationAssignmentTestData.get_pick_table_no_filter_params(),
        )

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
        # data is an object (not a list) for this endpoint.
        assert isinstance(json_data["data"], dict)

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (ENVIRONMENT): GET /api/Admin/locationassignmentpick returns HTTP 500 "
            "when open Pick orders exist in QA. Same root cause as H test. "
            "RCA: reports/failed-8-tests-rca-2026-10-15.md Cluster C."
        ),
    )
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_assignment_pick_response_structure(
        self,
        order_service_client,
    ):
        """S: LegacyCommonResponse envelope + LocationAssignmentPickResponse data shape."""

        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            LocationAssignmentTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LocationAssignmentTestData.EXPECTED_LEGACY_ENVELOPE_FIELDS:
            assert field in json_data

        data = json_data["data"]
        for field in LocationAssignmentTestData.EXPECTED_PICK_RESPONSE_DATA_FIELDS:
            assert field in data

        assert isinstance(data["transactionTypes"], list)
        assert isinstance(data["shortList"], list)
        assert isinstance(data["allShortList"], list)
        assert isinstance(data["fpzList"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_assignment_pick_with_non_existing_order_number_returns_empty_lists(
        self,
        order_service_client,
    ):
        """B: OrderNumber filter with a non-existing value returns empty transactionTypes list."""
        response = order_service_client.get(
            self.ENDPOINT,
            params=LocationAssignmentTestData.get_pick_table_order_number_params(
                "NONEXIST_ORD_999999",
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            LocationAssignmentTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["isExecuted"] is True
        data = json_data["data"]
        # Non-existing order number — transactionTypes must be empty.
        assert isinstance(data["transactionTypes"], list)
        assert len(data["transactionTypes"]) == 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_location_assignment_pick_without_auth_returns_401(self):
        """A: no bearer token -> 401."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(self.ENDPOINT)

            ResponseValidator.validate_status_code(
            response,
            LocationAssignmentTestData.STATUS_UNAUTHORIZED,
        )
        finally:
            client.close()

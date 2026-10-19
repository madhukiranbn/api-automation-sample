"""
Test cases for GET /api/Admin/transactiontypecounts API.

Current Swagger KEY: order|GET|/api/admin/transactiontypecounts
Backend: LocationAssignmentController.GetTransactionTypeCounts()
  -> ILocationAssignmentService.GetTransactionTypeCountsAsync()
  -> LegacyCommonResponse<List<TransactionTypeCountResponse>>

Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Data Available", isExecuted:true, statusCode, messages }
Each item in data: { transactionType:str, count:int }

Business intent: Returns counts of open, unassigned transactions grouped by type
  (Pick / Put Away / Count), ordered by type. Data is live/QA-seeded — list may be empty
  if no open transactions exist in QA.

Developer scenario reconciliation:
  - OrderManagerMenuIndex_WhenServiceReturnsSuccess_ReturnsOkResult (controller test) ->
    confirms controller returns Ok() on success. ALREADY_COVERED by H test.
  - LocationAssignmentClassifierTests -> NOT_APPLICABLE (internal classifier algorithm,
    no externally observable HTTP contract).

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


class TestGetTransactionTypeCountsAPI:
    """Tests for GET /api/Admin/transactiontypecounts."""

    ENDPOINT = LocationAssignmentTestData.ENDPOINT_TRANSACTION_TYPE_COUNTS

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (ENVIRONMENT): GET /api/Admin/transactiontypecounts returns HTTP 500. "
            "Root cause: LocationAssignmentRepository.GetTransactionTypeCountsAsync calls "
            "InventoryService.GetReelTrackedItemIdsAsync which throws InvalidOperationException "
            "because ExternalServices:InventoryServiceUrl is empty string in appsettings.json "
            "(confirmed from OrderService/src/order-service.Api/appsettings.json). "
            "DevOps action required: set InventoryServiceUrl=https://pickpro-inventory-service-qa.azurewebsites.net "
            "in Order Service QA Azure App Service Configuration. "
            "RCA: reports/failed-8-tests-rca-2026-10-15.md Cluster B."
        ),
    )
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_transaction_type_counts_returns_200(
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
        # data is a list — may be empty if no open transactions in QA.
        assert isinstance(json_data["data"], list)

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (ENVIRONMENT): GET /api/Admin/transactiontypecounts returns HTTP 500. "
            "Same root cause as H test — InventoryServiceUrl not configured. "
            "RCA: reports/failed-8-tests-rca-2026-10-15.md Cluster B."
        ),
    )
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_transaction_type_counts_response_structure(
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

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (ENVIRONMENT): GET /api/Admin/transactiontypecounts returns HTTP 500. "
            "Same root cause as H test — InventoryServiceUrl not configured. "
            "RCA: reports/failed-8-tests-rca-2026-10-15.md Cluster B."
        ),
    )
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_transaction_type_counts_item_schema_when_data_present(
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

        # NOTE_PP: QA may have no open transactions — list can be empty; schema only checked when present.
        if len(json_data["data"]) > 0:
            first_item = json_data["data"][0]
            for field in LocationAssignmentTestData.EXPECTED_TRANSACTION_TYPE_COUNT_ITEM_FIELDS:
                assert field in first_item

            assert isinstance(first_item["count"], int)
            assert first_item["count"] >= 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_transaction_type_counts_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(self.ENDPOINT)

            ResponseValidator.validate_status_code(
                response,
                [
                    LocationAssignmentTestData.STATUS_UNAUTHORIZED
                ],
            )
        finally:
            client.close()

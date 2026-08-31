"""
Test cases for GET /api/lookups/wave-statuses API.

Current Swagger KEY: order|GET|/api/lookups/wave-statuses
Backend: LookupsController.GetWaveStatuses() -> ILookupService.GetWaveStatusesPagedAsync()
Response: ApiResponse<PagedLookupResponse> (TotalCount, FilteredCount, StartRow, EndRow, Items[])
Each item: LookupResponse { id:int, description:str, sortOrder:int?, isActive:bool }

Developer scenario intelligence (LookupServiceAdditionalTests.cs):
  - GetWaveStatusesPagedAsync_WhenRecordsExist_ReturnsMappedItems -> H
  - GetWaveStatusesPagedAsync_WithActiveOnlyFilter_PassesFilterToRepository -> B (ActiveOnly=true)
  - GetWaveStatusesPagedAsync_WhenNoRecords_ReturnsEmptyPage -> B (empty set)
  - GetWaveStatusesPagedAsync_MapsAllFieldsOnEachItem (id=2, Description="Released") -> S
  - GetWaveStatusesPagedAsync_WhenInactiveOnly_FilterIsRespected -> B (ActiveOnly=false, IsActive=false)

Coverage: H (happy path + body), S (schema/contract), B (ActiveOnly filter boundary), A (auth).
Read-only lookup — no mutation, no cleanup required.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.lookups_test_data import LookupsTestData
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


class TestGetWaveStatusesLookupAPI:
    """Tests for GET /api/lookups/wave-statuses."""

    ENDPOINT = LookupsTestData.ENDPOINT_WAVE_STATUSES

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_wave_statuses_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: happy path returns 200 with a populated items list."""
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            LookupsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["items"], list)
        # Wave statuses are seeded via DB migration — must be present.
        assert len(json_data["data"]["items"]) > 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_wave_statuses_response_structure(
        self,
        order_service_client,
    ):
        """S: response envelope + data + item schema match the Swagger contract.
        Developer scenario: GetWaveStatusesPagedAsync_MapsAllFieldsOnEachItem.
        """
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            LookupsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in LookupsTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in LookupsTestData.EXPECTED_DATA_FIELDS:
            assert field in json_data["data"]

        first_item = json_data["data"]["items"][0]
        for field in LookupsTestData.EXPECTED_ITEM_FIELDS:
            assert field in first_item

        assert isinstance(first_item["id"], int)
        assert isinstance(first_item["description"], str)
        assert first_item["sortOrder"] is None or isinstance(first_item["sortOrder"], int)
        assert isinstance(first_item["isActive"], bool)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_wave_statuses_active_only_returns_only_active(
        self,
        order_service_client,
    ):
        """B: ActiveOnly=true returns only records with isActive True.
        Developer scenario: GetWaveStatusesPagedAsync_WithActiveOnlyFilter_PassesFilterToRepository.
        """
        response = order_service_client.get(
            self.ENDPOINT,
            params=LookupsTestData.get_active_only_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["items"], list)
        for item in json_data["data"]["items"]:
            assert item["isActive"] is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_wave_statuses_inactive_only_returns_only_inactive(
        self,
        order_service_client,
    ):
        """B: ActiveOnly=false returns only records with isActive False.
        Developer scenario: GetWaveStatusesPagedAsync_WhenInactiveOnly_FilterIsRespected.
        """
        response = order_service_client.get(
            self.ENDPOINT,
            params=LookupsTestData.get_inactive_only_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            LookupsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["items"], list)
        for item in json_data["data"]["items"]:
            assert item["isActive"] is False

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_wave_statuses_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(self.ENDPOINT)

            ResponseValidator.validate_status_code(
                response,
                [
                    LookupsTestData.STATUS_UNAUTHORIZED,
                    LookupsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

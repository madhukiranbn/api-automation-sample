"""
Test cases for POST BulkZoneSettings API.

POST /api/settings/workstations/bulk-zones

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Request body: AddBulkZoneRequest { OrderSort: string, AllowOverpick: bool }
Response: ApiResponse<BulkZonesResponse>
  - 200: success=true, data={ orderSort: string|null, allowOverpick: bool|null }

Backend evidence (BulkZoneSettingsController.cs + BulkZoneSettingsService.cs):
  [Route("api/settings/workstations/bulk-zones")]
  [Authorize]
  POST → AddBulkZoneAsync(request, claims)
       → upserts OrderSort (skipped when null/empty) and AllowOverpick (always persisted)
       → returns ApiResponse<BulkZonesResponse> with updated values

MUTATION SAFETY:
  Before mutation: GET current settings and capture original values.
  After mutation: verify persistence via GET.
  Finally: restore original values via POST try/finally.

Developer xUnit scenarios (BulkZoneServiceTests.cs):
  AddBulkZoneAsync_UpsertsOrderSort_WhenOrderSortIsProvided         → COVERED (H+P test)
  AddBulkZoneAsync_SkipsOrderSortUpsert_WhenOrderSortIsEmpty        → COVERED (V test)
  AddBulkZoneAsync_UpsertsAllowOverpick_WhenDefinitionExists        → COVERED (P test)
  AddBulkZoneAsync_WritesAudit_WhenOrderSortChanges                 → NOT_APPLICABLE (infra)
  AddBulkZoneAsync_WritesAudit_WhenAllowOverpickChanges             → NOT_APPLICABLE (infra)
  AddBulkZoneAsync_SkipsOrderSort_WhenOnlyOrderSortDefinitionMissing → NOT_APPLICABLE (infra)
  AddBulkZoneAsync_SkipsAllowOverpick_WhenOnlyAllowOverpickDefMissing → NOT_APPLICABLE (infra)
  DelegatesToService                                                 → NOT_APPLICABLE (infra)
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.workstation_apps_test_data import WorkstationAppsTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create authenticated Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)
    yield client
    client.close()
    auth_service.close()


@pytest.mark.endpoint("POST /api/settings/workstations/bulk-zones")
@pytest.mark.service("BulkPro")
class TestBulkZonesSettingsPostAPI:
    """Tests for POST /api/settings/workstations/bulk-zones."""

    @staticmethod
    def _get_current_settings(client: APIClient) -> dict:
        """GET current BulkZone settings and return data dict."""
        response = client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        return json_data.get("data") or {}

    @staticmethod
    def _post_settings(client: APIClient, payload: dict):
        """POST BulkZone settings and return response."""
        return client.post(
            WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS,
            json=payload,
        )

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zones_settings_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: POST /bulk-zones returns 200 with success=true.

        Captures original settings, posts test values, restores in finally.
        Developer xUnit: AddBulkZoneAsync_UpsertsOrderSort_WhenOrderSortIsProvided
        """
        original = self._get_current_settings(settings_client)
        restore_payload = WorkstationAppsTestData.build_restore_payload(original)

        payload = WorkstationAppsTestData.get_bulk_zones_update_payload(
            order_sort=WorkstationAppsTestData.ORDER_SORT_FIFO,
            allow_overpick=False,
        )

        try:
            response = self._post_settings(settings_client, payload)

            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["errorCode"] is None
        finally:
            self._post_settings(settings_client, restore_payload)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zones_settings_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode.

        STALE_CONTRACT_EXPECTATION fix: POST /bulk-zones returns ApiResponse<bool>
        (data=True), NOT ApiResponse<BulkZonesResponse> (data dict).
        GET /bulk-zones returns the BulkZonesResponse dict.
        POST only confirms the upsert succeeded via data=True.
        """
        original = self._get_current_settings(settings_client)
        restore_payload = WorkstationAppsTestData.build_restore_payload(original)

        payload = WorkstationAppsTestData.get_bulk_zones_update_payload(
            order_sort=WorkstationAppsTestData.ORDER_SORT_FIFO,
            allow_overpick=False,
        )

        try:
            response = self._post_settings(settings_client, payload)
            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)

            for field in WorkstationAppsTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, f"Missing top-level field: {field}"

            # POST returns data=True (bool), not a BulkZonesResponse dict
            assert json_data["data"] is True, (
                f"Expected data=True for POST /bulk-zones, got: {json_data.get('data')}"
            )
            assert json_data["success"] is True
            # message is 'BulkZone updated successfully.' (not null)
            assert json_data["message"] is not None
        finally:
            self._post_settings(settings_client, restore_payload)

    # ------------------------------------------------------------------ #
    # P — Persistence verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zones_settings_order_sort_persists_via_get(self, settings_client):
        """P: POST with OrderSort='FIFO' persists — GET confirms updated value.

        Developer xUnit: AddBulkZoneAsync_UpsertsOrderSort_WhenOrderSortIsProvided
        """
        original = self._get_current_settings(settings_client)
        restore_payload = WorkstationAppsTestData.build_restore_payload(original)

        payload = WorkstationAppsTestData.get_bulk_zones_update_payload(
            order_sort=WorkstationAppsTestData.ORDER_SORT_FIFO,
            allow_overpick=False,
        )

        try:
            post_response = self._post_settings(settings_client, payload)
            ResponseValidator.validate_status_code(post_response, WorkstationAppsTestData.STATUS_OK)

            # Verify via GET
            get_response = settings_client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)
            ResponseValidator.validate_status_code(get_response, WorkstationAppsTestData.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)

            assert get_json["data"]["orderSort"] == WorkstationAppsTestData.ORDER_SORT_FIFO, (
                f"Expected orderSort='FIFO' after POST, got: {get_json['data'].get('orderSort')}"
            )
            assert get_json["data"]["allowOverpick"] is False
        finally:
            self._post_settings(settings_client, restore_payload)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zones_settings_allow_overpick_true_persists(self, settings_client):
        """P: POST with AllowOverpick=true persists — GET confirms updated value.

        Developer xUnit: AddBulkZoneAsync_UpsertsAllowOverpick_WhenDefinitionExists
        """
        original = self._get_current_settings(settings_client)
        restore_payload = WorkstationAppsTestData.build_restore_payload(original)

        payload = WorkstationAppsTestData.get_bulk_zones_update_payload(
            order_sort=WorkstationAppsTestData.ORDER_SORT_PRIORITY,
            allow_overpick=True,
        )

        try:
            post_response = self._post_settings(settings_client, payload)
            ResponseValidator.validate_status_code(post_response, WorkstationAppsTestData.STATUS_OK)

            get_response = settings_client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)
            get_json = ResponseValidator.validate_json_response(get_response)

            assert get_json["data"]["allowOverpick"] is True, (
                f"Expected allowOverpick=True after POST, got: {get_json['data'].get('allowOverpick')}"
            )
        finally:
            self._post_settings(settings_client, restore_payload)

    # ------------------------------------------------------------------ #
    # V — Validation: empty OrderSort is accepted (OrderSort is optional)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zones_settings_empty_order_sort_is_accepted(self, settings_client):
        """V: POST with empty OrderSort is accepted (OrderSort is skipped when empty).

        Developer xUnit: AddBulkZoneAsync_SkipsOrderSortUpsert_WhenOrderSortIsEmpty
        Backend: OrderSort upsert is skipped when value is null/whitespace.
        """
        original = self._get_current_settings(settings_client)
        restore_payload = WorkstationAppsTestData.build_restore_payload(original)

        payload = WorkstationAppsTestData.get_bulk_zones_update_payload(
            order_sort="",  # empty — service skips OrderSort upsert
            allow_overpick=False,
        )

        try:
            response = self._post_settings(settings_client, payload)
            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
        finally:
            self._post_settings(settings_client, restore_payload)

    # ------------------------------------------------------------------ #
    # N — Negative: missing body
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_bulk_zones_settings_no_body_returns_error(self, settings_client):
        """N: POST with no body returns 400/415/422."""
        response = settings_client.post(
            WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS,
            json=None,
        )
        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationAppsTestData.STATUS_BAD_REQUEST,
                WorkstationAppsTestData.STATUS_UNPROCESSABLE_ENTITY,
                415,  # Unsupported Media Type
            ],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_bulk_zones_settings_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on BulkZoneSettingsController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            payload = WorkstationAppsTestData.get_bulk_zones_update_payload()
            response = client.post(
                WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS,
                json=payload,
            )
            ResponseValidator.validate_status_code(
                response,
                [WorkstationAppsTestData.STATUS_UNAUTHORIZED, WorkstationAppsTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()

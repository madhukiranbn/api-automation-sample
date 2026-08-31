"""
Test cases for GET GlobalConfig Workstation Default App API.

GET /api/global-config/workstations/{workstationId}/default-app

Base URL: config.base_url_settings_qa

Response: ApiResponse<string>
  - success=true
  - data: app name string (or empty string if no default app is set)
  - message: null
  - errorCode: null

Backend evidence (GlobalConfigServiceTests.cs):
  GetWorkstationDefaultAppAsync:
    H: ReturnsAppName_WhenDefaultAppSet                   → COVERED
    H: ReturnsEmpty_WhenDefaultAppIdNull                  → COVERED (new workstation)
    H: ReturnsEmpty_WhenDefaultAppIdLessThanOne           → COVERED
    H: ReturnsEmpty_WhenAppNotFound                       → COVERED
    N: ReturnsFail_WhenWorkstationNotFound                → COVERED (WORKSTATION_NOT_FOUND)
    N: ReturnsFail_WhenRepositoryThrows                   → NOT_APPLICABLE (infra)

Setup:
  POST /api/workstations → create automation workstation → capture id
  Use that workstationId for GET tests.
  DELETE /api/workstations/{id} in fixture teardown.

Notes:
  - A freshly created workstation has no default app → data is empty string "".
  - Non-existing workstationId → success=false, WORKSTATION_NOT_FOUND.
  - Invalid GUID format → 400 (model binding fails).
"""

import pytest
from uuid import uuid4

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.global_config_workstation_test_data import (
    GlobalConfigWorkstationTestData,
)
from test_data.settings_service.workstation_test_data import WorkstationTestData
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


@pytest.fixture(scope="function")
def created_workstation_id(settings_client: APIClient) -> str:
    """Create an automation-owned workstation and yield its ID. Delete on teardown."""
    payload = {
        "workstationCode": GlobalConfigWorkstationTestData.generate_unique_workstation_code(),
        "workstationName": "AUTO_GlobalConfig_Test",
        "isLogixProWS": True,
        "isBulkProWS": False,
    }
    response = settings_client.post(
        WorkstationTestData.ENDPOINT_WORKSTATIONS,
        json=payload,
    )
    ResponseValidator.validate_status_code(
        response,
        [WorkstationTestData.STATUS_OK, WorkstationTestData.STATUS_CREATED],
    )
    json_data = ResponseValidator.validate_json_response(response)
    workstation_id = json_data["data"]["id"]

    yield workstation_id

    # Teardown: delete the automation workstation
    try:
        delete_endpoint = WorkstationTestData.get_workstation_endpoint(workstation_id)
        settings_client.delete(delete_endpoint)
    except Exception:
        pass  # Best-effort cleanup


@pytest.mark.endpoint("GET /api/global-config/workstations/{workstationId}/default-app")
@pytest.mark.service("Settings")
class TestGetGlobalConfigWorkstationDefaultAppAPI:
    """Tests for GET /api/global-config/workstations/{workstationId}/default-app."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_default_app_returns_200(
        self,
        settings_client,
        created_workstation_id,
        performance_threshold_standard,
    ):
        """H: GET returns 200, success=true, data is a string.

        Developer xUnit: GetWorkstationDefaultAppAsync_ReturnsEmpty_WhenDefaultAppIdNull
        A freshly created workstation has no default app → data is empty string.
        """
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            created_workstation_id,
        )
        response = settings_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["errorCode"] is None
        # data is a string (app name or empty string)
        assert isinstance(json_data["data"], (str, type(None)))

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_default_app_response_envelope_structure(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: Response envelope contains success, data, message, errorCode."""
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            created_workstation_id,
        )
        response = settings_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in GlobalConfigWorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected envelope field '{field}' missing from response."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_default_app_new_workstation_has_empty_default(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: A freshly created workstation has no default app — data is empty string.

        Developer xUnit: GetWorkstationDefaultAppAsync_ReturnsEmpty_WhenDefaultAppIdNull
        """
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            created_workstation_id,
        )
        response = settings_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        # New workstation → no default app set → empty string or null
        assert json_data["data"] in ("", None), (
            f"Expected empty string or null for new workstation default app, "
            f"got '{json_data.get('data')}'."
        )

    # ------------------------------------------------------------------ #
    # N — Negative
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_default_app_nonexisting_workstation_returns_error(
        self,
        settings_client,
    ):
        """N: Non-existing workstationId returns success=false, WORKSTATION_NOT_FOUND.

        Developer xUnit: GetWorkstationDefaultAppAsync_ReturnsFail_WhenWorkstationNotFound
        """
        non_existing_id = str(uuid4())
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            non_existing_id,
        )
        response = settings_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == "WORKSTATION_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_default_app_invalid_guid_returns_400_or_404(
        self,
        settings_client,
    ):
        """N: Malformed workstationId returns 400 or 404.

        CONTRACT_DRIFT: {workstationId:guid} route constraint causes 404 (no route matched)
        rather than 400 (model binding failure). Both are valid. Deployed returns 404.
        """
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            "not-a-valid-guid",
        )
        response = settings_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                GlobalConfigWorkstationTestData.STATUS_BAD_REQUEST,
                GlobalConfigWorkstationTestData.STATUS_NOT_FOUND,
            ],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstation_default_app_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
                str(uuid4()),
            )
            response = client.get(endpoint)
            ResponseValidator.validate_status_code(
                response,
                [
                    GlobalConfigWorkstationTestData.STATUS_UNAUTHORIZED,
                    GlobalConfigWorkstationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

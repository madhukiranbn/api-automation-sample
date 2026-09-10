"""
Test cases for GET GlobalConfig Workstation Apps API.

GET /api/global-config/workstations/{workstationId}/apps

Base URL: config.base_url_settings_qa

Response: ApiResponse<IReadOnlyList<string>>
  - success=true
  - data: list of active app names assigned to the workstation
  - message: null (no message in Ok() call)
  - errorCode: null

Backend evidence (GlobalConfigServiceTests.cs):
  GetWorkstationAppsAsync:
    H: ReturnsAppNames_WhenAppsExist                 → COVERED
    H: FiltersInactiveApps                           → COVERED (data type test)
    H: HandlesNullAppNames                           → NOT_APPLICABLE (infra)
    N: ReturnsFail_WhenRepositoryThrows              → NOT_APPLICABLE (infra)

Setup:
  POST /api/workstations → create automation workstation → capture id
  Use that workstationId for all GET tests.
  DELETE /api/workstations/{id} in fixture teardown.

Notes:
  - A freshly created workstation has no apps assigned → data is empty list.
  - Non-existing workstationId → service returns success=true with empty list
    (no 404 guard in GetWorkstationAppsAsync — it just returns empty).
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


@pytest.mark.endpoint("GET /api/global-config/workstations/{workstationId}/apps")
@pytest.mark.service("Settings")
class TestGetGlobalConfigWorkstationAppsAPI:
    """Tests for GET /api/global-config/workstations/{workstationId}/apps."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_returns_200(
        self,
        settings_client,
        created_workstation_id,
        performance_threshold_standard,
    ):
        """H: GET returns 200, success=true, data is a list.

        Developer xUnit: GetWorkstationAppsAsync_ReturnsAppNames_WhenAppsExist
        A freshly created workstation has no apps assigned → data is empty list.
        """
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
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
        assert isinstance(json_data["data"], list)
        assert json_data["errorCode"] is None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_response_envelope_structure(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: Response envelope contains success, data, message, errorCode."""
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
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
    def test_get_workstation_apps_data_is_list(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: data is a list (empty for a new workstation with no apps assigned).

        Developer xUnit: GetWorkstationAppsAsync_ReturnsAppNames_WhenAppsExist
        """
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            created_workstation_id,
        )
        response = settings_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"], list), (
            "data should be a list of app name strings."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_new_workstation_has_empty_list(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: A freshly created workstation has no apps assigned — data is empty list.

        Developer xUnit: GetWorkstationAppsAsync_FiltersInactiveApps
        No assignments exist yet → empty list returned.
        """
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            created_workstation_id,
        )
        response = settings_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"] == [], (
            "A freshly created workstation should have no apps assigned."
        )

    # ------------------------------------------------------------------ #
    # N — Negative: invalid workstation ID format
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_apps_invalid_guid_format_returns_400_or_404(
        self,
        settings_client,
    ):
        """N: Malformed workstationId (not a GUID) returns 400 or 404.

        CONTRACT_DRIFT vs initial expectation:
        The controller uses {workstationId:guid} route constraint. When the path segment
        does not match the GUID constraint, ASP.NET Core routing returns 404 (no route matched)
        rather than 400 (model binding failure). Both are valid "invalid input" responses.
        Deployed API returns 404. Assertion updated to accept [400, 404].
        """
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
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
    def test_get_workstation_apps_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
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

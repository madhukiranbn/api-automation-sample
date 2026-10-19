"""
Test suite for GET /api/workstations/{id} (Get Workstation by ID) API.

Tests cover:
- Positive scenarios: successful retrieval, field validation, data types
- Negative scenarios: non-existing ID, invalid ID format, null GUID
- Security scenarios: missing authentication
"""

import pytest
from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_workstation_test_data import WorkstationTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client():
    """Fixture to provide authenticated API client for settings service."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_workstation(settings_client):
    """
    Fixture: Creates a workstation via POST and yields its full data dict.
    Cleans up (DELETE) after the test completes.
    """
    payload = WorkstationTestData.get_valid_post_payload()
    endpoint = WorkstationTestData.get_post_endpoint()
    response = settings_client.post(endpoint, json=payload)
    assert response.status_code == WorkstationTestData.STATUS_CREATED, (
        f"Setup failed — POST workstation returned {response.status_code}: {response.text}"
    )
    ws_data = response.json()["data"]
    yield ws_data

    # Teardown: delete the created workstation
    try:
        delete_endpoint = WorkstationTestData.get_delete_endpoint(ws_data["id"])
        settings_client.delete(delete_endpoint)
    except Exception:
        pass


@pytest.mark.api
@pytest.mark.get
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("GET /api/workstations/{id}")
class TestGetWorkstationByIdAPI:
    """Test cases for GET /api/workstations/{id} API."""

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_id_returns_200(self, settings_client, created_workstation):
        """
        Test: GET workstation by ID returns HTTP 200.

        Positive / Smoke test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        response = settings_client.get(endpoint)

        assert response.status_code == WorkstationTestData.STATUS_OK

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_id_success_is_true(self, settings_client, created_workstation):
        """
        Test: Response success field is true.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        response = settings_client.get(endpoint)
        data = response.json()

        assert data["success"] is True

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_id_response_structure(self, settings_client, created_workstation):
        """
        Test: Response has correct top-level structure.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        response = settings_client.get(endpoint)
        data = response.json()

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in data, (
                f"Expected top-level field '{field}' missing from response"
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_id_data_contains_all_fields(self, settings_client, created_workstation):
        """
        Test: Response data contains all expected workstation fields.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        response = settings_client.get(endpoint)
        data = response.json()

        for field in WorkstationTestData.EXPECTED_WORKSTATION_DATA_FIELDS:
            assert field in data["data"], (
                f"Expected workstation data field '{field}' missing from response"
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_id_returns_correct_id(self, settings_client, created_workstation):
        """
        Test: Returned workstation ID matches the requested ID.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        response = settings_client.get(endpoint)
        data = response.json()

        assert data["data"]["id"] == created_workstation["id"]

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_id_data_matches_created(self, settings_client, created_workstation):
        """
        Test: Retrieved data matches the originally created workstation.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        response = settings_client.get(endpoint)
        data = response.json()["data"]

        assert data["workstationCode"] == created_workstation["workstationCode"]
        assert data["workstationName"] == created_workstation["workstationName"]
        assert data["isLogixProWS"] == created_workstation["isLogixProWS"]
        assert data["isBulkProWS"] == created_workstation["isBulkProWS"]
        assert data["isActive"] == created_workstation["isActive"]

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_id_data_types(self, settings_client, created_workstation):
        """
        Test: Retrieved data fields have correct data types.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        response = settings_client.get(endpoint)
        data = response.json()["data"]

        assert isinstance(data["id"], str)
        assert isinstance(data["tenantId"], str)
        assert isinstance(data["workstationCode"], str)
        assert isinstance(data["workstationName"], str)
        assert isinstance(data["isLogixProWS"], bool)
        assert isinstance(data["isBulkProWS"], bool)
        assert isinstance(data["isActive"], bool)
        assert isinstance(data["createdAt"], str)

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_by_id_with_non_existing_id_returns_404(self, settings_client):
        """
        Test: GET with non-existing workstation ID returns 404.

        Negative / Validation test.
        """
        from uuid import uuid4
        non_existing_id = str(uuid4())
        endpoint = WorkstationTestData.get_get_endpoint(non_existing_id)

        response = settings_client.get(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_NOT_FOUND,
            WorkstationTestData.STATUS_BAD_REQUEST,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_by_id_with_invalid_id_format_returns_400(self, settings_client):
        """
        Test: GET with invalid ID format returns 400.

        Negative / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(
            WorkstationTestData.INVALID_ID_PLAINTEXT
        )

        response = settings_client.get(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_BAD_REQUEST,
            WorkstationTestData.STATUS_NOT_FOUND,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_by_id_with_null_guid_returns_error(self, settings_client):
        """
        Test: GET with null GUID returns 400 or 404.

        Negative / Validation test.
        """
        endpoint = WorkstationTestData.get_get_endpoint(
            WorkstationTestData.NULL_GUID
        )

        response = settings_client.get(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_BAD_REQUEST,
            WorkstationTestData.STATUS_NOT_FOUND,
        ]

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstation_by_id_without_auth_is_publicly_accessible(self):
        """
        A: GET /api/workstations/{id} without authentication returns 200 or 404.

        AUTOMATION FIX (2026-10-14): The previous test expected HTTP 401/403, but
        WorkstationsController.cs has [AllowAnonymous] on the [HttpGet("{id:guid}")]
        action — the endpoint intentionally allows anonymous access (pre-login
        workstation lookup). An unauthenticated request with a non-existing ID
        returns HTTP 404 WORKSTATION_NOT_FOUND, not 401.

        Backend source (WorkstationsController.cs):
            [HttpGet("{id:guid}")]
            [AllowAnonymous]
            public async Task<IActionResult> GetById(Guid id, ...) { ... }

        Acceptable responses without auth:
          - 200: if a workstation with the given ID exists (anonymous read allowed)
          - 404: if the workstation ID does not exist (not an auth error)

        A 500 would indicate an unhandled server exception and is NOT accepted.
        """
        from uuid import uuid4
        client = APIClient(base_url=config.base_url_settings_qa)
        endpoint = WorkstationTestData.get_get_endpoint(str(uuid4()))

        response = client.get(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_OK,
            WorkstationTestData.STATUS_NOT_FOUND,
        ], (
            f"Expected 200 (exists, anonymous allowed) or 404 (not found), "
            f"got {response.status_code}. "
            f"GET /api/workstations/{{id}} has [AllowAnonymous] — 401/403 is not expected."
        )

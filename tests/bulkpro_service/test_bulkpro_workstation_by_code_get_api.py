"""
Test suite for GET /api/workstations/by-code/{workstationCode} (Get Workstation by Code) API.

Tests cover:
- Positive scenarios: successful retrieval by code, field validation
- Negative scenarios: non-existing code, invalid code format, SQL injection attempts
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
@pytest.mark.endpoint("GET /api/workstations/by-code/{code}")
class TestGetWorkstationByCodeAPI:
    """Test cases for GET /api/workstations/by-code/{workstationCode} API."""

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_code_returns_200(self, settings_client, created_workstation):
        """
        Test: GET workstation by code returns HTTP 200.

        Positive / Smoke test.
        """
        endpoint = WorkstationTestData.get_by_code_endpoint(
            created_workstation["workstationCode"]
        )

        response = settings_client.get(endpoint)

        assert response.status_code == WorkstationTestData.STATUS_OK

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_code_success_is_true(self, settings_client, created_workstation):
        """
        Test: Response success field is true.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_by_code_endpoint(
            created_workstation["workstationCode"]
        )

        response = settings_client.get(endpoint)
        data = response.json()

        assert data["success"] is True

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_code_response_structure(self, settings_client, created_workstation):
        """
        Test: Response has correct top-level structure.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_by_code_endpoint(
            created_workstation["workstationCode"]
        )

        response = settings_client.get(endpoint)
        data = response.json()

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in data, (
                f"Expected top-level field '{field}' missing from response"
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_code_data_contains_all_fields(self, settings_client, created_workstation):
        """
        Test: Response data contains all expected workstation fields.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_by_code_endpoint(
            created_workstation["workstationCode"]
        )

        response = settings_client.get(endpoint)
        data = response.json()

        for field in WorkstationTestData.EXPECTED_WORKSTATION_DATA_FIELDS:
            assert field in data["data"], (
                f"Expected workstation data field '{field}' missing from response"
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_code_returns_correct_code(self, settings_client, created_workstation):
        """
        Test: Returned workstation code matches the requested code.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_by_code_endpoint(
            created_workstation["workstationCode"]
        )

        response = settings_client.get(endpoint)
        data = response.json()

        assert data["data"]["workstationCode"] == created_workstation["workstationCode"]

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_by_code_data_matches_created(self, settings_client, created_workstation):
        """
        Test: Retrieved data matches the originally created workstation.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_by_code_endpoint(
            created_workstation["workstationCode"]
        )

        response = settings_client.get(endpoint)
        data = response.json()["data"]

        assert data["id"] == created_workstation["id"]
        assert data["workstationName"] == created_workstation["workstationName"]
        assert data["isLogixProWS"] == created_workstation["isLogixProWS"]
        assert data["isBulkProWS"] == created_workstation["isBulkProWS"]
        assert data["isActive"] == created_workstation["isActive"]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_by_code_with_non_existing_code_returns_404(self, settings_client):
        """
        Test: GET with non-existing workstation code returns 404.

        Negative / Validation test.
        """
        from uuid import uuid4
        non_existing_code = f"NONEXISTENT_{str(uuid4())[:8]}"
        endpoint = WorkstationTestData.get_by_code_endpoint(non_existing_code)

        response = settings_client.get(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_NOT_FOUND,
            WorkstationTestData.STATUS_BAD_REQUEST,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_by_code_with_invalid_format_returns_error(self, settings_client):
        """
        Test: GET with invalid code format returns error.

        Negative / Validation test.
        """
        invalid_code = ""  # Empty code
        endpoint = WorkstationTestData.get_by_code_endpoint(invalid_code)

        response = settings_client.get(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_BAD_REQUEST,
            WorkstationTestData.STATUS_NOT_FOUND,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_by_code_with_sql_injection_returns_error(self, settings_client):
        """
        Test: GET with SQL injection attempt returns error (never returns 200).

        Negative / Security / Validation test.
        """
        sql_injection_code = WorkstationTestData.INVALID_CODE_SQL
        endpoint = WorkstationTestData.get_by_code_endpoint(sql_injection_code)

        response = settings_client.get(endpoint)

        # Should never return 200 for SQL injection attempts
        assert response.status_code != WorkstationTestData.STATUS_OK

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstation_by_code_without_auth_is_allowed(self):
        """
        Test: GET workstation by code is accessible without authentication.

        When an unknown workstation code is provided, the API reaches the
        application and returns 404 WORKSTATION_NOT_FOUND rather than 401/403.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        endpoint = WorkstationTestData.get_by_code_endpoint("ANY_CODE")

        response = client.get(endpoint)

        assert response.status_code == WorkstationTestData.STATUS_NOT_FOUND

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["errorCode"] == "WORKSTATION_NOT_FOUND"

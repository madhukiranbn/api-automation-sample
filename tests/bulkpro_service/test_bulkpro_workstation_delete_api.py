"""
Test suite for DELETE /api/workstations/{id} (Delete Workstation) API.

Tests cover:
- Positive scenarios: successful deletion, verification via GET after delete,
  response structure and message
- Negative scenarios: double delete, non-existing ID, invalid ID format, null GUID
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
def created_workstation_id(settings_client):
    """
    Fixture: Creates a workstation via POST and yields its ID.
    No teardown — the DELETE test itself handles deletion.
    If the test fails before deleting, a best-effort cleanup is attempted.
    """
    payload = WorkstationTestData.get_valid_post_payload()
    endpoint = WorkstationTestData.get_post_endpoint()
    response = settings_client.post(endpoint, json=payload)
    assert response.status_code == WorkstationTestData.STATUS_CREATED, (
        f"Setup failed — POST workstation returned {response.status_code}: {response.text}"
    )
    ws_id = response.json()["data"]["id"]
    yield ws_id

    # Best-effort cleanup in case the test did not delete
    try:
        delete_endpoint = WorkstationTestData.get_delete_endpoint(ws_id)
        settings_client.delete(delete_endpoint)
    except Exception:
        pass


@pytest.mark.api
@pytest.mark.delete
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("DELETE /api/workstations/{id}")
class TestDeleteWorkstationExtendedAPI:
    """Test cases for DELETE /api/workstations/{id} API."""

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_returns_success(self, settings_client, created_workstation_id):
        """
        Test: DELETE workstation returns HTTP 200 and success=true.

        Positive / Smoke test.
        """
        endpoint = WorkstationTestData.get_delete_endpoint(created_workstation_id)

        response = settings_client.delete(endpoint)

        assert response.status_code == WorkstationTestData.STATUS_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_response_structure(self, settings_client, created_workstation_id):
        """
        Test: Response has correct top-level structure.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_delete_endpoint(created_workstation_id)

        response = settings_client.delete(endpoint)
        data = response.json()

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in data, (
                f"Expected top-level field '{field}' missing from response"
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_data_equals_success_message(self, settings_client, created_workstation_id):
        """
        Test: Response data field equals 'Workstation deleted successfully.'.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_delete_endpoint(created_workstation_id)

        response = settings_client.delete(endpoint)
        data = response.json()

        assert data["data"] == WorkstationTestData.DELETE_SUCCESS_MESSAGE

    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_error_code_is_null(self, settings_client, created_workstation_id):
        """
        Test: Response errorCode is null on success.

        Positive / Validation test.
        """
        endpoint = WorkstationTestData.get_delete_endpoint(created_workstation_id)

        response = settings_client.delete(endpoint)
        data = response.json()

        assert data["errorCode"] is None

    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_marks_workstation_inactive(
        self,
        settings_client,
        created_workstation_id,
    ):
        """
        Test: DELETE performs a soft delete.
        After deletion the workstation remains retrievable but isActive=False.
        """
        delete_endpoint = WorkstationTestData.get_delete_endpoint(
            created_workstation_id
        )
        get_endpoint = WorkstationTestData.get_get_endpoint(
            created_workstation_id
        )

        delete_response = settings_client.delete(delete_endpoint)

        assert delete_response.status_code == WorkstationTestData.STATUS_OK
        assert delete_response.json()["success"] is True

        get_response = settings_client.get(get_endpoint)

        assert get_response.status_code == WorkstationTestData.STATUS_OK

        data = get_response.json()

        assert data["success"] is True
        assert data["data"]["id"] == created_workstation_id
        assert data["data"]["isActive"] is False

    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_twice_is_idempotent(
        self,
        settings_client,
        created_workstation_id,
    ):
        """
        Test: DELETE is idempotent.
        Repeated deletion returns successful response.
        """
        endpoint = WorkstationTestData.get_delete_endpoint(
            created_workstation_id
        )

        first_response = settings_client.delete(endpoint)

        assert first_response.status_code == WorkstationTestData.STATUS_OK
        assert first_response.json()["success"] is True

        second_response = settings_client.delete(endpoint)

        assert second_response.status_code == WorkstationTestData.STATUS_OK
        assert second_response.json()["success"] is True

    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_with_non_existing_id_returns_404(self, settings_client):
        """
        Test: DELETE with non-existing workstation ID returns 404.

        Negative / Validation test.
        """
        from uuid import uuid4
        non_existing_id = str(uuid4())
        endpoint = WorkstationTestData.get_delete_endpoint(non_existing_id)

        response = settings_client.delete(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_NOT_FOUND,
            WorkstationTestData.STATUS_BAD_REQUEST,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_with_invalid_id_format_returns_400(self, settings_client):
        """
        Test: DELETE with invalid ID format returns 400.

        Negative / Validation test.
        """
        endpoint = WorkstationTestData.get_delete_endpoint(
            WorkstationTestData.INVALID_ID_PLAINTEXT
        )

        response = settings_client.delete(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_BAD_REQUEST,
            WorkstationTestData.STATUS_NOT_FOUND,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_with_null_guid_returns_not_found(
        self,
        settings_client,
    ):
        """
        Test: DELETE with the configured null/sentinel GUID returns 404
        when no workstation exists for that ID.
        """
        endpoint = WorkstationTestData.get_delete_endpoint(
            WorkstationTestData.NULL_GUID
        )

        response = settings_client.delete(endpoint)

        assert response.status_code == WorkstationTestData.STATUS_NOT_FOUND

        data = response.json()

        assert data["success"] is False
        assert data["data"] is None
        assert data["errorCode"] == "WORKSTATION_NOT_FOUND"
        assert "not found" in data["message"].lower()

    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_workstation_without_auth_returns_401(self):
        """
        Test: DELETE without authentication returns 401.

        Security / Negative test — uses a non-existing ID to avoid deleting real data.
        """
        from uuid import uuid4
        client = APIClient(base_url=config.base_url_settings_qa)
        endpoint = WorkstationTestData.get_delete_endpoint(str(uuid4()))

        response = client.delete(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_UNAUTHORIZED,
            WorkstationTestData.STATUS_FORBIDDEN,
        ]

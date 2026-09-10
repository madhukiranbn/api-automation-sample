"""
Test suite for PUT /api/workstations/{id} (Update Workstation) API.

Tests cover:
- Positive scenarios: successful workstation update, field persistence via GET
- Negative scenarios: non-existing ID, empty payload, no body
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
    Fixture: Creates a workstation via POST and yields its id and workstationCode.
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
@pytest.mark.put
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("PUT /api/workstations/{id}")
class TestPutWorkstationExtendedAPI:
    """Test cases for PUT /api/workstations/{id} API."""

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_returns_success(self, settings_client, created_workstation):
        """
        Test: Update workstation returns HTTP 200 and success=true.

        Positive / Smoke test.
        """
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint, json=payload)

        assert response.status_code == WorkstationTestData.STATUS_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_response_structure(self, settings_client, created_workstation):
        """
        Test: Response has correct top-level structure.

        Positive / Validation test.
        """
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint, json=payload)
        data = response.json()

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in data, (
                f"Expected top-level field '{field}' missing from response"
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_message_equals_updated(self, settings_client, created_workstation):
        """
        Test: Response message equals 'Workstation updated.'.

        Positive / Validation test.
        """
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint, json=payload)
        data = response.json()

        assert data["message"] == WorkstationTestData.PUT_SUCCESS_MESSAGE

    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_error_code_is_null(self, settings_client, created_workstation):
        """
        Test: Response errorCode is null on success.

        Positive / Validation test.
        """
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint, json=payload)
        data = response.json()

        assert data["errorCode"] is None

    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_data_contains_all_fields(self, settings_client, created_workstation):
        """
        Test: Response data contains all expected workstation fields.

        Positive / Validation test.
        """
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint, json=payload)
        data = response.json()

        for field in WorkstationTestData.EXPECTED_WORKSTATION_DATA_FIELDS:
            assert field in data["data"], (
                f"Expected workstation data field '{field}' missing from response"
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_update_persists_via_get(self, settings_client, created_workstation):
        """
        Test: Updated workstation values are persisted and retrievable via GET.

        Positive / Validation test — PUT then GET verify, restores original.
        """
        put_payload = WorkstationTestData.get_valid_put_payload()
        put_endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])
        get_endpoint = WorkstationTestData.get_get_endpoint(created_workstation["id"])

        # PUT update
        settings_client.put(put_endpoint, json=put_payload)

        # GET and verify
        get_response = settings_client.get(get_endpoint)
        assert get_response.status_code == WorkstationTestData.STATUS_OK
        get_data = get_response.json()["data"]

        assert get_data["workstationCode"] == put_payload["workstationCode"]
        assert get_data["workstationName"] == put_payload["workstationName"]
        assert get_data["isLogixProWS"] == put_payload["isLogixProWS"]
        assert get_data["isBulkProWS"] == put_payload["isBulkProWS"]
        assert get_data["modifiedAt"] is not None

    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_id_unchanged_after_update(self, settings_client, created_workstation):
        """
        Test: Workstation ID remains unchanged after PUT update.

        Positive / Validation test.
        """
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint, json=payload)
        data = response.json()

        assert data["data"]["id"] == created_workstation["id"]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_workstation_with_non_existing_id_returns_404(self, settings_client):
        """
        Test: PUT with non-existing workstation ID returns 404.

        Negative / Validation test.
        """
        from uuid import uuid4
        non_existing_id = str(uuid4())
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(non_existing_id)

        response = settings_client.put(endpoint, json=payload)

        assert response.status_code in [
            WorkstationTestData.STATUS_NOT_FOUND,
            WorkstationTestData.STATUS_BAD_REQUEST,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_workstation_with_invalid_id_format_returns_400(self, settings_client):
        """
        Test: PUT with invalid ID format returns 400.

        Negative / Validation test.
        """
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(
            WorkstationTestData.INVALID_ID_PLAINTEXT
        )

        response = settings_client.put(endpoint, json=payload)

        assert response.status_code in [
            WorkstationTestData.STATUS_BAD_REQUEST,
            WorkstationTestData.STATUS_NOT_FOUND,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_workstation_with_empty_payload_returns_error(self, settings_client, created_workstation):
        """
        Test: PUT with empty payload returns error.

        Negative / Validation test.
        """
        payload = WorkstationTestData.get_empty_payload()
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint, json=payload)

        assert response.status_code in [
            WorkstationTestData.STATUS_BAD_REQUEST,
            WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
        ]

    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_workstation_with_no_body_returns_error(self, settings_client, created_workstation):
        """
        Test: PUT with no body returns error.

        Negative / Validation test.
        """
        endpoint = WorkstationTestData.get_put_endpoint(created_workstation["id"])

        response = settings_client.put(endpoint)

        assert response.status_code in [
            WorkstationTestData.STATUS_BAD_REQUEST,
            WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
            WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
        ]

    @pytest.mark.security
    @pytest.mark.negative
    def test_put_workstation_without_auth_returns_401(self):
        """
        Test: PUT without authentication returns 401.

        Security / Negative test.
        """
        from uuid import uuid4
        client = APIClient(base_url=config.base_url_settings_qa)
        payload = WorkstationTestData.get_valid_put_payload()
        endpoint = WorkstationTestData.get_put_endpoint(str(uuid4()))

        response = client.put(endpoint, json=payload)

        assert response.status_code in [
            WorkstationTestData.STATUS_UNAUTHORIZED,
            WorkstationTestData.STATUS_FORBIDDEN,
        ]

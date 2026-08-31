"""
Test suite for POST /api/workstations (Create Workstation) API.

Tests cover:
- Positive scenarios: successful workstation creation
- Negative scenarios: duplicate codes and invalid payloads
- Security scenarios: missing authentication
"""

from uuid import UUID

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_workstation_test_data import (
    WorkstationTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client():
    """Provide an authenticated Settings Service API client."""

    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_workstation_ids(settings_client):
    """Track and delete workstations created during a test."""

    workstation_ids = []

    yield workstation_ids

    for workstation_id in workstation_ids:
        try:
            endpoint = WorkstationTestData.get_delete_endpoint(
                workstation_id,
            )
            settings_client.delete(endpoint)
        except Exception:
            continue


@pytest.mark.api
@pytest.mark.post
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("POST /api/workstations")
class TestPostWorkstationExtendedAPI:
    """Test cases for POST /api/workstations."""

    @staticmethod
    def _create_workstation(
        settings_client,
        payload,
    ):
        """Create a workstation and return its response."""

        endpoint = WorkstationTestData.get_post_endpoint()

        return settings_client.post(
            endpoint,
            json=payload,
        )

    @staticmethod
    def _validate_created_response(response):
        """Validate and return a successful workstation response."""

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_CREATED,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert "data" in json_data
        assert isinstance(json_data["data"], dict)

        return json_data

    @staticmethod
    def _track_created_workstation(
        json_data,
        created_workstation_ids,
    ):
        """Add a created workstation ID to the cleanup list."""

        workstation_id = json_data["data"].get("id")

        assert workstation_id, (
            "The workstation creation response did not contain an ID."
        )

        created_workstation_ids.append(workstation_id)

        return workstation_id

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_returns_success(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate workstation creation returns 201 and success=true."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_response_structure(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate the workstation creation response structure."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        expected_fields = set(
            WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS,
        )

        assert expected_fields <= set(json_data.keys()), (
            "The workstation creation response is missing fields. "
            f"Expected {expected_fields}, "
            f"received {set(json_data.keys())}."
        )

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_message_equals_created(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate the successful creation response message."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        assert (
            json_data["message"]
            == WorkstationTestData.POST_SUCCESS_MESSAGE
        ), (
            "Unexpected workstation creation message. "
            f"Expected "
            f"{WorkstationTestData.POST_SUCCESS_MESSAGE!r}, "
            f"received {json_data['message']!r}."
        )

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_error_code_is_null(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate errorCode is null after successful creation."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        assert json_data["errorCode"] is None

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_data_contains_all_fields(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate created workstation data contains expected fields."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        actual_fields = set(json_data["data"].keys())
        expected_fields = set(
            WorkstationTestData
            .EXPECTED_WORKSTATION_DATA_FIELDS,
        )

        assert expected_fields <= actual_fields, (
            "The created workstation data is missing fields. "
            f"Expected {expected_fields}, "
            f"received {actual_fields}."
        )

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_data_reflects_payload(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate created workstation data reflects the request."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        workstation_data = json_data["data"]

        assert (
            workstation_data["workstationCode"]
            == payload["workstationCode"]
        )
        assert (
            workstation_data["workstationName"]
            == payload["workstationName"]
        )
        assert (
            workstation_data["defaultAppId"]
            == payload["defaultAppId"]
        )
        assert (
            workstation_data["isLogixProWS"]
            is payload["isLogixProWS"]
        )
        assert (
            workstation_data["isBulkProWS"]
            is payload["isBulkProWS"]
        )

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_returns_valid_uuid_id(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate the created workstation ID is a valid UUID."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        workstation_id = self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

        assert isinstance(workstation_id, str)
        assert workstation_id != WorkstationTestData.NULL_GUID

        parsed_uuid = UUID(workstation_id)

        assert str(parsed_uuid) == workstation_id.lower()

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_is_active_by_default(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate a created workstation is active by default."""

        payload = WorkstationTestData.get_valid_post_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        assert json_data["data"]["isActive"] is True

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_with_app_id(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate workstation creation with a default app ID."""

        payload = (
            WorkstationTestData
            .get_valid_post_payload_with_app_id()
        )

        response = self._create_workstation(
            settings_client,
            payload,
        )

        json_data = self._validate_created_response(
            response,
        )

        assert (
            json_data["data"]["defaultAppId"]
            == payload["defaultAppId"]
        )

        self._track_created_workstation(
            json_data,
            created_workstation_ids,
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_duplicate_code_returns_409(
        self,
        settings_client,
        created_workstation_ids,
    ):
        """Validate duplicate workstation codes return 409."""

        original_payload = (
            WorkstationTestData.get_valid_post_payload()
        )

        first_response = self._create_workstation(
            settings_client,
            original_payload,
        )

        first_json_data = self._validate_created_response(
            first_response,
        )

        self._track_created_workstation(
            first_json_data,
            created_workstation_ids,
        )

        duplicate_payload = (
            WorkstationTestData
            .get_post_payload_with_duplicate_code(
                original_payload["workstationCode"],
            )
        )

        duplicate_response = self._create_workstation(
            settings_client,
            duplicate_payload,
        )

        ResponseValidator.validate_status_code(
            duplicate_response,
            WorkstationTestData.STATUS_CONFLICT,
        )

        duplicate_json_data = (
            ResponseValidator.validate_json_response(
                duplicate_response,
            )
        )

        assert duplicate_json_data["success"] is False
        assert (
            duplicate_json_data["errorCode"]
            == WorkstationTestData.ERROR_CODE_CONFLICT
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_missing_code_returns_error(
        self,
        settings_client,
    ):
        """Validate workstationCode is required."""

        payload = WorkstationTestData.get_valid_post_payload()
        payload.pop("workstationCode")

        response = self._create_workstation(
            settings_client,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData
                .STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False

    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_missing_name_returns_success(
        self,
        settings_client,
    ):
        """Validate workstationName is required."""

        payload = WorkstationTestData.get_valid_post_payload()
        payload.pop("workstationName")

        response = self._create_workstation(
            settings_client,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True

    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Validate an empty workstation payload is rejected."""

        payload = WorkstationTestData.get_empty_payload()

        response = self._create_workstation(
            settings_client,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData
                .STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False

    @pytest.mark.security
    @pytest.mark.negative
    @pytest.mark.xfail(
        reason=(
            "BACKEND_API_DEFECT: POST /api/workstations allows unauthenticated "
            "workstation creation and returns 201 instead of 401/403."
        ),
        strict=True,
    )
    def test_post_workstation_without_auth_returns_401(
        self,
        settings_client,
    ):
        """
        Security defect sentinel.

        Expected contract:
        unauthenticated POST /api/workstations must return 401/403.

        Current deployed behavior:
        API returns 201 and creates the workstation with createdBy=empty GUID.
        """

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        created_id = None

        try:
            payload = WorkstationTestData.get_valid_post_payload()

            response = self._create_workstation(
                unauthenticated_client,
                payload,
            )

            # Capture created record so the defect does not pollute QA.
            if response.status_code == WorkstationTestData.STATUS_CREATED:
                json_data = ResponseValidator.validate_json_response(response)
                if json_data.get("data"):
                    created_id = json_data["data"].get("id")

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationTestData.STATUS_UNAUTHORIZED,
                    WorkstationTestData.STATUS_FORBIDDEN,
                ],
            )

        finally:
            # Cleanup only the record created by this test.
            if created_id:
                endpoint = WorkstationTestData.get_delete_endpoint(created_id)
                settings_client.delete(endpoint)

            unauthenticated_client.close()
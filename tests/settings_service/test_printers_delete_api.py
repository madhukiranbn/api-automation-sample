"""
Test cases for DELETE Printer API.

Endpoint:
    DELETE /api/settings/printers/{id}

Base URL:
    config.base_url_settings_qa

Setup flow:
    POST /api/settings/printers
    -> capture the automation-created printer ID
    -> DELETE /api/settings/printers/{id}

Current API behavior:
    - Deleting an existing printer returns HTTP 200 with success=True.
    - Deleting a missing printer also returns HTTP 200, but with:
        success=False
        data=False
        errorCode="PRINTER_NOT_FOUND"

Important:
    Positive tests delete only printers created by automation.
    Existing QA printer records are never deleted.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.printers_test_data import (
    PrintersTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def printers_client() -> APIClient:
    """Create an authenticated Settings Service API client."""
    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.mark.endpoint("DELETE /api/settings/printers/{id}")
@pytest.mark.service("Printers")
class TestDeletePrintersAPI:
    """Tests for DELETE /api/settings/printers/{id}."""

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _create_printer(client: APIClient) -> str:
        """Create an automation-owned printer and return its ID."""
        payload = PrintersTestData.get_valid_post_payload()

        response = client.post(
            PrintersTestData.ENDPOINT_PRINTERS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_OK,
                PrintersTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is True, (
            "Printer setup failed. "
            f"Response: {json_data}"
        )
        assert isinstance(json_data.get("data"), dict), (
            "Expected printer creation data to be a dictionary. "
            f"Response: {json_data}"
        )

        printer_id = json_data["data"].get("id")

        assert printer_id, (
            "Created printer ID is missing. "
            f"Response: {json_data}"
        )

        return printer_id

    @staticmethod
    def _delete_printer(
        client: APIClient,
        printer_id: str,
    ):
        """Delete a printer and return the raw API response."""
        return client.delete(
            PrintersTestData.get_delete_printer_endpoint(
                printer_id,
            ),
        )

    @staticmethod
    def _validate_printer_not_found_response(response) -> dict:
        """
        Validate the current API response for a missing printer.

        The API currently returns HTTP 200 with success=False rather than
        returning HTTP 404.
        """
        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_OK,
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_NOT_FOUND,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is False, (
            "Expected success=False when the printer does not exist. "
            f"Response: {json_data}"
        )
        assert json_data.get("data") is False, (
            "Expected data=False when the printer does not exist. "
            f"Response: {json_data}"
        )
        assert json_data.get("message") == "Printer not found.", (
            "Unexpected missing-printer message. "
            f"Response: {json_data}"
        )
        assert json_data.get("errorCode") == "PRINTER_NOT_FOUND", (
            "Expected errorCode='PRINTER_NOT_FOUND'. "
            f"Response: {json_data}"
        )

        return json_data

    # ------------------------------------------------------------------
    # Smoke
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_printer_returns_success(
        self,
        printers_client,
        performance_threshold_standard,
    ):
        """Deleting an automation-created printer should succeed."""
        printer_id = self._create_printer(
            printers_client,
        )

        response = self._delete_printer(
            printers_client,
            printer_id,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is True
        assert json_data.get("data") is True
        assert (
            json_data.get("message")
            == PrintersTestData.DELETE_SUCCESS_MESSAGE
        )
        assert json_data.get("errorCode") is None

    # ------------------------------------------------------------------
    # Positive response validation
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_printer_response_structure(
        self,
        printers_client,
    ):
        """Validate the successful DELETE response envelope."""
        printer_id = self._create_printer(
            printers_client,
        )

        response = self._delete_printer(
            printers_client,
            printer_id,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in PrintersTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field {field!r} was not found. "
                f"Available fields: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_printer_data_field_is_true(
        self,
        printers_client,
    ):
        """The data field should be True after successful deletion."""
        printer_id = self._create_printer(
            printers_client,
        )

        response = self._delete_printer(
            printers_client,
            printer_id,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("data") is True, (
            "Expected data=True after deleting the printer. "
            f"Response: {json_data}"
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_printer_message_equals_deleted_successfully(
        self,
        printers_client,
    ):
        """Validate the successful deletion message."""
        printer_id = self._create_printer(
            printers_client,
        )

        response = self._delete_printer(
            printers_client,
            printer_id,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert (
            json_data.get("message")
            == PrintersTestData.DELETE_SUCCESS_MESSAGE
        ), (
            f"Expected message "
            f"{PrintersTestData.DELETE_SUCCESS_MESSAGE!r}, "
            f"got {json_data.get('message')!r}."
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_printer_error_code_is_null(
        self,
        printers_client,
    ):
        """The errorCode should be null after successful deletion."""
        printer_id = self._create_printer(
            printers_client,
        )

        response = self._delete_printer(
            printers_client,
            printer_id,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("errorCode") is None, (
            f"Expected errorCode=None, "
            f"got {json_data.get('errorCode')!r}."
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_printer_is_no_longer_accessible(
        self,
        printers_client,
    ):
        """
        Deleting the same printer again should report that it is not found.

        The current API reports this with HTTP 200 and success=False.
        """
        printer_id = self._create_printer(
            printers_client,
        )

        first_response = self._delete_printer(
            printers_client,
            printer_id,
        )

        ResponseValidator.validate_status_code(
            first_response,
            PrintersTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(
            first_response,
        )

        assert first_json.get("success") is True
        assert first_json.get("data") is True

        second_response = self._delete_printer(
            printers_client,
            printer_id,
        )

        self._validate_printer_not_found_response(
            second_response,
        )

    # ------------------------------------------------------------------
    # Negative
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_printer_with_non_existing_id_returns_not_found(
        self,
        printers_client,
    ):
        """Deleting a non-existing UUID should return PRINTER_NOT_FOUND."""
        response = self._delete_printer(
            printers_client,
            str(uuid4()),
        )

        self._validate_printer_not_found_response(
            response,
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_printer_with_null_guid_returns_not_found(
        self,
        printers_client,
    ):
        """Deleting the null GUID should return PRINTER_NOT_FOUND."""
        response = self._delete_printer(
            printers_client,
            PrintersTestData.NULL_GUID,
        )

        self._validate_printer_not_found_response(
            response,
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_printer_with_invalid_id_format_returns_400(
        self,
        printers_client,
    ):
        """A malformed printer ID should return a validation error."""
        response = self._delete_printer(
            printers_client,
            PrintersTestData.INVALID_ID_PLAINTEXT,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_NOT_FOUND,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_printer_with_numeric_id_returns_400(
        self,
        printers_client,
    ):
        """A numeric printer ID should return a validation error."""
        response = self._delete_printer(
            printers_client,
            PrintersTestData.INVALID_ID_NUMERIC,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_NOT_FOUND,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_printer_without_auth_returns_401(self):
        """An unauthenticated DELETE should return HTTP 401 or 403."""
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = self._delete_printer(
                client,
                str(uuid4()),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_UNAUTHORIZED,
                    PrintersTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_printer_sql_injection_id_is_rejected(
        self,
        printers_client,
    ):
        """
        A SQL-injection-style ID should not cause a successful deletion.

        HTTP 200 may still be used by the API for business-level errors,
        so the response body is also checked.
        """
        response = self._delete_printer(
            printers_client,
            PrintersTestData.INVALID_ID_SQL,
        )

        assert response.status_code in {
            PrintersTestData.STATUS_OK,
            PrintersTestData.STATUS_BAD_REQUEST,
            PrintersTestData.STATUS_NOT_FOUND,
            PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
        }, (
            f"Unexpected HTTP status {response.status_code}. "
            f"Response: {response.text}"
        )

        if response.status_code == PrintersTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(
                response,
            )

            assert json_data.get("success") is False, (
                "SQL-injection-style ID must not produce success=True."
            )
            assert json_data.get("data") is False, (
                "SQL-injection-style ID must not delete printer data."
            )
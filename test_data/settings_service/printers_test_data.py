"""
Test data for Printer APIs.

Base URL:
    config.base_url_settings_qa

Endpoints:

GET    /api/settings/printers
POST   /api/settings/printers
GET    /api/settings/printers/{id}
PUT    /api/settings/printers/{id}
DELETE /api/settings/printers/{id}

GET    /api/settings/printers/service/status
POST   /api/settings/printers/service/start
POST   /api/settings/printers/service/stop
POST   /api/settings/printers/service/restart

Authentication:
Bearer token generated via
AuthService(config.base_url_frontend_qa)
"""

import uuid

from test_data.common.api_status_codes import APIStatusCodes


class PrintersTestData(APIStatusCodes):
    """Test data and helper factories for Printer Settings APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    ENDPOINT_PRINTERS: str = "/api/settings/printers"

    ENDPOINT_GET_PRINTERS_LIST: str = ENDPOINT_PRINTERS

    ENDPOINT_PRINTER_SERVICE_STATUS: str = (
        "/api/settings/printers/service/status"
    )

    ENDPOINT_PRINTER_SERVICE_START: str = (
        "/api/settings/printers/service/start"
    )

    ENDPOINT_PRINTER_SERVICE_STOP: str = (
        "/api/settings/printers/service/stop"
    )

    ENDPOINT_PRINTER_SERVICE_RESTART: str = (
        "/api/settings/printers/service/restart"
    )

    # ------------------------------------------------------------------
    # Status codes
    # ------------------------------------------------------------------

    STATUS_OK: int = 200
    STATUS_CREATED: int = 201
    STATUS_BAD_REQUEST: int = 400
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403
    STATUS_NOT_FOUND: int = 404
    STATUS_UNPROCESSABLE_ENTITY: int = 422


    # ------------------------------------------------------------------
    # Common constants:
    # ------------------------------------------------------------------

    PRINTER_NOT_FOUND_MESSAGE: str = "Printer not found."
    PRINTER_NOT_FOUND_ERROR_CODE: str = "PRINTER_NOT_FOUND"

    # ------------------------------------------------------------------
    # Expected response envelope fields
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS: tuple = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    # ------------------------------------------------------------------
    # Expected POST response data fields
    # ------------------------------------------------------------------

    EXPECTED_POST_DATA_FIELDS: tuple = (
        "id",
        "printerName",
        "printerAddress",
        "printerDisplayName",
        "isDefaultReport",
        "isDefaultLabel",
        "createdDate",
        "modifiedDate",
    )

    EXPECTED_PRINTER_DATA_FIELDS = EXPECTED_POST_DATA_FIELDS
    # ------------------------------------------------------------------
    # Expected messages
    # ------------------------------------------------------------------

    POST_SUCCESS_MESSAGE: str = "Printer created successfully."
    DELETE_SUCCESS_MESSAGE: str = "Printer deleted successfully."

    # ------------------------------------------------------------------
    # Invalid / edge-case values
    # ------------------------------------------------------------------

    NULL_GUID: str = "00000000-0000-0000-0000-000000000000"
    INVALID_ID_PLAINTEXT: str = "not-a-valid-guid"
    INVALID_ID_NUMERIC: str = "12345"
    INVALID_ID_SQL: str = "' OR '1'='1"

    # ------------------------------------------------------------------
    # Payload factories
    # ------------------------------------------------------------------

    @staticmethod
    def get_valid_post_payload() -> dict:
        """Return a valid POST payload with a unique printerName.

        printerName is suffixed with a short UUID to guarantee uniqueness
        across concurrent test runs and avoid duplicate-name conflicts.

        Returns:
            Dict with all required POST fields.
        """
        unique_suffix = str(uuid.uuid4())[:8]
        return {
            "printerName": f"AutoTest-Printer-{unique_suffix}",
            "printerAddress": "10.0.0.1",
            "isDefaultLabel": True,
            "isDefaultReport": False,
        }

    @staticmethod
    def get_post_payload_with_both_defaults_true() -> dict:
        """Return a POST payload with both isDefaultLabel and isDefaultReport True.

        Returns:
            Dict with isDefaultLabel=True and isDefaultReport=True.
        """
        unique_suffix = str(uuid.uuid4())[:8]
        return {
            "printerName": f"AutoTest-Both-{unique_suffix}",
            "printerAddress": "10.0.0.2",
            "isDefaultLabel": True,
            "isDefaultReport": True,
        }

    @staticmethod
    def get_post_payload_with_both_defaults_false() -> dict:
        """Return a POST payload with both defaults set to False.

        Returns:
            Dict with isDefaultLabel=False and isDefaultReport=False.
        """
        unique_suffix = str(uuid.uuid4())[:8]
        return {
            "printerName": f"AutoTest-None-{unique_suffix}",
            "printerAddress": "10.0.0.3",
            "isDefaultLabel": False,
            "isDefaultReport": False,
        }

    @staticmethod
    def get_post_payload_missing_printer_name() -> dict:
        """Return a POST payload with printerName omitted.

        Returns:
            Dict without the printerName key.
        """
        return {
            "printerAddress": "10.0.0.1",
            "isDefaultLabel": True,
            "isDefaultReport": False,
        }

    @staticmethod
    def get_post_payload_missing_printer_address() -> dict:
        """Return a POST payload with printerAddress omitted.

        Returns:
            Dict without the printerAddress key.
        """
        unique_suffix = str(uuid.uuid4())[:8]
        return {
            "printerName": f"AutoTest-NoAddr-{unique_suffix}",
            "isDefaultLabel": True,
            "isDefaultReport": False,
        }

    @staticmethod
    def get_post_payload_blank_printer_name() -> dict:
        """Return a POST payload with an empty printerName string.

        Returns:
            Dict with printerName set to an empty string.
        """
        return {
            "printerName": "",
            "printerAddress": "10.0.0.1",
            "isDefaultLabel": True,
            "isDefaultReport": False,
        }

    @staticmethod
    def get_post_payload_null_printer_name() -> dict:
        """Return a POST payload with printerName set to null.

        Returns:
            Dict with printerName=None.
        """
        return {
            "printerName": None,
            "printerAddress": "10.0.0.1",
            "isDefaultLabel": True,
            "isDefaultReport": False,
        }

    @staticmethod
    def get_post_payload_invalid_boolean_label() -> dict:
        """Return a POST payload with a non-boolean isDefaultLabel.

        Returns:
            Dict with isDefaultLabel set to a string value.
        """
        unique_suffix = str(uuid.uuid4())[:8]
        return {
            "printerName": f"AutoTest-BadBool-{unique_suffix}",
            "printerAddress": "10.0.0.1",
            "isDefaultLabel": "yes",
            "isDefaultReport": False,
        }

    EXPECTED_PRINTER_LIST_ITEM_FIELDS: tuple = (
        "id",
        "printerName",
        "printerAddress",
        "printerDisplayName",
        "isDefaultReport",
        "isDefaultLabel",
        "createdDate",
        "modifiedDate",
    )

    EXPECTED_SERVICE_STATUS_DATA_FIELDS: tuple = (
        "isRunning",
        "status",
    )

    # Known valid status strings returned by the API
    KNOWN_STATUS_VALUES: tuple = (
        "Unknown",
        "Running",
        "Stopped",
        "Paused",
        "Error",
    )

    # ------------------------------------------------------------------
    # GET /api/settings/printers/{id} — direct Settings Service
    # ------------------------------------------------------------------

    @staticmethod
    def get_printer_endpoint(printer_id: str) -> str:
        """Return /api/settings/printers/{id}."""
        return (
            f"{PrintersTestData.ENDPOINT_PRINTERS}/"
            f"{printer_id}"
        )
    


    @staticmethod
    def get_delete_printer_endpoint(printer_id: str) -> str:
        """Return DELETE /api/settings/printers/{id}."""
        return PrintersTestData.get_printer_endpoint(printer_id)
    


    @staticmethod
    def get_printer_by_id_endpoint(printer_id: str) -> str:
        """Return GET /api/settings/printers/{id}."""
        return PrintersTestData.get_printer_endpoint(printer_id)
    


    @staticmethod
    def get_put_printer_endpoint(printer_id: str) -> str:
        """Return PUT /api/settings/printers/{id}."""
        return PrintersTestData.get_printer_endpoint(printer_id)

    

    @staticmethod
    def get_valid_put_payload() -> dict:
        """Return a valid PUT payload for updating a printer.

        All fields are nullable per UpdatePrinterRequest — only the
        fields included will be updated. A unique printerName suffix
        ensures the updated name does not collide with existing records.

        Returns:
            Dict with all UpdatePrinterRequest fields populated.
        """
        unique_suffix = str(uuid.uuid4())[:8]
        return {
            "printerName": f"AutoTest-Updated-{unique_suffix}",
            "printerAddress": "10.0.0.99",
            "printerDisplayName": "",
            "isDefaultReport": False,
            "isDefaultLabel": True,
        }

    

    @staticmethod
    def get_put_payload_with_changed_name(
        original_name: str,
    ) -> dict:
        """Return a PUT payload with a unique changed printer name."""
        _ = original_name

        unique_suffix = uuid.uuid4().hex[:8]

        return {
            "printerName": f"AutoTest-Changed-{unique_suffix}",
            "printerAddress": "10.0.0.99",
            "printerDisplayName": "",
            "isDefaultReport": False,
            "isDefaultLabel": True,
        }

    

    @staticmethod
    def build_restore_payload(original_data: dict) -> dict:
        """Build a PUT payload that restores the original printer values.

        Used in try/finally blocks to leave QA data unchanged after a
        persistence test.

        Args:
            original_data: The data object from the GET-by-id response
                           captured before the test mutates the printer.

        Returns:
            Dict matching the original printer values.
        """
        return {
            "printerName": original_data.get("printerName"),
            "printerAddress": original_data.get("printerAddress"),
            "printerDisplayName": (
                original_data.get("printerDisplayName") or ""
            ),
            "isDefaultReport": original_data.get("isDefaultReport"),
            "isDefaultLabel": original_data.get("isDefaultLabel"),
        }

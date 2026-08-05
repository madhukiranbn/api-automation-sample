"""
Test data for GET Global Config Menu API.
GET /api/global-config/menu

Base URL: config.base_url_settings_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Returns a data object with four keys:
  connectionString  — list (may be empty)
  printers          — list of printer objects
  workstations      — list of workstation objects
  laConnectionString — list (may be empty)
"""

from test_data.common.api_status_codes import APIStatusCodes


class GlobalConfigMenuTestData(APIStatusCodes):
    """Test data and helper accessors for GET /api/global-config/menu."""

    # ------------------------------------------------------------------
    # Endpoint
    # ------------------------------------------------------------------

    ENDPOINT_GET_GLOBAL_CONFIG_MENU: str = "/api/global-config/menu"

    # ------------------------------------------------------------------
    # Status codes
    # ------------------------------------------------------------------

    STATUS_OK: int = 200
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403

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
    # Expected data-object keys
    # ------------------------------------------------------------------

    EXPECTED_DATA_KEYS: tuple = (
        "connectionString",
        "printers",
        "workstations",
        "laConnectionString",
    )

    # ------------------------------------------------------------------
    # Expected printer-item fields
    # ------------------------------------------------------------------

    EXPECTED_PRINTER_FIELDS: tuple = (
        "printerName",
        "printerAddress",
        "label",
    )

    # ------------------------------------------------------------------
    # Expected workstation-item fields
    # ------------------------------------------------------------------

    EXPECTED_WORKSTATION_FIELDS: tuple = (
        "pcName",
        "wsid",
    )

    # ------------------------------------------------------------------
    # Expected envelope values
    # ------------------------------------------------------------------

    EXPECTED_MESSAGE: str = "Data Available"

    # ------------------------------------------------------------------
    # Data-accessor helpers
    # ------------------------------------------------------------------

    @staticmethod
    def get_printers(json_data: dict) -> list:
        """Return the printers list from a parsed response body.

        Args:
            json_data: Parsed JSON response dict.

        Returns:
            List of printer objects (may be empty).
        """
        return json_data.get("data", {}).get("printers", [])

    @staticmethod
    def get_workstations(json_data: dict) -> list:
        """Return the workstations list from a parsed response body.

        Args:
            json_data: Parsed JSON response dict.

        Returns:
            List of workstation objects (may be empty).
        """
        return json_data.get("data", {}).get("workstations", [])

    @staticmethod
    def get_connection_strings(json_data: dict) -> list:
        """Return the connectionString list from a parsed response body.

        Args:
            json_data: Parsed JSON response dict.

        Returns:
            List of connection strings (may be empty).
        """
        return json_data.get("data", {}).get("connectionString", [])

    @staticmethod
    def get_la_connection_strings(json_data: dict) -> list:
        """Return the laConnectionString list from a parsed response body.

        Args:
            json_data: Parsed JSON response dict.

        Returns:
            List of LA connection strings (may be empty).
        """
        return json_data.get("data", {}).get("laConnectionString", [])

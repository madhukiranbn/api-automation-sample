"""
Test data for Settings Lookup APIs.

POST /api/settings/lookup/{listName}
GET  /api/settings/lookup/{listName}

Supported listName values: "userfield1", "userfield2"
"""

from datetime import datetime
from uuid import uuid4


class LookupTestData:
    """Settings Lookup API test data."""

    # Supported list names
    LIST_NAME_USERFIELD1 = "userfield1"
    LIST_NAME_USERFIELD2 = "userfield2"
    VALID_LIST_NAMES = ["userfield1", "userfield2"]

    # Endpoint builders
    @staticmethod
    def get_post_endpoint(list_name: str) -> str:
        """Return POST endpoint for a given listName."""
        return f"/api/settings/lookup/{list_name}"

    @staticmethod
    def get_get_endpoint(list_name: str) -> str:
        """Return GET endpoint for a given listName."""
        return f"/api/settings/lookup/{list_name}"

    # Status codes
    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_INTERNAL_SERVER_ERROR = 500

    # Expected response fields
    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_POST_DATA_FIELDS = [
        "oldValue",
        "newValue",
    ]

    EXPECTED_GET_ITEM_FIELDS = [
        "id",
        "codeValue",
    ]

    # Expected messages
    POST_SUCCESS_MESSAGE = "Insert Successful"
    GET_SUCCESS_MESSAGE = "Data Available"

    @staticmethod
    def generate_unique_value() -> str:
        """
        Generate a unique lookup value using timestamp + uuid4 microseconds.
        Ensures no duplicate codeValue entries across test runs.
        """
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S_%f")
        unique_id = str(uuid4())[:8]
        return f"AUTO_{timestamp}_{unique_id}"

    @staticmethod
    def get_valid_post_payload() -> dict:
        """
        Return a valid payload for POST /api/settings/lookup/{listName}.
        newValue is generated uniquely per call.
        oldValue is intentionally left empty (API returns empty string for oldValue).
        """
        return {
            "oldValue": "",
            "newValue": LookupTestData.generate_unique_value(),
        }

    @staticmethod
    def get_post_payload_with_blank_new_value() -> dict:
        """Return payload with newValue set to empty string."""
        return {
            "oldValue": "",
            "newValue": "",
        }

    @staticmethod
    def get_post_payload_with_null_new_value() -> dict:
        """Return payload with newValue set to null."""
        return {
            "oldValue": "",
            "newValue": None,
        }

    @staticmethod
    def get_post_payload_missing_new_value() -> dict:
        """Return payload with newValue key removed."""
        return {
            "oldValue": "",
        }

    # ------------------------------------------------------------------ #
    # PUT /api/settings/lookup/{listName}/{id}
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_put_endpoint(list_name: str, entry_id: str) -> str:
        """Return PUT endpoint for a given listName and entry id."""
        return f"/api/settings/lookup/{list_name}/{entry_id}"

    # Expected messages
    PUT_SUCCESS_MESSAGE = "Updated Successful"

    EXPECTED_PUT_DATA_FIELDS = [
        "oldValue",
        "newValue",
    ]

    @staticmethod
    def get_valid_put_payload(old_value: str) -> dict:
        """
        Return a valid payload for PUT /api/settings/lookup/{listName}/{id}.
        oldValue must match the current codeValue of the entry being updated.
        newValue is generated uniquely to avoid conflicts.
        """
        return {
            "oldValue": old_value,
            "newValue": LookupTestData.generate_unique_value(),
        }

    @staticmethod
    def get_put_payload_with_blank_new_value(old_value: str) -> dict:
        """Return PUT payload with newValue set to empty string."""
        return {
            "oldValue": old_value,
            "newValue": "",
        }

    @staticmethod
    def get_put_payload_with_null_new_value(old_value: str) -> dict:
        """Return PUT payload with newValue set to null."""
        return {
            "oldValue": old_value,
            "newValue": None,
        }

    # ------------------------------------------------------------------ #
    # DELETE /api/settings/lookup/{id}
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_delete_endpoint(entry_id: str) -> str:
        """Return DELETE endpoint for a given entry id."""
        return f"/api/settings/lookup/{entry_id}"

    # Expected messages
    DELETE_SUCCESS_MESSAGE = "Delete Successful"

    EXPECTED_DELETE_DATA_FIELDS = [
        "value",
    ]

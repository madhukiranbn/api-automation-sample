"""
Test data for Settings Lookup Entry APIs.

POST   /api/settings/lookup/entry/{listKey}
GET    /api/settings/lookup/entry/{listKey}
PUT    /api/settings/lookup/entry/{listKey}/{id}
DELETE /api/settings/lookup/entry/{id}

Supported listKey values:
  BlindInduct, HotMove, HotPick, HotPut, ShortPick, PutAwayChangeQty

Key behaviours:
  - POST: duplicate sequence → LOOKUP_SEQUENCE_DUPLICATE
  - POST: duplicate value   → LOOKUP_DUPLICATE
  - GET:  invalid listKey   → LOOKUP_LIST_UNKNOWN
  - PUT:  sequence cannot use leading zeros (e.g. 0147 is invalid)
  - DELETE: uses only {id} in path (no listKey)
  - DELETE: invalid id      → LOOKUP_NOT_FOUND
"""

import time
from datetime import datetime
from random import randint
from uuid import uuid4


class LookupEntryTestData:
    """Test data for /api/settings/lookup/entry/{listKey} APIs."""

    # ------------------------------------------------------------------ #
    # Supported listKey values
    # ------------------------------------------------------------------ #

    LIST_KEY_BLIND_INDUCT     = "BlindInduct"
    LIST_KEY_HOT_MOVE         = "HotMove"
    LIST_KEY_HOT_PICK         = "HotPick"
    LIST_KEY_HOT_PUT          = "HotPut"
    LIST_KEY_SHORT_PICK       = "ShortPick"
    LIST_KEY_PUT_AWAY_CHANGE  = "PutAwayChangeQty"

    VALID_LIST_KEYS = [
        "BlindInduct",
        "HotMove",
        "HotPick",
        "HotPut",
        "ShortPick",
        "PutAwayChangeQty",
    ]

    INVALID_LIST_KEY = "InvalidListKey999"

    # ------------------------------------------------------------------ #
    # Endpoint builders
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_post_endpoint(list_key: str) -> str:
        """Return POST endpoint for a given listKey."""
        return f"/api/settings/lookup/entry/{list_key}"

    @staticmethod
    def get_get_endpoint(list_key: str) -> str:
        """Return GET endpoint for a given listKey."""
        return f"/api/settings/lookup/entry/{list_key}"

    @staticmethod
    def get_put_endpoint(list_key: str, entry_id: str) -> str:
        """Return PUT endpoint for a given listKey and entry id."""
        return f"/api/settings/lookup/entry/{list_key}/{entry_id}"

    @staticmethod
    def get_delete_endpoint(entry_id: str) -> str:
        """
        Return DELETE endpoint for a given entry id.
        Note: DELETE uses only {id} — no listKey in the path.
        """
        return f"/api/settings/lookup/entry/{entry_id}"

    # ------------------------------------------------------------------ #
    # Status codes
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ------------------------------------------------------------------ #
    # Expected response fields
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_POST_DATA_FIELDS = [
        "id",
        "valueName",
        "value",
        "sequence",
    ]

    EXPECTED_GET_ITEM_FIELDS = [
        "id",
        "valueName",
        "value",
        "sequence",
    ]

    # ------------------------------------------------------------------ #
    # Expected messages / error codes
    # ------------------------------------------------------------------ #

    POST_SUCCESS_MESSAGE        = "Insert Successful"
    PUT_SUCCESS_MESSAGE         = "Updated Successful"
    DELETE_SUCCESS_MESSAGE      = "Delete Successful"
    GET_SUCCESS_MESSAGE         = "Data Available"
    ERROR_CODE_SEQUENCE_DUP     = "LOOKUP_SEQUENCE_DUPLICATE"
    ERROR_CODE_VALUE_DUP        = "LOOKUP_DUPLICATE"
    ERROR_CODE_LIST_UNKNOWN     = "LOOKUP_LIST_UNKNOWN"
    ERROR_CODE_NOT_FOUND        = "LOOKUP_NOT_FOUND"
    ERROR_CODE_VALIDATION_ERROR = "VALIDATION_ERROR"

    # ------------------------------------------------------------------ #
    # Dynamic data generators
    # ------------------------------------------------------------------ #

    @staticmethod
    def generate_unique_value_name() -> str:
        """Generate a unique valueName using timestamp + uuid4."""
        timestamp = datetime.now().strftime("%H%M%S_%f")
        unique_id = str(uuid4())[:6]
        return f"AUTO_{timestamp}_{unique_id}"

    @staticmethod
    def generate_unique_value() -> str:
        """Generate a unique value (codeValue) using uuid4."""
        unique_id = str(uuid4())[:8]
        return f"VAL_{unique_id}"

    @staticmethod
    def generate_unique_sequence(base: int = 1) -> int:
        """
        Generate a positive sequence within the signed int32 range.

        The value combines timestamp milliseconds and a random suffix while
        keeping the result below 2,147,483,647.
        """
        timestamp_part = int(time.time() * 1000) % 2_000_000
        random_part = randint(0, 999)

        sequence = (
            timestamp_part * 1_000
            + random_part
            + base
        )

        return min(sequence, 2_147_483_647)

    # ------------------------------------------------------------------ #
    # POST payload factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_post_payload(
        list_key: str | None = None,
    ) -> dict:
        """Return a valid POST payload with unique values."""
        _ = list_key

        return {
            "valueName": (
                LookupEntryTestData.generate_unique_value_name()
            ),
            "value": LookupEntryTestData.generate_unique_value(),
            "sequence": (
                LookupEntryTestData.generate_unique_sequence()
            ),
        }

    @staticmethod
    def get_post_payload_with_blank_value_name() -> dict:
        """Return payload with valueName set to empty string."""
        return {
            "valueName": "",
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  LookupEntryTestData.generate_unique_sequence(),
        }

    @staticmethod
    def get_post_payload_with_null_value_name() -> dict:
        """Return payload with valueName set to null."""
        return {
            "valueName": None,
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  LookupEntryTestData.generate_unique_sequence(),
        }

    @staticmethod
    def get_post_payload_with_blank_value() -> dict:
        """Return payload with value set to empty string."""
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     "",
            "sequence":  LookupEntryTestData.generate_unique_sequence(),
        }

    @staticmethod
    def get_post_payload_missing_sequence() -> dict:
        """Return payload with sequence key removed."""
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     LookupEntryTestData.generate_unique_value(),
        }

    @staticmethod
    def get_post_payload_with_zero_sequence() -> dict:
        """
        Return payload with sequence=0.
        Schema constraint: minimum=1, so 0 is invalid.
        """
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  0,
        }

    @staticmethod
    def get_post_payload_with_negative_sequence() -> dict:
        """
        Return payload with sequence=-1.
        Schema constraint: minimum=1, so negative values are invalid.
        """
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  -1,
        }

    @staticmethod
    def get_post_payload_with_exceeding_sequence() -> dict:
        """
        Return payload with sequence > 2147483647 (int32 max).
        Schema constraint: maximum=2147483647.
        """
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  2147483648,
        }

    @staticmethod
    def get_post_payload_missing_value() -> dict:
        """
        Return payload with value key removed.
        Schema constraint: value is required (minLength: 1).
        """
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "sequence":  LookupEntryTestData.generate_unique_sequence(),
        }

    @staticmethod
    def get_post_payload_with_null_value() -> dict:
        """Return payload with value set to null — value is required."""
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     None,
            "sequence":  LookupEntryTestData.generate_unique_sequence(),
        }

    # ------------------------------------------------------------------ #
    # PUT payload factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_put_payload() -> dict:
        """
        Return a valid PUT payload.
        Note: sequence is a plain integer — leading zeros are not allowed.
        Schema: sequence min=1, max=2147483647. value required (minLength:1).
        """
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  LookupEntryTestData.generate_unique_sequence(base=200),
        }

    @staticmethod
    def get_put_payload_with_blank_value_name() -> dict:
        """Return PUT payload with valueName set to empty string."""
        return {
            "valueName": "",
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  LookupEntryTestData.generate_unique_sequence(base=200),
        }

    @staticmethod
    def get_put_payload_with_zero_sequence() -> dict:
        """Return PUT payload with sequence=0 — below minimum of 1."""
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  0,
        }

    @staticmethod
    def get_put_payload_with_negative_sequence() -> dict:
        """Return PUT payload with sequence=-1 — below minimum of 1."""
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "value":     LookupEntryTestData.generate_unique_value(),
            "sequence":  -1,
        }

    @staticmethod
    def get_put_payload_missing_value() -> dict:
        """Return PUT payload with value removed — value is required."""
        return {
            "valueName": LookupEntryTestData.generate_unique_value_name(),
            "sequence":  LookupEntryTestData.generate_unique_sequence(base=200),
        }

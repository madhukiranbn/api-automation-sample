"""
Test data for Inventory Service /api/inventory/lookups/* endpoints (Batch 3).

Endpoints covered:
    GET    /api/inventory/lookups/lookup/{listName}     — GetLookup
    POST   /api/inventory/lookups/lookup/{listName}     — AddLookup
    PUT    /api/inventory/lookups/lookup/{listName}/{id} — UpdateLookup
    DELETE /api/inventory/lookups/lookup/{id}           — DeleteLookup

Backend contract (LookupsController.cs):
    - listName route param is resolved via LookupListKeys.TryResolve()
    - Valid listName values: "Adjustment Lookup Setup", "adjustment-lookup-setup"
    - Unknown listName → 400 with errorCode="LOOKUP_LIST_UNKNOWN"
    - POST: LookupValueRequest { OldValue (Required, empty for insert), NewValue (Required) }
      - Empty NewValue → 400 with errorCode="LOOKUP_VALUE_REQUIRED"
      - Duplicate NewValue → 409 with errorCode="LOOKUP_DUPLICATE"
      - Success → 200 with ApiResponse<LookupValueResponse> { oldValue, newValue }
    - PUT: LookupValueRequest { OldValue, NewValue }; id (int) in route
      - Not found → 404 with errorCode="LOOKUP_NOT_FOUND"
      - Duplicate → 409 with errorCode="LOOKUP_DUPLICATE"
    - DELETE: id (int) in route
      - Not found → 404 with errorCode="LOOKUP_NOT_FOUND"
      - Success → 200 with ApiResponse<LookupValueDeleteResponse> { value }

Response envelope (ApiResponse — NOT legacy CommonModel):
    { success: bool, data: {...}, message: str, errorCode: str|null }

LookupValueItem (GET response data items):
    { id: int, codeValue: str }

LookupValueResponse (POST/PUT response data):
    { oldValue: str, newValue: str }

LookupValueDeleteResponse (DELETE response data):
    { value: str }

NOTE_PP: Only "Adjustment Lookup Setup" / "adjustment-lookup-setup" are valid listName
values in the current deployed service. UserField1, UserField2, etc. are rejected with
LOOKUP_LIST_UNKNOWN (confirmed from LookupListKeys.cs backend evidence).

Mutation safety:
    All automation-owned entries use the prefix AUTO_ALS_ to avoid collision with QA data.
    CREATE → VERIFY → (UPDATE) → DELETE → VERIFY ABSENT lifecycle enforced per test.
    Teardown in try/finally. DELETE by id (integer PK from POST response).
"""

import uuid


class InventoryLookupsTestData:
    """Test data and constants for Inventory Lookups API (Batch 3)."""

    # =========================================================================
    # Endpoints
    # =========================================================================

    #: Valid list name accepted by the deployed service.
    VALID_LIST_NAME = "Adjustment Lookup Setup"

    #: Kebab-case alias — also accepted by LookupListKeys.TryResolve().
    VALID_LIST_NAME_KEBAB = "adjustment-lookup-setup"

    #: A list name that is NOT registered — triggers LOOKUP_LIST_UNKNOWN (400).
    INVALID_LIST_NAME = "UserField1"

    @staticmethod
    def endpoint_get_lookup(list_name: str) -> str:
        """Build GET /api/inventory/lookups/lookup/{listName} endpoint."""
        return f"/api/inventory/lookups/lookup/{list_name}"

    @staticmethod
    def endpoint_add_lookup(list_name: str) -> str:
        """Build POST /api/inventory/lookups/lookup/{listName} endpoint."""
        return f"/api/inventory/lookups/lookup/{list_name}"

    @staticmethod
    def endpoint_update_lookup(list_name: str, lookup_id: int) -> str:
        """Build PUT /api/inventory/lookups/lookup/{listName}/{id} endpoint."""
        return f"/api/inventory/lookups/lookup/{list_name}/{lookup_id}"

    @staticmethod
    def endpoint_delete_lookup(lookup_id: int) -> str:
        """Build DELETE /api/inventory/lookups/lookup/{id} endpoint."""
        return f"/api/inventory/lookups/lookup/{lookup_id}"

    # =========================================================================
    # HTTP Status Codes
    # =========================================================================

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409

    # =========================================================================
    # Error codes (from LookupsController.cs MapLookupErrorToHttp)
    # =========================================================================

    ERROR_LOOKUP_LIST_UNKNOWN = "LOOKUP_LIST_UNKNOWN"
    ERROR_LOOKUP_VALUE_REQUIRED = "LOOKUP_VALUE_REQUIRED"
    ERROR_LOOKUP_NOT_FOUND = "LOOKUP_NOT_FOUND"
    ERROR_LOOKUP_DUPLICATE = "LOOKUP_DUPLICATE"

    # =========================================================================
    # Automation-owned value prefix — ensures uniqueness and safe cleanup.
    # NOTE_PP: All automation-owned lookup values use this prefix so they can
    # be identified and never confused with real QA data.
    # =========================================================================

    AUTO_LOOKUP_PREFIX = "AUTO_ALS_"

    @staticmethod
    def generate_unique_lookup_value() -> str:
        """Generate a unique automation-owned lookup value.

        Format: AUTO_ALS_XXXXXXXX (8 hex chars from uuid4).
        Ensures uniqueness per call and avoids collision with real QA data.
        """
        return f"AUTO_ALS_{uuid.uuid4().hex[:8].upper()}"

    # =========================================================================
    # POST /api/inventory/lookups/lookup/{listName} — LookupValueRequest
    # Required fields: OldValue (Required, AllowEmptyStrings=true), NewValue (Required)
    # Insert pattern: OldValue="" (empty string), NewValue=<new value>
    # =========================================================================

    @staticmethod
    def get_valid_add_lookup_payload(new_value: str | None = None) -> dict:
        """Return a valid LookupValueRequest payload for inserting a new lookup value.

        SWAGGER_CONFIRMED_ASSERTION: OldValue is [Required, AllowEmptyStrings=true].
        SWAGGER_CONFIRMED_ASSERTION: NewValue is [Required].
        Insert pattern: OldValue="" (empty string), NewValue=<new value>.
        """
        return {
            "oldValue": "",
            "newValue": new_value or InventoryLookupsTestData.generate_unique_lookup_value(),
        }

    @staticmethod
    def get_add_lookup_payload_empty_new_value() -> dict:
        """Return a LookupValueRequest with empty NewValue (V case — triggers LOOKUP_VALUE_REQUIRED).

        BACKEND_IMPLEMENTATION_OBSERVATION: empty NewValue → 400 LOOKUP_VALUE_REQUIRED
        (confirmed from LookupService.AddAdjustmentLookupAsync validation).
        """
        return {
            "oldValue": "",
            "newValue": "",
        }

    @staticmethod
    def get_add_lookup_payload_missing_new_value() -> dict:
        """Return a LookupValueRequest with NewValue omitted (V case — missing required field)."""
        return {
            "oldValue": "",
        }

    # =========================================================================
    # PUT /api/inventory/lookups/lookup/{listName}/{id} — LookupValueRequest
    # Update pattern: OldValue=<previous value> (audit-only), NewValue=<new value>
    # =========================================================================

    @staticmethod
    def get_valid_update_lookup_payload(
        old_value: str = "",
        new_value: str | None = None,
    ) -> dict:
        """Return a valid LookupValueRequest payload for updating a lookup value.

        SWAGGER_CONFIRMED_ASSERTION: OldValue is [Required, AllowEmptyStrings=true].
        SWAGGER_CONFIRMED_ASSERTION: NewValue is [Required].
        Update pattern: OldValue=<previous value> (audit-only), NewValue=<replacement>.
        """
        return {
            "oldValue": old_value,
            "newValue": new_value or InventoryLookupsTestData.generate_unique_lookup_value(),
        }

    # =========================================================================
    # Expected response fields (ApiResponse envelope — NOT legacy CommonModel)
    # =========================================================================

    EXPECTED_API_RESPONSE_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    #: Fields present in each LookupValueItem returned by GET.
    EXPECTED_LOOKUP_VALUE_ITEM_FIELDS = [
        "id",
        "codeValue",
    ]

    #: Fields present in LookupValueResponse returned by POST/PUT.
    EXPECTED_LOOKUP_VALUE_RESPONSE_FIELDS = [
        "oldValue",
        "newValue",
    ]

    #: Fields present in LookupValueDeleteResponse returned by DELETE.
    EXPECTED_LOOKUP_VALUE_DELETE_RESPONSE_FIELDS = [
        "value",
    ]

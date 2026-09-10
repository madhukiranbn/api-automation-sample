"""
Test data for Inventory Service /api/common/* lookup and CRUD APIs.

Base URL: config.base_url_inventory_qa (https://pickpro-inventory-service-qa.azurewebsites.net).
Auth: Bearer token via AuthService(config.base_url_frontend_qa).

Response contract: all endpoints use the legacy execution envelope, confirmed by an OBSERVED live
response (playbook rule 4a.7):
  { data: [...], responseMessage, isExecuted, statusCode, messages }

Observed data-item shapes (only asserted where observed):
  /api/common/categories   -> list[{category, subCategory}]
  /api/common/cellsize      -> list[{cells, cellTypes}]
  /api/common/unitofmeasure -> list[str]
  /api/common/searchitem    -> list[{id, itemNumber, description, unitOfMeasure, exactMatch, ...}]
  /api/common/warehouse     -> {warehouseId, oldWarehouse, warehouse}  (POST/DELETE response data)
  /api/common/warehouses    -> list[str]  (warehouse name strings)
The remaining endpoints (velocitycode, scancodetypes, adjustquantityreason,
lookup/warehouses) share the envelope with data as a list; item fields were not fully observed,
so only the envelope + list-type are asserted for them (limitation recorded in the report / G3).
"""

import uuid


class InventoryCommonLookupsTestData:
    """Endpoints, status codes and observed contract fields for the inventory common-lookup batch."""

    # ------------------------------------------------------------------
    # Endpoints — read-only lookups
    # ------------------------------------------------------------------
    ENDPOINT_CATEGORIES: str = "/api/common/categories"
    ENDPOINT_CELLSIZE: str = "/api/common/cellsize"
    ENDPOINT_UNIT_OF_MEASURE: str = "/api/common/unitofmeasure"
    ENDPOINT_VELOCITY_CODE: str = "/api/common/velocitycode"
    ENDPOINT_WAREHOUSES: str = "/api/common/warehouses"
    ENDPOINT_SCAN_CODE_TYPES: str = "/api/common/scancodetypes"
    ENDPOINT_ADJUST_QTY_REASON: str = "/api/common/adjustquantityreason"
    ENDPOINT_LOOKUP_WAREHOUSES: str = "/api/common/lookup/warehouses"

    # Endpoints — search
    ENDPOINT_SEARCHITEM: str = "/api/common/searchitem"

    # Endpoints — warehouse CRUD
    ENDPOINT_WAREHOUSE: str = "/api/common/warehouse"

    # ------------------------------------------------------------------
    # Status codes
    # ------------------------------------------------------------------
    STATUS_OK: int = 200
    STATUS_BAD_REQUEST: int = 400
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403

    # ------------------------------------------------------------------
    # Legacy execution envelope (observed, shared by all endpoints)
    # ------------------------------------------------------------------
    ENVELOPE_FIELDS: tuple = (
        "data",
        "responseMessage",
        "isExecuted",
        "statusCode",
    )

    # Observed per-endpoint item fields
    CATEGORY_ITEM_FIELDS: tuple = ("category", "subCategory")
    CELLSIZE_ITEM_FIELDS: tuple = ("cells", "cellTypes")

    # Observed search-item fields (subset confirmed by live response 2026-08-10)
    SEARCHITEM_ITEM_FIELDS: tuple = (
        "id",
        "itemNumber",
        "description",
        "unitOfMeasure",
        "exactMatch",
    )

    # Warehouse CRUD response messages (observed live 2026-08-10)
    WAREHOUSE_SAVE_MESSAGE: str = "Warehouse Saved Successfully"
    WAREHOUSE_DELETE_MESSAGE: str = "Warehouse Deleted Successfully"

    # ------------------------------------------------------------------
    # Query params
    # ------------------------------------------------------------------

    @staticmethod
    def get_adjust_qty_reason_params(reason: str = "") -> dict:
        """Return the optional Reason filter param for /api/common/adjustquantityreason."""
        return {"Reason": reason}

    @staticmethod
    def get_searchitem_params(item_number: str = "") -> dict:
        """Return the ItemNumber filter query param for GET /api/common/searchitem."""
        return {"ItemNumber": item_number}

    # ------------------------------------------------------------------
    # Warehouse CRUD helpers
    # ------------------------------------------------------------------

    @staticmethod
    def unique_warehouse_name() -> str:
        """Return a uniquely-namespaced, automation-owned warehouse name (AUTO_WH_<hex>)."""
        return f"AUTO_WH_{uuid.uuid4().hex[:10]}"

    @staticmethod
    def get_create_warehouse_payload(name: str) -> dict:
        """Return a valid POST /api/common/warehouse request body for a new warehouse."""
        return {"warehouseId": None, "oldWarehouse": "", "warehouse": name}

    @staticmethod
    def get_delete_warehouse_params(name: str) -> dict:
        """Return the DELETE /api/common/warehouse query params for an owned warehouse."""
        return {"Warehouse": name}

    # ------------------------------------------------------------------
    # POST /api/common/cellsize helpers (V4.1 Inventory batch)
    # Swagger: SaveCellSizeRequest { oldCell, newCell, cellType } — all nullable strings
    # Pattern: POST with empty oldCell = INSERT; POST with oldCell = RENAME
    # Cleanup: DELETE /api/common/cellsize?Cell=<newCell>
    # ------------------------------------------------------------------

    ENDPOINT_CELLSIZE_DELETE: str = "/api/common/cellsize"  # DELETE uses same path

    @staticmethod
    def unique_cell_name() -> str:
        """Return a uniquely-namespaced, automation-owned cell size code (AUTO_CS_<hex>)."""
        return f"AUTO_CS_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def get_create_cellsize_payload(new_cell: str, cell_type: str = "AUTO") -> dict:
        """Return a valid POST /api/common/cellsize body for inserting a new cell size."""
        return {"oldCell": "", "newCell": new_cell, "cellType": cell_type}

    @staticmethod
    def get_delete_cellsize_params(cell: str) -> dict:
        """Return DELETE /api/common/cellsize query params for an automation-owned cell size."""
        return {"Cell": cell}

    # ------------------------------------------------------------------
    # POST /api/common/velocitycode helpers (V4.1 Inventory batch)
    # Swagger: SaveVelocityCodeRequest { oldVelocity, velocity } — all nullable strings
    # Pattern: POST with empty oldVelocity = INSERT; POST with oldVelocity = RENAME
    # Cleanup: DELETE /api/common/velocitycode?Velocity=<velocity>
    # ------------------------------------------------------------------

    ENDPOINT_VELOCITYCODE_DELETE: str = "/api/common/velocitycode"  # DELETE uses same path

    @staticmethod
    def unique_velocity_code() -> str:
        """Return a uniquely-namespaced, automation-owned velocity code (AUTO_VC_<hex>)."""
        return f"AUTO_VC_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def get_create_velocitycode_payload(velocity: str) -> dict:
        """Return a valid POST /api/common/velocitycode body for inserting a new velocity code."""
        return {"oldVelocity": "", "velocity": velocity}

    @staticmethod
    def get_delete_velocitycode_params(velocity: str) -> dict:
        """Return DELETE /api/common/velocitycode query params for an automation-owned code."""
        return {"Velocity": velocity}

    # ------------------------------------------------------------------
    # POST /api/common/unitofmeasure helpers (V4.1 Inventory batch)
    # Swagger: SaveUnitOfMeasureTypeRequest { oldValue, newValue } — all nullable strings
    # Pattern: POST with empty oldValue = INSERT; POST with oldValue = RENAME
    # Cleanup: DELETE /api/common/unitofmeasure?NewValue=<newValue>
    # ------------------------------------------------------------------

    ENDPOINT_UNITOFMEASURE_DELETE: str = "/api/common/unitofmeasure"  # DELETE uses same path

    @staticmethod
    def unique_unit_of_measure() -> str:
        """Return a uniquely-namespaced, automation-owned unit of measure (AUTO_UM_<hex>)."""
        return f"AUTO_UM_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def get_create_unitofmeasure_payload(new_value: str) -> dict:
        """Return a valid POST /api/common/unitofmeasure body for inserting a new UoM."""
        return {"oldValue": "", "newValue": new_value}

    @staticmethod
    def get_delete_unitofmeasure_params(new_value: str) -> dict:
        """Return DELETE /api/common/unitofmeasure query params for an automation-owned UoM."""
        return {"NewValue": new_value}

    # ------------------------------------------------------------------
    # GET /api/common/userfieldtypeahead helpers (V4.1 Inventory batch)
    # Swagger: optional params Value (string), UFs (integer — slot 1 or 2)
    # ------------------------------------------------------------------

    ENDPOINT_USERFIELDTYPEAHEAD: str = "/api/common/userfieldtypeahead"

    @staticmethod
    def get_userfieldtypeahead_params(
        value: str = None, ufs: int = None
    ) -> dict:
        """Return query params for GET /api/common/userfieldtypeahead."""
        params = {}
        if value is not None:
            params["Value"] = value
        if ufs is not None:
            params["UFs"] = ufs
        return params

    # ------------------------------------------------------------------
    # GET /api/inventory/internal/items/reel-tracked helpers (V4.1 Inventory batch)
    # Swagger: parameterless GET; TenantId resolved from JWT; returns list of ItemId strings
    # ------------------------------------------------------------------

    ENDPOINT_REEL_TRACKED: str = "/api/inventory/internal/items/reel-tracked"

    # ------------------------------------------------------------------
    # POST /api/common/scancodetype helpers (V4.1 Inventory batch 2)
    # Swagger: SaveScanCodeTypeRequest { oldScanCodeType, scanCodeType } — all nullable strings
    # Pattern: POST with empty oldScanCodeType = INSERT; POST with oldScanCodeType = RENAME
    # No DELETE endpoint documented in Swagger for scancodetype — POST only
    # Verify: GET /api/common/scancodetypes (returns flat list of type strings)
    # ------------------------------------------------------------------

    ENDPOINT_SCANCODETYPE_POST: str = "/api/common/scancodetype"

    @staticmethod
    def unique_scan_code_type() -> str:
        """Return a uniquely-namespaced, automation-owned scan code type (AUTO_SCT_<hex>)."""
        return f"AUTO_SCT_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def get_create_scancodetype_payload(scan_code_type: str) -> dict:
        """Return a valid POST /api/common/scancodetype body for inserting a new type."""
        return {"oldScanCodeType": "", "scanCodeType": scan_code_type}

    # ------------------------------------------------------------------
    # POST /api/common/category helpers (V4.1 Inventory batch 2)
    # Swagger: CreateCategoryLegacyRequest { category, subCategory, username, wsid }
    # All nullable strings; verify via GET /api/common/categories
    # No DELETE endpoint documented in Swagger for category
    # ------------------------------------------------------------------

    ENDPOINT_CATEGORY_POST: str = "/api/common/category"

    # Observed category item fields from GET /api/common/categories (confirmed earlier)
    # CATEGORY_ITEM_FIELDS already defined above: ("category", "subCategory")

    @staticmethod
    def unique_category_name() -> str:
        """Return a uniquely-namespaced, automation-owned category name (AUTO_CAT_<hex>)."""
        return f"AUTO_CAT_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def get_create_category_payload(category: str, sub_category: str | None = None) -> dict:
        """Return a valid POST /api/common/category body for inserting a new category.

        NOTE_PP: subCategory must be None (omitted) or a non-empty string.
        An empty string subCategory causes the service to return isExecuted=False.
        Observed deployed behavior: subCategory="" → Failed; subCategory=None → success.
        """
        payload: dict = {
            "category": category,
            "username": "automation",
            "wsid": "",
        }
        if sub_category is not None:
            payload["subCategory"] = sub_category
        return payload

    # ------------------------------------------------------------------
    # PUT /api/common/category helpers (V4.1 Inventory batch 2)
    # Swagger: SaveCategoryRequest { category, oldCategory, subCategory, oldSubCategory }
    # All nullable strings; rename pattern: oldCategory=existing → category=new name
    # Inverse: PUT with oldCategory=new → category=original (self-reverting restore)
    # ------------------------------------------------------------------

    ENDPOINT_CATEGORY_PUT: str = "/api/common/category"

    @staticmethod
    def get_rename_category_payload(
        old_category: str,
        new_category: str,
        old_sub_category: str = "",
        new_sub_category: str = "",
    ) -> dict:
        """Return a valid PUT /api/common/category body for renaming a category."""
        return {
            "category": new_category,
            "oldCategory": old_category,
            "subCategory": new_sub_category,
            "oldSubCategory": old_sub_category,
        }

    # ------------------------------------------------------------------
    # GET /api/common/lookup/warehouses helpers (V4.1 Inventory batch 2)
    # Swagger: optional params: ids (string, comma-separated UUIDs), tenantId (string)
    # Response: standard or legacy envelope (to be confirmed live); data = list of warehouse objects
    # ------------------------------------------------------------------

    ENDPOINT_LOOKUP_WAREHOUSES: str = "/api/common/lookup/warehouses"

    @staticmethod
    def get_lookup_warehouses_params(ids: str = None, tenant_id: str = None) -> dict:
        """Return query params for GET /api/common/lookup/warehouses."""
        params = {}
        if ids is not None:
            params["ids"] = ids
        if tenant_id is not None:
            params["tenantId"] = tenant_id
        return params

    # ------------------------------------------------------------------
    # GET /api/common/adjustquantity helpers (V4.1 Inventory batch 2)
    # Swagger: optional param: MapID (integer)
    # Response: legacy execution envelope; data = quantity-adjustment display data for one row
    # ------------------------------------------------------------------

    ENDPOINT_ADJUST_QUANTITY: str = "/api/Common/AdjustQuantity"

    @staticmethod
    def get_adjust_quantity_params(map_id: int = None) -> dict:
        """Return query params for GET /api/common/adjustquantity."""
        params = {}
        if map_id is not None:
            params["MapID"] = map_id
        return params

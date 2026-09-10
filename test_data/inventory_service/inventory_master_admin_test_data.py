"""
Test data and helper methods for Inventory Master Admin APIs.

API Covered:
GET /api/Admin/itemnumber
"""


class InventoryMasterAdminTestData:
    """Centralized test data for Inventory Master Admin APIs."""

    # ========================================================================
    # Endpoints
    # ========================================================================
    ENDPOINT_ADMIN_ITEMNUMBER = "/api/Admin/itemnumber"
    ENDPOINT_ADMIN_INVENTORY = "/api/Admin/inventory"
    ENDPOINT_ADMIN_INVENTORYMASTERDATA = "/api/Admin/inventorymasterdata"
    ENDPOINT_ADMIN_INVENTORYMASTERLOCATION = "/api/Admin/inventorymasterlocation"
    ENDPOINT_ADMIN_LOCATION = "/api/Admin/location"
    ENDPOINT_ADMIN_NEXTITEMNUMBER = "/api/Admin/nextitemnumber"
    ENDPOINT_ADMIN_PREVIOUSITEMNUMBER = "/api/Admin/previousitemnumber"
    ENDPOINT_ADMIN_ITEMNUMBERCOUNT = "/api/Admin/itemnumbercount"
    ENDPOINT_ADMIN_DESCRIPTIONBYITEM = "/api/Admin/descriptionbyitem"
    ENDPOINT_ADMIN_INVENTORYMASTER = "/api/Admin/inventorymaster"
    ENDPOINT_ADMIN_INVENTORYMAP = "/api/Admin/inventorymap"
    ENDPOINT_ADMIN_ITEMDETAIL = "/api/Admin/itemdetail"
    ENDPOINT_ADMIN_TYPEAHEAD_INVENTORYMAP = "/api/Admin/typeaheadinventorymap"
    ENDPOINT_ADMIN_LOCATIONZONE_TYPEAHEAD_INVENTORYMAP = "/api/Admin/locationzonetypeaheadinventorymap"
    ENDPOINT_INVENTORY_CAROUSEL_ZONES = "/api/inventory/zones/carousel-zones"
    ENDPOINT_ADMIN_INVENTORYMAPOTQUARANTINE = "/api/Admin/inventorymapotquarantine"
    ENDPOINT_ADMIN_INVENTORYMAPOTUNQUARANTINE = "/api/Admin/inventorymapotUnquarantine"
    ENDPOINT_ADMIN_ITEMQUANTITY = "/api/Admin/itemquantity"
    ENDPOINT_ADMIN_DUPLICATEITEM = "/api/Admin/duplicateitem"
    ENDPOINT_ADMIN_DELETE_INVENTORYMAP = "/api/Admin/inventorymap"
    ENDPOINT_ADMIN_DELETE_INVENTORYMAP_LOCATION = "/api/Admin/inventorymap/location"
    ENDPOINT_ADMIN_DELETE_INVENTORYMAP_STORAGEBINS = "/api/Admin/inventorymap/storagebins"
    ENDPOINT_ADMIN_ITEMDELETE = "/api/Admin/itemdelete"
    ENDPOINT_ADMIN_ITEM = "/api/Admin/item"
    ENDPOINT_ADMIN_INVENTORYMASTER_PUT = "/api/Admin/inventorymaster"
    ENDPOINT_ADMIN_CLEARINVENTORYMAP = "/api/Admin/clearinventorymap"
    ENDPOINT_ADMIN_CLEARWHOLELOCATION = "/api/Admin/clearwholelocation"
    ENDPOINT_INVENTORY_LAYOUTS_CONTAINER_PUT = "/api/inventory/layouts/container"
    ENDPOINT_LEGACY_LAYOUTS_CONTAINER_PUT = "/api/layouts/container"
    ENDPOINT_PRODUCTIMAGES_FIND = "/api/ProductImages/FindProductImageItems"
    ENDPOINT_PRODUCTIMAGES_GET_BY_ITEM_NUMBER = "/api/ProductImages/GetProductImageByItemNumber"
    ENDPOINT_PRODUCTIMAGES_UPLOAD = "/api/ProductImages/UploadProductImage"
    ENDPOINT_PRODUCTIMAGES_GET_BY_ID = "/api/ProductImages/GetProductImageById"
    ENDPOINT_PRODUCTIMAGES_GET_IMAGE_DATA = "/api/ProductImages/GetImageData"
    ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE = "/api/ProductImages/GetItemNumbersUsingSameImage"
    ENDPOINT_PRODUCTIMAGES_CLEAR = "/api/ProductImages/ClearItemProductImage"
    ENDPOINT_PRODUCTIMAGES_SET = "/api/ProductImages/SetItemProductImage"
    ENDPOINT_HEALTH_ROOT = "/"
    ENDPOINT_INVENTORY_ITEMS = "/api/inventory/items"
    ENDPOINT_INVENTORY_INTERNAL_AVAILABILITY = "/api/inventory/internal/items/availability"
    ENDPOINT_INVENTORY_LAYOUTS_CONTAINER = "/api/inventory/layouts/container"
    ENDPOINT_INVENTORY_STORAGE_CONTAINERS_VALIDATE = "/api/inventory/storage-containers/validate"
    ENDPOINT_LAYOUTS = "/api/layouts"
    ENDPOINT_COMMON_SEARCHITEM = "/api/Common/searchitem"
    ENDPOINT_ADMIN_ITEM = "/api/Admin/item"
    ENDPOINT_ADMIN_ITEMDELETE = "/api/Admin/itemdelete"
    ENDPOINT_ADMIN_INVENTORYMASTEROTQUARANTINE = "/api/Admin/inventorymasterotquarantine"
    ENDPOINT_ADMIN_INVENTORYMASTEROTUNQUARANTINE = "/api/Admin/inventorymasterotunQuarantine"
    ENDPOINT_ADMIN_KITS = "/api/Admin/kits"
    ENDPOINT_ADMIN_KIT = "/api/Admin/kit"
    ENDPOINT_ADMIN_KITDELETE = "/api/Admin/kitdelete"
    ENDPOINT_ADMIN_VALIDATEKIT = "/api/Admin/validatekit"
    ENDPOINT_ADMIN_SCANCODES = "/api/Admin/scancodes"
    ENDPOINT_ADMIN_SCANCODEDELETE = "/api/Admin/scancodedelete"
    ENDPOINT_ADMIN_RTS = "/api/Admin/rts"
    ENDPOINT_ADMIN_REELQUANTITY = "/api/Admin/reelquantity"
    ENDPOINT_ADMIN_REELALL = "/api/Admin/reelall"

    # ========================================================================
    # HTTP Status Codes
    # ========================================================================
    STATUS_OK = 200
    STATUS_NO_CONTENT = 204
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ========================================================================
    # Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_itemnumber_params(item_number: str) -> dict:
        """
        Build query parameters for GET /api/Admin/itemnumber.

        Args:
            item_number: The item number to query (string).

        Returns:
            Dictionary with ItemNumber query parameter.
        """
        return {
            "ItemNumber": item_number,
        }

    @staticmethod
    def get_blank_itemnumber_params() -> dict:
        """
        Build query parameters with blank ItemNumber.

        Returns:
            Dictionary with empty ItemNumber query parameter.
        """
        return {
            "ItemNumber": "",
        }

    @staticmethod
    def get_missing_itemnumber_params() -> dict:
        """
        Build query parameters without ItemNumber.

        Returns:
            Empty dictionary (no ItemNumber parameter).
        """
        return {}

    # ========================================================================
    # GET /api/Admin/inventory Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_inventory_params(
        item_number: str = None,
        app: str = None,
        filter_param: str = None,
        new_item: bool = None,
    ) -> dict:
        """
        Build query parameters for GET /api/Admin/inventory.

        Args:
            item_number: ItemNumber query parameter (optional).
            app: App query parameter (optional).
            filter_param: Filter query parameter (optional).
            new_item: NewItem boolean query parameter (optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        if app is not None:
            params["App"] = app
        if filter_param is not None:
            params["Filter"] = filter_param
        if new_item is not None:
            params["NewItem"] = new_item
        return params

    # ========================================================================
    # GET /api/Admin/inventorymasterdata Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_inventorymasterdata_params(item_number: str) -> dict:
        """
        Build query parameters for GET /api/Admin/inventorymasterdata.

        Args:
            item_number: The item number to query (string).

        Returns:
            Dictionary with ItemNumber query parameter.
        """
        return {
            "ItemNumber": item_number,
        }

    # ========================================================================
    # PUT /api/Admin/itemnumber Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_item_number_update_payload() -> dict:
        """
        Build a valid ItemNumberUpdateRequest payload for PUT /api/Admin/itemnumber.

        Note: The exact schema is not fully documented in Swagger.
        This is a placeholder that should be updated with actual field requirements.

        Returns:
            Dictionary with ItemNumberUpdateRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # GET /api/Admin/inventorymasterlocation Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_inventorymasterlocation_params(
        draw: int = None,
        item_number: str = None,
        start: int = None,
        length: int = None,
        sort_column_number: int = None,
        sort_order: str = None,
    ) -> dict:
        """
        Build query parameters for GET /api/Admin/inventorymasterlocation.

        Args:
            draw: Draw counter for pagination (int, optional).
            item_number: ItemNumber to filter (string, optional).
            start: Start row for pagination (int, optional).
            length: Length/page size (int, optional).
            sort_column_number: Column number to sort by (int, optional).
            sort_order: Sort order direction (string, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if draw is not None:
            params["Draw"] = draw
        if item_number is not None:
            params["ItemNumber"] = item_number
        if start is not None:
            params["Start"] = start
        if length is not None:
            params["Length"] = length
        if sort_column_number is not None:
            params["SortColumnNumber"] = sort_column_number
        if sort_order is not None:
            params["SortOrder"] = sort_order
        return params

    # ========================================================================
    # GET /api/Admin/location Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_location_params(
        stock_code: str = None,
        page_number: int = None,
    ) -> dict:
        """
        Build query parameters for GET /api/Admin/location.

        Args:
            stock_code: StockCode to filter (string, optional).
            page_number: Page number for pagination (int, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if stock_code is not None:
            params["StockCode"] = stock_code
        if page_number is not None:
            params["PageNumber"] = page_number
        return params

    # ========================================================================
    # GET /api/Admin/nextitemnumber Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_nextitemnumber_params(
        item_number: str = None,
        filter_param: str = None,
        first_item: int = None,
    ) -> dict:
        """
        Build query parameters for GET /api/Admin/nextitemnumber.

        Args:
            item_number: ItemNumber to query (string, optional).
            filter_param: Filter criteria (string, optional).
            first_item: FirstItem flag (int, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        if filter_param is not None:
            params["Filter"] = filter_param
        if first_item is not None:
            params["FirstItem"] = first_item
        return params

    # ========================================================================
    # GET /api/Admin/previousitemnumber Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_previousitemnumber_params(
        item_number: str = None,
        filter_param: str = None,
        first_item: int = None,
    ) -> dict:
        """
        Build query parameters for GET /api/Admin/previousitemnumber.

        Args:
            item_number: ItemNumber to query (string, optional).
            filter_param: Filter criteria (string, optional).
            first_item: FirstItem flag (int, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        if filter_param is not None:
            params["Filter"] = filter_param
        if first_item is not None:
            params["FirstItem"] = first_item
        return params

    # ========================================================================
    # GET /api/Admin/itemnumbercount Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_itemnumbercount_params(
        item_number: str = None,
        filter_param: str = None,
        first_item: int = None,
    ) -> dict:
        """
        Build query parameters for GET /api/Admin/itemnumbercount.

        Args:
            item_number: ItemNumber to query (string, optional).
            filter_param: Filter criteria (string, optional).
            first_item: FirstItem flag (int, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        if filter_param is not None:
            params["Filter"] = filter_param
        if first_item is not None:
            params["FirstItem"] = first_item
        return params

    # ========================================================================
    # GET /api/Admin/descriptionbyitem Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_descriptionbyitem_params(item_number: str = None) -> dict:
        """
        Build query parameters for GET /api/Admin/descriptionbyitem.

        Args:
            item_number: ItemNumber to query (string, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        return params

    # ========================================================================
    # PUT /api/Admin/inventorymaster Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_inventorymaster_update_payload() -> dict:
        """
        Build a placeholder InventoryMasterDataRequest payload.

        Note: The exact schema is not fully documented in Swagger.
        Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with InventoryMasterDataRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # POST /api/Admin/item Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_insert_item_payload() -> dict:
        """
        Build a placeholder InsertItemNumber payload.

        Note: The exact schema is not fully documented in Swagger.
        Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with InsertItemNumber fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # POST /api/Admin/itemdelete Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_itemdelete_payload() -> dict:
        """
        Build a placeholder UpdateInventoryMasterQuarantineRequest payload.

        Note: The exact schema is not fully documented in Swagger.
        Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with UpdateInventoryMasterQuarantineRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # PUT /api/Admin/inventorymasterotquarantine Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_quarantine_payload() -> dict:
        """
        Build a placeholder UpdateInventoryMasterQuarantineRequest payload
        for PUT /api/Admin/inventorymasterotquarantine.

        Returns:
            Dictionary with UpdateInventoryMasterQuarantineRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # PUT /api/Admin/inventorymasterotunQuarantine Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_unquarantine_payload() -> dict:
        """
        Build a placeholder UpdateInventoryMasterQuarantineRequest payload
        for PUT /api/Admin/inventorymasterotunQuarantine.

        Returns:
            Dictionary with UpdateInventoryMasterQuarantineRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # GET /api/Admin/kits Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_kits_params(item_number: str = None) -> dict:
        """
        Build query parameters for GET /api/Admin/kits.

        Args:
            item_number: ItemNumber to query (string, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        return params

    # ========================================================================
    # POST /api/Admin/kit Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_kit_post_payload() -> dict:
        """
        Build a placeholder KitInventoryRequest payload for POST /api/Admin/kit.

        Returns:
            Dictionary with KitInventoryRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # PUT /api/Admin/kit Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_kit_put_payload() -> dict:
        """
        Build a placeholder UpdateKitInventoryRequest payload for PUT /api/Admin/kit.

        Returns:
            Dictionary with UpdateKitInventoryRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # POST /api/Admin/kitdelete Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_kitdelete_payload() -> dict:
        """
        Build a placeholder KitInventoryRequest payload for POST /api/Admin/kitdelete.

        Returns:
            Dictionary with KitInventoryRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # GET /api/Admin/validatekit Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_validatekit_params(
        kit: str = None,
        item_number: str = None,
    ) -> dict:
        """
        Build query parameters for GET /api/Admin/validatekit.

        Args:
            kit: Kit identifier (string, optional).
            item_number: ItemNumber to validate against (string, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if kit is not None:
            params["Kit"] = kit
        if item_number is not None:
            params["ItemNumber"] = item_number
        return params

    # ========================================================================
    # GET /api/Admin/scancodes Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_scancodes_params(item_number: str = None) -> dict:
        """
        Build query parameters for GET /api/Admin/scancodes.

        Args:
            item_number: ItemNumber to query scan codes for (string, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        return params

    # ========================================================================
    # POST /api/Admin/scancodes Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_scancodes_post_payload() -> dict:
        """
        Build a placeholder ScanCodesRequest payload for POST /api/Admin/scancodes.

        Note: The exact ScanCodesRequest schema is not fully documented in Swagger.
        Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with ScanCodesRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # PUT /api/Admin/scancodes Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_scancodes_put_payload() -> dict:
        """
        Build a placeholder UpdateScanCodesRequest payload for PUT /api/Admin/scancodes.

        Note: The exact UpdateScanCodesRequest schema is not fully documented in Swagger.
        Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with UpdateScanCodesRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # POST /api/Admin/scancodedelete Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_scancodedelete_payload() -> dict:
        """
        Build a placeholder ScanCodesRequest payload for POST /api/Admin/scancodedelete.

        Note: The exact ScanCodesRequest schema is not fully documented in Swagger.
        Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with ScanCodesRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # GET /api/Admin/rts Query Parameter Helpers
    # ========================================================================

    @staticmethod
    def get_rts_params(item_number: str = None) -> dict:
        """
        Build query parameters for GET /api/Admin/rts.

        Args:
            item_number: ItemNumber to query RTS data for (string, optional).

        Returns:
            Dictionary with provided query parameters.
        """
        params = {}
        if item_number is not None:
            params["ItemNumber"] = item_number
        return params

    # ========================================================================
    # PUT /api/Admin/reelquantity Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_reelquantity_payload() -> dict:
        """
        Build a placeholder UpdateReelQuantityRequest payload
        for PUT /api/Admin/reelquantity.

        Note: The exact UpdateReelQuantityRequest schema is not fully documented
        in Swagger. Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with UpdateReelQuantityRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

    # ========================================================================
    # PUT /api/Admin/reelall Request Body Helpers
    # ========================================================================

    @staticmethod
    def get_valid_reelall_payload() -> dict:
        """
        Build a placeholder UpdateReelAllRequest payload for PUT /api/Admin/reelall.

        Note: The exact UpdateReelAllRequest schema is not fully documented
        in Swagger. Update with actual field requirements from the QA environment.

        Returns:
            Dictionary with UpdateReelAllRequest fields.
        """
        return {
            "itemNumber": "ITEM001",
        }

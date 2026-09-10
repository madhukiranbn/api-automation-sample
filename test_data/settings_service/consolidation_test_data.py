"""
Test data for Consolidation Settings APIs.

Main Consolidation APIs:
GET  /api/settings/consolidation
PUT  /api/settings/consolidation

Shipping API:
PUT  /api/settings/consolidation/shipping

Markout APIs:
PUT  /api/settings/consolidation/markout
GET  /api/settings/consolidation/markout

Base URLs:

# Proxy APIs:
# config.base_url_bulkpro_qa
# https://pickpro-settings-service-qa.azurewebsites.net

Direct Settings Service API:
config.base_url_settings_qa
https://pickpro-settings-service-qa.azurewebsites.net
"""

from test_data.common.api_status_codes import APIStatusCodes


class ConsolidationTestData(APIStatusCodes):
    """Test data and constants for Consolidation Settings APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    # GET and PUT through frontend settings-api proxy
    ENDPOINT_CONSOLIDATION = "/api/settings/consolidation"

    # PUT Shipping through frontend settings-api proxy
    ENDPOINT_CONSOLIDATION_SHIPPING = (
        "/api/settings/consolidation/shipping"
    )

    # PUT Markout through frontend settings-api proxy
    ENDPOINT_CONSOLIDATION_MARKOUT = (
        "/api/settings/consolidation/markout"
    )

    # GET Markout directly through Settings Service
    ENDPOINT_GET_CONSOLIDATION_MARKOUT = (
        "/api/settings/consolidation/markout"
    )

    # ------------------------------------------------------------------
    # Success messages
    # ------------------------------------------------------------------

    PUT_SUCCESS_MESSAGE = (
        "Consolidation Settings updated successfully."
    )

    SHIPPING_PUT_SUCCESS_MESSAGE = (
        "Shipping Settings updated successfully."
    )

    MARKOUT_PUT_SUCCESS_MESSAGE = (
        "Markout Settings updated successfully."
    )

    # ------------------------------------------------------------------
    # Common response envelope fields
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # ------------------------------------------------------------------
    # All fields returned by GET /settings/consolidation
    # ------------------------------------------------------------------

    EXPECTED_DATA_FIELDS = [
        "packingListDefault",
        "defaultLookupType",
        "verifyEachItem",
        "autoCompleteBackordersAt",
        "packingListSort",
        "allowPacking",
        "confirmAndPacking",
        "autoPrintContainerPL",
        "autoPrintOrderPl",
        "autoPrintContainerLabel",
        "enterContainerId",
        "defaultTextForContainerId",
        "confirmQuantity",
        "freight",
        "freight1",
        "freight2",
        "weight",
        "length",
        "width",
        "height",
        "cube",
        "allowShipping",
        "stageNonPickProOrders",
        "validateStagingLocations",
        "userField1",
        "userField2",
        "userField3",
        "userField4",
        "userField5",
        "userField6",
        "userField7",
        "userField1Alias",
        "userField2Alias",
        "userField3Alias",
        "userField4Alias",
        "userField5Alias",
        "userField6Alias",
        "userField7Alias",
        "decrementInvOnCompletion",
        "autoPrintToteManifest",
        "autoPrintToteManifest2",
        "autoPrintMarkoutReport",
        "defaultViewType",
        "currentStatus",
        "short",
        "missed",
        "shipShort",
        "complete",
        "notInducted",
        "emailPickingSlip",
    ]

    # ------------------------------------------------------------------
    # Shipping fields
    # ------------------------------------------------------------------

    EXPECTED_SHIPPING_FIELDS = [
        "allowShipping",
        "allowPacking",
        "confirmAndPacking",
        "confirmQuantity",
        "autoPrintContainerPL",
        "autoPrintOrderPl",
        "autoPrintContainerLabel",
        "enterContainerId",
        "defaultTextForContainerId",
        "freight",
        "freight1",
        "freight2",
        "weight",
        "length",
        "width",
        "height",
        "cube",
        "userField1",
        "userField1Alias",
        "userField2",
        "userField2Alias",
        "userField3",
        "userField3Alias",
        "userField4",
        "userField4Alias",
        "userField5",
        "userField5Alias",
        "userField6",
        "userField6Alias",
        "userField7",
        "userField7Alias",
    ]

    SHIPPING_BOOLEAN_FIELDS = [
        "allowShipping",
        "allowPacking",
        "confirmAndPacking",
        "confirmQuantity",
        "autoPrintContainerPL",
        "autoPrintOrderPl",
        "autoPrintContainerLabel",
        "enterContainerId",
        "freight",
        "freight1",
        "freight2",
        "weight",
        "length",
        "width",
        "height",
        "cube",
        "userField1",
        "userField2",
        "userField3",
        "userField4",
        "userField5",
        "userField6",
        "userField7",
    ]

    SHIPPING_ALIAS_FIELDS = [
        "defaultTextForContainerId",
        "userField1Alias",
        "userField2Alias",
        "userField3Alias",
        "userField4Alias",
        "userField5Alias",
        "userField6Alias",
        "userField7Alias",
    ]

    # ------------------------------------------------------------------
    # Markout fields
    # ------------------------------------------------------------------

    EXPECTED_MARKOUT_FIELDS = [
        "defaultViewType",
        "autoPrintMarkoutReport",
        "autoPrintToteManifest",
        "autoPrintToteManifest2",
        "decrementInvOnCompletion",
        "currentStatus",
        "missed",
        "short",
        "shipShort",
        "complete",
        "notInducted",
    ]

    MARKOUT_BOOLEAN_FIELDS = [
        "autoPrintMarkoutReport",
        "autoPrintToteManifest",
        "autoPrintToteManifest2",
        "decrementInvOnCompletion",
        "currentStatus",
        "missed",
        "short",
        "shipShort",
        "complete",
        "notInducted",
    ]

    # ------------------------------------------------------------------
    # Valid dropdown / enum values
    # ------------------------------------------------------------------

    PACKING_LIST_DEFAULT_VALUES = [
        "Packing List",
        "Packing List 2",
    ]

    DEFAULT_LOOKUP_TYPE_VALUES = [
        "Lot Number",
        "Region",
        "Item Number",
        "Serial Number",
        "Any Code",
    ]

    VERIFY_EACH_ITEM_VALUES = [
        "Yes",
        "No",
    ]

    PACKING_LIST_SORT_VALUES = [
        "[Item Number], [Line Number]",
        "[Line Number], [Item Number]",
        "[Tote ID], [Item Number], [Line Number]",
        "[Tote ID], [Line Number], [Item Number]",
    ]

    MARKOUT_DEFAULT_VIEW_TYPE_VALUES = [
        "View by Order",
        "View by Tote",
    ]

    # ------------------------------------------------------------------
    # Main Consolidation payload methods
    # ------------------------------------------------------------------

    @staticmethod
    def get_valid_put_payload() -> dict:
        """Return a valid main consolidation PUT payload."""
        return {
            "packingListDefault": "Packing List",
            "verifyEachItem": "Yes",
            "packingListSort": (
                "[Tote ID], [Line Number], [Item Number]"
            ),
            "defaultLookupType": "Item Number",
            "autoCompleteBackordersAt": True,
            "stageNonPickProOrders": True,
            "emailPickingSlip": False,
            "validateStagingLocations": False,
        }

    @staticmethod
    def get_put_payload_with_packing_list_2() -> dict:
        """Return an alternate valid main consolidation payload."""
        return {
            "packingListDefault": "Packing List 2",
            "verifyEachItem": "No",
            "packingListSort": (
                "[Item Number], [Line Number]"
            ),
            "defaultLookupType": "Lot Number",
            "autoCompleteBackordersAt": False,
            "stageNonPickProOrders": False,
            "emailPickingSlip": True,
            "validateStagingLocations": True,
        }

    @staticmethod
    def get_put_payload_all_sort_options(
        sort_value: str,
    ) -> dict:
        """Return payload with the supplied packing-list sort value."""
        payload = ConsolidationTestData.get_valid_put_payload()
        payload["packingListSort"] = sort_value
        return payload

    @staticmethod
    def get_put_payload_all_lookup_types(
        lookup_type: str,
    ) -> dict:
        """Return payload with the supplied lookup type."""
        payload = ConsolidationTestData.get_valid_put_payload()
        payload["defaultLookupType"] = lookup_type
        return payload

    @staticmethod
    def build_main_payload_from_get_data(
        data: dict,
    ) -> dict:
        """Build a main consolidation restore payload from GET data."""
        return {
            "packingListDefault": data["packingListDefault"],
            "verifyEachItem": data["verifyEachItem"],
            "packingListSort": data["packingListSort"],
            "defaultLookupType": data["defaultLookupType"],
            "autoCompleteBackordersAt": (
                data["autoCompleteBackordersAt"]
            ),
            "stageNonPickProOrders": (
                data["stageNonPickProOrders"]
            ),
            "emailPickingSlip": data["emailPickingSlip"],
            "validateStagingLocations": (
                data["validateStagingLocations"]
            ),
        }

    # ------------------------------------------------------------------
    # Shipping payload methods
    # ------------------------------------------------------------------

    @staticmethod
    def get_valid_shipping_payload() -> dict:
        """Return a valid consolidation shipping payload."""
        return {
            "allowShipping": True,
            "allowPacking": True,
            "confirmAndPacking": False,
            "confirmQuantity": False,
            "autoPrintContainerPL": False,
            "autoPrintOrderPl": False,
            "autoPrintContainerLabel": False,
            "enterContainerId": False,
            "defaultTextForContainerId": "",
            "freight": False,
            "freight1": False,
            "freight2": False,
            "weight": False,
            "length": False,
            "width": False,
            "height": False,
            "cube": False,
            "userField1": False,
            "userField1Alias": "",
            "userField2": False,
            "userField2Alias": "",
            "userField3": False,
            "userField3Alias": "",
            "userField4": False,
            "userField4Alias": "",
            "userField5": False,
            "userField5Alias": "",
            "userField6": False,
            "userField6Alias": "",
            "userField7": False,
            "userField7Alias": "",
        }

    @staticmethod
    def get_alternate_shipping_payload() -> dict:
        """Return alternate values for persistence verification."""
        payload = (
            ConsolidationTestData.get_valid_shipping_payload()
        )

        payload.update({
            "allowShipping": True,
            "allowPacking": False,
            "confirmAndPacking": True,
            "confirmQuantity": True,
            "autoPrintContainerPL": True,
            "autoPrintOrderPl": True,
            "autoPrintContainerLabel": True,
            "enterContainerId": True,
            "defaultTextForContainerId": "AUTO-CONTAINER",
            "freight": True,
            "weight": True,
            "length": True,
            "width": True,
            "height": True,
            "cube": True,
            "userField1": True,
            "userField1Alias": "Automation Field 1",
        })

        return payload

    @staticmethod
    def build_shipping_payload_from_get_data(
        data: dict,
    ) -> dict:
        """Build shipping restore payload from consolidation GET data."""
        return {
            field: data.get(field)
            for field in ConsolidationTestData.EXPECTED_SHIPPING_FIELDS
        }

    @staticmethod
    def get_shipping_payload_missing_required_field() -> dict:
        """Return shipping payload with allowShipping removed."""
        payload = (
            ConsolidationTestData.get_valid_shipping_payload()
        )
        payload.pop("allowShipping", None)
        return payload

    @staticmethod
    def get_shipping_payload_with_invalid_boolean() -> dict:
        """Return shipping payload with invalid boolean type."""
        payload = (
            ConsolidationTestData.get_valid_shipping_payload()
        )
        payload["allowShipping"] = "invalid-boolean"
        return payload

    @staticmethod
    def get_shipping_payload_with_alias(
        alias_field: str,
        alias_value: str,
    ) -> dict:
        """Return shipping payload with a supplied alias value."""
        payload = (
            ConsolidationTestData.get_valid_shipping_payload()
        )
        payload[alias_field] = alias_value
        return payload

    # ------------------------------------------------------------------
    # Markout payload methods
    # ------------------------------------------------------------------

    @staticmethod
    def get_valid_markout_payload() -> dict:
        """Return a valid consolidation markout payload."""
        return {
            "defaultViewType": "View by Order",
            "autoPrintMarkoutReport": False,
            "autoPrintToteManifest": False,
            "autoPrintToteManifest2": False,
            "decrementInvOnCompletion": False,
            "currentStatus": False,
            "short": False,
            "missed": False,
            "shipShort": False,
            "complete": False,
            "notInducted": False,
        }

    @staticmethod
    def get_markout_payload_view_by_tote() -> dict:
        """Return markout payload using View by Tote."""
        payload = (
            ConsolidationTestData.get_valid_markout_payload()
        )
        payload["defaultViewType"] = "View by Tote"
        return payload

    @staticmethod
    def get_markout_payload_for_view_type(
        view_type: str,
    ) -> dict:
        """Return markout payload for a supplied valid view type."""
        payload = (
            ConsolidationTestData.get_valid_markout_payload()
        )
        payload["defaultViewType"] = view_type
        return payload

    @staticmethod
    def get_alternate_markout_payload() -> dict:
        """Return alternate markout values for persistence testing."""
        return {
            "defaultViewType": "View by Tote",
            "autoPrintMarkoutReport": True,
            "autoPrintToteManifest": True,
            "autoPrintToteManifest2": True,
            "decrementInvOnCompletion": True,
            "currentStatus": True,
            "short": True,
            "missed": True,
            "shipShort": True,
            "complete": True,
            "notInducted": True,
        }

    @staticmethod
    def build_markout_payload_from_get_data(
        data: dict,
    ) -> dict:
        """Build a markout restore payload from GET response data."""
        return {
            field: data.get(field)
            for field in ConsolidationTestData.EXPECTED_MARKOUT_FIELDS
        }

    @staticmethod
    def get_markout_payload_missing_view_type() -> dict:
        """Return markout payload without defaultViewType."""
        payload = (
            ConsolidationTestData.get_valid_markout_payload()
        )
        payload.pop("defaultViewType", None)
        return payload

    @staticmethod
    def get_markout_payload_with_invalid_view_type() -> dict:
        """Return markout payload with unsupported view type."""
        payload = (
            ConsolidationTestData.get_valid_markout_payload()
        )
        payload["defaultViewType"] = "Invalid View Type"
        return payload

    @staticmethod
    def get_markout_payload_with_invalid_boolean() -> dict:
        """Return markout payload with invalid boolean type."""
        payload = (
            ConsolidationTestData.get_valid_markout_payload()
        )
        payload["autoPrintMarkoutReport"] = "invalid-boolean"
        return payload